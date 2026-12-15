from datetime import datetime, timezone
from types import SimpleNamespace
from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user, get_optional_current_user
from ..database import get_db
from ..models import LearningHistoryEvent, Roadmap, RoadmapDay, User
from ..pdf_export import generate_roadmap_pdf
from ..roadmap_generator import generate_roadmap_days
from ..schemas import (
    DayToggleRequest,
    GuestPdfRequest,
    RoadmapDayOut,
    RoadmapGenerateRequest,
    RoadmapOut,
    RoadmapSummaryOut,
)

router = APIRouter(prefix="/api/roadmaps", tags=["Roadmaps"])


def _serialize_roadmap(rm: Roadmap) -> RoadmapOut:
    days = sorted(rm.days, key=lambda d: d.day_number)
    completed = sum(1 for d in days if d.is_completed)
    return RoadmapOut(
        id=rm.id,
        client_roadmap_id=rm.client_roadmap_id,
        domain=rm.domain,
        duration_days=rm.duration_days,
        skill_level=rm.skill_level,
        daily_hours=rm.daily_hours,
        degree=rm.degree,
        is_active=rm.is_active,
        is_guest=False,
        created_at=rm.created_at,
        completed_days=completed,
        days=[RoadmapDayOut.model_validate(d) for d in days],
    )


@router.post("/generate", response_model=RoadmapOut, status_code=status.HTTP_201_CREATED)
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Generate a personalized roadmap for EITHER a guest or an authenticated user.
    Never blocks guests or requires authentication.
    """
    clean_degree = payload.degree.strip() if payload.degree and payload.degree.strip() else None
    day_dicts = generate_roadmap_days(
        domain=payload.domain,
        duration_days=payload.duration_days,
        skill_level=payload.skill_level,
        daily_hours=payload.daily_hours,
        degree=clean_degree,
    )
    client_id = payload.client_roadmap_id or f"rm_{uuid.uuid4().hex[:16]}"
    now = datetime.now(timezone.utc)

    # Guest mode: return complete generated roadmap directly without requiring auth or DB persistence
    if current_user is None:
        return RoadmapOut(
            id=None,
            client_roadmap_id=client_id,
            domain=payload.domain,
            duration_days=payload.duration_days,
            skill_level=payload.skill_level,
            daily_hours=payload.daily_hours,
            degree=clean_degree,
            is_active=True,
            is_guest=True,
            created_at=now,
            completed_days=0,
            days=[
                RoadmapDayOut(
                    id=None,
                    day_number=d["day_number"],
                    phase_number=d["phase_number"],
                    phase_name=d["phase_name"],
                    topic=d["topic"],
                    estimated_hours=d["estimated_hours"],
                    objectives=d["objectives"],
                    coding_exercises=d["coding_exercises"],
                    interview_questions=d["interview_questions"],
                    mini_assignment=d["mini_assignment"],
                    resources=d["resources"],
                    is_completed=False,
                    completed_at=None,
                    user_notes="",
                )
                for d in day_dicts
            ],
        )

    # Authenticated mode: deactivate existing active roadmaps and persist in PostgreSQL
    db.query(Roadmap).filter(Roadmap.user_id == current_user.id, Roadmap.is_active == True).update(
        {"is_active": False}
    )

    roadmap = Roadmap(
        user_id=current_user.id,
        client_roadmap_id=client_id,
        domain=payload.domain,
        duration_days=payload.duration_days,
        skill_level=payload.skill_level,
        daily_hours=payload.daily_hours,
        degree=clean_degree,
        is_active=True,
    )
    if clean_degree:
        merged_prefs = dict(current_user.preferences or {})
        merged_prefs["degree"] = clean_degree
        current_user.preferences = merged_prefs
    db.add(roadmap)
    db.flush()

    for d in day_dicts:
        db.add(
            RoadmapDay(
                roadmap_id=roadmap.id,
                day_number=d["day_number"],
                phase_number=d["phase_number"],
                phase_name=d["phase_name"],
                topic=d["topic"],
                estimated_hours=d["estimated_hours"],
                objectives=d["objectives"],
                coding_exercises=d["coding_exercises"],
                interview_questions=d["interview_questions"],
                mini_assignment=d["mini_assignment"],
                resources=d["resources"],
                is_completed=False,
                user_notes="",
            )
        )

    db.add(
        LearningHistoryEvent(
            user_id=current_user.id,
            client_event_id=f"gen_{client_id}",
            event_type="roadmap_generated",
            title=f"Generated {payload.duration_days}-day {payload.domain} roadmap",
            domain=payload.domain,
            metadata_json={"duration_days": payload.duration_days, "skill_level": payload.skill_level, "degree": clean_degree},
        )
    )

    db.commit()
    created = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.id == roadmap.id)
        .first()
    )
    return _serialize_roadmap(created)


@router.post("/guest/pdf")
def export_guest_roadmap_pdf(payload: GuestPdfRequest):
    """Export PDF for a guest roadmap without requiring authentication."""
    synthetic_rm = SimpleNamespace(
        domain=payload.domain,
        duration_days=payload.duration_days,
        skill_level=payload.skill_level,
        daily_hours=payload.daily_hours,
        degree=payload.degree,
        days=[SimpleNamespace(**d.model_dump()) for d in payload.days],
    )
    pdf_bytes = generate_roadmap_pdf(synthetic_rm)
    filename = f"CAREERPATH-90-{payload.domain.replace(' ', '-')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/active", response_model=RoadmapOut)
def get_active_roadmap(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rm = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.user_id == current_user.id, Roadmap.is_active == True)
        .order_by(Roadmap.created_at.desc())
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active roadmap found.")
    return _serialize_roadmap(rm)


@router.get("", response_model=List[RoadmapSummaryOut])
def list_roadmaps(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.created_at.desc())
        .all()
    )
    return [
        RoadmapSummaryOut(
            id=rm.id,
            client_roadmap_id=rm.client_roadmap_id,
            domain=rm.domain,
            duration_days=rm.duration_days,
            skill_level=rm.skill_level,
            daily_hours=rm.daily_hours,
            degree=rm.degree,
            is_active=rm.is_active,
            created_at=rm.created_at,
            completed_days=sum(1 for d in rm.days if d.is_completed),
        )
        for rm in rows
    ]


@router.post("/{roadmap_id}/activate", response_model=RoadmapOut)
def activate_roadmap(
    roadmap_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.id == roadmap_id, Roadmap.user_id == current_user.id)
        .first()
    )
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")

    db.query(Roadmap).filter(Roadmap.user_id == current_user.id).update({"is_active": False})
    target.is_active = True
    db.commit()
    db.refresh(target)
    return _serialize_roadmap(target)


@router.post("/{roadmap_id}/days/{day_number}/toggle", response_model=RoadmapDayOut)
def toggle_day(
    roadmap_id: int,
    day_number: int,
    payload: DayToggleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rm = (
        db.query(Roadmap)
        .filter(Roadmap.id == roadmap_id, Roadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")

    day = (
        db.query(RoadmapDay)
        .filter(RoadmapDay.roadmap_id == roadmap_id, RoadmapDay.day_number == day_number)
        .first()
    )
    if not day:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap day not found.")

    was_completed = day.is_completed
    day.is_completed = payload.completed
    day.completed_at = datetime.now(timezone.utc) if payload.completed else None
    if payload.notes is not None:
        day.user_notes = payload.notes

    if payload.completed and not was_completed:
        db.add(
            LearningHistoryEvent(
                user_id=current_user.id,
                event_type="day_completed",
                title=f"Completed Day {day.day_number}: {day.topic}",
                domain=rm.domain,
                metadata_json={"roadmap_id": rm.id, "day_number": day.day_number},
            )
        )

    db.commit()
    db.refresh(day)
    return RoadmapDayOut.model_validate(day)


@router.get("/{roadmap_id}/pdf")
def export_roadmap_pdf(
    roadmap_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rm = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.id == roadmap_id, Roadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")

    pdf_bytes = generate_roadmap_pdf(rm)
    filename = f"CAREERPATH-90-{rm.domain.replace(' ', '-')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
