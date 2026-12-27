#!/bin/bash

branch=$1
app=$2
force_mode=${3:-}
SYNCED_PRODUCTION_VERSION=0
FORCE_RESTART=0
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"

case "$force_mode" in
  "") ;;
  --force|force) FORCE_RESTART=1 ;;
  *)
    echo "Usage: $0 <branch> <qltp_test|qltp|qltpchay> [--force]"
    exit 1
    ;;
esac

case "$app" in
  qltp_test)
    SERVICE="qltp_test"
    ;;

  qltp)
    SERVICE="qltp"
    ;;

  qltpchay)
    SERVICE="qltpchay"
    ;;

  *)
    echo "Usage: $0 <branch> <qltp_test|qltp|qltpchay> [--force]"
    exit 1
    ;;
esac

cd "$APP_DIR" || exit 1

sync_production_config_version() {
    # Đồng bộ version runtime để APP_ENV=production không giữ metadata cũ sau deploy.
    local runtime_app_env="${APP_ENV:-}"
    if [ -z "$runtime_app_env" ] && command -v systemctl >/dev/null 2>&1; then
        runtime_app_env=$(systemctl show "$SERVICE" --property=Environment --value 2>/dev/null || true)
    fi
    if [ "$FORCE_RESTART" -eq 0 ] && [ "$runtime_app_env" != "production" ] && [[ "$runtime_app_env" != *"APP_ENV=production"* ]]; then
        return 0
    fi

    local source_config="$APP_DIR/data/system_config.json"
    local production_config="$APP_DIR/data/system_config.production.json"
    if [ ! -f "$source_config" ] || [ ! -f "$production_config" ]; then
        echo "==> Skip production config version sync (missing config file)"
        return 0
    fi

    local python_bin="${PYTHON_BIN:-python3}"
    if ! command -v "$python_bin" >/dev/null 2>&1; then
        echo "Production config version sync failed: không tìm thấy $python_bin" >&2
        return 1
    fi

    local sync_output
    if ! sync_output=$("$python_bin" - "$source_config" "$production_config" <<'PY'
import json
import os
import re
import sys
import tempfile

source_path, production_path = sys.argv[1:]
with open(source_path, "r", encoding="utf-8") as source_file:
    source_config = json.load(source_file)
with open(production_path, "r", encoding="utf-8") as production_file:
    production_text = production_file.read()
    production_config = json.loads(production_text)

version = source_config.get("version")
if not isinstance(version, str) or not version.strip():
    raise ValueError(f"version không hợp lệ trong {source_path}")

if production_config.get("version") == version:
    print(f"UNCHANGED: Production config version đã đồng bộ: {version}")
    raise SystemExit(0)

version_pattern = re.compile(r'(^\s*"version"\s*:\s*)"(?:[^"\\]|\\.)*"', re.MULTILINE)
updated_text, replacements = version_pattern.subn(
    lambda match: f'{match.group(1)}{json.dumps(version, ensure_ascii=False)}',
    production_text,
    count=1,
)
if replacements != 1:
    raise ValueError(f"Không tìm thấy trường version trong {production_path}")

directory = os.path.dirname(production_path) or "."
file_descriptor, temporary_path = tempfile.mkstemp(
    prefix=".system_config.production.", suffix=".tmp", dir=directory
)
try:
    with os.fdopen(file_descriptor, "w", encoding="utf-8", newline="") as temporary_file:
        temporary_file.write(updated_text)
        temporary_file.flush()
        os.fsync(temporary_file.fileno())
    os.replace(temporary_path, production_path)
finally:
    if os.path.exists(temporary_path):
        os.unlink(temporary_path)
print(f"CHANGED: Đồng bộ production config version: {version}")
PY
    ); then
        echo "$sync_output" >&2
        echo "Production config version sync failed" >&2
        return 1
    else
        echo "$sync_output"
        if [[ "$sync_output" == CHANGED:* ]]; then
            SYNCED_PRODUCTION_VERSION=1
        fi
    fi
}

echo "==> Checkout $branch"
git checkout "$branch" || exit 1

OLD_COMMIT=$(git rev-parse HEAD)

echo "==> Pull latest source"
git pull --rebase --autostash || exit 1

sync_production_config_version || exit 1

NEW_COMMIT=$(git rev-parse HEAD)

if [ "$OLD_COMMIT" != "$NEW_COMMIT" ] || [ "$SYNCED_PRODUCTION_VERSION" -eq 1 ] || [ "$FORCE_RESTART" -eq 1 ]; then
    echo "==> Source updated"
    echo "==> Restarting $SERVICE ..."
    sudo systemctl restart "$SERVICE"

    if systemctl is-active --quiet "$SERVICE"; then
        echo "==> Service restarted successfully"
    else
        echo "==> Service restart failed"
        exit 1
    fi
else
    echo "==> Already up-to-date"
    echo "==> Skip restart"
fi
