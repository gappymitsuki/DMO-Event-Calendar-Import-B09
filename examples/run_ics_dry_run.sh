#!/usr/bin/env bash
# ICS → JSON dry-run example
# ICSからJSONへのドライラン実行例

set -euo pipefail

# Set environment variables (or use .env file)
# 環境変数を設定（または.envファイルを使用）
export GAPPY_API_KEY="YOUR_API_KEY_HERE"
export GAPPY_BASE_URL="https://api.gappy.jp"

echo "Running ICS import (dry-run mode)..."
echo "ICSインポートを実行中（ドライランモード）..."

python -m gappy_dmo_import \
  --ics examples/sample_events.ics \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_ics.json \
  --default-city "Osaka" \
  --default-prefecture "Osaka" \
  --default-country "Japan" \
  --default-language "en" \
  --default-timezone "Asia/Tokyo" \
  --dry-run \
  --max-events 100

echo ""
echo "Done! Check out/events_from_ics.json"
echo "完了！out/events_from_ics.jsonを確認してください"
