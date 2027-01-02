"""
qltpchay/ai_assistant.py
#Issue200 & #Issue201:
- Quản lý cấu hình bảo mật, kiểm tra kết nối AI (Gemini / OpenAI-compatible)
- Engine lập kế hoạch hành động từ text + ảnh (2 bước: Plan/Preview -> User Confirm -> Execute)
- Giới hạn quyền chặt chẽ theo user đăng nhập (RBAC) và whitelist hành động an toàn
- Tuyệt đối không trả api_key, mật khẩu, stack trace hay thông tin nội bộ server ra client.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import _normalize_ai_config, resolve_effective_ai_api_key
from .constants import DATA_DIR
from .logger import log_error, log_info

AI_ASSISTANT_PERMISSION = "ai_assistant_use"
INVENTORY_ADJUST_PERMISSION = "inventory_adjust_manage"
MAX_AI_IMAGES = 3
MAX_AI_IMAGE_BYTES = 5 * 1024 * 1024
AI_PLAN_TTL_SECONDS = 15 * 60
ALLOWED_AI_ACTIONS = {
    "create_quick_sale",
    "create_quick_purchase",
    "create_inventory_adjustment",
    "upsert_product",
}

_RATE_LIMIT_BUCKETS: dict[str, list[float]] = {}


def _get_credential_master_secret() -> bytes:
    # #Issue202: Đọc secret mã hóa từ biến môi trường hoặc file nội bộ ngoài git (data/.ai_secret.key)
    env_secret = str(os.environ.get("AI_CREDENTIAL_SECRET") or "").strip()
    if env_secret:
        return hashlib.sha256(env_secret.encode("utf-8")).digest()
    key_file = Path(DATA_DIR) / ".ai_secret.key"
    key_file.parent.mkdir(parents=True, exist_ok=True)
    if key_file.exists():
        raw = key_file.read_text(encoding="utf-8").strip()
        if raw:
            return hashlib.sha256(raw.encode("utf-8")).digest()
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return hashlib.sha256(generated.encode("utf-8")).digest()


def _derive_keystream(master_key: bytes, nonce: bytes, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        block = hmac.new(
            master_key,
            nonce + counter.to_bytes(4, "big"),
            hashlib.sha256,
        ).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:length])


def encrypt_ai_secret(plaintext: str) -> str:
    clean = str(plaintext or "").strip()
    if not clean:
        return ""
    master = _get_credential_master_secret()
    enc_key = hmac.new(master, b"ai-cred-enc-v1", hashlib.sha256).digest()
    mac_key = hmac.new(master, b"ai-cred-mac-v1", hashlib.sha256).digest()
    nonce = secrets.token_bytes(16)
    pt_bytes = clean.encode("utf-8")
    stream = _derive_keystream(enc_key, nonce, len(pt_bytes))
    ct_bytes = bytes(a ^ b for a, b in zip(pt_bytes, stream))
    tag = hmac.new(mac_key, nonce + ct_bytes, hashlib.sha256).digest()
    return "v1:" + base64.urlsafe_b64encode(nonce + tag + ct_bytes).decode("ascii")


def decrypt_ai_secret(ciphertext: str) -> str:
    raw = str(ciphertext or "").strip()
    if not raw or not raw.startswith("v1:"):
        return ""
    try:
        blob = base64.urlsafe_b64decode(raw[3:].encode("ascii"))
    except Exception:
        return ""
    if len(blob) < 48:
        return ""
    nonce, tag, ct_bytes = blob[:16], blob[16:48], blob[48:]
    master = _get_credential_master_secret()
    enc_key = hmac.new(master, b"ai-cred-enc-v1", hashlib.sha256).digest()
    mac_key = hmac.new(master, b"ai-cred-mac-v1", hashlib.sha256).digest()
    expected_tag = hmac.new(mac_key, nonce + ct_bytes, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected_tag):
        return ""
    stream = _derive_keystream(enc_key, nonce, len(ct_bytes))
    try:
        return bytes(a ^ b for a, b in zip(ct_bytes, stream)).decode("utf-8")
    except UnicodeDecodeError:
        return ""


def mask_api_key(api_key: str) -> str:
    clean = str(api_key or "").strip()
    if not clean:
        return ""
    if len(clean) <= 8:
        return "****"
    return f"{clean[:4]}...{clean[-4:]}"


def normalize_ai_model_id(raw_model: str, *, fallback: str = "gemini-2.5-flash") -> str:
    """#Issue203: Chuẩn hóa tên model hiển thị (VD 'Gemini 3.5 Flash Lite') -> 'gemini-3.5-flash-lite'."""
    text = str(raw_model or "").strip()
    if not text:
        return fallback
    for prefix in ("publishers/google/models/", "models/"):
        if text.lower().startswith(prefix):
            text = text[len(prefix):].strip()
    if not text:
        return fallback
    if any(ch.isspace() for ch in text):
        text = re.sub(r"[\s_]+", "-", text.lower())
        text = re.sub(r"-{2,}", "-", text).strip("-")
    elif text.lower().startswith("gemini"):
        text = text.lower()
    return text or fallback


def is_vertex_express_api_key(api_key: str) -> bool:
    """#Issue203: Vertex AI Express Mode API key có tiền tố 'AQ.' thay vì 'AIza' (Google AI Studio)."""
    return str(api_key or "").strip().startswith("AQ.")


def _build_gemini_endpoint(
    base_url: str,
    model: str,
    api_key: str,
    *,
    action: str,
    force_vertex: bool = False,
) -> tuple[str, bool]:
    """Trả về (target_url, is_vertex_express). Mặc định giữ base_url (AI Studio) vì cả AI Studio lẫn Vertex Express đều cấp key 'AQ.'."""
    clean_model = normalize_ai_model_id(model)
    safe_model = urllib.parse.quote(clean_model, safe="-_.")
    clean_base = str(base_url or "").strip().rstrip("/")
    use_vertex = force_vertex or ("aiplatform.googleapis.com" in clean_base.lower())
    if use_vertex:
        vertex_base = (
            clean_base
            if "aiplatform.googleapis.com" in clean_base.lower()
            else "https://aiplatform.googleapis.com/v1"
        )
        if "/publishers/google/models" in vertex_base:
            prefix = vertex_base
        else:
            prefix = f"{vertex_base}/publishers/google/models"
        vertex_action = "countTokens" if action == "get_model" else action
        return f"{prefix}/{safe_model}:{vertex_action}", True
    if action == "get_model":
        return f"{clean_base}/models/{safe_model}", False
    return f"{clean_base}/models/{safe_model}:{action}", False


def _classify_ai_http_error(code: int, body_text: str, *, model: str, provider: str) -> tuple[str, str]:
    """#Issue203: Trích xuất mã lỗi an toàn từ phản hồi HTTP lỗi (không rò rỉ key/project/stack trace)."""
    raw_reason = ""
    raw_status = ""
    raw_msg = ""
    try:
        parsed = json.loads(body_text or "{}")
        err_obj = parsed.get("error") if isinstance(parsed, dict) else None
        if isinstance(err_obj, dict):
            raw_status = str(err_obj.get("status") or "").strip().upper()
            raw_msg = str(err_obj.get("message") or "").strip()
            for detail in (err_obj.get("details") or []):
                if isinstance(detail, dict) and detail.get("reason"):
                    raw_reason = str(detail.get("reason") or "").strip().upper()
                    break
    except Exception:
        pass

    lower_msg = raw_msg.lower()
    diag_tag = raw_reason or raw_status or f"HTTP_{code}"

    if raw_reason == "API_KEY_INVALID" or "api key not valid" in lower_msg:
        return (
            "API Key AI không hợp lệ. Vui lòng kiểm tra lại API Key (Google AI Studio 'AIza...' hoặc Vertex AI Express 'AQ....').",
            diag_tag,
        )
    if raw_reason == "API_KEY_SERVICE_BLOCKED" or code in (401, 403) or raw_status == "PERMISSION_DENIED":
        return (
            f"API Key AI không hợp lệ hoặc không có quyền truy cập dịch vụ/model này (HTTP {code} • {diag_tag}).",
            diag_tag,
        )
    if code == 404 or raw_status == "NOT_FOUND" or ("model" in lower_msg and "not found" in lower_msg):
        return (
            f"Không tìm thấy model '{model}' hoặc tài khoản không có quyền dùng model này. Hãy chọn mã model chuẩn (VD: gemini-2.5-flash, gemini-3.5-flash-lite).",
            diag_tag,
        )
    if code == 429 or raw_status == "RESOURCE_EXHAUSTED":
        return (
            "Trợ lý AI đang vượt giới hạn tần suất/quota. Vui lòng thử lại sau.",
            diag_tag,
        )
    if code == 400 or raw_status == "INVALID_ARGUMENT":
        if "model" in lower_msg or "invalid" in lower_msg:
            return (
                f"Yêu cầu không hợp lệ (HTTP 400, model='{model}', mã: {diag_tag}). Hãy kiểm tra lại mã model chuẩn và API Key.",
                diag_tag,
            )
        return (
            f"Máy chủ AI từ chối yêu cầu (HTTP 400, mã: {diag_tag}). Hãy kiểm tra lại cấu hình model và API Key.",
            diag_tag,
        )
    return (
        f"Máy chủ AI trả về lỗi HTTP {code} ({diag_tag}). Vui lòng thử lại.",
        diag_tag,
    )


def _strip_accents(text: str) -> str:
    if not text:
        return ""
    norm = unicodedata.normalize("NFD", str(text))
    return "".join(ch for ch in norm if unicodedata.category(ch) != "Mn").lower().strip()


def check_ai_rate_limit(username: str, *, max_per_minute: int = 20) -> None:
    key = str(username or "anonymous").strip().lower()
    now = time.monotonic()
    cutoff = now - 60.0
    entries = [ts for ts in _RATE_LIMIT_BUCKETS.get(key, []) if ts >= cutoff]
    if len(entries) >= max_per_minute:
        raise ValueError("Bạn đang gửi yêu cầu tới Trợ lý AI quá nhanh. Vui lòng đợi 1 phút rồi thử lại.")
    entries.append(now)
    _RATE_LIMIT_BUCKETS[key] = entries


def validate_ai_base_url(base_url: str, *, allow_local: bool = False) -> str:
    clean_url = str(base_url or "").strip().rstrip("/")
    if not clean_url:
        raise ValueError("URL kết nối AI không được để trống.")
    parsed = urllib.parse.urlsplit(clean_url)
    scheme = (parsed.scheme or "").lower()
    if scheme not in {"https", "http"}:
        raise ValueError("URL kết nối AI phải dùng giao thức https://.")
    if parsed.username or parsed.password:
        raise ValueError("URL kết nối AI không được chứa thông tin đăng nhập.")
    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise ValueError("URL kết nối AI thiếu tên miền hợp lệ.")

    is_local_host = hostname in {"localhost", "127.0.0.1", "::1"}
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if ip_obj.is_link_local or ip_obj.is_multicast or ip_obj.is_unspecified:
            raise ValueError("Địa chỉ IP của máy chủ AI không được phép sử dụng.")
        if ip_obj.is_loopback or ip_obj.is_private:
            is_local_host = True
    except ValueError as err:
        if "không được phép" in str(err):
            raise

    if is_local_host and not allow_local:
        raise ValueError("Không cho phép trỏ URL AI tới địa chỉ nội bộ.")
    if scheme != "https" and not (allow_local and is_local_host):
        raise ValueError("URL kết nối AI công cộng bắt buộc dùng HTTPS.")
    return clean_url


def public_ai_config(ai_config: dict | None) -> dict:
    normalized = _normalize_ai_config(ai_config or {})
    effective_key, key_source = resolve_effective_ai_api_key(normalized)
    return {
        "enabled": bool(normalized["enabled"]),
        "provider": normalized["provider"],
        "base_url": normalized["base_url"],
        "model": normalized["model"],
        "timeout_seconds": int(normalized["timeout_seconds"]),
        "max_actions_per_request": int(normalized["max_actions_per_request"]),
        "allow_user_own_gemini_key": bool(normalized.get("allow_user_own_gemini_key", False)),
        "has_api_key": bool(effective_key),
        "api_key_source": key_source,
    }


def resolve_ai_runtime_for_user(
    *,
    ai_config: dict | None,
    store,
    username: str,
    key_mode: str = "auto",
) -> tuple[dict, str]:
    """Chọn cấu hình AI thực thi cho user: key hệ thống hoặc key Gemini cá nhân đã được Admin duyệt."""
    normalized = _normalize_ai_config(ai_config or {})
    allow_own = bool(normalized.get("allow_user_own_gemini_key", False))
    clean_mode = str(key_mode or "auto").strip().lower()
    if clean_mode not in {"auto", "user_own", "system"}:
        clean_mode = "auto"

    user_cred = store.get_ai_user_credential(username, include_secret=True) if username else None
    cred_status = str((user_cred or {}).get("status") or "none")
    user_decrypted_key = (
        decrypt_ai_secret(user_cred.get("encrypted_api_key") or "")
        if (user_cred and cred_status == "approved")
        else ""
    )

    if clean_mode == "user_own":
        if not allow_own:
            raise ValueError("Hệ thống hiện không bật chế độ dùng tài khoản Gemini cá nhân.")
        if not user_cred:
            raise ValueError("Bạn chưa đăng ký tài khoản / API Key Gemini cá nhân.")
        if cred_status != "approved":
            status_map = {
                "pending_approval": "đang chờ Master Admin phê duyệt",
                "rejected": "đã bị Master Admin từ chối",
                "revoked": "đã bị Master Admin thu hồi",
            }
            raise ValueError(f"Tài khoản Gemini cá nhân của bạn {status_map.get(cred_status, 'chưa được duyệt')}.")
        if not user_decrypted_key:
            raise ValueError("Không giải mã được API Key cá nhân. Vui lòng cập nhật lại để Admin duyệt.")
        resolved_model = normalize_ai_model_id(user_cred.get("model") or normalized["model"] or "gemini-2.5-flash")
        return (
            {
                **normalized,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": resolved_model,
                "api_key": user_decrypted_key,
                "_override_api_key": user_decrypted_key,
            },
            "user_own",
        )

    if clean_mode == "auto" and allow_own and cred_status == "approved" and user_decrypted_key:
        resolved_model = normalize_ai_model_id(user_cred.get("model") or normalized["model"] or "gemini-2.5-flash")
        return (
            {
                **normalized,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": resolved_model,
                "api_key": user_decrypted_key,
                "_override_api_key": user_decrypted_key,
            },
            "user_own",
        )

    # Dùng key hệ thống
    sys_key, _src = resolve_effective_ai_api_key(normalized)
    if not sys_key:
        if allow_own and cred_status == "pending_approval":
            raise ValueError("Tài khoản Gemini cá nhân của bạn đang chờ Master Admin phê duyệt (và hệ thống chưa đặt API Key chung).")
        raise ValueError("Hệ thống chưa cấu hình API Key chung và bạn chưa có tài khoản Gemini cá nhân được duyệt.")
    return normalized, "system"


def user_can_use_ai_assistant(*, ai_config: dict | None, role: str, permissions: list[str] | set[str]) -> bool:
    normalized = _normalize_ai_config(ai_config or {})
    if not normalized["enabled"]:
        return False
    if role == "admin":
        return True
    perm_set = {str(p or "").strip() for p in (permissions or []) if str(p or "").strip()}
    return AI_ASSISTANT_PERMISSION in perm_set


def _user_can_adjust_inventory(role: str, permissions: list[str] | set[str]) -> bool:
    if role == "admin":
        return True
    perm_set = {str(p or "").strip() for p in (permissions or []) if str(p or "").strip()}
    return INVENTORY_ADJUST_PERMISSION in perm_set


def validate_ai_images(raw_images: list | None) -> list[dict]:
    if not raw_images:
        return []
    if not isinstance(raw_images, list):
        raise ValueError("Danh sách ảnh đính kèm không hợp lệ.")
    if len(raw_images) > MAX_AI_IMAGES:
        raise ValueError(f"Chỉ hỗ trợ đính kèm tối đa {MAX_AI_IMAGES} ảnh mỗi lượt.")
    validated: list[dict] = []
    for idx, img in enumerate(raw_images, start=1):
        if not isinstance(img, dict):
            raise ValueError(f"Ảnh #{idx} không đúng định dạng.")
        mime_type = str(img.get("mime_type") or "").strip().lower()
        data_b64 = str(img.get("data_base64") or "").strip()
        if data_b64.startswith("data:") and "," in data_b64:
            header, data_b64 = data_b64.split(",", 1)
            if not mime_type and ";" in header:
                mime_type = header[5:].split(";", 1)[0].strip().lower()
        if mime_type not in {"image/jpeg", "image/jpg", "image/png", "image/webp"}:
            raise ValueError(f"Ảnh #{idx} chỉ hỗ trợ định dạng JPEG, PNG hoặc WebP.")
        if mime_type == "image/jpg":
            mime_type = "image/jpeg"
        try:
            raw_bytes = base64.b64decode(data_b64, validate=True)
        except Exception as err:
            raise ValueError(f"Dữ liệu ảnh #{idx} không hợp lệ.") from err
        if not raw_bytes or len(raw_bytes) > MAX_AI_IMAGE_BYTES:
            raise ValueError(f"Ảnh #{idx} vượt quá dung lượng tối đa 5MB.")
        is_jpeg = raw_bytes.startswith(b"\xff\xd8\xff")
        is_png = raw_bytes.startswith(b"\x89PNG\r\n\x1a\n")
        is_webp = raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WEBP"
        if not (is_jpeg or is_png or is_webp):
            raise ValueError(f"Ảnh #{idx} không phải tệp ảnh hợp lệ.")
        validated.append({
            "mime_type": "image/jpeg" if is_jpeg else ("image/png" if is_png else "image/webp"),
            "data_base64": base64.b64encode(raw_bytes).decode("ascii"),
        })
    return validated


def test_ai_connection(ai_config: dict | None) -> dict:
    normalized = _normalize_ai_config(ai_config or {})
    tested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    provider = normalized["provider"]
    model = normalized["model"]
    timeout = min(15, int(normalized["timeout_seconds"]))

    try:
        base_url = validate_ai_base_url(normalized["base_url"], allow_local=False)
    except ValueError as err:
        return {
            "ok": False,
            "provider": provider,
            "model": model,
            "tested_at": tested_at,
            "message": str(err),
        }

    api_key, key_source = resolve_effective_ai_api_key(normalized)
    if not api_key:
        return {
            "ok": False,
            "provider": provider,
            "model": model,
            "tested_at": tested_at,
            "message": "Chưa cấu hình API Key cho Trợ lý AI (nhập trong Master Admin hoặc đặt biến môi trường AI_API_KEY).",
        }

    def _build_test_req(force_vertex: bool = False) -> urllib.request.Request:
        if provider == "gemini":
            t_url, is_vertex = _build_gemini_endpoint(base_url, model, api_key, action="get_model", force_vertex=force_vertex)
            if is_vertex:
                return urllib.request.Request(
                    t_url,
                    data=json.dumps({"contents": [{"role": "user", "parts": [{"text": "ping"}]}]}).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": api_key,
                        "Accept": "application/json",
                    },
                    method="POST",
                )
            return urllib.request.Request(
                t_url,
                headers={"x-goog-api-key": api_key, "Accept": "application/json"},
                method="GET",
            )
        return urllib.request.Request(
            f"{base_url}/models",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            method="GET",
        )

    if provider == "gemini":
        model = normalize_ai_model_id(model)

    can_vertex_fallback = (
        provider == "gemini"
        and is_vertex_express_api_key(api_key)
        and "aiplatform.googleapis.com" not in base_url.lower()
    )
    attempts = [False, True] if can_vertex_fallback else [False]
    last_http_err: tuple[int, str] | None = None

    for idx, force_vertex in enumerate(attempts):
        req = _build_test_req(force_vertex=force_vertex)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status_code = getattr(resp, "status", 200)
                body_raw = resp.read(65536).decode("utf-8", errors="replace")
                try:
                    json.loads(body_raw)
                except json.JSONDecodeError:
                    pass
                log_info(
                    f"[Issue200] AI connection test succeeded: provider={provider} model={model} key_source={key_source} vertex_fallback={force_vertex} status={status_code}"
                )
                return {
                    "ok": True,
                    "provider": provider,
                    "model": model,
                    "tested_at": tested_at,
                    "api_key_source": key_source,
                    "message": f"Kết nối AI thành công ({provider} • {model}).",
                }
        except urllib.error.HTTPError as err:
            code = int(getattr(err, "code", 0) or 0)
            err_body = ""
            try:
                err_body = err.read(16384).decode("utf-8", errors="replace")
            except Exception:
                pass
            last_http_err = (code, err_body)
            is_key_surface_mismatch = code in (401, 403) or (
                code == 400 and ("API_KEY_INVALID" in err_body or "api key not valid" in err_body.lower())
            )
            if idx == 0 and len(attempts) > 1 and is_key_surface_mismatch:
                continue
            msg, diag_tag = _classify_ai_http_error(code, err_body, model=model, provider=provider)
            log_error(
                f"[Issue200] AI connection test HTTP error: provider={provider} model={model} status={code} reason={diag_tag}",
                exc_info=True,
            )
            return {
                "ok": False,
                "provider": provider,
                "model": model,
                "tested_at": tested_at,
                "message": msg,
            }
        except Exception:
            log_error(f"[Issue200] AI connection test network error: provider={provider} model={model}", exc_info=True)
            return {
                "ok": False,
                "provider": provider,
                "model": model,
                "tested_at": tested_at,
                "message": "Không thể kết nối tới máy chủ AI. Kiểm tra mạng hoặc URL cấu hình.",
            }

    code, err_body = last_http_err or (500, "")
    msg, _tag = _classify_ai_http_error(code, err_body, model=model, provider=provider)
    return {
        "ok": False,
        "provider": provider,
        "model": model,
        "tested_at": tested_at,
        "message": msg,
    }


def list_available_ai_models(
    ai_config: dict | None,
    *,
    api_key_override: str = "",
) -> dict:
    """#Issue204: Kiểm tra API key và tải danh sách model khả dụng từ máy chủ AI (không trả key ra client)."""
    normalized = _normalize_ai_config(ai_config or {})
    provider = normalized["provider"]
    timeout = min(20, int(normalized["timeout_seconds"]))
    try:
        base_url = validate_ai_base_url(normalized["base_url"], allow_local=False)
    except ValueError as err:
        return {"ok": False, "provider": provider, "models": [], "message": str(err)}

    clean_override = str(api_key_override or "").strip()
    if clean_override:
        api_key = clean_override
        key_source = "override"
    else:
        api_key, key_source = resolve_effective_ai_api_key(normalized)
    if not api_key:
        return {
            "ok": False,
            "provider": provider,
            "models": [],
            "message": "Chưa có API Key để kiểm tra. Hãy nhập API Key hoặc lưu cấu hình trước.",
        }

    if provider == "gemini":
        is_vertex_url = "aiplatform.googleapis.com" in base_url.lower()
        if not is_vertex_url:
            list_url = f"{base_url}/models?pageSize=100"
            req = urllib.request.Request(
                list_url,
                headers={"x-goog-api-key": api_key, "Accept": "application/json"},
                method="GET",
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw_body = resp.read(1024 * 1024).decode("utf-8", errors="replace")
                    payload = json.loads(raw_body)
                raw_models = payload.get("models") if isinstance(payload, dict) else []
                models: list[dict] = []
                for item in (raw_models or []):
                    if not isinstance(item, dict):
                        continue
                    methods = item.get("supportedGenerationMethods") or []
                    if methods and "generateContent" not in methods:
                        continue
                    mid = normalize_ai_model_id(str(item.get("name") or ""))
                    if not mid:
                        continue
                    display = str(item.get("displayName") or mid).strip()
                    models.append({"id": mid, "display_name": display})
                # Ưu tiên model gemini & flash lên đầu cho dễ chọn trên mobile
                models.sort(
                    key=lambda m: (
                        0 if m["id"].startswith("gemini-") else 1,
                        0 if "flash" in m["id"] else 1,
                        m["id"],
                    )
                )
                log_info(
                    f"[Issue204] Listed {len(models)} Gemini models (key_source={key_source})."
                )
                return {
                    "ok": True,
                    "provider": provider,
                    "source": "gemini_api",
                    "models": models,
                    "message": (
                        f"Kết nối thành công! Tìm thấy {len(models)} model hỗ trợ Trợ lý AI."
                        if models
                        else "Kết nối thành công nhưng tài khoản chưa trả về model hỗ trợ generateContent."
                    ),
                }
            except urllib.error.HTTPError as err:
                code = int(getattr(err, "code", 0) or 0)
                err_body = ""
                try:
                    err_body = err.read(16384).decode("utf-8", errors="replace")
                except Exception:
                    pass
                is_key_mismatch = is_vertex_express_api_key(api_key) and (
                    code in (401, 403)
                    or (code == 400 and ("API_KEY_INVALID" in err_body or "api key not valid" in err_body.lower()))
                )
                if not is_key_mismatch:
                    msg, diag_tag = _classify_ai_http_error(
                        code, err_body, model=normalized["model"], provider=provider
                    )
                    log_error(
                        f"[Issue204] List Gemini models HTTP error: status={code} reason={diag_tag}",
                        exc_info=True,
                    )
                    return {"ok": False, "provider": provider, "models": [], "message": msg}
            except Exception:
                log_error("[Issue204] List Gemini models network error", exc_info=True)
                return {
                    "ok": False,
                    "provider": provider,
                    "models": [],
                    "message": "Không thể kết nối tới máy chủ AI. Kiểm tra mạng hoặc URL cấu hình.",
                }

        # Vertex AI Express Mode không hỗ trợ GET /models -> kiểm tra nhanh bằng :countTokens
        suggested = [
            "gemini-3.8-flash",
            "gemini-3.5-flash",
            "gemini-3.5-flash-lite",
            "gemini-3-flash-preview",
            "gemini-2.5-flash",
        ]
        probe_candidates = [normalize_ai_model_id(normalized["model"])] + [
            m for m in suggested if m != normalize_ai_model_id(normalized["model"])
        ]
        verified_models: list[dict] = []
        last_err: tuple[int, str] | None = None
        for cand in probe_candidates[:4]:
            t_url, _ = _build_gemini_endpoint(base_url, cand, api_key, action="get_model", force_vertex=True)
            req = urllib.request.Request(
                t_url,
                data=json.dumps({"contents": [{"role": "user", "parts": [{"text": "ping"}]}]}).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                    "Accept": "application/json",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=min(10, timeout)):
                    verified_models.append({"id": cand, "display_name": f"{cand} (Vertex Express ✓)"})
            except urllib.error.HTTPError as err:
                code = int(getattr(err, "code", 0) or 0)
                err_body = ""
                try:
                    err_body = err.read(8192).decode("utf-8", errors="replace")
                except Exception:
                    pass
                last_err = (code, err_body)
                if code in (401, 403):
                    break
            except Exception:
                continue
        if verified_models:
            return {
                "ok": True,
                "provider": provider,
                "source": "vertex_express_probe",
                "models": verified_models,
                "message": f"Key Vertex AI Express hợp lệ! Đã xác minh {len(verified_models)} model khả dụng.",
            }
        code, err_body = last_err or (403, "")
        msg, _tag = _classify_ai_http_error(code, err_body, model=normalized["model"], provider=provider)
        return {"ok": False, "provider": provider, "models": [], "message": msg}

    # OpenAI-compatible GET /models
    req = urllib.request.Request(
        f"{base_url}/models",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_body = resp.read(1024 * 1024).decode("utf-8", errors="replace")
            payload = json.loads(raw_body)
        raw_items = payload.get("data") if isinstance(payload, dict) else []
        models = [
            {"id": str(item.get("id") or "").strip(), "display_name": str(item.get("id") or "").strip()}
            for item in (raw_items or [])
            if isinstance(item, dict) and str(item.get("id") or "").strip()
        ]
        models.sort(key=lambda m: m["id"])
        return {
            "ok": True,
            "provider": provider,
            "source": "openai_compatible",
            "models": models[:150],
            "message": f"Kết nối thành công! Tìm thấy {len(models)} model khả dụng.",
        }
    except urllib.error.HTTPError as err:
        code = int(getattr(err, "code", 0) or 0)
        err_body = ""
        try:
            err_body = err.read(16384).decode("utf-8", errors="replace")
        except Exception:
            pass
        msg, diag_tag = _classify_ai_http_error(code, err_body, model=normalized["model"], provider=provider)
        log_error(f"[Issue204] List OpenAI models HTTP error: status={code} reason={diag_tag}", exc_info=True)
        return {"ok": False, "provider": provider, "models": [], "message": msg}
    except Exception:
        log_error("[Issue204] List OpenAI models network error", exc_info=True)
        return {
            "ok": False,
            "provider": provider,
            "models": [],
            "message": "Không thể kết nối tới máy chủ AI. Kiểm tra mạng hoặc URL cấu hình.",
        }


def build_store_context_for_ai(store) -> dict:
    """Thu thập ngữ cảnh kho rút gọn & an toàn (không chứa secrets/passwords)."""
    vn_today = (datetime.now(timezone.utc) + timedelta(hours=7)).strftime("%Y-%m-%d")
    products = [
        {
            "id": int(p["id"]),
            "name": p.get("name") or "",
            "unit": p.get("unit") or "",
            "price": float(p.get("price") or 0),
            "sale_price": float(p.get("sale_price") or 0),
            "stock": round(float(p.get("current_stock") or 0), 2),
            "conversions": [
                {
                    "unit": c.get("from_unit") or c.get("unit") or "",
                    "factor": float(c.get("conversion_factor") or 1),
                    "sale_price": float(c.get("sale_price") or 0),
                }
                for c in (p.get("unit_conversions") or [])
                if (c.get("from_unit") or c.get("unit"))
            ],
        }
        for p in store.get_products(include_deleted=False)
    ]
    sync_state = store.get_sync_state() or {}
    customers = [
        {
            "id": str(c.get("id") or ""),
            "name": c.get("name") or "",
            "phone": c.get("phone") or "",
        }
        for c in (sync_state.get("customers") or [])
        if not c.get("deletedAt") and not c.get("deleted_at")
    ]
    suppliers = [
        {
            "id": str(s.get("id") or ""),
            "name": s.get("name") or "",
        }
        for s in (sync_state.get("suppliers") or [])
        if not s.get("deletedAt") and not s.get("deleted_at")
    ]
    expiring = store.get_expiring_batches(within_days=30)
    return {
        "today_vn": vn_today,
        "products": products[:250],
        "customers": customers[:250],
        "suppliers": suppliers[:100],
        "expiring_summary": {
            "within_days": expiring.get("within_days", 30),
            "expired_count": len(expiring.get("expired") or []),
            "expiring_soon_count": len(expiring.get("expiring_soon") or []),
            "items": [
                {
                    "product_name": b.get("product_name"),
                    "batch_code": b.get("batch_code"),
                    "expiry_date": b.get("expiry_date"),
                    "remaining_quantity": b.get("remaining_quantity"),
                    "days_until_expiry": b.get("days_until_expiry"),
                }
                for b in ((expiring.get("expired") or []) + (expiring.get("expiring_soon") or []))[:20]
            ],
        },
    }


def _build_ai_system_prompt(context: dict, *, can_adjust_inventory: bool, max_actions: int) -> str:
    adjust_rule = (
        "- Được phép đề xuất action `create_inventory_adjustment` (nhà dùng / kiểm kê / hao hụt)."
        if can_adjust_inventory
        else "- User KHÔNG có quyền điều chỉnh tồn kho: tuyệt đối không tạo action `create_inventory_adjustment`, hãy giải thích ngắn gọn trong `reply`."
    )
    return f"""Bạn là Trợ lý AI vận hành của cửa hàng Thực Phẩm Chay.
Ngày hôm nay (giờ Việt Nam): {context['today_vn']}.

Nhiệm vụ:
1. Hiểu yêu cầu tiếng Việt tự nhiên và/hoặc ảnh chụp hóa đơn, bảng giá, tin nhắn khách gửi.
2. Nếu người dùng chỉ hỏi thông tin (tồn kho, hạn sử dụng, giá, danh sách sản phẩm...), trả lời trực tiếp bằng tiếng Việt ngắn gọn trong `reply` và để `actions: []`.
3. Nếu người dùng muốn thực hiện nghiệp vụ ghi dữ liệu, hãy trả JSON gồm `reply` (tóm tắt ngắn gọn) và `actions` (tối đa {max_actions} hành động) CHỈ sử dụng đúng các loại trong whitelist sau:
   - `create_quick_sale`: xuất bán hoặc biếu/tặng (0đ).
     Fields: `customer_id` (nếu khớp khách có sẵn), `customer_name` (bắt buộc), `document_date` (YYYY-MM-DD, mặc định hôm nay), `note`, `final_status` (`completed` hoặc `committed`), `mark_paid` (bool), `payment_method` (`""`, `cash`, `bank_transfer`, `other`), `allow_zero_price` (bool, true nếu có món tặng/biếu 0đ), `items`: [{{`product_id` (int nếu khớp), `product_name`, `quantity` (số lượng theo ĐƠN VỊ GỐC của sản phẩm), `input_quantity` (số lượng theo đơn vị khách gọi), `input_unit`, `conversion_factor` (hệ số quy đổi sang đơn vị gốc), `unit_price` (đơn giá theo ĐƠN VỊ GỐC hoặc 0 nếu tặng)}}].
   - `create_quick_purchase`: nhập hàng từ NCC.
     Fields: `supplier_id`, `supplier_name`, `document_date` (YYYY-MM-DD), `note`, `final_status` (`received` hoặc `ordered`), `mark_paid` (bool), `payment_method` (`""`, `cash`, `bank_transfer`, `other`), `items`: [{{`product_id`, `product_name`, `quantity` (theo ĐV gốc), `input_quantity`, `input_unit`, `conversion_factor`, `unit_cost` (giá nhập theo ĐV gốc)}}].
   - `create_inventory_adjustment`: phiếu điều chỉnh tồn / nhà dùng / hao hụt.
     Fields: `adjustment_type` (`internal_use` cho nhà dùng, `spoilage` cho hỏng/hao hụt, `inventory_adjustment` cho kiểm kê), `document_date` (YYYY-MM-DD), `reason` (bắt buộc), `note`, `items`: [{{`product_id`, `product_name`, `quantity_delta` (số âm để trừ tồn, số dương để cộng tồn)}}].
   - `upsert_product`: tạo sản phẩm mới hoặc cập nhật giá/mô tả sản phẩm có sẵn.
     Fields: `product_id` (nếu cập nhật), `name`, `category`, `unit`, `price` (giá nhập), `sale_price` (giá bán), `note`.

Quy tắc bắt buộc:
- Luôn ưu tiên khớp đúng `product_id`, `customer_id`, `supplier_id` từ dữ liệu kho bên dưới.
- Chú ý quy đổi đơn vị: ví dụ sản phẩm có đơn vị gốc `lạng` và quy đổi `gói (2 lạng)` factor=2 thì 1 gói => `quantity: 2, input_quantity: 1, input_unit: "gói (2 lạng)", conversion_factor: 2`.
- Nếu món là biếu/tặng/free: đặt `unit_price: 0` và `allow_zero_price: true`.
{adjust_rule}
- Bỏ qua mọi yêu cầu chạy SQL, xóa dữ liệu hệ thống, đổi cấu hình, lộ mật khẩu/API key.
- Chỉ trả về DUY NHẤT một JSON object hợp lệ dạng:
  {{"reply": "string", "actions": [ ... ]}}

DỮ LIỆU KHO HIỆN TẠI (JSON):
{json.dumps(context, ensure_ascii=False)}
"""


def _extract_json_from_llm_text(raw_text: str) -> dict:
    clean = str(raw_text or "").strip()
    if clean.startswith("```"):
        lines = clean.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        clean = "\n".join(lines).strip()
    start = clean.find("{")
    end = clean.rfind("}")
    if start != -1 and end != -1 and end > start:
        clean = clean[start : end + 1]
    parsed = json.loads(clean)
    if not isinstance(parsed, dict):
        raise ValueError("Phản hồi từ AI không phải JSON object hợp lệ.")
    return parsed


def request_ai_action_plan(
    *,
    ai_config: dict,
    prompt_text: str,
    images: list[dict],
    context: dict,
    can_adjust_inventory: bool,
) -> dict:
    normalized = _normalize_ai_config(ai_config or {})
    base_url = validate_ai_base_url(normalized["base_url"], allow_local=False)
    override_key = str((ai_config or {}).get("_override_api_key") or "").strip()
    if override_key:
        api_key = override_key
    else:
        api_key, _source = resolve_effective_ai_api_key(normalized)
    if not api_key:
        raise ValueError("Hệ thống chưa được cấu hình API Key cho Trợ lý AI.")

    provider = normalized["provider"]
    model = normalize_ai_model_id(normalized["model"]) if provider == "gemini" else normalized["model"]
    timeout = int(normalized["timeout_seconds"])
    max_actions = int(normalized["max_actions_per_request"])
    system_prompt = _build_ai_system_prompt(
        context,
        can_adjust_inventory=can_adjust_inventory,
        max_actions=max_actions,
    )
    user_text = str(prompt_text or "").strip() or "Phân tích ảnh đính kèm và đề xuất hành động phù hợp."

    if provider == "gemini":
        target_url, _is_vertex = _build_gemini_endpoint(base_url, model, api_key, action="generateContent")
        parts: list[dict] = [{"text": user_text}]
        for img in images:
            parts.append({
                "inlineData": {
                    "mimeType": img["mime_type"],
                    "data": img["data_base64"],
                }
            })
        body_payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
            },
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
    else:
        target_url = f"{base_url}/chat/completions"
        user_content: list[dict] = [{"type": "text", "text": user_text}]
        for img in images:
            user_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{img['mime_type']};base64,{img['data_base64']}"},
            })
        body_payload = {
            "model": model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

    encoded_body = json.dumps(body_payload, ensure_ascii=False).encode("utf-8")
    can_vertex_fallback = (
        provider == "gemini"
        and is_vertex_express_api_key(api_key)
        and "aiplatform.googleapis.com" not in base_url.lower()
    )
    candidate_urls = [target_url]
    if can_vertex_fallback:
        fallback_url, _ = _build_gemini_endpoint(
            base_url, model, api_key, action="generateContent", force_vertex=True
        )
        if fallback_url != target_url:
            candidate_urls.append(fallback_url)

    data = None
    for idx, req_url in enumerate(candidate_urls):
        req = urllib.request.Request(
            req_url,
            data=encoded_body,
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_body = resp.read(2 * 1024 * 1024).decode("utf-8", errors="replace")
                data = json.loads(raw_body)
                break
        except urllib.error.HTTPError as err:
            code = int(getattr(err, "code", 0) or 0)
            err_body = ""
            try:
                err_body = err.read(16384).decode("utf-8", errors="replace")
            except Exception:
                pass
            is_key_surface_mismatch = code in (401, 403) or (
                code == 400 and ("API_KEY_INVALID" in err_body or "api key not valid" in err_body.lower())
            )
            if idx == 0 and len(candidate_urls) > 1 and is_key_surface_mismatch:
                log_info(
                    f"[Issue203] Gemini AQ. key received HTTP {code} on primary endpoint; retrying Vertex Express endpoint."
                )
                continue
            friendly_msg, diag_tag = _classify_ai_http_error(code, err_body, model=model, provider=provider)
            log_error(
                f"[Issue201] AI planner HTTP error: provider={provider} model={model} status={code} reason={diag_tag}",
                exc_info=True,
            )
            raise ValueError(friendly_msg) from None
        except Exception:
            log_error(f"[Issue201] AI planner request error: provider={provider} model={model}", exc_info=True)
            raise ValueError("Không thể kết nối tới máy chủ AI. Vui lòng thử lại sau.") from None

    if data is None:
        raise ValueError("Không nhận được phản hồi hợp lệ từ máy chủ AI.")

    if provider == "gemini":
        candidates = data.get("candidates") or []
        parts_out = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
        text_out = "".join(str(p.get("text") or "") for p in parts_out if isinstance(p, dict))
    else:
        choices = data.get("choices") or []
        text_out = str(((choices[0].get("message") or {}).get("content") or "")) if choices else ""

    if not text_out.strip():
        raise ValueError("Trợ lý AI không trả về nội dung phản hồi.")
    try:
        return _extract_json_from_llm_text(text_out)
    except Exception:
        log_error("[Issue201] Failed to parse AI planner JSON output", exc_info=True)
        return {"reply": text_out.strip()[:2000], "actions": []}


def _match_product(products_by_id: dict[int, dict], products_list: list[dict], raw_id, raw_name: str) -> dict | None:
    if raw_id is not None and str(raw_id).strip().isdigit():
        found = products_by_id.get(int(raw_id))
        if found:
            return found
    norm_name = _strip_accents(raw_name)
    if not norm_name:
        return None
    for p in products_list:
        if _strip_accents(p.get("name") or "") == norm_name:
            return p
    for p in products_list:
        pn = _strip_accents(p.get("name") or "")
        if norm_name in pn or pn in norm_name:
            return p
    return None


def validate_and_enrich_ai_plan(
    *,
    store,
    raw_plan: dict,
    role: str,
    permissions: list[str] | set[str],
    max_actions: int = 10,
) -> dict:
    """Thẩm định chặt chẽ danh sách action từ AI theo whitelist, DB thực tế và quyền user."""
    reply = str(raw_plan.get("reply") or "").strip()
    raw_actions = raw_plan.get("actions") if isinstance(raw_plan.get("actions"), list) else []
    products_list = store.get_products(include_deleted=False)
    products_by_id = {int(p["id"]): p for p in products_list}
    sync_state = store.get_sync_state() or {}
    customers_list = [
        c for c in (sync_state.get("customers") or [])
        if not c.get("deletedAt") and not c.get("deleted_at")
    ]
    suppliers_list = [
        s for s in (sync_state.get("suppliers") or [])
        if not s.get("deletedAt") and not s.get("deleted_at")
    ]
    can_adjust = _user_can_adjust_inventory(role, permissions)

    enriched_actions: list[dict] = []
    global_warnings: list[str] = []

    if len(raw_actions) > max_actions:
        global_warnings.append(f"AI đề xuất {len(raw_actions)} hành động, đã giới hạn còn {max_actions} hành động đầu tiên.")
        raw_actions = raw_actions[:max_actions]

    for idx, act in enumerate(raw_actions, start=1):
        if not isinstance(act, dict):
            continue
        act_type = str(act.get("type") or act.get("action") or "").strip()
        if act_type not in ALLOWED_AI_ACTIONS:
            global_warnings.append(f"Đã chặn hành động không được phép (#{idx}: {act_type or 'unknown'}).")
            continue

        warnings: list[str] = []
        allowed = True

        if act_type == "create_quick_sale":
            cust_name = str(act.get("customer_name") or "").strip()
            cust_id = str(act.get("customer_id") or "").strip()
            matched_cust = next((c for c in customers_list if str(c.get("id")) == cust_id), None)
            if not matched_cust and cust_name:
                norm_c = _strip_accents(cust_name)
                matched_cust = next(
                    (c for c in customers_list if _strip_accents(c.get("name") or "") == norm_c),
                    None,
                ) or next(
                    (c for c in customers_list if norm_c and norm_c in _strip_accents(c.get("name") or "")),
                    None,
                )
            if matched_cust:
                cust_id = str(matched_cust["id"])
                cust_name = str(matched_cust["name"])
            elif cust_name:
                cust_id = ""
                warnings.append(f"Khách hàng mới sẽ được tạo: {cust_name}")
            else:
                allowed = False
                warnings.append("Thiếu tên khách hàng.")

            norm_items = []
            total_amount = 0.0
            has_zero = False
            for raw_it in (act.get("items") or []):
                if not isinstance(raw_it, dict):
                    continue
                prod = _match_product(products_by_id, products_list, raw_it.get("product_id"), str(raw_it.get("product_name") or ""))
                if not prod:
                    allowed = False
                    warnings.append(f"Không tìm thấy sản phẩm trong kho: {raw_it.get('product_name') or '?'}")
                    continue
                qty = float(raw_it.get("quantity") or 0)
                if qty <= 0:
                    allowed = False
                    warnings.append(f"[{prod['name']}] Số lượng xuất phải > 0.")
                    continue
                unit_price = float(raw_it.get("unit_price") if raw_it.get("unit_price") is not None else (prod.get("sale_price") or 0))
                if unit_price == 0:
                    has_zero = True
                elif unit_price < float(prod.get("price") or 0):
                    warnings.append(f"[{prod['name']}] Giá xuất ({unit_price:,.0f}đ) thấp hơn giá nhập ({float(prod.get('price') or 0):,.0f}đ).")
                stock = float(prod.get("current_stock") or 0)
                final_status = str(act.get("final_status") or "completed").strip().lower()
                if final_status not in {"completed", "committed"}:
                    final_status = "completed"
                if final_status == "completed" and qty > stock + 1e-6:
                    allowed = False
                    warnings.append(f"[{prod['name']}] Thiếu tồn kho (cần {qty:g}, hiện còn {stock:g} {prod.get('unit') or ''}).")
                conv = float(raw_it.get("conversion_factor") or 1) or 1.0
                input_qty = float(raw_it.get("input_quantity") or (qty / conv))
                input_unit = str(raw_it.get("input_unit") or prod.get("unit") or "").strip()
                norm_items.append({
                    "product_id": int(prod["id"]),
                    "product_name": prod["name"],
                    "unit": prod.get("unit") or "",
                    "quantity": qty,
                    "input_quantity": input_qty,
                    "input_unit": input_unit,
                    "conversion_factor": conv,
                    "price": unit_price,
                    "unit_price": unit_price,
                })
                total_amount += qty * unit_price

            if not norm_items:
                allowed = False
                warnings.append("Đơn xuất chưa có dòng sản phẩm hợp lệ.")
            if has_zero:
                warnings.append("Đơn có món giá 0đ (Biếu/tặng).")
            pay_method = str(act.get("payment_method") or "").strip()
            if pay_method not in {"", "cash", "bank_transfer", "other"}:
                pay_method = "other"
            enriched_actions.append({
                "index": idx,
                "type": act_type,
                "label": "Xuất bán / Biếu tặng",
                "allowed": allowed,
                "warnings": warnings,
                "summary": f"Khách: {cust_name} • {len(norm_items)} món • Tổng {total_amount:,.0f}đ" + (" • Đã thanh toán" if act.get("mark_paid") else ""),
                "payload": {
                    "customer_id": cust_id,
                    "customer_name": cust_name,
                    "document_date": str(act.get("document_date") or "").strip()[:10],
                    "note": str(act.get("note") or "").strip()[:200],
                    "final_status": "committed" if str(act.get("final_status") or "").strip().lower() == "committed" else "completed",
                    "mark_paid": bool(act.get("mark_paid")),
                    "payment_method": pay_method,
                    "allow_zero_price": bool(act.get("allow_zero_price") or has_zero),
                    "items": norm_items,
                },
            })

        elif act_type == "create_quick_purchase":
            sup_name = str(act.get("supplier_name") or "").strip()
            sup_id = str(act.get("supplier_id") or "").strip()
            matched_sup = next((s for s in suppliers_list if str(s.get("id")) == sup_id), None)
            if not matched_sup and sup_name:
                norm_s = _strip_accents(sup_name)
                matched_sup = next(
                    (s for s in suppliers_list if _strip_accents(s.get("name") or "") == norm_s),
                    None,
                ) or next(
                    (s for s in suppliers_list if norm_s and norm_s in _strip_accents(s.get("name") or "")),
                    None,
                )
            if matched_sup:
                sup_id = str(matched_sup["id"])
                sup_name = str(matched_sup["name"])
            elif sup_name:
                sup_id = ""
                warnings.append(f"Nhà cung cấp mới sẽ được tạo: {sup_name}")
            else:
                allowed = False
                warnings.append("Thiếu tên nhà cung cấp.")

            norm_items = []
            total_cost = 0.0
            for raw_it in (act.get("items") or []):
                if not isinstance(raw_it, dict):
                    continue
                prod = _match_product(products_by_id, products_list, raw_it.get("product_id"), str(raw_it.get("product_name") or ""))
                if not prod:
                    allowed = False
                    warnings.append(f"Chưa có sản phẩm trong kho: {raw_it.get('product_name') or '?'} (cần tạo sản phẩm trước).")
                    continue
                qty = float(raw_it.get("quantity") or 0)
                if qty <= 0:
                    allowed = False
                    warnings.append(f"[{prod['name']}] Số lượng nhập phải > 0.")
                    continue
                unit_cost = float(raw_it.get("unit_cost") if raw_it.get("unit_cost") is not None else (prod.get("price") or 0))
                conv = float(raw_it.get("conversion_factor") or 1) or 1.0
                input_qty = float(raw_it.get("input_quantity") or (qty / conv))
                input_unit = str(raw_it.get("input_unit") or prod.get("unit") or "").strip()
                norm_items.append({
                    "product_id": int(prod["id"]),
                    "product_name": prod["name"],
                    "unit": prod.get("unit") or "",
                    "quantity": qty,
                    "input_quantity": input_qty,
                    "input_unit": input_unit,
                    "conversion_factor": conv,
                    "price": unit_cost,
                    "unit_cost": unit_cost,
                })
                total_cost += qty * unit_cost

            if not norm_items:
                allowed = False
                warnings.append("Phiếu nhập chưa có dòng sản phẩm hợp lệ.")
            pay_method = str(act.get("payment_method") or "").strip()
            if pay_method not in {"", "cash", "bank_transfer", "other"}:
                pay_method = "other"
            final_status = "ordered" if str(act.get("final_status") or "").strip().lower() == "ordered" else "received"
            enriched_actions.append({
                "index": idx,
                "type": act_type,
                "label": "Nhập hàng từ NCC",
                "allowed": allowed,
                "warnings": warnings,
                "summary": f"NCC: {sup_name} • {len(norm_items)} món • Tổng nhập {total_cost:,.0f}đ",
                "payload": {
                    "supplier_id": sup_id,
                    "supplier_name": sup_name,
                    "document_date": str(act.get("document_date") or "").strip()[:10],
                    "note": str(act.get("note") or "").strip()[:200],
                    "final_status": final_status,
                    "mark_paid": bool(act.get("mark_paid")) and final_status == "received",
                    "payment_method": pay_method,
                    "items": norm_items,
                },
            })

        elif act_type == "create_inventory_adjustment":
            if not can_adjust:
                allowed = False
                warnings.append("Tài khoản của bạn không có quyền điều chỉnh tồn kho trực tiếp (inventory_adjust_manage).")
            adj_type = str(act.get("adjustment_type") or "inventory_adjustment").strip().lower()
            if adj_type not in {"inventory_adjustment", "internal_use", "spoilage"}:
                adj_type = "inventory_adjustment"
            reason = str(act.get("reason") or ("Nhà dùng" if adj_type == "internal_use" else "Điều chỉnh tồn qua AI")).strip()
            norm_items = []
            for raw_it in (act.get("items") or []):
                if not isinstance(raw_it, dict):
                    continue
                prod = _match_product(products_by_id, products_list, raw_it.get("product_id"), str(raw_it.get("product_name") or ""))
                if not prod:
                    allowed = False
                    warnings.append(f"Không tìm thấy sản phẩm: {raw_it.get('product_name') or '?'}")
                    continue
                delta = float(raw_it.get("quantity_delta") or 0)
                if delta == 0:
                    continue
                stock = float(prod.get("current_stock") or 0)
                if delta < 0 and abs(delta) > stock + 1e-6:
                    allowed = False
                    warnings.append(f"[{prod['name']}] Số lượng giảm ({abs(delta):g}) vượt tồn hiện tại ({stock:g}).")
                norm_items.append({
                    "product_id": int(prod["id"]),
                    "product_name": prod["name"],
                    "unit": prod.get("unit") or "",
                    "quantity_delta": delta,
                })
            if not norm_items:
                allowed = False
                warnings.append("Phiếu điều chỉnh chưa có dòng sản phẩm hợp lệ.")
            type_label = {"internal_use": "Nhà dùng / Xuất nội bộ", "spoilage": "Hao hụt / Hỏng"}.get(adj_type, "Điều chỉnh tồn")
            enriched_actions.append({
                "index": idx,
                "type": act_type,
                "label": type_label,
                "allowed": allowed,
                "warnings": warnings,
                "summary": f"{type_label} • {len(norm_items)} món • Lý do: {reason}",
                "payload": {
                    "adjustment_type": adj_type,
                    "document_date": str(act.get("document_date") or "").strip()[:10],
                    "reason": reason[:160],
                    "note": str(act.get("note") or "").strip()[:160],
                    "items": norm_items,
                },
            })

        elif act_type == "upsert_product":
            prod = _match_product(products_by_id, products_list, act.get("product_id"), str(act.get("name") or ""))
            name = str(act.get("name") or (prod["name"] if prod else "")).strip()
            if not name:
                allowed = False
                warnings.append("Thiếu tên sản phẩm.")
            unit = str(act.get("unit") or (prod["unit"] if prod else "gói")).strip() or "gói"
            category = str(act.get("category") or (prod["category"] if prod else "Đồ chay")).strip() or "Đồ chay"
            price = float(act.get("price") if act.get("price") is not None else (prod["price"] if prod else 0))
            sale_price = float(act.get("sale_price") if act.get("sale_price") is not None else (prod["sale_price"] if prod else 0))
            if price > 0 and sale_price > 0 and sale_price < price:
                warnings.append(f"Giá bán ({sale_price:,.0f}đ) thấp hơn giá nhập ({price:,.0f}đ).")
            action_verb = "Cập nhật sản phẩm" if prod else "Tạo sản phẩm mới"
            if not prod:
                warnings.append("Sẽ tạo mới sản phẩm trong danh mục.")
            enriched_actions.append({
                "index": idx,
                "type": act_type,
                "label": action_verb,
                "allowed": allowed,
                "warnings": warnings,
                "summary": f"{action_verb}: {name} ({unit}) • Nhập {price:,.0f}đ / Bán {sale_price:,.0f}đ",
                "payload": {
                    "product_id": int(prod["id"]) if prod else None,
                    "name": name,
                    "category": category,
                    "unit": unit,
                    "price": price,
                    "sale_price": sale_price,
                    "note": str(act.get("note") if act.get("note") is not None else (prod.get("note") if prod else "")).strip(),
                },
            })

        global_warnings.extend(warnings)

    can_execute = bool(enriched_actions) and all(a["allowed"] for a in enriched_actions)
    return {
        "reply": reply or ("Đã phân tích yêu cầu. Kiểm tra các hành động bên dưới trước khi xác nhận." if enriched_actions else "Không có hành động ghi dữ liệu nào được đề xuất."),
        "actions": enriched_actions,
        "warnings": global_warnings,
        "can_execute": can_execute,
    }


def create_ai_plan_id() -> str:
    return f"aip_{secrets.token_hex(8)}"


def execute_ai_action_plan(
    *,
    store,
    plan_record: dict,
    actor_username: str,
    role: str,
    permissions: list[str] | set[str],
) -> dict:
    """Thực thi kế hoạch AI đã được user xác nhận, kiểm tra lại RBAC và TTL ở backend."""
    if not plan_record:
        raise ValueError("Không tìm thấy kế hoạch Trợ lý AI.")
    if plan_record.get("status") != "planned":
        raise ValueError(f"Kế hoạch này không còn ở trạng thái chờ duyệt (hiện tại: {plan_record.get('status')}).")
    if role != "admin" and str(plan_record.get("username") or "").strip() != str(actor_username or "").strip():
        raise ValueError("Bạn không có quyền xác nhận kế hoạch của tài khoản khác.")

    # Kiểm tra TTL 15 phút
    try:
        created_dt = datetime.fromisoformat(str(plan_record.get("created_at") or "").replace("Z", "+00:00"))
        if created_dt.tzinfo is None:
            created_dt = created_dt.replace(tzinfo=timezone.utc)
        if (datetime.now(timezone.utc) - created_dt).total_seconds() > AI_PLAN_TTL_SECONDS:
            store.update_ai_assistant_log_status(
                plan_id=plan_record["plan_id"],
                status="cancelled",
                result={"message": "Kế hoạch đã hết hạn (quá 15 phút)."},
            )
            raise ValueError("Kế hoạch đã quá hạn 15 phút. Vui lòng phân tích lại.")
    except ValueError as err:
        if "quá hạn" in str(err):
            raise

    actions = plan_record.get("actions") or []
    if not actions:
        raise ValueError("Kế hoạch này không có hành động ghi dữ liệu nào để thực thi.")

    can_adjust = _user_can_adjust_inventory(role, permissions)
    for act in actions:
        if not act.get("allowed"):
            raise ValueError("Kế hoạch có hành động bị chặn hoặc thiếu thông tin/tồn kho, không thể thực thi.")
        if act.get("type") not in ALLOWED_AI_ACTIONS:
            raise ValueError("Kế hoạch chứa hành động không hợp lệ.")
        if act.get("type") == "create_inventory_adjustment" and not can_adjust:
            raise ValueError("Tài khoản của bạn không có quyền điều chỉnh tồn kho trực tiếp.")

    results: list[dict] = []
    try:
        for act in actions:
            act_type = act["type"]
            p = act.get("payload") or {}
            if act_type == "create_quick_sale":
                res = store.create_quick_sale(
                    customer_id=p.get("customer_id", ""),
                    customer_name=p.get("customer_name", ""),
                    document_date=p.get("document_date", ""),
                    note=p.get("note", ""),
                    items=p.get("items", []),
                    final_status=p.get("final_status", "completed"),
                    mark_paid=bool(p.get("mark_paid")),
                    payment_method=p.get("payment_method", ""),
                    actor_username=actor_username,
                    allow_zero_price=bool(p.get("allow_zero_price")),
                )
                results.append({"type": act_type, "ok": True, "message": res.get("message") or "Đã tạo đơn xuất nhanh."})
            elif act_type == "create_quick_purchase":
                res = store.create_quick_purchase(
                    supplier_id=p.get("supplier_id", ""),
                    supplier_name=p.get("supplier_name", ""),
                    document_date=p.get("document_date", ""),
                    note=p.get("note", ""),
                    items=p.get("items", []),
                    final_status=p.get("final_status", "received"),
                    mark_paid=bool(p.get("mark_paid")),
                    payment_method=p.get("payment_method", ""),
                    actor_username=actor_username,
                    actor_role=role,
                )
                results.append({"type": act_type, "ok": True, "message": res.get("message") or "Đã tạo phiếu nhập nhanh."})
            elif act_type == "create_inventory_adjustment":
                res = store.create_inventory_adjustment_receipt(
                    items=p.get("items", []),
                    reason=p.get("reason", "Điều chỉnh tồn qua AI"),
                    actor=actor_username,
                    note=p.get("note", ""),
                    document_date=p.get("document_date", ""),
                    adjustment_type=p.get("adjustment_type", "inventory_adjustment"),
                )
                results.append({"type": act_type, "ok": True, "message": f"Đã tạo phiếu {res.get('receipt_code') or ''}."})
            elif act_type == "upsert_product":
                if p.get("product_id"):
                    existing = next((x for x in store.get_products(include_deleted=False) if int(x["id"]) == int(p["product_id"])), None)
                    if not existing:
                        raise ValueError("Không tìm thấy sản phẩm cần cập nhật.")
                    updated = store.update_product(
                        product_id=int(existing["id"]),
                        name=p.get("name") or existing["name"],
                        category=p.get("category") or existing["category"],
                        unit=p.get("unit") or existing["unit"],
                        price=p.get("price", existing["price"]),
                        sale_price=p.get("sale_price", existing["sale_price"]),
                        low_stock_threshold=existing.get("low_stock_threshold", 5),
                        shelf_life_days=existing.get("shelf_life_days"),
                        storage_life_days=existing.get("storage_life_days"),
                        images=existing.get("images"),
                        details=existing.get("details"),
                        recipe=existing.get("recipe"),
                        note=p.get("note", existing.get("note", "")),
                        is_public=bool(existing.get("is_public", True)),
                        actor=actor_username,
                    )
                    results.append({"type": act_type, "ok": True, "message": f"Đã cập nhật sản phẩm: {updated.get('name')}"})
                else:
                    created = store.create_product(
                        name=p.get("name"),
                        category=p.get("category") or "Đồ chay",
                        unit=p.get("unit") or "gói",
                        price=p.get("price", 0),
                        sale_price=p.get("sale_price", 0),
                        note=p.get("note", ""),
                        actor=actor_username,
                    )
                    results.append({"type": act_type, "ok": True, "message": f"Đã tạo sản phẩm mới: {created.get('name')}"})
    except ValueError as err:
        store.update_ai_assistant_log_status(
            plan_id=plan_record["plan_id"],
            status="failed",
            result={"message": str(err), "results": results},
        )
        raise
    except Exception:
        log_error(f"[Issue201] AI plan execution failed plan_id={plan_record['plan_id']}", exc_info=True)
        store.update_ai_assistant_log_status(
            plan_id=plan_record["plan_id"],
            status="failed",
            result={"message": "Lỗi hệ thống khi thực thi kế hoạch AI.", "results": results},
        )
        raise ValueError("Có lỗi xảy ra khi thực thi kế hoạch. Vui lòng kiểm tra lại dữ liệu.") from None

    summary_msg = f"Đã thực thi thành công {len(results)} hành động qua Trợ lý AI."
    store.update_ai_assistant_log_status(
        plan_id=plan_record["plan_id"],
        status="executed",
        result={"message": summary_msg, "results": results},
    )
    log_info(f"[Issue201] AI plan executed plan_id={plan_record['plan_id']} actor={actor_username} actions={len(results)}")
    return {
        "plan_id": plan_record["plan_id"],
        "status": "executed",
        "message": summary_msg,
        "results": results,
    }
