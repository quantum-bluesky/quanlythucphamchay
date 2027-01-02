"""
qltpchay/ai_assistant.py
#Issue200: Quản lý cấu hình bảo mật, kiểm tra kết nối và tầng trợ lý AI vận hành.
Tuyệt đối không trả api_key, stack trace hay thông tin nội bộ server ra response client.
"""

from __future__ import annotations

import ipaddress
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from .config import _normalize_ai_config, resolve_effective_ai_api_key
from .logger import log_error, log_info

AI_ASSISTANT_PERMISSION = "ai_assistant_use"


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

    # Chặn các địa chỉ metadata / link-local / loopback (chống SSRF)
    is_local_host = hostname in {"localhost", "127.0.0.1", "::1"}
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if ip_obj.is_link_local or ip_obj.is_multicast or ip_obj.is_unspecified:
            raise ValueError("Địa chỉ IP của máy chủ AI không được phép sử dụng.")
        if ip_obj.is_loopback or ip_obj.is_private:
            is_local_host = True
    except ValueError as err:
        # Không phải IP thuần (là domain) hoặc đã raise ở trên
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
        "has_api_key": bool(effective_key),
        "api_key_source": key_source,
    }


def user_can_use_ai_assistant(*, ai_config: dict | None, role: str, permissions: list[str] | set[str]) -> bool:
    normalized = _normalize_ai_config(ai_config or {})
    if not normalized["enabled"]:
        return False
    if role == "admin":
        return True
    perm_set = {str(p or "").strip() for p in (permissions or []) if str(p or "").strip()}
    return AI_ASSISTANT_PERMISSION in perm_set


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

    if provider == "gemini":
        safe_model = urllib.parse.quote(model, safe="-_.")
        target_url = f"{base_url}/models/{safe_model}"
        headers = {
            "x-goog-api-key": api_key,
            "Accept": "application/json",
        }
    else:
        target_url = f"{base_url}/models"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        }

    req = urllib.request.Request(target_url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status_code = getattr(resp, "status", 200)
            body_raw = resp.read(65536).decode("utf-8", errors="replace")
            try:
                json.loads(body_raw)
            except json.JSONDecodeError:
                pass
            log_info(
                f"[Issue200] AI connection test succeeded: provider={provider} model={model} key_source={key_source} status={status_code}"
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
        log_error(f"[Issue200] AI connection test HTTP error: provider={provider} model={model} status={code}", exc_info=True)
        if code in (401, 403):
            msg = "API Key không hợp lệ hoặc không có quyền truy cập model này."
        elif code == 404:
            msg = f"Không tìm thấy model '{model}' tại máy chủ AI."
        elif code == 429:
            msg = "Máy chủ AI đang giới hạn tần suất (quota/rate limit). Thử lại sau."
        else:
            msg = f"Máy chủ AI trả về lỗi HTTP {code}. Vui lòng kiểm tra lại cấu hình."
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
