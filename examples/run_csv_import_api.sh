#!/usr/bin/env bash
# CSV → JSON + API import example
# CSVからJSON + APIインポートの実行例

set -euo pipefail

# IMPORTANT: Set your real API key
# 重要：実際のAPIキーを設定してください
export GAPPY_API_KEY="${GAPPY_API_KEY:-YOUR_REAL_API_KEY}"
export GAPPY_BASE_URL="${GAPPY_BASE_URL:-https://api.gappy.jp}"

if [ "$GAPPY_API_KEY" = "YOUR_REAL_API_KEY" ]; then
  echo "ERROR: Please set GAPPY_API_KEY environment variable with your real API key"
  echo "エラー：実際のAPIキーでGAPPY_API_KEY環境変数を設定してください"
  exit 1
fi

echo "Running CSV import with API..."
echo "CSVインポートをAPI経由で実行中..."

python -m gappy_dmo_import \
  --csv examples/sample_events.csv \
  --mapping examples/sample_events_mapping.yml \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_csv.json \
  --chunk-size 50 \
  --import-api

echo ""
echo "Done! Events imported to API and saved to out/events_from_csv.json"
echo "完了！イベントはAPIにインポートされ、out/events_from_csv.jsonに保存されました"
