"""
Data models for Gappy event activities.
Gappyイベントアクティビティのデータモデル。
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class GappyEventActivity(BaseModel):
    """
    Standardized Gappy event activity schema.
    Gappy標準のイベントアクティビティスキーマ。

    This model represents a single event/activity that can be ingested into Gappy.
    このモデルはGappyに取り込めるイベント/アクティビティを表します。
    """

    # Identifiers / 識別子
    id: Optional[str] = Field(
        None,
        description="External/partner event ID / 外部/パートナーのイベントID"
    )
    partner_id: str = Field(
        ...,
        description="Partner organization ID (e.g., 'osaka_tourism_bureau') / パートナー組織ID"
    )

    # Basic info / 基本情報
    title: str = Field(
        ...,
        min_length=1,
        description="Event title / イベントタイトル"
    )
    description: Optional[str] = Field(
        None,
        description="Event description / イベント説明"
    )
    category: Optional[str] = Field(
        None,
        description="Event category (e.g., 'Festival', 'Exhibition') / イベントカテゴリ"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Event tags for filtering / フィルタリング用のタグ"
    )

    # Location / 場所
    location_name: Optional[str] = Field(
        None,
        description="Venue or location name / 会場名"
    )
    address: Optional[str] = Field(
        None,
        description="Street address / 住所"
    )
    city: Optional[str] = Field(
        None,
        description="City / 市区町村"
    )
    prefecture: Optional[str] = Field(
        None,
        description="Prefecture / 都道府県"
    )
    country: Optional[str] = Field(
        None,
        description="Country / 国"
    )
    lat: Optional[float] = Field(
        None,
        ge=-90,
        le=90,
        description="Latitude / 緯度"
    )
    lng: Optional[float] = Field(
        None,
        ge=-180,
        le=180,
        description="Longitude / 経度"
    )

    # Timing / 日時
    start_time: str = Field(
        ...,
        description="Event start time in ISO 8601 format / イベント開始時刻（ISO 8601形式）"
    )
    end_time: Optional[str] = Field(
        None,
        description="Event end time in ISO 8601 format / イベント終了時刻（ISO 8601形式）"
    )
    allday: bool = Field(
        default=False,
        description="Whether this is an all-day event / 終日イベントかどうか"
    )
    timezone: Optional[str] = Field(
        None,
        description="Timezone (e.g., 'Asia/Tokyo') / タイムゾーン"
    )
    language: Optional[str] = Field(
        None,
        description="Language code (e.g., 'en', 'ja') / 言語コード"
    )

    # Recurrence (ICS-friendly) / 繰り返し（ICS対応）
    recurrence_rule: Optional[str] = Field(
        None,
        description="RRULE string for recurring events / 繰り返しイベント用のRRULE文字列"
    )
    recurrence_id: Optional[str] = Field(
        None,
        description="Series/group ID for recurring events / 繰り返しイベントのシリーズ/グループID"
    )

    # Pricing & booking / 価格・予約
    price_from: Optional[float] = Field(
        None,
        ge=0,
        description="Minimum price / 最低価格"
    )
    price_to: Optional[float] = Field(
        None,
        ge=0,
        description="Maximum price / 最高価格"
    )
    currency: Optional[str] = Field(
        None,
        description="Currency code (e.g., 'JPY') / 通貨コード"
    )
    booking_required: Optional[bool] = Field(
        None,
        description="Whether booking is required / 予約が必要かどうか"
    )
    booking_url: Optional[str] = Field(
        None,
        description="URL for booking / 予約URL"
    )

    # Media & metadata / メディア・メタデータ
    url: Optional[str] = Field(
        None,
        description="Event detail page URL / イベント詳細ページURL"
    )
    image_url: Optional[str] = Field(
        None,
        description="Event image URL / イベント画像URL"
    )

    # Source tracking / ソース追跡
    source_type: str = Field(
        default="csv",
        description="Source format: 'csv' or 'ics' / ソース形式"
    )
    source_uid: Optional[str] = Field(
        None,
        description="Original ICS UID or CSV row identifier / 元のICS UIDまたはCSV行識別子"
    )

    # Status / ステータス
    is_active: bool = Field(
        default=True,
        description="Whether this event is active / このイベントがアクティブかどうか"
    )

    @field_validator('tags', mode='before')
    @classmethod
    def split_tags_if_string(cls, v):
        """
        Convert comma-separated tag string to list if needed.
        カンマ区切りのタグ文字列をリストに変換（必要な場合）。
        """
        if isinstance(v, str):
            return [tag.strip() for tag in v.split(',') if tag.strip()]
        return v or []

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "E001",
                    "partner_id": "osaka_tourism_bureau",
                    "title": "Osaka Night Food Fest",
                    "description": "A local night food festival near Namba.",
                    "category": "Festival",
                    "tags": ["Food", "Nightlife", "Local"],
                    "location_name": "Namba Park",
                    "city": "Osaka",
                    "prefecture": "Osaka",
                    "country": "Japan",
                    "lat": 34.6633,
                    "lng": 135.5010,
                    "start_time": "2025-04-10T18:00:00+09:00",
                    "end_time": "2025-04-10T22:00:00+09:00",
                    "allday": False,
                    "timezone": "Asia/Tokyo",
                    "language": "ja",
                    "price_from": 0,
                    "currency": "JPY",
                    "source_type": "csv",
                    "is_active": True
                }
            ]
        }
    }
