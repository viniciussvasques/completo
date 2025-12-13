from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.training_content import TrainingSection, TrainingProgress, TrainingQuiz
from app.models.user import User
from pydantic import BaseModel

router = APIRouter(prefix="/training", tags=["training"])

# Schemas
class TrainingSectionBase(BaseModel):
    title: str
    slug: str
    icon: Optional[str] = None
    order: int = 0
    content: str
    section_metadata: Optional[dict] = None
    is_active: bool = True

class TrainingSectionResponse(TrainingSectionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TrainingProgressCreate(BaseModel):
    section_id: int
    completed: bool = True
    time_spent_minutes: Optional[int] = 0
    notes: Optional[str] = None
    quiz_score: Optional[float] = None

class TrainingProgressResponse(BaseModel):
    id: int
    user_id: int
    section_id: int
    section: TrainingSectionResponse
    completed: bool
    completed_at: Optional[datetime]
    time_spent_minutes: int
    notes: Optional[str]
    quiz_score: Optional[float]
    
    class Config:
        from_attributes = True

class UserProgressSummary(BaseModel):
    total_sections: int
    completed_sections: int
    progress_percentage: float
    sections: List[TrainingProgressResponse]

# Endpoints
@router.get("/sections", response_model=List[TrainingSectionResponse])
async def get_sections(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todas as seções do curso"""
    query = select(TrainingSection)
    if active_only:
        query = query.where(TrainingSection.is_active == True)
    query = query.order_by(TrainingSection.order)
    
    result = await db.execute(query)
    sections = result.scalars().all()
    return sections

@router.get("/sections/{slug}", response_model=TrainingSectionResponse)
async def get_section(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Busca uma seção específica por slug"""
    result = await db.execute(
        select(TrainingSection).where(TrainingSection.slug == slug)
    )
    section = result.scalar_one_or_none()
    
    if not section:
        raise HTTPException(status_code=404, detail="Seção não encontrada")
    
    return section

@router.get("/progress", response_model=UserProgressSummary)
async def get_user_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retorna o progresso do usuário atual"""
    # Buscar todas as seções ativas
    sections_result = await db.execute(
        select(TrainingSection)
        .where(TrainingSection.is_active == True)
        .order_by(TrainingSection.order)
    )
    all_sections = sections_result.scalars().all()
    
    # Buscar progresso do usuário
    progress_result = await db.execute(
        select(TrainingProgress)
        .where(TrainingProgress.user_id == current_user.id)
        .options(selectinload(TrainingProgress.section))
    )
    user_progress = progress_result.scalars().all()
    
    # Criar mapa de progresso por section_id
    progress_map = {p.section_id: p for p in user_progress}
    
    # Criar lista de progresso para todas as seções
    progress_list = []
    for section in all_sections:
        if section.id in progress_map:
            progress_list.append(progress_map[section.id])
        else:
            # Criar progresso vazio
            progress = TrainingProgress(
                user_id=current_user.id,
                section_id=section.id,
                completed=False,
                time_spent_minutes=0
            )
            progress.section = section
            progress_list.append(progress)
    
    completed_count = sum(1 for p in progress_list if p.completed)
    total_count = len(progress_list)
    progress_percentage = (completed_count / total_count * 100) if total_count > 0 else 0
    
    return UserProgressSummary(
        total_sections=total_count,
        completed_sections=completed_count,
        progress_percentage=round(progress_percentage, 2),
        sections=progress_list
    )

@router.post("/progress", response_model=TrainingProgressResponse)
async def update_progress(
    progress_data: TrainingProgressCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza ou cria progresso do usuário em uma seção"""
    # Verificar se a seção existe
    section_result = await db.execute(
        select(TrainingSection).where(TrainingSection.id == progress_data.section_id)
    )
    section = section_result.scalar_one_or_none()
    
    if not section:
        raise HTTPException(status_code=404, detail="Seção não encontrada")
    
    # Buscar progresso existente
    progress_result = await db.execute(
        select(TrainingProgress).where(
            and_(
                TrainingProgress.user_id == current_user.id,
                TrainingProgress.section_id == progress_data.section_id
            )
        )
    )
    progress = progress_result.scalar_one_or_none()
    
    if progress:
        # Atualizar progresso existente
        progress.completed = progress_data.completed
        progress.time_spent_minutes = progress_data.time_spent_minutes or progress.time_spent_minutes
        progress.notes = progress_data.notes or progress.notes
        progress.quiz_score = progress_data.quiz_score or progress.quiz_score
        if progress_data.completed and not progress.completed_at:
            progress.completed_at = datetime.utcnow()
        progress.updated_at = datetime.utcnow()
    else:
        # Criar novo progresso
        progress = TrainingProgress(
            user_id=current_user.id,
            section_id=progress_data.section_id,
            completed=progress_data.completed,
            time_spent_minutes=progress_data.time_spent_minutes or 0,
            notes=progress_data.notes,
            quiz_score=progress_data.quiz_score,
            completed_at=datetime.utcnow() if progress_data.completed else None
        )
        db.add(progress)
    
    await db.commit()
    await db.refresh(progress)
    
    # Carregar seção relacionada
    await db.refresh(progress, ["section"])
    
    return progress

@router.get("/quizzes/{section_id}", response_model=List[dict])
async def get_section_quizzes(
    section_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Busca quizzes de uma seção (sem mostrar resposta correta)"""
    result = await db.execute(
        select(TrainingQuiz)
        .where(
            and_(
                TrainingQuiz.section_id == section_id,
                TrainingQuiz.is_active == True
            )
        )
        .order_by(TrainingQuiz.order)
    )
    quizzes = result.scalars().all()
    
    # Retornar sem a resposta correta
    return [
        {
            "id": q.id,
            "question": q.question,
            "options": q.options,
            "order": q.order
        }
        for q in quizzes
    ]

@router.post("/quizzes/{quiz_id}/submit")
async def submit_quiz_answer(
    quiz_id: int,
    answer: int,  # Índice da resposta escolhida
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submete resposta de um quiz"""
    result = await db.execute(
        select(TrainingQuiz).where(TrainingQuiz.id == quiz_id)
    )
    quiz = result.scalar_one_or_none()
    
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz não encontrado")
    
    is_correct = answer == quiz.correct_answer
    score = 100.0 if is_correct else 0.0
    
    # Atualizar progresso com o score do quiz
    progress_result = await db.execute(
        select(TrainingProgress).where(
            and_(
                TrainingProgress.user_id == current_user.id,
                TrainingProgress.section_id == quiz.section_id
            )
        )
    )
    progress = progress_result.scalar_one_or_none()
    
    if progress:
        progress.quiz_score = score
        await db.commit()
    
    return {
        "correct": is_correct,
        "score": score,
        "explanation": quiz.explanation
    }

# Endpoints administrativos (apenas para admins)
@router.post("/sections", response_model=TrainingSectionResponse)
async def create_section(
    section_data: TrainingSectionBase,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cria uma nova seção (apenas admin)"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    section = TrainingSection(**section_data.dict())
    db.add(section)
    await db.commit()
    await db.refresh(section)
    
    return section

@router.put("/sections/{section_id}", response_model=TrainingSectionResponse)
async def update_section(
    section_id: int,
    section_data: TrainingSectionBase,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza uma seção (apenas admin)"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    result = await db.execute(
        select(TrainingSection).where(TrainingSection.id == section_id)
    )
    section = result.scalar_one_or_none()
    
    if not section:
        raise HTTPException(status_code=404, detail="Seção não encontrada")
    
    for key, value in section_data.dict().items():
        setattr(section, key, value)
    
    section.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(section)
    
    return section

