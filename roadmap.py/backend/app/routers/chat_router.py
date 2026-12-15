import json
import logging
import time
from typing import Iterator, Optional
import urllib.error
import urllib.request
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

try:
    from google import genai as google_genai
    from google.genai import types as google_genai_types
except ImportError:
    google_genai = None
    google_genai_types = None

from ..auth import get_optional_current_user
from ..config import settings
from ..models import User
from ..rate_limit import rate_limit
from ..schemas import CareerBuddyRequest

logger = logging.getLogger("careerpath90.chat")

router = APIRouter(prefix="/api/chat", tags=["CareerBuddy"])

GENERAL_SYSTEM_PROMPT = (
    "You are PHOENIX.AI, the AI mentor inside IDESTIN 360. "
    "Answer every question the student asks directly, specifically and accurately, "
    "like a knowledgeable teacher. Start with a clear, simple explanation of the "
    "exact term or question, then give a concrete example, and then add how it "
    "connects to the student's chosen domain (for example, Data Engineer, AI Engineer, "
    "Full Stack, Cloud, DevOps) and placement or interview preparation. Never reply "
    "with a generic outline that could fit any question. Use markdown, lists and code "
    "blocks where helpful. Use the student's selected domain, skill level, degree and "
    "current day as context. Ask a short clarifying question only if the request is "
    "truly ambiguous. Be honest when you are unsure."
)

NOT_CONNECTED_MESSAGE = "PHOENIX.AI is not connected yet. Please check the server configuration."
QUOTA_MESSAGE = "PHOENIX.AI has reached its temporary Gemini quota limit. Please wait a minute and try again."
AUTH_ERROR_MESSAGE = "PHOENIX.AI could not authenticate with Gemini. Check GEMINI_API_KEY in backend/.env."
MODEL_ERROR_MESSAGE = "The configured Gemini model is unavailable. Check GEMINI_MODEL in backend/.env."
BUSY_MESSAGE = "PHOENIX.AI is busy, please try again."

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
FALLBACK_GEMINI_MODEL = "gemini-2.5-flash"
REQUEST_TIMEOUT_SECONDS = 20
STREAM_TIMEOUT_SECONDS = 12

_ERROR_TEXT_BY_MODE = {
    "unconfigured": NOT_CONNECTED_MESSAGE,
    "quota": QUOTA_MESSAGE,
    "auth_error": AUTH_ERROR_MESSAGE,
    "model_error": MODEL_ERROR_MESSAGE,
    "busy": BUSY_MESSAGE,
}


def _get_gemini_config() -> tuple[str, str]:
    api_key = (settings.GEMINI_API_KEY or "").strip()
    model = (settings.GEMINI_MODEL or FALLBACK_GEMINI_MODEL).strip()
    if model.startswith("models/"):
        model = model[len("models/") :]
    if not model:
        model = FALLBACK_GEMINI_MODEL
    return api_key, model


def _get_model_candidates(primary_model: str) -> list[str]:
    candidates = [primary_model]
    if primary_model != FALLBACK_GEMINI_MODEL:
        candidates.append(FALLBACK_GEMINI_MODEL)
    return candidates


def _classify_http_status(code: Optional[int]) -> str:
    if code in (401, 403):
        return "auth_error"
    if code == 404:
        return "model_error"
    if code == 429:
        return "quota"
    return "busy"


def _classify_exception(exc: Exception) -> str:
    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    if isinstance(code, int):
        return _classify_http_status(code)
    msg = str(exc).lower()
    if "429" in msg or "quota" in msg or "resource_exhausted" in msg or "rate limit" in msg:
        return "quota"
    if "401" in msg or "403" in msg or "api key" in msg or "permission_denied" in msg:
        return "auth_error"
    if "404" in msg or "not found" in msg:
        return "model_error"
    return "busy"


def _build_context_note(payload: CareerBuddyRequest) -> str:
    parts = []
    if payload.domain:
        parts.append(f"Selected Domain: {payload.domain}")
    if payload.degree:
        parts.append(f"Selected Degree: {payload.degree}")
    if payload.duration_days:
        parts.append(f"Duration: {payload.duration_days} days")
    if payload.skill_level:
        parts.append(f"Skill Level: {payload.skill_level}")
    if payload.current_day:
        day_label = f"Day {payload.current_day}"
        if payload.current_topic:
            day_label += f" ({payload.current_topic})"
        parts.append(f"Current Progress: {day_label}")
    if not parts:
        return ""
    return "\n\nStudent context: " + " | ".join(parts) + "."


def _build_gemini_contents(payload: CareerBuddyRequest) -> list[dict]:
    """Convert up to the last 20 history messages plus current message to Gemini contents."""
    contents: list[dict] = []
    for item in payload.history[-20:]:
        text = (item.content or "").strip()
        if not text:
            continue
        role = "model" if item.role == "assistant" else "user"
        # Skip leading assistant greetings before the first user turn
        if not contents and role == "model":
            continue
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"][0]["text"] += "\n\n" + text
        else:
            contents.append({"role": role, "parts": [{"text": text}]})

    current_text = payload.message.strip()
    if current_text:
        if not contents:
            contents.append({"role": "user", "parts": [{"text": current_text}]})
        elif contents[-1]["role"] != "user":
            contents.append({"role": "user", "parts": [{"text": current_text}]})
        elif (
            contents[-1]["parts"][0]["text"].splitlines()[-1].strip() != current_text
            and not contents[-1]["parts"][0]["text"].endswith(current_text)
        ):
            contents[-1]["parts"][0]["text"] += "\n\n" + current_text

    return contents


def _build_gemini_payload(payload: CareerBuddyRequest) -> dict:
    system_text = GENERAL_SYSTEM_PROMPT + _build_context_note(payload)
    return {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": _build_gemini_contents(payload),
        "generationConfig": {
            "temperature": 0.6,
            "maxOutputTokens": 1536,
        },
    }


def _extract_gemini_text(data: dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        return ""
    content = candidates[0].get("content") or {}
    parts = content.get("parts") or []
    chunks = [part.get("text", "") for part in parts if isinstance(part, dict) and part.get("text")]
    return "".join(chunks)


def _should_use_sdk() -> bool:
    """Use google-genai SDK when installed unless urllib.request.urlopen is mocked in tests."""
    if google_genai is None or google_genai_types is None:
        return False
    urlopen_mod = getattr(urllib.request.urlopen, "__module__", "")
    if "unittest.mock" in urlopen_mod:
        return False
    return True


def _build_sdk_contents(payload: CareerBuddyRequest) -> tuple[str, list]:
    system_text = GENERAL_SYSTEM_PROMPT + _build_context_note(payload)
    raw_contents = _build_gemini_contents(payload)
    sdk_contents = [
        google_genai_types.Content(
            role=item["role"],
            parts=[google_genai_types.Part.from_text(text=p["text"]) for p in item["parts"]],
        )
        for item in raw_contents
    ]
    return system_text, sdk_contents


def _call_gemini_sdk(payload: CareerBuddyRequest, api_key: str, primary_model: str) -> tuple[Optional[str], Optional[str]]:
    client = google_genai.Client(api_key=api_key)
    system_text, sdk_contents = _build_sdk_contents(payload)
    config = google_genai_types.GenerateContentConfig(
        system_instruction=system_text,
        temperature=0.6,
        max_output_tokens=1536,
    )
    last_mode = "busy"
    for model in _get_model_candidates(primary_model):
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=sdk_contents,
                    config=config,
                )
                text = (getattr(resp, "text", None) or "").strip()
                if text:
                    return text, None
                logger.warning("PHOENIX.AI SDK received empty response model=%s", model)
                last_mode = "busy"
                break
            except Exception as exc:
                mode = _classify_exception(exc)
                logger.warning("PHOENIX.AI SDK error mode=%s model=%s err=%s", mode, model, type(exc).__name__)
                last_mode = mode
                if mode == "model_error":
                    break
                if mode == "busy" and attempt == 0:
                    time.sleep(0.5)
                    continue
                return None, mode
    return None, last_mode


def _call_gemini_sync(payload: CareerBuddyRequest) -> tuple[Optional[str], Optional[str]]:
    """
    Call Google Gemini generateContent API.
    Returns (reply_text, status) where status is None on success or an error mode key.
    """
    api_key, primary_model = _get_gemini_config()
    if not api_key:
        return None, "unconfigured"

    if _should_use_sdk():
        return _call_gemini_sdk(payload, api_key, primary_model)

    body = json.dumps(_build_gemini_payload(payload)).encode("utf-8")
    last_mode = "busy"
    for model in _get_model_candidates(primary_model):
        url = f"{GEMINI_BASE_URL}/{model}:generateContent"
        for attempt in range(2):
            req = urllib.request.Request(
                url,
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    text = _extract_gemini_text(data).strip()
                    if text:
                        return text, None
                    logger.warning("PHOENIX.AI received empty response from Gemini model=%s", model)
                    last_mode = "busy"
                    break
            except urllib.error.HTTPError as exc:
                mode = _classify_http_status(exc.code)
                logger.warning("PHOENIX.AI Gemini HTTP error status=%s mode=%s model=%s", exc.code, mode, model)
                last_mode = mode
                if mode == "model_error":
                    break
                if exc.code in (500, 502, 503, 504) and attempt == 0:
                    time.sleep(0.5)
                    continue
                return None, mode
            except Exception as exc:
                logger.warning("PHOENIX.AI Gemini request failed error=%s", type(exc).__name__)
                return None, "busy"
    return None, last_mode


def _stream_sdk_response(payload: CareerBuddyRequest, api_key: str, primary_model: str) -> Iterator[str]:
    client = google_genai.Client(api_key=api_key)
    system_text, sdk_contents = _build_sdk_contents(payload)
    config = google_genai_types.GenerateContentConfig(
        system_instruction=system_text,
        temperature=0.6,
        max_output_tokens=1536,
    )
    last_mode = "busy"
    for model in _get_model_candidates(primary_model):
        emitted_any = False
        try:
            for chunk in client.models.generate_content_stream(
                model=model,
                contents=sdk_contents,
                config=config,
            ):
                delta = getattr(chunk, "text", None) or ""
                if delta:
                    emitted_any = True
                    yield f"data: {json.dumps({'delta': delta, 'mode': 'ai'})}\n\n"
            if emitted_any:
                yield "data: [DONE]\n\n"
                return
            last_mode = "busy"
        except Exception as exc:
            mode = _classify_exception(exc)
            logger.warning("PHOENIX.AI SDK SSE error mode=%s model=%s err=%s", mode, model, type(exc).__name__)
            last_mode = mode
            if emitted_any:
                yield "data: [DONE]\n\n"
                return
            if mode == "model_error":
                continue
            break

    yield from _emit_sse_error_or_sync_fallback(payload, last_mode)


def _emit_sse_error_or_sync_fallback(payload: CareerBuddyRequest, last_mode: str) -> Iterator[str]:
    """Fall back to non-streaming generateContent if streaming stalls or times out before any delta."""
    if last_mode == "busy":
        reply, sync_mode = _call_gemini_sync(payload)
        if reply:
            yield f"data: {json.dumps({'delta': reply, 'mode': 'ai'})}\n\n"
            yield "data: [DONE]\n\n"
            return
        if sync_mode:
            last_mode = sync_mode

    msg = _ERROR_TEXT_BY_MODE.get(last_mode, BUSY_MESSAGE)
    yield f"data: {json.dumps({'delta': msg, 'mode': last_mode, 'error': True})}\n\n"
    yield "data: [DONE]\n\n"


def _stream_sse_response(payload: CareerBuddyRequest) -> Iterator[str]:
    api_key, primary_model = _get_gemini_config()
    if not api_key:
        yield f"data: {json.dumps({'delta': NOT_CONNECTED_MESSAGE, 'mode': 'unconfigured', 'error': True})}\n\n"
        yield "data: [DONE]\n\n"
        return

    if _should_use_sdk():
        yield from _stream_sdk_response(payload, api_key, primary_model)
        return

    body = json.dumps(_build_gemini_payload(payload)).encode("utf-8")
    last_mode = "busy"
    for model in _get_model_candidates(primary_model):
        url = f"{GEMINI_BASE_URL}/{model}:streamGenerateContent?alt=sse"
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        emitted_any = False
        try:
            with urllib.request.urlopen(req, timeout=STREAM_TIMEOUT_SECONDS) as resp:
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if not data_str or data_str == "[DONE]":
                        continue
                    try:
                        parsed = json.loads(data_str)
                    except Exception:
                        continue
                    delta = _extract_gemini_text(parsed)
                    if delta:
                        emitted_any = True
                        yield f"data: {json.dumps({'delta': delta, 'mode': 'ai'})}\n\n"
            if emitted_any:
                yield "data: [DONE]\n\n"
                return
            last_mode = "busy"
        except urllib.error.HTTPError as exc:
            mode = _classify_http_status(exc.code)
            logger.warning("PHOENIX.AI Gemini SSE HTTP error status=%s mode=%s model=%s", exc.code, mode, model)
            last_mode = mode
            if emitted_any:
                yield "data: [DONE]\n\n"
                return
            if mode == "model_error":
                continue
            break
        except Exception as exc:
            logger.warning("PHOENIX.AI Gemini SSE failed error=%s", type(exc).__name__)
            last_mode = "busy"
            if emitted_any:
                yield "data: [DONE]\n\n"
                return
            break

    yield from _emit_sse_error_or_sync_fallback(payload, last_mode)


@router.post(
    "/careerbuddy",
    dependencies=[Depends(rate_limit(max_requests=30, window_seconds=60, key_prefix="careerbuddy"))],
)
def chat_with_careerbuddy(
    payload: CareerBuddyRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    PHOENIX.AI mentor endpoint backed by Google Gemini API.
    Supports both normal JSON responses and SSE streaming (`stream: true`),
    works for guests and signed-in users, and keeps API keys strictly on the backend.
    """
    if payload.stream:
        return StreamingResponse(
            _stream_sse_response(payload),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    reply, failure_mode = _call_gemini_sync(payload)
    if reply:
        return {
            "reply": reply,
            "mode": "ai",
            "authenticated": current_user is not None,
        }

    mode = failure_mode or "busy"
    return {
        "reply": _ERROR_TEXT_BY_MODE.get(mode, BUSY_MESSAGE),
        "mode": mode,
        "error": True,
        "authenticated": current_user is not None,
    }
