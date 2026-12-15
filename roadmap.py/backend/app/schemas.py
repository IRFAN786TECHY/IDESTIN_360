from datetime import datetime
import re
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v):
            raise ValueError("Password must include at least one letter and one number.")
        return v


class UserLogin(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned


class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    preferences: Optional[Dict[str, Any]] = None


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    preferences: Dict[str, Any] = {}
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800
    user: UserOut


class RoadmapGenerateRequest(BaseModel):
    domain: str
    duration_days: int = Field(default=90, ge=7, le=365)
    skill_level: str = "Intermediate"
    daily_hours: str = "2 Hours"
    degree: Optional[str] = Field(default=None, max_length=120)
    client_roadmap_id: Optional[str] = None


class RoadmapDayOut(BaseModel):
    id: Optional[int] = None
    day_number: int
    phase_number: int
    phase_name: str
    topic: str
    estimated_hours: str
    objectives: List[str]
    coding_exercises: List[str]
    interview_questions: List[str]
    mini_assignment: str
    resources: List[Any]
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    user_notes: str = ""

    model_config = {"from_attributes": True}


class RoadmapOut(BaseModel):
    id: Optional[int] = None
    client_roadmap_id: Optional[str] = None
    domain: str
    duration_days: int
    skill_level: str
    daily_hours: str
    degree: Optional[str] = None
    is_active: bool = True
    is_guest: bool = False
    created_at: datetime
    completed_days: int = 0
    days: List[RoadmapDayOut] = []

    model_config = {"from_attributes": True}


class RoadmapSummaryOut(BaseModel):
    id: int
    client_roadmap_id: Optional[str] = None
    domain: str
    duration_days: int
    skill_level: str
    daily_hours: str
    degree: Optional[str] = None
    is_active: bool
    created_at: datetime
    completed_days: int = 0


class DayToggleRequest(BaseModel):
    completed: bool
    notes: Optional[str] = None


class GuestPdfRequest(BaseModel):
    domain: str
    duration_days: int = 90
    skill_level: str = "Intermediate"
    daily_hours: str = "2 Hours"
    degree: Optional[str] = None
    days: List[RoadmapDayOut]


class CodingSolveRequest(BaseModel):
    code: str = ""
    domain: str = "general"


class HrAnswerRequest(BaseModel):
    answer: str = ""


class AptitudeSubmitRequest(BaseModel):
    category: str
    score: int = Field(ge=0)
    total: int = Field(ge=1)
    client_attempt_id: Optional[str] = None


class ProjectStatusRequest(BaseModel):
    status: str


class ResumeBulletsRequest(BaseModel):
    bullets: List[str]


class MockInterviewCreateRequest(BaseModel):
    domain: str
    round_type: str
    score: int = Field(ge=0, le=100)
    notes: str = ""
    duration_minutes: int = Field(default=10, ge=1, le=120)
    client_session_id: Optional[str] = None


class GuestRoadmapPayload(BaseModel):
    client_roadmap_id: str = Field(min_length=1, max_length=64)
    domain: str
    duration_days: int = Field(ge=7, le=365)
    skill_level: str
    daily_hours: str
    degree: Optional[str] = Field(default=None, max_length=120)
    created_at: Optional[datetime] = None
    days: List[RoadmapDayOut] = []


class GuestCodingPayload(BaseModel):
    challenge_id: str
    domain: str = "general"
    code: str = ""
    solved: bool = False


class GuestAptitudePayload(BaseModel):
    client_attempt_id: str = Field(min_length=1, max_length=64)
    category: str
    score: int = Field(ge=0)
    total: int = Field(ge=1)
    created_at: Optional[datetime] = None


class GuestMockPayload(BaseModel):
    client_session_id: str = Field(min_length=1, max_length=64)
    domain: str
    round_type: str
    score: int = Field(ge=0, le=100)
    notes: str = ""
    duration_minutes: int = Field(default=10, ge=1, le=120)
    created_at: Optional[datetime] = None


class GuestHistoryPayload(BaseModel):
    client_event_id: str = Field(min_length=1, max_length=64)
    event_type: str
    title: str
    domain: str = ""
    metadata_json: Dict[str, Any] = {}
    created_at: Optional[datetime] = None


class GuestProgressPayload(BaseModel):
    coding: List[GuestCodingPayload] = []
    technical: Dict[str, bool] = {}
    hr: Dict[str, str] = {}
    aptitude: List[GuestAptitudePayload] = []
    projects: Dict[str, str] = {}
    resume_items: Dict[str, bool] = {}
    resume_bullets: List[str] = []
    mock_interviews: List[GuestMockPayload] = []
    learning_history: List[GuestHistoryPayload] = []


class GuestMigrateRequest(BaseModel):
    roadmap: Optional[GuestRoadmapPayload] = None
    progress: Optional[GuestProgressPayload] = None
    preferences: Optional[Dict[str, Any]] = None
    conflict_resolution: str = Field(default="ask", pattern="^(ask|keep_both|replace|merge_progress_only)$")


class CareerBuddyMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=4000)


class CareerBuddyRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    domain: Optional[str] = None
    duration_days: Optional[int] = Field(default=None, ge=1, le=365)
    skill_level: Optional[str] = None
    degree: Optional[str] = Field(default=None, max_length=120)
    current_day: Optional[int] = Field(default=None, ge=1, le=365)
    current_topic: Optional[str] = Field(default=None, max_length=255)
    history: List[CareerBuddyMessage] = Field(default_factory=list, max_length=20)
    stream: bool = False
