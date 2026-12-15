from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user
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
    RoadmapDay,
    TechQuestionProgress,
    User,
)
from ..schemas import GuestMigrateRequest
from .roadmap_router import _serialize_roadmap

router = APIRouter(prefix="/api/guest", tags=["Guest Migration"])

PROJECT_STATUS_RANK = {"Not Started": 0, "In Progress": 1, "Completed": 2}


def _merge_days_into_roadmap(target: Roadmap, guest_days: list) -> int:
    """Idempotently merge completed days and notes from guest_days into target Roadmap."""
    day_map = {d.day_number: d for d in target.days}
    merged_count = 0
    for gd in guest_days:
        row = day_map.get(gd.day_number)
        if not row:
            continue
        if gd.is_completed and not row.is_completed:
            row.is_completed = True
            row.completed_at = gd.completed_at or datetime.now(timezone.utc)
            merged_count += 1
        if gd.user_notes and gd.user_notes.strip() and not (row.user_notes or "").strip():
            row.user_notes = gd.user_notes.strip()
    return merged_count


@router.post("/migrate")
def migrate_guest_data(
    payload: GuestMigrateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Idempotently migrate guest roadmap, completed days, quiz scores, practice progress,
    learning history, and preferences into the authenticated user's PostgreSQL account.

    If the user already has saved roadmap(s) and `conflict_resolution == "ask"`,
    returns `status: "conflict"` without modifying any data so the frontend can prompt
    the user to choose Keep Both, Replace, or Merge Progress Only.
    """
    existing_roadmaps = (
        db.query(Roadmap)
        .options(joinedload(Roadmap.days))
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.created_at.desc())
        .all()
    )
    active_existing = next((r for r in existing_roadmaps if r.is_active), existing_roadmaps[0] if existing_roadmaps else None)

    guest_rm = payload.roadmap
    already_imported_rm = None
    if guest_rm:
        already_imported_rm = next(
            (r for r in existing_roadmaps if r.client_roadmap_id == guest_rm.client_roadmap_id),
            None,
        )

    # Detect conflict when user already has a different saved roadmap and hasn't chosen resolution
    if guest_rm and existing_roadmaps and not already_imported_rm and payload.conflict_resolution == "ask":
        return {
            "status": "conflict",
            "message": "Your account already has a saved roadmap. Choose whether to keep both or replace your active roadmap.",
            "existing_roadmap": {
                "id": active_existing.id,
                "domain": active_existing.domain,
                "duration_days": active_existing.duration_days,
                "skill_level": active_existing.skill_level,
                "degree": active_existing.degree,
                "completed_days": sum(1 for d in active_existing.days if d.is_completed),
            }
            if active_existing
            else None,
            "guest_roadmap_summary": {
                "client_roadmap_id": guest_rm.client_roadmap_id,
                "domain": guest_rm.domain,
                "duration_days": guest_rm.duration_days,
                "skill_level": guest_rm.skill_level,
                "degree": guest_rm.degree,
                "completed_days": sum(1 for d in guest_rm.days if d.is_completed),
            },
        }

    counts = {
        "roadmaps_created": 0,
        "days_merged": 0,
        "coding_merged": 0,
        "technical_merged": 0,
        "hr_merged": 0,
        "quizzes_merged": 0,
        "projects_merged": 0,
        "resume_items_merged": 0,
        "mock_interviews_merged": 0,
        "history_events_merged": 0,
    }

    # 1. Roadmap migration / merge
    resulting_active = active_existing
    if guest_rm:
        if already_imported_rm:
            counts["days_merged"] += _merge_days_into_roadmap(already_imported_rm, guest_rm.days)
            resulting_active = already_imported_rm
        elif payload.conflict_resolution == "merge_progress_only":
            # Keep existing roadmaps intact; if active matches domain & duration, merge completed days so none are lost
            if active_existing and active_existing.domain == guest_rm.domain and active_existing.duration_days == guest_rm.duration_days:
                counts["days_merged"] += _merge_days_into_roadmap(active_existing, guest_rm.days)
        else:
            # Either no existing roadmaps, "keep_both", or "replace"
            matching_existing = next(
                (
                    r
                    for r in existing_roadmaps
                    if r.domain == guest_rm.domain and r.duration_days == guest_rm.duration_days
                ),
                None,
            )

            if payload.conflict_resolution == "replace" and active_existing:
                # Preserve any completed days from the replaced roadmap if same track before removing it
                db.delete(active_existing)
                db.flush()
            else:
                db.query(Roadmap).filter(Roadmap.user_id == current_user.id, Roadmap.is_active == True).update(
                    {"is_active": False}
                )

            new_rm = Roadmap(
                user_id=current_user.id,
                client_roadmap_id=guest_rm.client_roadmap_id,
                domain=guest_rm.domain,
                duration_days=guest_rm.duration_days,
                skill_level=guest_rm.skill_level,
                daily_hours=guest_rm.daily_hours,
                degree=guest_rm.degree,
                is_active=True,
                created_at=guest_rm.created_at or datetime.now(timezone.utc),
            )
            db.add(new_rm)
            db.flush()

            existing_day_lookup = (
                {d.day_number: d for d in matching_existing.days} if matching_existing else {}
            )

            for gd in guest_rm.days:
                prev_day = existing_day_lookup.get(gd.day_number)
                merged_completed = bool(gd.is_completed or (prev_day and prev_day.is_completed))
                merged_completed_at = gd.completed_at or (prev_day.completed_at if prev_day else None)
                if merged_completed and not merged_completed_at:
                    merged_completed_at = datetime.now(timezone.utc)
                merged_notes = gd.user_notes or (prev_day.user_notes if prev_day else "") or ""

                db.add(
                    RoadmapDay(
                        roadmap_id=new_rm.id,
                        day_number=gd.day_number,
                        phase_number=gd.phase_number,
                        phase_name=gd.phase_name,
                        topic=gd.topic,
                        estimated_hours=gd.estimated_hours,
                        objectives=gd.objectives,
                        coding_exercises=gd.coding_exercises,
                        interview_questions=gd.interview_questions,
                        mini_assignment=gd.mini_assignment,
                        resources=gd.resources,
                        is_completed=merged_completed,
                        completed_at=merged_completed_at,
                        user_notes=merged_notes,
                    )
                )
                if merged_completed:
                    counts["days_merged"] += 1

            counts["roadmaps_created"] += 1
            db.flush()
            resulting_active = (
                db.query(Roadmap)
                .options(joinedload(Roadmap.days))
                .filter(Roadmap.id == new_rm.id)
                .first()
            )

    # 2. Practice & quiz progress migration (all idempotent)
    prog = payload.progress
    if prog:
        for item in prog.coding:
            att = (
                db.query(CodingAttempt)
                .filter(CodingAttempt.user_id == current_user.id, CodingAttempt.challenge_id == item.challenge_id)
                .first()
            )
            if att:
                if item.solved and not att.solved:
                    att.solved = True
                    counts["coding_merged"] += 1
                if item.code and not att.code:
                    att.code = item.code
            else:
                db.add(
                    CodingAttempt(
                        user_id=current_user.id,
                        challenge_id=item.challenge_id,
                        domain=item.domain or "general",
                        code=item.code,
                        solved=item.solved,
                    )
                )
                counts["coding_merged"] += 1

        for q_id, practiced in prog.technical.items():
            if not practiced:
                continue
            row = (
                db.query(TechQuestionProgress)
                .filter(TechQuestionProgress.user_id == current_user.id, TechQuestionProgress.question_id == q_id)
                .first()
            )
            if not row:
                db.add(TechQuestionProgress(user_id=current_user.id, question_id=q_id, practiced=True))
                counts["technical_merged"] += 1
            elif not row.practiced:
                row.practiced = True
                counts["technical_merged"] += 1

        for q_id, ans in prog.hr.items():
            if not ans or not ans.strip():
                continue
            row = (
                db.query(HrAnswer)
                .filter(HrAnswer.user_id == current_user.id, HrAnswer.question_id == q_id)
                .first()
            )
            if not row:
                db.add(HrAnswer(user_id=current_user.id, question_id=q_id, answer=ans))
                counts["hr_merged"] += 1
            elif not (row.answer or "").strip():
                row.answer = ans
                counts["hr_merged"] += 1

        for qz in prog.aptitude:
            existing_qz = (
                db.query(AptitudeAttempt)
                .filter(
                    AptitudeAttempt.user_id == current_user.id,
                    AptitudeAttempt.client_attempt_id == qz.client_attempt_id,
                )
                .first()
            )
            if not existing_qz:
                db.add(
                    AptitudeAttempt(
                        user_id=current_user.id,
                        client_attempt_id=qz.client_attempt_id,
                        category=qz.category,
                        score=qz.score,
                        total=qz.total,
                        created_at=qz.created_at or datetime.now(timezone.utc),
                    )
                )
                counts["quizzes_merged"] += 1

        for p_id, p_status in prog.projects.items():
            row = (
                db.query(ProjectProgress)
                .filter(ProjectProgress.user_id == current_user.id, ProjectProgress.project_id == p_id)
                .first()
            )
            if not row:
                db.add(ProjectProgress(user_id=current_user.id, project_id=p_id, status=p_status))
                counts["projects_merged"] += 1
            elif PROJECT_STATUS_RANK.get(p_status, 0) > PROJECT_STATUS_RANK.get(row.status, 0):
                row.status = p_status
                counts["projects_merged"] += 1

        for r_id, checked in prog.resume_items.items():
            if not checked:
                continue
            row = (
                db.query(ResumeItemProgress)
                .filter(ResumeItemProgress.user_id == current_user.id, ResumeItemProgress.item_id == r_id)
                .first()
            )
            if not row:
                db.add(ResumeItemProgress(user_id=current_user.id, item_id=r_id, checked=True))
                counts["resume_items_merged"] += 1
            elif not row.checked:
                row.checked = True
                counts["resume_items_merged"] += 1

        if prog.resume_bullets:
            store = db.query(ResumeBulletStore).filter(ResumeBulletStore.user_id == current_user.id).first()
            if store:
                merged_bullets = list(store.bullets or [])
                for b in prog.resume_bullets:
                    if b not in merged_bullets:
                        merged_bullets.append(b)
                store.bullets = merged_bullets
            else:
                db.add(ResumeBulletStore(user_id=current_user.id, bullets=list(dict.fromkeys(prog.resume_bullets))))

        for mk in prog.mock_interviews:
            existing_mk = (
                db.query(MockInterviewSession)
                .filter(
                    MockInterviewSession.user_id == current_user.id,
                    MockInterviewSession.client_session_id == mk.client_session_id,
                )
                .first()
            )
            if not existing_mk:
                db.add(
                    MockInterviewSession(
                        user_id=current_user.id,
                        client_session_id=mk.client_session_id,
                        domain=mk.domain,
                        round_type=mk.round_type,
                        score=mk.score,
                        notes=mk.notes,
                        duration_minutes=mk.duration_minutes,
                        created_at=mk.created_at or datetime.now(timezone.utc),
                    )
                )
                counts["mock_interviews_merged"] += 1

        for ev in prog.learning_history:
            existing_ev = (
                db.query(LearningHistoryEvent)
                .filter(
                    LearningHistoryEvent.user_id == current_user.id,
                    LearningHistoryEvent.client_event_id == ev.client_event_id,
                )
                .first()
            )
            if not existing_ev:
                db.add(
                    LearningHistoryEvent(
                        user_id=current_user.id,
                        client_event_id=ev.client_event_id,
                        event_type=ev.event_type,
                        title=ev.title,
                        domain=ev.domain,
                        metadata_json=ev.metadata_json,
                        created_at=ev.created_at or datetime.now(timezone.utc),
                    )
                )
                counts["history_events_merged"] += 1

    # 3. Preferences merge
    if payload.preferences or (guest_rm and guest_rm.degree):
        merged_prefs = dict(current_user.preferences or {})
        for k, v in (payload.preferences or {}).items():
            if v is not None:
                merged_prefs[k] = v
        if guest_rm and guest_rm.degree and not merged_prefs.get("degree"):
            merged_prefs["degree"] = guest_rm.degree
        current_user.preferences = merged_prefs

    db.commit()

    active_out = None
    if resulting_active:
        refreshed = (
            db.query(Roadmap)
            .options(joinedload(Roadmap.days))
            .filter(Roadmap.id == resulting_active.id)
            .first()
        )
        if refreshed:
            active_out = _serialize_roadmap(refreshed)

    return {
        "status": "migrated",
        "message": "Your roadmap and placement progress have been synced to your account.",
        "migrated_counts": counts,
        "active_roadmap": active_out,
    }
