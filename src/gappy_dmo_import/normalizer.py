"""
Normalization logic for converting CSV/ICS data to GappyEventActivity.
CSV/ICSデータをGappyEventActivityに変換する正規化ロジック。
"""

from typing import Dict, Any, Optional
from datetime import datetime
from dateutil import parser as date_parser
from dateutil.tz import gettz
import logging

from .models import GappyEventActivity
from .config import CsvMappingConfig

logger = logging.getLogger("gappy_dmo_import")


class RowMappingError(Exception):
    """
    Exception raised when a CSV row cannot be mapped to GappyEventActivity.
    CSV行をGappyEventActivityにマッピングできない場合に発生する例外。
    """
    pass


def apply_transform(value: str, transform_config: Optional[Dict[str, str]]) -> Any:
    """
    Apply transformation to a field value based on transform config.
    変換設定に基づいてフィールド値を変換する。

    Args:
        value: Raw string value from CSV / CSVからの生の文字列値
        transform_config: Transform configuration dict / 変換設定辞書

    Returns:
        Transformed value / 変換後の値
    """
    if not transform_config or not value:
        return value

    transform_type = transform_config.get('type')

    if transform_type == 'split_comma':
        # Split comma-separated values into list / カンマ区切り値をリストに分割
        return [item.strip() for item in value.split(',') if item.strip()]

    elif transform_type == 'bool_from_str':
        # Convert string to boolean / 文字列をブール値に変換
        if isinstance(value, bool):
            return value
        value_lower = str(value).lower().strip()
        return value_lower in ('true', 'yes', '1', 't', 'y', 'on', 'enabled')

    elif transform_type == 'datetime_parse':
        # Parse datetime string to ISO 8601 / 日時文字列をISO 8601に変換
        try:
            dt = date_parser.parse(value)
            # Convert to ISO 8601 string / ISO 8601文字列に変換
            return dt.isoformat()
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to parse datetime '{value}': {e}")
            return None

    elif transform_type == 'float':
        # Convert to float / floatに変換
        try:
            return float(value) if value else None
        except (ValueError, TypeError):
            logger.warning(f"Failed to convert '{value}' to float")
            return None

    elif transform_type == 'int':
        # Convert to int / intに変換
        try:
            return int(value) if value else None
        except (ValueError, TypeError):
            logger.warning(f"Failed to convert '{value}' to int")
            return None

    return value


def map_csv_row_to_event(
    row: Dict[str, str],
    mapping: CsvMappingConfig,
    partner_id: str,
    row_number: Optional[int] = None
) -> GappyEventActivity:
    """
    Map a single CSV row to a GappyEventActivity using the mapping config.
    マッピング設定を使用してCSV行をGappyEventActivityにマッピングする。

    Args:
        row: CSV row as dictionary / 辞書形式のCSV行
        mapping: CSV mapping configuration / CSVマッピング設定
        partner_id: Partner organization ID / パートナー組織ID
        row_number: Row number for error reporting / エラー報告用の行番号

    Returns:
        GappyEventActivity instance / GappyEventActivityインスタンス

    Raises:
        RowMappingError: If required fields are missing or invalid / 必須フィールドが欠落または無効な場合
    """
    row_id = row_number or "unknown"

    # Build event data dict / イベントデータ辞書を構築
    event_data: Dict[str, Any] = {
        'partner_id': partner_id,
        'source_type': 'csv',
    }

    # Map each Gappy field from CSV / 各GappyフィールドをCSVからマッピング
    for gappy_field, csv_column in mapping.column_mapping.items():
        # Get raw value from CSV row / CSV行から生の値を取得
        raw_value = row.get(csv_column, '').strip() if csv_column in row else ''

        # Apply transformation if configured / 設定されている場合は変換を適用
        transform_config = mapping.get_transform(gappy_field)
        transformed_value = apply_transform(raw_value, transform_config)

        # Use default if value is empty / 値が空の場合はデフォルトを使用
        if not transformed_value and transformed_value != 0 and transformed_value is not False:
            default_value = mapping.get_default(gappy_field)
            if default_value is not None:
                transformed_value = default_value

        # Set the value if non-empty / 空でない場合は値を設定
        if transformed_value or transformed_value == 0 or transformed_value is False:
            event_data[gappy_field] = transformed_value

    # Validate required fields / 必須フィールドを検証
    if 'title' not in event_data or not event_data['title']:
        raise RowMappingError(f"Row {row_id}: Missing required field 'title'")

    if 'start_time' not in event_data or not event_data['start_time']:
        raise RowMappingError(f"Row {row_id}: Missing required field 'start_time'")

    # Set source_uid to event ID if available / 利用可能な場合はsource_uidをイベントIDに設定
    if 'id' in event_data and event_data['id']:
        event_data['source_uid'] = str(event_data['id'])

    try:
        # Create and validate GappyEventActivity / GappyEventActivityを作成して検証
        return GappyEventActivity(**event_data)
    except Exception as e:
        raise RowMappingError(f"Row {row_id}: Failed to create event: {e}")


def normalize_datetime_to_iso(dt: datetime, timezone: Optional[str] = None) -> str:
    """
    Normalize datetime to ISO 8601 string format.
    datetimeをISO 8601文字列形式に正規化する。

    Args:
        dt: datetime object / datetimeオブジェクト
        timezone: Optional timezone name (e.g., 'Asia/Tokyo') / オプションのタイムゾーン名

    Returns:
        ISO 8601 formatted string / ISO 8601形式の文字列
    """
    if timezone and not dt.tzinfo:
        # Apply timezone if datetime is naive / datetimeがnaiveな場合はタイムゾーンを適用
        tz = gettz(timezone)
        if tz:
            dt = dt.replace(tzinfo=tz)

    return dt.isoformat()
