from datetime import datetime, timedelta, timezone
import hashlib
import logging
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from ..auth import (
    REFRESH_COOKIE_NAME,
    clear_auth_cookies,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    hash_password,
    set_auth_cookies,
    verify_password,
)
from ..config import settings
from ..database import get_db
from ..models import PasswordResetToken, User
from ..rate_limit import rate_limit
from ..schemas import (
    ForgotPasswordRequest,
    TokenOut,
    UserLogin,
    UserOut,
    UserRegister,
    UserUpdate,
)

logger = logging.getLogger("careerpath90.auth")

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _issue_session(response: Response, user: User, remember_me: bool = False) -> TokenOut:
    access_token = create_access_token(user.id, user.email)
    refresh_token = create_refresh_token(user.id, user.email, remember_me=remember_me)
    set_auth_cookies(response, access_token, refresh_token, remember_me=remember_me)
    return TokenOut(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_EXPIRE_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


def _signup_impl(payload: UserRegister, response: Response, db: Session) -> TokenOut:
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        # Safe error message that avoids overly detailed account enumeration
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to create account with those details. If you already registered, please sign in.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        preferences={},
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _issue_session(response, user, remember_me=True)


def _signin_impl(payload: UserLogin, response: Response, db: Session) -> TokenOut:
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return _issue_session(response, user, remember_me=payload.remember_me)


@router.post(
    "/signup",
    response_model=TokenOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(max_requests=15, window_seconds=60, key_prefix="auth_signup"))],
)
def signup(payload: UserRegister, response: Response, db: Session = Depends(get_db)):
    return _signup_impl(payload, response, db)


@router.post(
    "/register",
    response_model=TokenOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(max_requests=15, window_seconds=60, key_prefix="auth_signup"))],
)
def register(payload: UserRegister, response: Response, db: Session = Depends(get_db)):
    """Backwards-compatible alias for /api/auth/signup."""
    return _signup_impl(payload, response, db)


@router.post(
    "/signin",
    response_model=TokenOut,
    dependencies=[Depends(rate_limit(max_requests=20, window_seconds=60, key_prefix="auth_signin"))],
)
def signin(payload: UserLogin, response: Response, db: Session = Depends(get_db)):
    return _signin_impl(payload, response, db)


@router.post(
    "/login",
    response_model=TokenOut,
    dependencies=[Depends(rate_limit(max_requests=20, window_seconds=60, key_prefix="auth_signin"))],
)
def login(payload: UserLogin, response: Response, db: Session = Depends(get_db)):
    """Backwards-compatible alias for /api/auth/signin."""
    return _signin_impl(payload, response, db)


@router.post(
    "/refresh",
    response_model=TokenOut,
    dependencies=[Depends(rate_limit(max_requests=30, window_seconds=60, key_prefix="auth_refresh"))],
)
def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_refresh = request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh session not found.",
        )
    try:
        payload = decode_token(raw_refresh, expected_type="refresh")
        user_id = int(payload.get("sub"))
        remember_me = bool(payload.get("remember_me", False))
    except Exception:
        clear_auth_cookies(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh session.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        clear_auth_cookies(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")

    return _issue_session(response, user, remember_me=remember_me)


@router.post("/logout")
def logout(response: Response):
    clear_auth_cookies(response)
    return {"logged_out": True, "message": "Signed out cleanly."}


@router.post(
    "/forgot-password",
    dependencies=[Depends(rate_limit(max_requests=10, window_seconds=60, key_prefix="auth_forgot"))],
)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Request a password reset.
    Never reveals whether an account exists for the supplied email.
    """
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    email_configured = bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)

    if user:
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        reset_row = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            used=False,
        )
        db.add(reset_row)
        db.commit()

        if email_configured:
            # TODO: Integrate SMTP / transactional email delivery using:
            # settings.SMTP_HOST, settings.SMTP_PORT, settings.SMTP_USER,
            # settings.SMTP_PASSWORD, and settings.EMAIL_FROM.
            logger.info("SMTP configured for password reset delivery (user_id=%s).", user.id)
        else:
            # Do NOT fake email delivery when SMTP env vars are unconfigured.
            logger.info(
                "Password reset token created for user_id=%s, but email sending is not configured (set SMTP_HOST/SMTP_USER/SMTP_PASSWORD).",
                user.id,
            )

    return {
        "accepted": True,
        "email_configured": email_configured,
        "message": (
            "If an account with that email exists, password reset instructions have been processed."
            if email_configured
            else "If an account with that email exists, your reset request was recorded. Email delivery is not configured on this server yet (SMTP_* env vars)."
        ),
    }


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.preferences is not None:
        merged = dict(current_user.preferences or {})
        merged.update(payload.preferences)
        current_user.preferences = merged
    db.commit()
    db.refresh(current_user)
    return current_user
