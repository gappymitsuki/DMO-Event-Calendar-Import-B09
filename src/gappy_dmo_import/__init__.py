"""
Gappy DMO Event Calendar Importer

DMOのイベントカレンダー（CSV/ICS）をGappy標準のイベントJSONに変換するインポータ。
Converts DMO event calendars (CSV/ICS) into standardized Gappy event JSON.
"""

__version__ = "0.1.0"
__author__ = "Gappy Team"

from .models import GappyEventActivity

__all__ = ["GappyEventActivity"]
