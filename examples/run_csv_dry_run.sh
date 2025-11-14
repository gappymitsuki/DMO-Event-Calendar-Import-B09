#!/usr/bin/env bash
# CSV → JSON dry-run example
# CSVからJSONへのドライラン実行例

set -euo pipefail

# Set environment variables (or use .env file)
# 環境変数を設定（または.envファイルを使用）
export GAPPY_API_KEY="YOUR_API_KEY_HERE"
export GAPPY_BASE_URL="https://api.gappy.jp"

echo "Running CSV import (dry-run mode)..."
echo "CSVインポートを実行中（ドライランモード）..."

python -m gappy_dmo_import \
  --csv examples/sample_events.csv \
  --mapping examples/sample_events_mapping.yml \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_csv.json \
  --dry-run \
  --max-events 100

echo ""
echo "Done! Check out/events_from_csv.json"
echo "完了！out/events_from_csv.jsonを確認してください"
