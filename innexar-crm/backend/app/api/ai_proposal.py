"""
API para geração automática de propostas comerciais usando IA
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.opportunity import Opportunity
from app.models.contact import Contact
from app.models.ai_proposal import AIProposal
from app.models.project import Project
from app.api.dependencies import get_current_user, get_user_role_str
from app.api.ai import call_ai_api, get_active_ai_config
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import json

router = APIRouter(prefix="/ai/proposal", tags=["ai-proposal"])

class GenerateProposalRequest(BaseModel):
    opportunity_id: int
    template_type: Optional[str] = "standard"  # standard, detailed, simple
    include_pricing: bool = True
    custom_notes: Optional[str] = None

class ProposalResponse(BaseModel):
    id: int
    opportunity_id: int
    content: str
    content_html: Optional[str] = None
    edited: bool
    sent: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/generate", response_model=ProposalResponse)
async def generate_proposal(
    request: GenerateProposalRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Gera uma proposta comercial automaticamente usando IA"""
    try:
        # Buscar oportunidade
        result = await db.execute(
            select(Opportunity).where(Opportunity.id == request.opportunity_id)
        )
        opportunity = result.scalar_one_or_none()
        
        if not opportunity:
            raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
        
        # Verificar permissão
        user_role = get_user_role_str(current_user)
        if user_role == "vendedor" and opportunity.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Sem permissão para gerar proposta desta oportunidade")
        
        # Buscar contato
        result = await db.execute(
            select(Contact).where(Contact.id == opportunity.contact_id)
        )
        contact = result.scalar_one_or_none()
        
        if not contact:
            raise HTTPException(status_code=404, detail="Contato não encontrado")
        
        # Buscar projetos relacionados
        result = await db.execute(
            select(Project).where(Project.opportunity_id == request.opportunity_id)
        )
        projects = result.scalars().all()
        
        # Preparar dados para a IA
        opportunity_data = {
            "name": opportunity.name,
            "value": float(opportunity.value) if opportunity.value else None,
            "stage": opportunity.stage,
            "probability": opportunity.probability,
            "expected_close_date": opportunity.expected_close_date.isoformat() if opportunity.expected_close_date else None,
            "notes": opportunity.notes
        }
        
        contact_data = {
            "name": contact.name,
            "company": contact.company,
            "email": contact.email,
            "phone": contact.phone,
            "industry": contact.industry,
            "company_size": contact.company_size,
            "project_type": contact.project_type,
            "budget_range": contact.budget_range,
            "timeline": contact.timeline
        }
        
        projects_data = [
            {
                "name": p.name,
                "type": p.type,
                "status": p.status,
                "description": p.description
            }
            for p in projects
        ]
        
        # Criar prompt para geração de proposta
        prompt = f"""Você é um especialista em criação de propostas comerciais para uma agência digital full-stack chamada Innexar.

DADOS DA OPORTUNIDADE:
{json.dumps(opportunity_data, indent=2, ensure_ascii=False)}

DADOS DO CLIENTE:
{json.dumps(contact_data, indent=2, ensure_ascii=False)}

PROJETOS RELACIONADOS:
{json.dumps(projects_data, indent=2, ensure_ascii=False) if projects_data else "Nenhum projeto relacionado ainda"}

INSTRUÇÕES:
Crie uma proposta comercial PROFISSIONAL e COMPLETA em formato Markdown. A proposta deve incluir:

1. **Cabeçalho**
   - Logo e informações da Innexar
   - Data da proposta
   - Cliente e contato

2. **Introdução**
   - Agradecimento pela oportunidade
   - Resumo do entendimento das necessidades

3. **Escopo do Projeto**
   - Descrição detalhada do que será entregue
   - Funcionalidades principais
   - Tecnologias que serão utilizadas (se aplicável)

4. **Metodologia**
   - Processo de trabalho
   - Fases do projeto
   - Entregas por fase

5. **Cronograma**
   - Timeline estimado
   - Marcos principais (milestones)

6. **Investimento**
   - {"Valor total: R$ " + str(opportunity_data['value']) if request.include_pricing and opportunity_data['value'] else "Valor a ser discutido"}
   - Forma de pagamento (sugerir parcelas)
   - Condições comerciais

7. **Próximos Passos**
   - Como proceder
   - Prazo para resposta
   - Contato

8. **Sobre a Innexar**
   - Breve descrição da empresa
   - Diferenciais
   - Cases de sucesso (mencionar que temos 120+ lançamentos)

IMPORTANTE:
- Use tom profissional mas amigável
- Seja específico sobre o escopo
- Destaque o valor entregue
- Personalize baseado nos dados do cliente
- Use formatação Markdown adequada
- Se não houver valor definido, mencione que o investimento será discutido em reunião

{"NOTAS ADICIONAIS DO VENDEDOR: " + request.custom_notes if request.custom_notes else ""}

Gere a proposta completa em Markdown, pronta para ser convertida em PDF ou HTML."""

        # Chamar IA para gerar proposta
        ai_config = await get_active_ai_config(db)
        if not ai_config:
            raise HTTPException(status_code=500, detail="Nenhuma configuração de IA ativa encontrada")
        
        proposal_content = await call_ai_api(prompt, max_tokens=3000, db=db, config=ai_config)
        
        # Criar registro da proposta
        proposal = AIProposal(
            opportunity_id=request.opportunity_id,
            content=proposal_content,
            proposal_metadata={
                "template_type": request.template_type,
                "include_pricing": request.include_pricing,
                "generated_by": current_user.id,
                "generated_at": datetime.utcnow().isoformat(),
                "ai_model": ai_config.provider
            }
        )
        
        db.add(proposal)
        await db.commit()
        await db.refresh(proposal)
        
        return ProposalResponse(
            id=proposal.id,
            opportunity_id=proposal.opportunity_id,
            content=proposal.content,
            content_html=proposal.content_html,
            edited=proposal.edited,
            sent=proposal.sent,
            created_at=proposal.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao gerar proposta: {str(e)}")

@router.get("/opportunity/{opportunity_id}")
async def get_proposals_by_opportunity(
    opportunity_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todas as propostas de uma oportunidade"""
    try:
        # Verificar permissão
        result = await db.execute(
            select(Opportunity).where(Opportunity.id == opportunity_id)
        )
        opportunity = result.scalar_one_or_none()
        
        if not opportunity:
            raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
        
        user_role = get_user_role_str(current_user)
        if user_role == "vendedor" and opportunity.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Sem permissão")
        
        # Buscar propostas
        result = await db.execute(
            select(AIProposal).where(AIProposal.opportunity_id == opportunity_id)
            .order_by(AIProposal.created_at.desc())
        )
        proposals = result.scalars().all()
        
        return {
            "proposals": [
                {
                    "id": p.id,
                    "content": p.content,
                    "content_html": p.content_html,
                    "edited": p.edited,
                    "sent": p.sent,
                    "sent_at": p.sent_at.isoformat() if p.sent_at else None,
                    "created_at": p.created_at.isoformat(),
                    "updated_at": p.updated_at.isoformat()
                }
                for p in proposals
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar propostas: {str(e)}")

@router.get("/{proposal_id}")
async def get_proposal(
    proposal_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Busca uma proposta específica"""
    try:
        result = await db.execute(
            select(AIProposal).where(AIProposal.id == proposal_id)
        )
        proposal = result.scalar_one_or_none()
        
        if not proposal:
            raise HTTPException(status_code=404, detail="Proposta não encontrada")
        
        # Verificar permissão
        result = await db.execute(
            select(Opportunity).where(Opportunity.id == proposal.opportunity_id)
        )
        opportunity = result.scalar_one_or_none()
        
        if opportunity:
            user_role = get_user_role_str(current_user)
            if user_role == "vendedor" and opportunity.owner_id != current_user.id:
                raise HTTPException(status_code=403, detail="Sem permissão")
        
        return ProposalResponse(
            id=proposal.id,
            opportunity_id=proposal.opportunity_id,
            content=proposal.content,
            content_html=proposal.content_html,
            edited=proposal.edited,
            sent=proposal.sent,
            created_at=proposal.created_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar proposta: {str(e)}")

@router.put("/{proposal_id}")
async def update_proposal(
    proposal_id: int,
    content: Optional[str] = None,
    content_html: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza uma proposta (edição manual)"""
    try:
        result = await db.execute(
            select(AIProposal).where(AIProposal.id == proposal_id)
        )
        proposal = result.scalar_one_or_none()
        
        if not proposal:
            raise HTTPException(status_code=404, detail="Proposta não encontrada")
        
        # Verificar permissão
        result = await db.execute(
            select(Opportunity).where(Opportunity.id == proposal.opportunity_id)
        )
        opportunity = result.scalar_one_or_none()
        
        if opportunity:
            user_role = get_user_role_str(current_user)
            if user_role == "vendedor" and opportunity.owner_id != current_user.id:
                raise HTTPException(status_code=403, detail="Sem permissão")
        
        if content is not None:
            proposal.content = content
            proposal.edited = True
        
        if content_html is not None:
            proposal.content_html = content_html
        
        proposal.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(proposal)
        
        return ProposalResponse(
            id=proposal.id,
            opportunity_id=proposal.opportunity_id,
            content=proposal.content,
            content_html=proposal.content_html,
            edited=proposal.edited,
            sent=proposal.sent,
            created_at=proposal.created_at
        )
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar proposta: {str(e)}")

@router.post("/{proposal_id}/mark-sent")
async def mark_proposal_sent(
    proposal_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Marca uma proposta como enviada"""
    try:
        result = await db.execute(
            select(AIProposal).where(AIProposal.id == proposal_id)
        )
        proposal = result.scalar_one_or_none()
        
        if not proposal:
            raise HTTPException(status_code=404, detail="Proposta não encontrada")
        
        # Verificar permissão
        result = await db.execute(
            select(Opportunity).where(Opportunity.id == proposal.opportunity_id)
        )
        opportunity = result.scalar_one_or_none()
        
        if opportunity:
            user_role = get_user_role_str(current_user)
            if user_role == "vendedor" and opportunity.owner_id != current_user.id:
                raise HTTPException(status_code=403, detail="Sem permissão")
        
        proposal.sent = True
        proposal.sent_at = datetime.utcnow()
        await db.commit()
        
        return {"success": True, "message": "Proposta marcada como enviada"}
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao marcar proposta: {str(e)}")

