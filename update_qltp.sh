#!/bin/bash

branch=$1
app=$2
SYNCED_PRODUCTION_VERSION=0

case "$app" in
  qltp_test)
    APP_DIR="/home/quannd/QuanLyThucPham_Test"
    SERVICE="qltp_test"
    ;;

  qltp)
    APP_DIR="/home/quan/quanlythucphamchay"
    SERVICE="qltp"
    ;;

  qltpchay)
    APP_DIR="/home/quannd/QuanLyDoChay"
    SERVICE="qltpchay"
    ;;

  *)
    echo "Usage: $0 <branch> <qltp_test|qltp|qltpchay>"
    exit 1
    ;;
esac

cd "$APP_DIR" || exit 1

sync_production_config_version() {
    local runtime_app_env="${APP_ENV:-}"
    if [ -z "$runtime_app_env" ] && command -v systemctl >/dev/null 2>&1; then
        runtime_app_env=$(systemctl show "$SERVICE" --property=Environment --value 2>/dev/null || true)
    fi
    if [ "$runtime_app_env" != "production" ] && [[ "$runtime_app_env" != *"APP_ENV=production"* ]]; then
        return 0
    fi

    local source_config="$APP_DIR/data/system_config.json"
    local production_config="$APP_DIR/data/system_config.production.json"
    if [ ! -f "$source_config" ] || [ ! -f "$production_config" ]; then
        echo "==> Skip production config version sync (missing config file)"
        return 0
    fi

    local python_bin="${PYTHON_BIN:-python3}"
    local sync_output
    if ! sync_output=$("$python_bin" - "$source_config" "$production_config" <<'PY'
import json
import os
import sys
import tempfile

source_path, production_path = sys.argv[1:]
with open(source_path, encoding="utf-8") as source_file:
    source_config = json.load(source_file)
with open(production_path, encoding="utf-8") as production_file:
    production_config = json.load(production_file)

version = source_config.get("version")
if not isinstance(version, str) or not version.strip():
    raise ValueError(f"version không hợp lệ trong {source_path}")
if production_config.get("version") == version:
    print(f"UNCHANGED: Production config version đã đồng bộ: {version}")
    raise SystemExit(0)

production_config["version"] = version
directory = os.path.dirname(production_path) or "."
file_descriptor, temporary_path = tempfile.mkstemp(prefix=".system_config.production.", suffix=".tmp", dir=directory)
try:
    with os.fdopen(file_descriptor, "w", encoding="utf-8") as temporary_file:
        json.dump(production_config, temporary_file, ensure_ascii=False, indent=2)
        temporary_file.write("\n")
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
        return 1
    fi
    echo "$sync_output"
    if [[ "$sync_output" == CHANGED:* ]]; then
        SYNCED_PRODUCTION_VERSION=1
    fi
}

echo "==> Checkout $branch"
git checkout "$branch" || exit 1

OLD_COMMIT=$(git rev-parse HEAD)

echo "==> Pull latest source"
git pull --rebase --autostash || exit 1

sync_production_config_version || exit 1

NEW_COMMIT=$(git rev-parse HEAD)

if [ "$OLD_COMMIT" != "$NEW_COMMIT" ] || [ "$SYNCED_PRODUCTION_VERSION" -eq 1 ]; then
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
