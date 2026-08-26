#!/usr/bin/env bash

# 3つのアラートプログラムを rain_cloud_alert.py → heatstrok_alert.py → co2_alert.py の
# 順に同期実行し、実行結果を /tmp/alert.log にまとめて書き込む（実行のたびに上書き）スクリプト
# config.py の ENABLE_*_ALERT が False のプログラムは実行をスキップする

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/alert.log"

# config.py の真偽値設定を1つ読み取る（例: is_enabled ENABLE_RAIN_CLOUD_ALERT）
is_enabled() {
    python3 -c "import sys; sys.path.insert(0, '${SCRIPT_DIR}'); import config; print(bool(getattr(config, '$1')))"
}

# 有効な場合はアラートプログラムを実行し、無効な場合はスキップした旨をログに残す
run_if_enabled() {
    local flag_name="$1"
    local script_name="$2"

    if [ "$(is_enabled "${flag_name}")" = "True" ]; then
        echo "--- ${script_name} ---"
        python3 "${SCRIPT_DIR}/${script_name}"
    else
        echo "--- ${script_name} (${flag_name}=Falseのためスキップ) ---"
    fi
}

{
    echo "===== $(date '+%Y-%m-%d %H:%M:%S') 実行開始 ====="

    run_if_enabled ENABLE_RAIN_CLOUD_ALERT rain_cloud_alert.py
    run_if_enabled ENABLE_HEATSTROKE_ALERT heatstrok_alert.py
    run_if_enabled ENABLE_CO2_ALERT co2_alert.py

    echo "===== $(date '+%Y-%m-%d %H:%M:%S') 実行終了 ====="
} > "${LOG_FILE}" 2>&1
