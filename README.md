# Gappy DMO Event Calendar Importer

**EN**: DMO Event Calendar Importer for Gappy – converts CSV/ICS event calendars into standardized Gappy event JSON, and optionally posts to an import API.

**JP**: DMOのイベントカレンダー（CSV/ICS）をGappy標準のイベントJSONに変換し、必要に応じてインポートAPIへ送信するためのインポータリポジトリです。

---

## Overview / 概要

This tool enables Destination Management Organizations (DMOs) and tourism bureaus to:

- **Read** event calendars in CSV or ICS (iCalendar) format
- **Transform** them into standardized Gappy activity JSON
- **Export** to JSON files for review
- **Import** to Gappy's event ingestion API (optional)

このツールにより、DMO（観光地域づくり法人）や観光局は以下が可能になります：

- CSV または ICS（iCalendar）形式のイベントカレンダーを**読み込む**
- Gappy標準のアクティビティJSONに**変換する**
- レビュー用のJSONファイルに**エクスポートする**
- Gappyのイベント取り込みAPIに**インポートする**（オプション）

---

## Features / 機能

✅ **CSV Import**: Flexible column mapping via YAML configuration
✅ **ICS Import**: Standard iCalendar (RFC 5545) VEVENT parsing
✅ **JSON Export**: Human-readable output for validation
✅ **API Import**: Optional batch upload to Gappy's import API
✅ **Error Handling**: Graceful skipping of invalid entries with detailed logs
✅ **Dry-run Mode**: Test transformations without API calls

---

## Installation / インストール

### Prerequisites / 前提条件

- Python 3.9 or higher / Python 3.9以上
- pip

### Install Dependencies / 依存関係のインストール

```bash
# Clone or download this repository
# このリポジトリをクローンまたはダウンロード

# Install in development mode
# 開発モードでインストール
pip install -e .

# Or install dependencies directly
# または依存関係を直接インストール
pip install pydantic python-dateutil icalendar pyyaml httpx python-dotenv
```

---

## Quick Start / クイックスタート

### 1. CSV Import (Dry-run) / CSV インポート（ドライラン）

```bash
python -m gappy_dmo_import \
  --csv examples/sample_events.csv \
  --mapping examples/sample_events_mapping.yml \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_csv.json \
  --dry-run
```

Or use the provided script:

```bash
./examples/run_csv_dry_run.sh
```

### 2. ICS Import (Dry-run) / ICS インポート（ドライラン）

```bash
python -m gappy_dmo_import \
  --ics examples/sample_events.ics \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_ics.json \
  --default-city "Osaka" \
  --default-prefecture "Osaka" \
  --dry-run
```

Or use the provided script:

```bash
./examples/run_ics_dry_run.sh
```

### 3. CSV Import with API / CSV インポート（API経由）

```bash
export GAPPY_API_KEY="your_real_api_key"

python -m gappy_dmo_import \
  --csv examples/sample_events.csv \
  --mapping examples/sample_events_mapping.yml \
  --partner-id osaka_tourism_bureau \
  --output out/events_from_csv.json \
  --import-api
```

---

## Configuration / 設定

### Environment Variables / 環境変数

Create a `.env` file (or export directly):

```bash
GAPPY_BASE_URL=https://api.gappy.jp
GAPPY_API_KEY=your_api_key_here
```

### CSV Mapping Configuration / CSVマッピング設定

CSV files vary by DMO. Create a YAML mapping file to map CSV columns to Gappy fields:

**`examples/sample_events_mapping.yml`**:

```yaml
column_mapping:
  id: "Event ID"
  title: "Title"
  description: "Description"
  category: "Category"
  tags: "Tags"
  location_name: "Venue"
  address: "Address"
  city: "City"
  prefecture: "Prefecture"
  start_time: "Start DateTime"
  end_time: "End DateTime"
  # ... (see examples/sample_events_mapping.yml for complete config)

defaults:
  country: "Japan"
  currency: "JPY"
  language: "en"
  is_active: true

transforms:
  tags:
    type: "split_comma"       # Split comma-separated tags
  start_time:
    type: "datetime_parse"    # Parse datetime to ISO 8601
  allday:
    type: "bool_from_str"     # Convert string to boolean
  # ...
```

**Key concepts**:

- **column_mapping**: Maps Gappy field names to your CSV column names
- **defaults**: Fallback values if CSV doesn't provide them
- **transforms**: Data transformations (e.g., parse dates, split strings)

---

## GappyEventActivity Schema / GappyEventActivity スキーマ

The standardized event schema includes:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` (optional) | External event ID / 外部イベントID |
| `partner_id` | `str` (required) | Partner organization ID / パートナー組織ID |
| `title` | `str` (required) | Event title / イベントタイトル |
| `description` | `str` | Event description / イベント説明 |
| `category` | `str` | Category (e.g., "Festival") / カテゴリ |
| `tags` | `List[str]` | Tags for filtering / タグ |
| `location_name` | `str` | Venue name / 会場名 |
| `address` | `str` | Street address / 住所 |
| `city` | `str` | City / 市区町村 |
| `prefecture` | `str` | Prefecture / 都道府県 |
| `country` | `str` | Country / 国 |
| `lat` | `float` | Latitude / 緯度 |
| `lng` | `float` | Longitude / 経度 |
| `start_time` | `str` (required) | ISO 8601 start time / 開始時刻（ISO 8601） |
| `end_time` | `str` | ISO 8601 end time / 終了時刻（ISO 8601） |
| `allday` | `bool` | All-day event flag / 終日イベントフラグ |
| `timezone` | `str` | Timezone (e.g., "Asia/Tokyo") / タイムゾーン |
| `language` | `str` | Language code (e.g., "en", "ja") / 言語コード |
| `recurrence_rule` | `str` | RRULE string for recurring events / 繰り返しルール |
| `price_from` | `float` | Minimum price / 最低価格 |
| `price_to` | `float` | Maximum price / 最高価格 |
| `currency` | `str` | Currency code (e.g., "JPY") / 通貨コード |
| `booking_required` | `bool` | Booking required flag / 予約必須フラグ |
| `booking_url` | `str` | Booking URL / 予約URL |
| `url` | `str` | Event detail page URL / イベント詳細URL |
| `image_url` | `str` | Event image URL / イベント画像URL |
| `source_type` | `str` | "csv" or "ics" / ソースタイプ |
| `source_uid` | `str` | Original ICS UID or CSV row ID / 元のUID |
| `is_active` | `bool` | Active status / アクティブステータス |

---

## ICS (iCalendar) Import / ICSインポート

### Supported ICS Fields / 対応ICSフィールド

The importer reads the following ICS VEVENT properties:

| ICS Property | Maps to Gappy Field |
|--------------|---------------------|
| `UID` | `source_uid` |
| `SUMMARY` | `title` (required) |
| `DESCRIPTION` | `description` |
| `DTSTART` | `start_time` (required) |
| `DTEND` | `end_time` |
| `LOCATION` | `location_name`, `address` |
| `CATEGORIES` | `tags` |
| `URL` | `url` |
| `RRULE` | `recurrence_rule` |

### All-Day Events / 終日イベント

Events with `DTSTART;VALUE=DATE` (date-only, no time) are automatically detected as all-day events and `allday` is set to `true`.

### Recurring Events / 繰り返しイベント

RRULE strings are preserved in the `recurrence_rule` field. Future versions may expand recurring events into individual instances.

---

## CLI Reference / CLIリファレンス

### Required Arguments / 必須引数

- `--csv PATH` **OR** `--ics PATH`: Input file (mutually exclusive)
- `--partner-id ID`: Partner organization ID

### CSV-Specific / CSV固有

- `--mapping PATH`: YAML mapping configuration (required for CSV)

### Output Options / 出力オプション

- `--output PATH`: Output JSON file path (default: `out/gappy_events.json`)

### API Options / APIオプション

- `--api-base-url URL`: API base URL (default: from `GAPPY_BASE_URL` env or `https://api.gappy.jp`)
- `--api-key KEY`: API key (default: from `GAPPY_API_KEY` env)
- `--chunk-size N`: Events per API call (default: 100)
- `--import-api`: Enable API import in addition to JSON export

### Processing Options / 処理オプション

- `--dry-run`: Output JSON only, skip API calls
- `--max-events N`: Limit number of events (for testing)

### ICS Defaults / ICSデフォルト

- `--default-city CITY`: Default city for ICS events
- `--default-prefecture PREF`: Default prefecture
- `--default-country COUNTRY`: Default country (default: "Japan")
- `--default-language LANG`: Default language (default: "en")
- `--default-timezone TZ`: Default timezone (default: "Asia/Tokyo")

### Other / その他

- `-v, --verbose`: Verbose logging

---

## Example Workflows / ワークフロー例

### Scenario 1: DMO provides CSV / シナリオ1：DMOがCSVを提供

1. **Receive CSV** from DMO with their custom columns
2. **Create mapping YAML** matching their column names to Gappy schema
3. **Run dry-run** to validate transformation
4. **Review JSON output** for accuracy
5. **Import to API** when ready

```bash
# Step 3: Dry-run
python -m gappy_dmo_import --csv dmo_events.csv --mapping dmo_mapping.yml --partner-id dmo_xyz --dry-run --output out/preview.json

# Step 5: Import
python -m gappy_dmo_import --csv dmo_events.csv --mapping dmo_mapping.yml --partner-id dmo_xyz --import-api
```

### Scenario 2: DMO provides ICS calendar URL / シナリオ2：DMOがICSカレンダーURLを提供

1. **Download ICS file** from DMO's calendar URL
2. **Run importer** with ICS mode and location defaults
3. **Review output** and adjust defaults if needed
4. **Import to API**

```bash
# Download ICS
curl -o dmo_calendar.ics https://dmo-website.com/events.ics

# Import
python -m gappy_dmo_import --ics dmo_calendar.ics --partner-id dmo_xyz --default-city "Tokyo" --default-prefecture "Tokyo" --import-api
```

---

## Error Handling / エラー処理

The importer is designed to be **fault-tolerant**:

- **Invalid rows/events** are logged and skipped (not fail entire import)
- **Missing required fields** (title, start_time) cause row to be skipped
- **Malformed dates** are logged with warnings
- **API errors** don't prevent JSON output from being saved

Check logs for warnings and errors:

```
WARNING: Skipping row 5: Missing required field 'title'
WARNING: Failed to parse datetime '2025-13-40': ...
```

---

## Limitations & Future Improvements / 制限と今後の改善

### Current Limitations / 現在の制限

- **Recurrence expansion**: RRULE strings are preserved but not expanded into individual event instances
- **Geocoding**: Latitude/longitude must be provided in source data (no auto-geocoding)
- **Multi-language**: Single language per event (future: support both EN/JP descriptions)
- **Image upload**: Only image URLs supported (not file upload)

### Planned Improvements / 今後の改善予定

- ✅ Recurrence expansion (RRULE → individual events)
- ✅ Address geocoding integration
- ✅ Multi-language field support (title_en, title_ja, etc.)
- ✅ Direct integration with Gappy's production ingestion pipeline
- ✅ Web UI for mapping configuration

---

## Testing / テスト

Run the example scripts to verify installation:

```bash
# CSV dry-run
./examples/run_csv_dry_run.sh

# ICS dry-run
./examples/run_ics_dry_run.sh
```

Expected output:

```
============================================================
Import Summary / インポートサマリー
============================================================

  Total processed / 処理総数:     3
  Valid events / 有効イベント:    3
  Skipped / スキップ:             0

  → JSON output: out/events_from_csv.json

============================================================
```

---

## Project Structure / プロジェクト構成

```
gappy-dmo-calendar-importer/
├── pyproject.toml              # Project configuration / プロジェクト設定
├── README.md                   # This file / このファイル
├── .env.example                # Environment variables template / 環境変数テンプレート
├── src/
│   └── gappy_dmo_import/
│       ├── __init__.py         # Package initialization / パッケージ初期化
│       ├── cli.py              # CLI entrypoint / CLIエントリポイント
│       ├── config.py           # Mapping configuration / マッピング設定
│       ├── models.py           # GappyEventActivity model / データモデル
│       ├── csv_parser.py       # CSV parsing / CSV解析
│       ├── ics_parser.py       # ICS parsing / ICS解析
│       ├── normalizer.py       # Data transformation / データ変換
│       ├── exporter.py         # JSON & API export / JSON・APIエクスポート
│       └── log_utils.py        # Logging utilities / ログユーティリティ
└── examples/
    ├── sample_events.csv       # Sample CSV file / サンプルCSV
    ├── sample_events_mapping.yml  # Sample mapping config / サンプルマッピング設定
    ├── sample_events.ics       # Sample ICS file / サンプルICS
    ├── run_csv_dry_run.sh      # CSV dry-run script / CSVドライランスクリプト
    ├── run_ics_dry_run.sh      # ICS dry-run script / ICSドライランスクリプト
    └── run_csv_import_api.sh   # CSV API import script / CSV APIインポートスクリプト
```

---

## API Specification / API仕様

### Import Endpoint / インポートエンドポイント

**Request**:

```http
POST /v1/import/events
Content-Type: application/json
Authorization: Bearer <API_KEY>

{
  "partner_id": "osaka_tourism_bureau",
  "events": [
    { /* GappyEventActivity #1 */ },
    { /* GappyEventActivity #2 */ }
  ]
}
```

**Response**:

```json
{
  "import_id": "imp_evt_abc123",
  "received": 20,
  "inserted": 18,
  "skipped": 2,
  "errors": [
    {
      "index": 5,
      "message": "Missing title",
      "code": "VALIDATION_ERROR"
    }
  ]
}
```

---

## Contributing / 貢献

This is a **v0 starter template** for Gappy's DMO integration. Contributions and feedback are welcome!

To report issues or suggest improvements:
- Create an issue in this repository
- Contact: hello@gappy.jp

---

## License / ライセンス

MIT License

---

## Support / サポート

For questions or support:
- **Email**: hello@gappy.jp
- **Documentation**: [Gappy Docs](https://docs.gappy.jp) *(coming soon)*

---

**Built with ❤️ for DMOs and tourism organizations in Japan**
