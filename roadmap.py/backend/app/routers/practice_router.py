from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user, get_optional_current_user
from ..content_data import (
    APTITUDE_QUESTIONS,
    HR_QUESTIONS,
    RESUME_CHECKLIST,
    get_coding_challenges,
    get_domain_projects,
    get_mock_prompts,
    get_technical_questions,
)
from ..database import get_db
from ..models import (
    AptitudeAttempt,
    CodingAttempt,
    HrAnswer,
    LearningHistoryEvent,
    MockInterviewSession,
    ProjectProgress,
    ResumeBulletStore,
    ResumeItemProgress,
    Roadmap,
    TechQuestionProgress,
    User,
)
from ..schemas import (
    AptitudeSubmitRequest,
    CodingSolveRequest,
    HrAnswerRequest,
    MockInterviewCreateRequest,
    ProjectStatusRequest,
    ResumeBulletsRequest,
)

router = APIRouter(prefix="/api/practice", tags=["Practice & Prep"])


@router.get("/coding")
def list_coding(
    domain: str = Query("Software Engineer"),
    day_number: Optional[int] = Query(None, ge=1, le=365),
    skill_level: Optional[str] = Query(None),
    duration_days: Optional[int] = Query(None, ge=7, le=365),
    topic: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    eff_day = day_number
    eff_level = skill_level
    eff_dur = duration_days
    eff_topic = topic

    if current_user and (eff_day is None or eff_level is None or eff_dur is None):
        active_rm = (
            db.query(Roadmap)
            .options(joinedload(Roadmap.days))
            .filter(Roadmap.user_id == current_user.id, Roadmap.is_active == True)
            .order_by(Roadmap.created_at.desc())
            .first()
        )
        if active_rm and (not domain or active_rm.domain == domain):
            ordered_days = sorted(active_rm.days, key=lambda d: d.day_number)
            first_todo = next((d for d in ordered_days if not d.is_completed), ordered_days[0] if ordered_days else None)
            if eff_day is None:
                eff_day = first_todo.day_number if first_todo else 1
            if eff_topic is None and first_todo and eff_day == first_todo.day_number:
                eff_topic = first_todo.topic
            if eff_level is None:
                eff_level = active_rm.skill_level
            if eff_dur is None:
                eff_dur = active_rm.duration_days

    items = get_coding_challenges(
        domain=domain,
        day_number=eff_day or 1,
        skill_level=eff_level or "Intermediate",
        duration_days=eff_dur or 90,
        topic=eff_topic,
    )
    attempts = {}
    if current_user:
        attempts = {
            a.challenge_id: a
            for a in db.query(CodingAttempt).filter(CodingAttempt.user_id == current_user.id).all()
        }
    enriched = []
    for ch in items:
        att = attempts.get(ch["id"])
        enriched.append(
            {
                **ch,
                "solved": att.solved if att else False,
                "user_code": att.code if att else ch["starter_code"],
            }
        )
    return {"items": enriched}


@router.post("/coding/{challenge_id}/solve")
def solve_coding(
    challenge_id: str,
    payload: CodingSolveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    att = (
        db.query(CodingAttempt)
        .filter(CodingAttempt.user_id == current_user.id, CodingAttempt.challenge_id == challenge_id)
        .first()
    )
    newly_solved = not att or not att.solved
    if att:
        att.code = payload.code
        att.solved = True
        if payload.domain:
            att.domain = payload.domain
    else:
        att = CodingAttempt(
            user_id=current_user.id,
            challenge_id=challenge_id,
            domain=payload.domain or "general",
            code=payload.code,
            solved=True,
        )
        db.add(att)

    if newly_solved:
        db.add(
            LearningHistoryEvent(
                user_id=current_user.id,
                event_type="coding_solved",
                title=f"Solved coding challenge: {challenge_id}",
                domain=payload.domain or "general",
                metadata_json={"challenge_id": challenge_id},
            )
        )
    db.commit()
    return {"challenge_id": challenge_id, "solved": True}


@router.get("/technical")
def list_technical(
    domain: str = Query("Software Engineer"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    items = get_technical_questions(domain)
    done_map = {}
    if current_user:
        done_map = {
            row.question_id: row.practiced
            for row in db.query(TechQuestionProgress).filter(TechQuestionProgress.user_id == current_user.id).all()
        }
    return {"items": [{**q, "practiced": done_map.get(q["id"], False)} for q in items]}


@router.post("/technical/{question_id}/toggle")
def toggle_technical(
    question_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(TechQuestionProgress)
        .filter(TechQuestionProgress.user_id == current_user.id, TechQuestionProgress.question_id == question_id)
        .first()
    )
    if row:
        row.practiced = not row.practiced
    else:
        row = TechQuestionProgress(user_id=current_user.id, question_id=question_id, practiced=True)
        db.add(row)
    db.commit()
    return {"question_id": question_id, "practiced": row.practiced}


@router.get("/hr")
def list_hr(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    ans_map = {}
    if current_user:
        ans_map = {
            r.question_id: r.answer
            for r in db.query(HrAnswer).filter(HrAnswer.user_id == current_user.id).all()
        }
    return {"items": [{**q, "user_answer": ans_map.get(q["id"], "")} for q in HR_QUESTIONS]}


@router.put("/hr/{question_id}")
def save_hr(
    question_id: str,
    payload: HrAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(HrAnswer)
        .filter(HrAnswer.user_id == current_user.id, HrAnswer.question_id == question_id)
        .first()
    )
    if row:
        row.answer = payload.answer
    else:
        row = HrAnswer(user_id=current_user.id, question_id=question_id, answer=payload.answer)
        db.add(row)
    db.commit()
    return {"question_id": question_id, "saved": True}


@router.get("/aptitude")
def list_aptitude(category: str = Query("All")):
    if category == "All":
        return {"items": APTITUDE_QUESTIONS}
    return {"items": [q for q in APTITUDE_QUESTIONS if q["category"] == category]}


@router.get("/aptitude/history")
def list_aptitude_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(AptitudeAttempt)
        .filter(AptitudeAttempt.user_id == current_user.id)
        .order_by(AptitudeAttempt.created_at.desc())
        .limit(30)
        .all()
    )
    return {
        "items": [
            {
                "id": r.id,
                "client_attempt_id": r.client_attempt_id,
                "category": r.category,
                "score": r.score,
                "total": r.total,
                "percentage": round((r.score / max(1, r.total)) * 100),
                "created_at": r.created_at,
            }
            for r in rows
        ]
    }


@router.post("/aptitude/submit")
def submit_aptitude(
    payload: AptitudeSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.client_attempt_id:
        existing = (
            db.query(AptitudeAttempt)
            .filter(
                AptitudeAttempt.user_id == current_user.id,
                AptitudeAttempt.client_attempt_id == payload.client_attempt_id,
            )
            .first()
        )
        if existing:
            return {
                "id": existing.id,
                "category": existing.category,
                "score": existing.score,
                "total": existing.total,
            }

    row = AptitudeAttempt(
        user_id=current_user.id,
        client_attempt_id=payload.client_attempt_id,
        category=payload.category,
        score=payload.score,
        total=payload.total,
    )
    db.add(row)
    db.add(
        LearningHistoryEvent(
            user_id=current_user.id,
            client_event_id=f"apt_{payload.client_attempt_id}" if payload.client_attempt_id else None,
            event_type="quiz_submitted",
            title=f"Aptitude Quiz ({payload.category}): {payload.score}/{payload.total}",
            domain="Aptitude",
            metadata_json={"category": payload.category, "score": payload.score, "total": payload.total},
        )
    )
    db.commit()
    db.refresh(row)
    return {"id": row.id, "category": row.category, "score": row.score, "total": row.total}


@router.get("/projects")
def list_projects(
    domain: str = Query("Software Engineer"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    items = get_domain_projects(domain)
    status_map = {}
    if current_user:
        status_map = {
            r.project_id: r.status
            for r in db.query(ProjectProgress).filter(ProjectProgress.user_id == current_user.id).all()
        }
    return {"items": [{**p, "status": status_map.get(p["id"], "Not Started")} for p in items]}


@router.put("/projects/{project_id}")
def update_project_status(
    project_id: str,
    payload: ProjectStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(ProjectProgress)
        .filter(ProjectProgress.user_id == current_user.id, ProjectProgress.project_id == project_id)
        .first()
    )
    if row:
        row.status = payload.status
    else:
        row = ProjectProgress(user_id=current_user.id, project_id=project_id, status=payload.status)
        db.add(row)
    db.commit()
    return {"project_id": project_id, "status": row.status}


@router.get("/resume")
def get_resume_state(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    checked_map = {}
    bullet_store = None
    if current_user:
        checked_map = {
            r.item_id: r.checked
            for r in db.query(ResumeItemProgress).filter(ResumeItemProgress.user_id == current_user.id).all()
        }
        bullet_store = (
            db.query(ResumeBulletStore).filter(ResumeBulletStore.user_id == current_user.id).first()
        )
    return {
        "items": [{**it, "checked": checked_map.get(it["id"], False)} for it in RESUME_CHECKLIST],
        "bullets": bullet_store.bullets if bullet_store else [],
    }


@router.post("/resume/{item_id}/toggle")
def toggle_resume_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(ResumeItemProgress)
        .filter(ResumeItemProgress.user_id == current_user.id, ResumeItemProgress.item_id == item_id)
        .first()
    )
    if row:
        row.checked = not row.checked
    else:
        row = ResumeItemProgress(user_id=current_user.id, item_id=item_id, checked=True)
        db.add(row)
    db.commit()
    return {"item_id": item_id, "checked": row.checked}


@router.put("/resume/bullets")
def save_resume_bullets(
    payload: ResumeBulletsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    store = db.query(ResumeBulletStore).filter(ResumeBulletStore.user_id == current_user.id).first()
    if store:
        store.bullets = payload.bullets
    else:
        store = ResumeBulletStore(user_id=current_user.id, bullets=payload.bullets)
        db.add(store)
    db.commit()
    return {"bullets": store.bullets}


@router.get("/mock-interviews")
def list_mock_interviews(
    domain: str = Query("Software Engineer"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    sessions = []
    if current_user:
        sessions = (
            db.query(MockInterviewSession)
            .filter(MockInterviewSession.user_id == current_user.id)
            .order_by(MockInterviewSession.created_at.desc())
            .limit(15)
            .all()
        )
    return {
        "prompts": get_mock_prompts(domain),
        "history": [
            {
                "id": s.id,
                "domain": s.domain,
                "round_type": s.round_type,
                "score": s.score,
                "notes": s.notes,
                "duration_minutes": s.duration_minutes,
                "created_at": s.created_at,
            }
            for s in sessions
        ],
    }


@router.post("/mock-interviews")
def create_mock_interview(
    payload: MockInterviewCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.client_session_id:
        existing = (
            db.query(MockInterviewSession)
            .filter(
                MockInterviewSession.user_id == current_user.id,
                MockInterviewSession.client_session_id == payload.client_session_id,
            )
            .first()
        )
        if existing:
            return {
                "id": existing.id,
                "domain": existing.domain,
                "round_type": existing.round_type,
                "score": existing.score,
                "notes": existing.notes,
                "duration_minutes": existing.duration_minutes,
                "created_at": existing.created_at,
            }

    row = MockInterviewSession(
        user_id=current_user.id,
        client_session_id=payload.client_session_id,
        domain=payload.domain,
        round_type=payload.round_type,
        score=payload.score,
        notes=payload.notes,
        duration_minutes=payload.duration_minutes,
    )
    db.add(row)
    db.add(
        LearningHistoryEvent(
            user_id=current_user.id,
            client_event_id=f"mock_{payload.client_session_id}" if payload.client_session_id else None,
            event_type="mock_completed",
            title=f"Mock Interview ({payload.round_type}): {payload.score}%",
            domain=payload.domain,
            metadata_json={"round_type": payload.round_type, "score": payload.score},
        )
    )
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "domain": row.domain,
        "round_type": row.round_type,
        "score": row.score,
        "notes": row.notes,
        "duration_minutes": row.duration_minutes,
        "created_at": row.created_at,
    }
