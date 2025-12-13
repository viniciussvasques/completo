"""
API para análise de sentimento e priorização de leads usando IA
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.core.database import get_db
from app.models.user import User
from app.models.contact import Contact
from app.models.activity import Activity
from app.models.sentiment_analysis import SentimentAnalysis, PriorityLevel
from app.api.dependencies import get_current_user, get_user_role_str
from app.api.ai import call_ai_api, get_active_ai_config
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
import re

router = APIRouter(prefix="/ai/sentiment", tags=["ai-sentiment"])

class SentimentAnalysisResponse(BaseModel):
    id: int
    contact_id: int
    activity_id: Optional[int] = None
    sentiment_score: float
    engagement_score: int
    priority: str
    summary: Optional[str] = None
    recommendations: Optional[Dict[str, Any]] = None
    analyzed_at: datetime
    
    class Config:
        from_attributes = True

async def analyze_text_sentiment(text: str, db: AsyncSession) -> Dict[str, Any]:
    """Analisa o sentimento de um texto usando IA"""
    if not text or len(text.strip()) < 10:
        return {
            "sentiment_score": 0.0,
            "engagement_score": 50,
            "priority": PriorityLevel.MEDIUM.value,
            "summary": "Texto muito curto para análise",
            "recommendations": []
        }
    
    prompt = f"""Você é um especialista em análise de sentimento e engajamento comercial. Analise o seguinte texto e forneça uma análise estruturada.

TEXTO PARA ANÁLISE:
{text}

INSTRUÇÕES:
Analise o texto e forneça:
1. Sentimento (score de -1.0 a 1.0, onde -1.0 é muito negativo e 1.0 é muito positivo)
2. Nível de engajamento (0 a 100, onde 100 é muito engajado)
3. Prioridade (high, medium, low)
4. Resumo da análise (2-3 frases)
5. Recomendações de ação (lista de 2-4 ações sugeridas)

Responda APENAS com um JSON válido no seguinte formato:
{{
    "sentiment_score": 0.75,
    "engagement_score": 85,
    "priority": "high",
    "summary": "Resumo da análise em 2-3 frases",
    "recommendations": [
        "Recomendação 1",
        "Recomendação 2"
    ]
}}

IMPORTANTE: Responda APENAS com o JSON, sem texto adicional antes ou depois."""

    try:
        ai_config = await get_active_ai_config(db)
        if not ai_config:
            raise HTTPException(status_code=500, detail="Nenhuma configuração de IA ativa encontrada")
        
        response = await call_ai_api(prompt, max_tokens=500, db=db, config=ai_config)
        
        # Extrair JSON da resposta
        json_match = re.search(r'\{[^{}]*\}', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            try:
                analysis = json.loads(json_str)
                
                # Validar e normalizar
                sentiment_score = float(analysis.get("sentiment_score", 0.0))
                engagement_score = int(analysis.get("engagement_score", 50))
                priority = analysis.get("priority", "medium").lower()
                
                # Garantir valores válidos
                sentiment_score = max(-1.0, min(1.0, sentiment_score))
                engagement_score = max(0, min(100, engagement_score))
                
                if priority not in ["high", "medium", "low"]:
                    # Determinar prioridade baseado em scores
                    if engagement_score >= 70 and sentiment_score >= 0.5:
                        priority = "high"
                    elif engagement_score >= 50 and sentiment_score >= 0.0:
                        priority = "medium"
                    else:
                        priority = "low"
                
                return {
                    "sentiment_score": sentiment_score,
                    "engagement_score": engagement_score,
                    "priority": priority,
                    "summary": analysis.get("summary", ""),
                    "recommendations": analysis.get("recommendations", [])
                }
            except json.JSONDecodeError:
                pass
        
        # Fallback se não conseguir parsear JSON
        # Análise simples baseada em palavras-chave
        text_lower = text.lower()
        positive_words = ["interessado", "gostaria", "quero", "preciso", "urgente", "sim", "ok", "ótimo", "perfeito"]
        negative_words = ["não", "cancelar", "desistir", "não quero", "não preciso"]
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        sentiment_score = 0.0
        if positive_count > negative_count:
            sentiment_score = min(0.8, 0.3 + (positive_count * 0.1))
        elif negative_count > positive_count:
            sentiment_score = max(-0.8, -0.3 - (negative_count * 0.1))
        
        engagement_score = min(100, 50 + (len(text) // 10))
        
        if engagement_score >= 70 and sentiment_score >= 0.5:
            priority = "high"
        elif engagement_score >= 50:
            priority = "medium"
        else:
            priority = "low"
        
        return {
            "sentiment_score": sentiment_score,
            "engagement_score": engagement_score,
            "priority": priority,
            "summary": "Análise automática baseada em palavras-chave",
            "recommendations": []
        }
        
    except Exception as e:
        # Fallback em caso de erro
        return {
            "sentiment_score": 0.0,
            "engagement_score": 50,
            "priority": PriorityLevel.MEDIUM.value,
            "summary": f"Erro na análise: {str(e)}",
            "recommendations": []
        }

@router.post("/analyze-contact/{contact_id}")
async def analyze_contact_sentiment(
    contact_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analisa o sentimento e prioriza um contato baseado em todas as interações"""
    try:
        # Buscar contato
        result = await db.execute(
            select(Contact).where(Contact.id == contact_id)
        )
        contact = result.scalar_one_or_none()
        
        if not contact:
            raise HTTPException(status_code=404, detail="Contato não encontrado")
        
        # Verificar permissão
        user_role = get_user_role_str(current_user)
        if user_role == "vendedor" and contact.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Sem permissão")
        
        # Buscar todas as atividades relacionadas
        result = await db.execute(
            select(Activity)
            .where(Activity.contact_id == contact_id)
            .order_by(Activity.created_at.desc())
            .limit(20)  # Últimas 20 atividades
        )
        activities = result.scalars().all()
        
        # Coletar textos para análise
        texts_to_analyze = []
        
        # Adicionar notas do contato
        if contact.notes:
            texts_to_analyze.append(f"Notas do contato: {contact.notes}")
        
        # Adicionar descrições de atividades recentes
        for activity in activities:
            if activity.description:
                texts_to_analyze.append(f"{activity.type}: {activity.description}")
            if activity.subject:
                texts_to_analyze.append(f"Assunto: {activity.subject}")
        
        # Se não houver texto suficiente, usar informações básicas
        if not texts_to_analyze:
            texts_to_analyze.append(f"Contato: {contact.name}, Empresa: {contact.company or 'Não informado'}, Status: {contact.status}")
        
        # Combinar todos os textos
        combined_text = "\n\n".join(texts_to_analyze)
        
        # Analisar sentimento
        analysis_result = await analyze_text_sentiment(combined_text, db)
        
        # Calcular score médio considerando múltiplas interações
        if len(activities) > 0:
            # Ajustar scores baseado em número de interações
            interaction_bonus = min(20, len(activities) * 2)  # Bônus até 20 pontos
            analysis_result["engagement_score"] = min(100, analysis_result["engagement_score"] + interaction_bonus)
        
        # Criar ou atualizar análise de sentimento
        result = await db.execute(
            select(SentimentAnalysis)
            .where(SentimentAnalysis.contact_id == contact_id)
            .order_by(SentimentAnalysis.analyzed_at.desc())
        )
        existing_analysis = result.scalar_one_or_none()
        
        if existing_analysis:
            # Atualizar análise existente
            existing_analysis.sentiment_score = analysis_result["sentiment_score"]
            existing_analysis.engagement_score = analysis_result["engagement_score"]
            existing_analysis.priority = analysis_result["priority"]
            existing_analysis.summary = analysis_result["summary"]
            existing_analysis.recommendations = analysis_result["recommendations"]
            existing_analysis.analysis_text = combined_text[:1000]  # Limitar tamanho
            existing_analysis.analyzed_at = datetime.utcnow()
            analysis = existing_analysis
        else:
            # Criar nova análise
            analysis = SentimentAnalysis(
                contact_id=contact_id,
                sentiment_score=analysis_result["sentiment_score"],
                engagement_score=analysis_result["engagement_score"],
                priority=analysis_result["priority"],
                summary=analysis_result["summary"],
                recommendations=analysis_result["recommendations"],
                analysis_text=combined_text[:1000],
                factors={
                    "activities_count": len(activities),
                    "has_notes": bool(contact.notes),
                    "text_length": len(combined_text)
                }
            )
            db.add(analysis)
        
        await db.commit()
        await db.refresh(analysis)
        
        return SentimentAnalysisResponse(
            id=analysis.id,
            contact_id=analysis.contact_id,
            activity_id=analysis.activity_id,
            sentiment_score=analysis.sentiment_score,
            engagement_score=analysis.engagement_score,
            priority=analysis.priority,
            summary=analysis.summary,
            recommendations=analysis.recommendations,
            analyzed_at=analysis.analyzed_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao analisar sentimento: {str(e)}")

@router.post("/analyze-activity/{activity_id}")
async def analyze_activity_sentiment(
    activity_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analisa o sentimento de uma atividade específica"""
    try:
        # Buscar atividade
        result = await db.execute(
            select(Activity).where(Activity.id == activity_id)
        )
        activity = result.scalar_one_or_none()
        
        if not activity:
            raise HTTPException(status_code=404, detail="Atividade não encontrada")
        
        # Verificar permissão
        user_role = get_user_role_str(current_user)
        if user_role == "vendedor" and activity.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Sem permissão")
        
        # Coletar texto da atividade
        text_to_analyze = ""
        if activity.description:
            text_to_analyze = activity.description
        if activity.subject:
            text_to_analyze = f"{activity.subject}\n\n{text_to_analyze}"
        
        if not text_to_analyze.strip():
            raise HTTPException(status_code=400, detail="Atividade não possui texto para análise")
        
        # Analisar sentimento
        analysis_result = await analyze_text_sentiment(text_to_analyze, db)
        
        # Criar análise de sentimento para a atividade
        analysis = SentimentAnalysis(
            contact_id=activity.contact_id,
            activity_id=activity_id,
            sentiment_score=analysis_result["sentiment_score"],
            engagement_score=analysis_result["engagement_score"],
            priority=analysis_result["priority"],
            summary=analysis_result["summary"],
            recommendations=analysis_result["recommendations"],
            analysis_text=text_to_analyze[:1000],
            factors={
                "activity_type": activity.type,
                "activity_status": activity.status
            }
        )
        
        db.add(analysis)
        await db.commit()
        await db.refresh(analysis)
        
        return SentimentAnalysisResponse(
            id=analysis.id,
            contact_id=analysis.contact_id,
            activity_id=analysis.activity_id,
            sentiment_score=analysis.sentiment_score,
            engagement_score=analysis.engagement_score,
            priority=analysis.priority,
            summary=analysis.summary,
            recommendations=analysis.recommendations,
            analyzed_at=analysis.analyzed_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao analisar sentimento: {str(e)}")

@router.get("/contact/{contact_id}")
async def get_contact_sentiment(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Busca a análise de sentimento mais recente de um contato"""
    try:
        # Verificar permissão
        result = await db.execute(
            select(Contact).where(Contact.id == contact_id)
        )
        contact = result.scalar_one_or_none()
        
        if not contact:
            raise HTTPException(status_code=404, detail="Contato não encontrado")
        
        user_role = get_user_role_str(current_user)
        if user_role == "vendedor" and contact.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Sem permissão")
        
        # Buscar análise mais recente
        result = await db.execute(
            select(SentimentAnalysis)
            .where(SentimentAnalysis.contact_id == contact_id)
            .order_by(SentimentAnalysis.analyzed_at.desc())
        )
        analysis = result.scalar_one_or_none()
        
        if not analysis:
            return {"message": "Nenhuma análise encontrada para este contato"}
        
        return SentimentAnalysisResponse(
            id=analysis.id,
            contact_id=analysis.contact_id,
            activity_id=analysis.activity_id,
            sentiment_score=analysis.sentiment_score,
            engagement_score=analysis.engagement_score,
            priority=analysis.priority,
            summary=analysis.summary,
            recommendations=analysis.recommendations,
            analyzed_at=analysis.analyzed_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar análise: {str(e)}")

@router.get("/prioritized-leads")
async def get_prioritized_leads(
    priority: Optional[str] = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista leads priorizados por análise de sentimento"""
    try:
        user_role = get_user_role_str(current_user)
        
        # Query base
        query = (
            select(
                Contact,
                SentimentAnalysis.engagement_score,
                SentimentAnalysis.sentiment_score,
                SentimentAnalysis.priority,
                SentimentAnalysis.analyzed_at
            )
            .join(SentimentAnalysis, Contact.id == SentimentAnalysis.contact_id)
            .where(Contact.status == "lead")
        )
        
        # Filtrar por owner se for vendedor
        if user_role == "vendedor":
            query = query.where(Contact.owner_id == current_user.id)
        
        # Filtrar por prioridade se especificado
        if priority:
            query = query.where(SentimentAnalysis.priority == priority)
        
        # Ordenar por engajamento e sentimento
        query = query.order_by(
            desc(SentimentAnalysis.engagement_score),
            desc(SentimentAnalysis.sentiment_score)
        ).limit(limit)
        
        result = await db.execute(query)
        rows = result.all()
        
        leads = []
        for contact, engagement_score, sentiment_score, priority_level, analyzed_at in rows:
            leads.append({
                "contact": {
                    "id": contact.id,
                    "name": contact.name,
                    "company": contact.company,
                    "email": contact.email,
                    "phone": contact.phone,
                    "status": contact.status
                },
                "sentiment": {
                    "score": sentiment_score,
                    "engagement_score": engagement_score,
                    "priority": priority_level,
                    "analyzed_at": analyzed_at.isoformat() if analyzed_at else None
                }
            })
        
        return {
            "leads": leads,
            "total": len(leads)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar leads priorizados: {str(e)}")

