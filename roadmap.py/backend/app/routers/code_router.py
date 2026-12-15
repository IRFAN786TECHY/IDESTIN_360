from collections import defaultdict, deque
import threading
import time
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from ..auth import get_optional_current_user
from ..code_sandbox import MAX_CODE_LENGTH, run_code_check
from ..models import User
from ..rate_limit import rate_limit

router = APIRouter(prefix="/api/code", tags=["Code Runner"])

_user_rl_lock = threading.Lock()
_user_rl_buckets: dict[int, deque[float]] = defaultdict(deque)


class CodeCheckRequest(BaseModel):
    challenge_id: str = Field(min_length=1, max_length=120)
    code: str = Field(default="", max_length=MAX_CODE_LENGTH)
    domain: Optional[str] = Field(default=None, max_length=120)


def _enforce_user_rate_limit(user: Optional[User], max_requests: int = 25, window_seconds: int = 60) -> None:
    if not user:
        return
    now = time.monotonic()
    cutoff = now - window_seconds
    with _user_rl_lock:
        q = _user_rl_buckets[user.id]
        while q and q[0] <= cutoff:
            q.popleft()
        if len(q) >= max_requests:
            retry_after = max(1, int(window_seconds - (now - q[0])))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many code check requests. Please wait a moment and try again.",
                headers={"Retry-After": str(retry_after)},
            )
        q.append(now)


@router.post(
    "/check",
    dependencies=[Depends(rate_limit(max_requests=25, window_seconds=60, key_prefix="code_check"))],
)
def check_challenge_code(
    payload: CodeCheckRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Execute submitted Coding Practice solution against challenge test cases
    inside an isolated subprocess sandbox. Works for both guests and signed-in users,
    never modifies database progress or readiness score, and enforces time/output limits.
    """
    _enforce_user_rate_limit(current_user)
    return run_code_check(payload.challenge_id.strip(), payload.code)
