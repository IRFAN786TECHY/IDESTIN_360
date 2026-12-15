from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user
from ..content_data import RESUME_CHECKLIST, get_coding_challenges, get_daily_quote, get_technical_questions
from ..database import get_db
from ..models import (
    AptitudeAttempt,
    CodingAttempt,
    LearningHistoryEvent,
    MockInterviewSession,
    ResumeItemProgress,
    Roadmap,
    TechQuestionProgress,
    User,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_dashboard_analytics(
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

    roadmap_pct = 0.0
    streak = 0
    today = datetime.now(timezone.utc).date()
    day_counts = {}
    for offset in range(6, -1, -1):
        d = today - timedelta(days=offset)
        day_counts[d] = 0

    if rm and rm.days:
        total = len(rm.days)
        completed_days = [d for d in rm.days if d.is_completed]
        roadmap_pct = (len(completed_days) / total) * 100.0 if total else 0.0

        completed_dates = set()
        for d in completed_days:
            if d.completed_at:
                dt = d.completed_at.date()
                completed_dates.add(dt)
                if dt in day_counts:
                    day_counts[dt] += 1

        cursor = today if today in completed_dates else (today - timedelta(days=1))
        while cursor in completed_dates:
            streak += 1
            cursor -= timedelta(days=1)

        if streak == 0 and completed_days:
            streak = len(completed_dates)

    domain = rm.domain if rm else "Software Engineer"

    coding_total = max(1, len(get_coding_challenges(domain)))
    coding_solved = (
        db.query(CodingAttempt)
        .filter(CodingAttempt.user_id == current_user.id, CodingAttempt.solved == True)
        .count()
    )
    coding_pct = min(100.0, (coding_solved / coding_total) * 100.0)

    tech_total = max(1, len(get_technical_questions(domain)))
    tech_done = (
        db.query(TechQuestionProgress)
        .filter(TechQuestionProgress.user_id == current_user.id, TechQuestionProgress.practiced == True)
        .count()
    )
    tech_pct = min(100.0, (tech_done / tech_total) * 100.0)

    apt_attempts = (
        db.query(AptitudeAttempt)
        .filter(AptitudeAttempt.user_id == current_user.id)
        .order_by(AptitudeAttempt.created_at.desc())
        .limit(5)
        .all()
    )
    apt_pct = (
        sum((a.score / max(1, a.total)) * 100.0 for a in apt_attempts) / len(apt_attempts)
        if apt_attempts
        else 0.0
    )

    resume_total = max(1, len(RESUME_CHECKLIST))
    resume_done = (
        db.query(ResumeItemProgress)
        .filter(ResumeItemProgress.user_id == current_user.id, ResumeItemProgress.checked == True)
        .count()
    )
    resume_pct = min(100.0, (resume_done / resume_total) * 100.0)

    mocks = (
        db.query(MockInterviewSession)
        .filter(MockInterviewSession.user_id == current_user.id)
        .order_by(MockInterviewSession.created_at.desc())
        .limit(5)
        .all()
    )
    mock_pct = sum(m.score for m in mocks) / len(mocks) if mocks else 0.0

    readiness = round(
        0.35 * roadmap_pct
        + 0.20 * coding_pct
        + 0.15 * tech_pct
        + 0.10 * apt_pct
        + 0.10 * resume_pct
        + 0.10 * mock_pct
    )

    weekly_progress = [
        {"label": dt.strftime("%a"), "date": dt.isoformat(), "completed": count}
        for dt, count in day_counts.items()
    ]

    return {
        "current_streak": streak,
        "placement_readiness_score": min(100, readiness),
        "readiness_breakdown": {
            "roadmap_pct": round(roadmap_pct, 1),
            "coding_pct": round(coding_pct, 1),
            "technical_pct": round(tech_pct, 1),
            "aptitude_pct": round(apt_pct, 1),
            "resume_pct": round(resume_pct, 1),
            "mock_pct": round(mock_pct, 1),
        },
        "weekly_progress": weekly_progress,
        "daily_quote": get_daily_quote(),
    }


@router.get("/history")
def get_learning_and_quiz_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz_rows = (
        db.query(AptitudeAttempt)
        .filter(AptitudeAttempt.user_id == current_user.id)
        .order_by(AptitudeAttempt.created_at.desc())
        .limit(30)
        .all()
    )
    event_rows = (
        db.query(LearningHistoryEvent)
        .filter(LearningHistoryEvent.user_id == current_user.id)
        .order_by(LearningHistoryEvent.created_at.desc())
        .limit(40)
        .all()
    )
    mock_rows = (
        db.query(MockInterviewSession)
        .filter(MockInterviewSession.user_id == current_user.id)
        .order_by(MockInterviewSession.created_at.desc())
        .limit(20)
        .all()
    )

    return {
        "quiz_history": [
            {
                "id": q.id,
                "category": q.category,
                "score": q.score,
                "total": q.total,
                "percentage": round((q.score / max(1, q.total)) * 100),
                "created_at": q.created_at,
            }
            for q in quiz_rows
        ],
        "learning_history": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "title": e.title,
                "domain": e.domain,
                "metadata": e.metadata_json,
                "created_at": e.created_at,
            }
            for e in event_rows
        ],
        "mock_history": [
            {
                "id": m.id,
                "domain": m.domain,
                "round_type": m.round_type,
                "score": m.score,
                "notes": m.notes,
                "duration_minutes": m.duration_minutes,
                "created_at": m.created_at,
            }
            for m in mock_rows
        ],
    }
