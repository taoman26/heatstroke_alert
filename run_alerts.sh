#!/usr/bin/env bash

# 3つのアラートプログラムを rain_cloud_alert.py → heatstrok_alert.py → co2_alert.py の
# 順に同期実行し、実行結果を /tmp/alert.log にまとめて書き込む（実行のたびに上書き）スクリプト

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/alert.log"

{
    echo "===== $(date '+%Y-%m-%d %H:%M:%S') 実行開始 ====="

    echo "--- rain_cloud_alert.py ---"
    python3 "${SCRIPT_DIR}/rain_cloud_alert.py"

    echo "--- heatstrok_alert.py ---"
    python3 "${SCRIPT_DIR}/heatstrok_alert.py"

    echo "--- co2_alert.py ---"
    python3 "${SCRIPT_DIR}/co2_alert.py"

    echo "===== $(date '+%Y-%m-%d %H:%M:%S') 実行終了 ====="
} > "${LOG_FILE}" 2>&1
