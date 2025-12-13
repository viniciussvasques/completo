"""
API para busca automática de leads
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.contact import Contact
from app.models.lead_finder_config import LeadFinderConfig
from app.api.dependencies import get_current_user
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import httpx
import re
from urllib.parse import quote_plus, urlparse
import json

router = APIRouter(prefix="/lead-finder", tags=["lead-finder"])

class LeadSearchRequest(BaseModel):
    query: str
    location: Optional[str] = None
    source: str = "google_maps"  # google_maps, web_search, linkedin, all
    max_results: int = 20

class Lead(BaseModel):
    name: str
    company: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    category: Optional[str] = None
    source: str
    raw_data: Optional[Dict[str, Any]] = None

class SaveLeadsRequest(BaseModel):
    leads: List[Lead]

async def get_api_config(provider: str, db: AsyncSession) -> Optional[LeadFinderConfig]:
    """Obtém configuração de API se disponível e ativa"""
    result = await db.execute(
        select(LeadFinderConfig).where(
            LeadFinderConfig.provider == provider,
            LeadFinderConfig.is_active == True
        )
    )
    return result.scalar_one_or_none()

async def search_google_maps(query: str, location: str = "", max_results: int = 20, db: Optional[AsyncSession] = None) -> List[Lead]:
    """Busca leads no Google Maps"""
    leads = []
    
    try:
        # Verificar se há API key configurada
        api_config = None
        if db:
            api_config = await get_api_config("google_maps", db)
        
        # Construir query de busca
        search_query = query
        if location:
            search_query += f" em {location}"
        
        # Se tiver API key, usar Google Maps Places API
        if api_config and api_config.api_key:
            try:
                async with httpx.AsyncClient() as client:
                    # Usar Places API Text Search
                    places_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
                    params = {
                        "query": search_query,
                        "key": api_config.api_key,
                        "language": "pt-BR"
                    }
                    if location:
                        params["region"] = "br"  # Ajustar conforme necessário
                    
                    response = await client.get(places_url, params=params, timeout=15.0)
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("status") == "OK" and "results" in data:
                            for place in data["results"][:max_results]:
                                try:
                                    # Obter detalhes completos do lugar
                                    place_id = place.get("place_id")
                                    details = None
                                    
                                    if place_id:
                                        details_url = "https://maps.googleapis.com/maps/api/place/details/json"
                                        details_params = {
                                            "place_id": place_id,
                                            "key": api_config.api_key,
                                            "fields": "name,formatted_address,formatted_phone_number,website,rating,user_ratings_total,types",
                                            "language": "pt-BR"
                                        }
                                        details_response = await client.get(details_url, params=details_params, timeout=15.0)
                                        if details_response.status_code == 200:
                                            details_data = details_response.json()
                                            if details_data.get("status") == "OK":
                                                details = details_data.get("result", {})
                                    
                                    # Extrair informações
                                    name = place.get("name", "")
                                    address = details.get("formatted_address") if details else place.get("formatted_address")
                                    phone = details.get("formatted_phone_number") if details else None
                                    website = details.get("website") if details else None
                                    rating = place.get("rating") or (details.get("rating") if details else None)
                                    reviews = place.get("user_ratings_total") or (details.get("user_ratings_total") if details else None)
                                    types = place.get("types", [])
                                    category = types[0] if types else None
                                    
                                    lead = Lead(
                                        name=name,
                                        address=address,
                                        phone=phone,
                                        website=website,
                                        rating=rating,
                                        reviews=reviews,
                                        category=category,
                                        source="google_maps",
                                        raw_data={
                                            "place_id": place_id,
                                            "url": f"https://www.google.com/maps/place/?q=place_id:{place_id}" if place_id else None
                                        }
                                    )
                                    leads.append(lead)
                                except Exception as e:
                                    print(f"Erro ao processar lugar do Google Maps: {e}")
                                    continue
                            
                            return leads  # Retornar se conseguiu resultados via API
            except Exception as e:
                print(f"Erro ao usar Google Maps Places API: {e}")
                # Continuar com fallback
        
        # Fallback: Usar DuckDuckGo para buscar no Google Maps (quando não há API key)
        async with httpx.AsyncClient() as client:
            # Buscar no Google Maps via DuckDuckGo
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus('site:google.com/maps ' + search_query)}"
            
            response = await client.get(
                search_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
                timeout=15.0,
                follow_redirects=True
            )
            
            if response.status_code == 200:
                html = response.text
                
                # Extrair links do Google Maps
                map_links = re.findall(
                    r'https?://(?:www\.)?google\.com/maps[^\s"<>]+',
                    html
                )
                
                # Processar cada link encontrado (limitado)
                for link in map_links[:max_results]:
                    try:
                        # Extrair informações básicas do link
                        # Google Maps links geralmente contêm informações no formato:
                        # /maps/place/Nome+do+Negócio/@lat,lng
                        place_match = re.search(r'/maps/place/([^/@]+)', link)
                        if place_match:
                            name = place_match.group(1).replace('+', ' ').replace('%20', ' ')
                            
                            lead = Lead(
                                name=name,
                                address=location if location else None,
                                source="google_maps",
                                raw_data={"url": link}
                            )
                            leads.append(lead)
                    except Exception as e:
                        print(f"Erro ao processar link do Google Maps: {e}")
                        continue
                
                # Se não encontrou via DuckDuckGo, tentar busca direta
                if not leads:
                    # Buscar diretamente no Google Maps (scraping)
                    direct_url = f"https://www.google.com/maps/search/{quote_plus(search_query)}"
                    
                    try:
                        direct_response = await client.get(
                            direct_url,
                            headers={
                                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                            },
                            timeout=15.0,
                            follow_redirects=True
                        )
                        
                        if direct_response.status_code == 200:
                            # Google Maps usa JavaScript, então precisamos de uma abordagem diferente
                            # Por enquanto, retornar resultados baseados na busca
                            # Em produção, considere usar Google Maps Places API
                            pass
                    except:
                        pass
    except Exception as e:
        print(f"Erro ao buscar no Google Maps: {e}")
    
    return leads

async def search_web(query: str, location: str = "", max_results: int = 20) -> List[Lead]:
    """Busca leads via busca web genérica"""
    leads = []
    
    try:
        search_query = query
        if location:
            search_query += f" {location}"
        
        async with httpx.AsyncClient() as client:
            # Usar DuckDuckGo para busca
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(search_query)}"
            
            response = await client.get(
                search_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
                timeout=15.0,
                follow_redirects=True
            )
            
            if response.status_code == 200:
                html = response.text
                
                # Extrair resultados
                result_sections = re.split(
                    r'<div[^>]*class="[^"]*result[^"]*"[^>]*>',
                    html,
                    flags=re.IGNORECASE
                )
                
                for section in result_sections[1:max_results+1]:
                    # Extrair título
                    title_match = re.search(
                        r'<a[^>]*class="[^"]*result__a[^"]*"[^>]*>([^<]+)</a>',
                        section,
                        re.IGNORECASE
                    )
                    
                    if title_match:
                        title = title_match.group(1)
                        # Limpar HTML
                        title = re.sub(r'<[^>]+>', '', title)
                        title = title.replace('&amp;', '&').strip()
                        
                        # Extrair URL
                        url_match = re.search(
                            r'<a[^>]*href="([^"]*)"[^>]*class="[^"]*result__a',
                            section,
                            re.IGNORECASE
                        )
                        url = url_match.group(1) if url_match else None
                        
                        # Extrair snippet
                        snippet_match = re.search(
                            r'<a[^>]*class="[^"]*result__snippet[^"]*"[^>]*>([^<]+)</a>',
                            section,
                            re.IGNORECASE
                        )
                        snippet = snippet_match.group(1) if snippet_match else None
                        if snippet:
                            snippet = re.sub(r'<[^>]+>', '', snippet).strip()
                        
                        # Tentar extrair informações do snippet
                        phone_match = re.search(r'(\+?[\d\s\-\(\)]{10,})', snippet or "")
                        phone = phone_match.group(1) if phone_match else None
                        
                        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', snippet or "")
                        email = email_match.group(1) if email_match else None
                        
                        # Extrair domínio do URL
                        website = None
                        if url:
                            try:
                                parsed = urlparse(url)
                                website = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme else parsed.netloc
                            except:
                                pass
                        
                        lead = Lead(
                            name=title,
                            phone=phone,
                            email=email,
                            website=website,
                            source="web_search",
                            raw_data={
                                "url": url,
                                "snippet": snippet
                            }
                        )
                        leads.append(lead)
    except Exception as e:
        print(f"Erro ao buscar na web: {e}")
    
    return leads

@router.post("/search")
async def search_leads(
    request: LeadSearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Busca leads em diferentes fontes"""
    all_leads = []
    
    try:
        if request.source == "google_maps" or request.source == "all":
            google_leads = await search_google_maps(
                request.query,
                request.location or "",
                request.max_results,
                db
            )
            all_leads.extend(google_leads)
        
        if request.source == "web_search" or request.source == "all":
            web_leads = await search_web(
                request.query,
                request.location or "",
                request.max_results
            )
            all_leads.extend(web_leads)
        
        # Remover duplicados (por nome)
        seen_names = set()
        unique_leads = []
        for lead in all_leads:
            name_lower = lead.name.lower().strip()
            if name_lower not in seen_names:
                seen_names.add(name_lower)
                unique_leads.append(lead)
        
        # Limitar resultados
        unique_leads = unique_leads[:request.max_results]
        
        return {
            "leads": [lead.dict() for lead in unique_leads],
            "total": len(unique_leads)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao buscar leads: {str(e)}"
        )

@router.post("/save")
async def save_leads(
    request: SaveLeadsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Salva leads encontrados como contatos no CRM"""
    saved_count = 0
    
    try:
        for lead_data in request.leads:
            # Verificar se já existe contato com mesmo nome ou email
            from sqlalchemy import select, or_
            from app.models.contact import Contact
            
            existing = await db.execute(
                select(Contact).where(
                    or_(
                        Contact.name.ilike(f"%{lead_data.name}%"),
                        (Contact.email == lead_data.email if lead_data.email else False)
                    )
                )
            )
            
            if existing.scalar_one_or_none():
                continue  # Pular se já existe
            
            # Criar novo contato
            contact = Contact(
                name=lead_data.name,
                email=lead_data.email,
                phone=lead_data.phone,
                company=lead_data.company or lead_data.name,
                status="lead",
                source="lead_finder",
                notes=f"Encontrado via {lead_data.source}. "
                      f"{'Endereço: ' + lead_data.address if lead_data.address else ''} "
                      f"{'Website: ' + lead_data.website if lead_data.website else ''} "
                      f"{'Categoria: ' + lead_data.category if lead_data.category else ''}"
            )
            
            db.add(contact)
            saved_count += 1
        
        await db.commit()
        
        return {
            "saved": saved_count,
            "total": len(request.leads)
        }
    
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao salvar leads: {str(e)}"
        )

