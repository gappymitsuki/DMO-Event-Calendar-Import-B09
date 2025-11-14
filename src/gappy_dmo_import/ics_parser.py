"""
ICS (iCalendar) event calendar parser.
ICS（iCalendar）イベントカレンダーのパーサー。
"""

from typing import Iterator, Optional, List
from pathlib import Path
from datetime import datetime, date
import logging

from icalendar import Calendar, Event
from dateutil.tz import gettz

from .models import GappyEventActivity
from .normalizer import normalize_datetime_to_iso

logger = logging.getLogger("gappy_dmo_import")


def parse_ics_file(
    path: Path,
    partner_id: str,
    default_city: Optional[str] = None,
    default_prefecture: Optional[str] = None,
    default_country: Optional[str] = "Japan",
    default_language: Optional[str] = "en",
    default_timezone: Optional[str] = "Asia/Tokyo",
) -> Iterator[GappyEventActivity]:
    """
    Parse ICS file and yield GappyEventActivity objects for each VEVENT.
    ICSファイルを解析し、各VEVENTのGappyEventActivityオブジェクトを返す。

    Args:
        path: Path to ICS file / ICSファイルのパス
        partner_id: Partner organization ID / パートナー組織ID
        default_city: Default city if not in ICS / ICSにない場合のデフォルト都市
        default_prefecture: Default prefecture / デフォルト都道府県
        default_country: Default country / デフォルト国
        default_language: Default language code / デフォルト言語コード
        default_timezone: Default timezone / デフォルトタイムゾーン

    Yields:
        GappyEventActivity instances / GappyEventActivityインスタンス

    Raises:
        FileNotFoundError: If ICS file doesn't exist / ICSファイルが存在しない場合
        ValueError: If ICS file is malformed / ICSファイルの形式が不正な場合
    """
    if not path.exists():
        raise FileNotFoundError(f"ICS file not found: {path}")

    logger.info(f"Reading ICS file: {path}")

    try:
        with open(path, 'rb') as f:
            cal = Calendar.from_ical(f.read())

        event_count = 0

        # Iterate over all VEVENT components / すべてのVEVENTコンポーネントを反復処理
        for component in cal.walk():
            if component.name != "VEVENT":
                continue

            try:
                event = _parse_vevent(
                    component,
                    partner_id=partner_id,
                    default_city=default_city,
                    default_prefecture=default_prefecture,
                    default_country=default_country,
                    default_language=default_language,
                    default_timezone=default_timezone,
                )
                if event:
                    event_count += 1
                    yield event
            except Exception as e:
                # Log error and skip this event / エラーをログに記録してこのイベントをスキップ
                uid = component.get('UID', 'unknown')
                logger.warning(f"Skipping VEVENT {uid}: {e}")
                continue

        logger.info(f"Parsed {event_count} events from ICS file")

    except Exception as e:
        logger.error(f"Failed to parse ICS file: {e}")
        raise ValueError(f"Invalid ICS file: {e}")


def _parse_vevent(
    component: Event,
    partner_id: str,
    default_city: Optional[str],
    default_prefecture: Optional[str],
    default_country: str,
    default_language: str,
    default_timezone: str,
) -> Optional[GappyEventActivity]:
    """
    Parse a single VEVENT component into GappyEventActivity.
    単一のVEVENTコンポーネントをGappyEventActivityに解析する。

    Args:
        component: VEVENT component from icalendar / icalendarからのVEVENTコンポーネント
        partner_id: Partner organization ID / パートナー組織ID
        default_city: Default city / デフォルト都市
        default_prefecture: Default prefecture / デフォルト都道府県
        default_country: Default country / デフォルト国
        default_language: Default language / デフォルト言語
        default_timezone: Default timezone / デフォルトタイムゾーン

    Returns:
        GappyEventActivity or None if event is invalid / GappyEventActivity（無効な場合はNone）
    """
    # Extract UID / UIDを抽出
    uid = str(component.get('UID', ''))

    # Extract SUMMARY (title) - required / SUMMARY（タイトル）を抽出 - 必須
    summary = component.get('SUMMARY')
    if not summary:
        logger.warning(f"VEVENT {uid} has no SUMMARY, skipping")
        return None
    title = str(summary)

    # Extract DTSTART (start time) - required / DTSTART（開始時刻）を抽出 - 必須
    dtstart = component.get('DTSTART')
    if not dtstart:
        logger.warning(f"VEVENT {uid} has no DTSTART, skipping")
        return None

    # Determine if all-day event / 終日イベントかどうかを判定
    start_dt = dtstart.dt
    allday = isinstance(start_dt, date) and not isinstance(start_dt, datetime)

    # Convert to datetime and ISO string / datetimeとISO文字列に変換
    if allday:
        # All-day event: create datetime at midnight / 終日イベント: 深夜0時のdatetimeを作成
        start_datetime = datetime.combine(start_dt, datetime.min.time())
        tz = gettz(default_timezone)
        if tz:
            start_datetime = start_datetime.replace(tzinfo=tz)
        start_time = start_datetime.isoformat()
    else:
        # Timed event / 時刻指定イベント
        if not isinstance(start_dt, datetime):
            start_dt = datetime.combine(start_dt, datetime.min.time())
        start_time = normalize_datetime_to_iso(start_dt, default_timezone)

    # Extract DTEND (end time) - optional / DTEND（終了時刻）を抽出 - オプション
    end_time = None
    dtend = component.get('DTEND')
    if dtend:
        end_dt = dtend.dt
        if isinstance(end_dt, date) and not isinstance(end_dt, datetime):
            # All-day end date / 終日終了日
            end_datetime = datetime.combine(end_dt, datetime.min.time())
            tz = gettz(default_timezone)
            if tz:
                end_datetime = end_datetime.replace(tzinfo=tz)
            end_time = end_datetime.isoformat()
        else:
            if not isinstance(end_dt, datetime):
                end_dt = datetime.combine(end_dt, datetime.min.time())
            end_time = normalize_datetime_to_iso(end_dt, default_timezone)

    # Extract DESCRIPTION / DESCRIPTIONを抽出
    description = None
    if component.get('DESCRIPTION'):
        description = str(component.get('DESCRIPTION'))

    # Extract LOCATION / LOCATIONを抽出
    location_name = None
    address = None
    if component.get('LOCATION'):
        location_str = str(component.get('LOCATION'))
        # Use full location string as location_name / 完全な場所文字列をlocation_nameとして使用
        location_name = location_str
        # Could also use as address / addressとしても使用可能
        address = location_str

    # Extract CATEGORIES as tags / CATEGORIESをタグとして抽出
    tags: List[str] = []
    categories = component.get('CATEGORIES')
    if categories:
        if isinstance(categories, list):
            # Handle list of category objects / カテゴリオブジェクトのリストを処理
            for cat in categories:
                if hasattr(cat, 'to_ical'):
                    # It's an icalendar property object / icalendarプロパティオブジェクト
                    tags.append(cat.to_ical().decode('utf-8'))
                else:
                    tags.append(str(cat))
        else:
            # Single category or comma-separated string / 単一カテゴリまたはカンマ区切り文字列
            if hasattr(categories, 'to_ical'):
                cat_str = categories.to_ical().decode('utf-8')
            else:
                cat_str = str(categories)
            # Some ICS use comma-separated string / 一部のICSはカンマ区切り文字列を使用
            tags = [tag.strip() for tag in cat_str.split(',') if tag.strip()]

    # Extract URL / URLを抽出
    url = None
    if component.get('URL'):
        url = str(component.get('URL'))

    # Extract RRULE (recurrence rule) / RRULE（繰り返しルール）を抽出
    recurrence_rule = None
    if component.get('RRULE'):
        rrule = component.get('RRULE')
        # Convert RRULE to string / RRULEを文字列に変換
        recurrence_rule = str(rrule.to_ical().decode('utf-8'))

    # Build event data / イベントデータを構築
    event_data = {
        'partner_id': partner_id,
        'title': title,
        'description': description,
        'tags': tags,
        'location_name': location_name,
        'address': address,
        'city': default_city,
        'prefecture': default_prefecture,
        'country': default_country,
        'start_time': start_time,
        'end_time': end_time,
        'allday': allday,
        'timezone': default_timezone,
        'language': default_language,
        'url': url,
        'recurrence_rule': recurrence_rule,
        'source_type': 'ics',
        'source_uid': uid,
        'is_active': True,
    }

    # Remove None values / None値を削除
    event_data = {k: v for k, v in event_data.items() if v is not None}

    try:
        return GappyEventActivity(**event_data)
    except Exception as e:
        logger.warning(f"Failed to create event from VEVENT {uid}: {e}")
        return None
