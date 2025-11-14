"""
Exporter for Gappy events - JSON file and optional API import.
Gappyイベントのエクスポート - JSONファイルとオプションのAPIインポート。
"""

import json
from typing import List, Dict, Any
from pathlib import Path
import logging

import httpx

from .models import GappyEventActivity

logger = logging.getLogger("gappy_dmo_import")


def export_events_to_json(events: List[GappyEventActivity], output_path: Path) -> None:
    """
    Write events list as JSON array to output file.
    イベントリストをJSON配列として出力ファイルに書き出す。

    Args:
        events: List of GappyEventActivity instances / GappyEventActivityインスタンスのリスト
        output_path: Path to output JSON file / 出力JSONファイルのパス

    Raises:
        IOError: If file cannot be written / ファイルを書き込めない場合
    """
    logger.info(f"Exporting {len(events)} events to JSON: {output_path}")

    # Ensure output directory exists / 出力ディレクトリが存在することを確認
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Convert events to dictionaries / イベントを辞書に変換
    events_data = [event.model_dump(exclude_none=True) for event in events]

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(
                events_data,
                f,
                ensure_ascii=False,
                indent=2,
                default=str  # Handle any non-serializable types / 非シリアル化可能な型を処理
            )
        logger.info(f"Successfully exported {len(events)} events to {output_path}")
    except IOError as e:
        logger.error(f"Failed to write JSON file: {e}")
        raise


def import_events_via_api(
    events: List[GappyEventActivity],
    partner_id: str,
    api_base_url: str,
    api_key: str,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Send batch of events to Gappy import API.
    イベントのバッチをGappyインポートAPIに送信する。

    Args:
        events: List of GappyEventActivity instances / GappyEventActivityインスタンスのリスト
        partner_id: Partner organization ID / パートナー組織ID
        api_base_url: Base URL for API (e.g., 'https://api.gappy.jp') / APIのベースURL
        api_key: API authentication key / API認証キー
        timeout: Request timeout in seconds / リクエストタイムアウト（秒）

    Returns:
        API response as dictionary / 辞書形式のAPIレスポンス

    Raises:
        RuntimeError: If API request fails / APIリクエストが失敗した場合
    """
    endpoint = f"{api_base_url.rstrip('/')}/v1/import/events"

    # Convert events to dictionaries / イベントを辞書に変換
    events_data = [event.model_dump(exclude_none=True) for event in events]

    # Build request payload / リクエストペイロードを構築
    payload = {
        "partner_id": partner_id,
        "events": events_data
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    logger.info(f"Sending {len(events)} events to API: {endpoint}")

    try:
        response = httpx.post(
            endpoint,
            json=payload,
            headers=headers,
            timeout=timeout
        )

        # Check for successful response / 成功レスポンスを確認
        if response.status_code >= 200 and response.status_code < 300:
            result = response.json()
            logger.info(
                f"API import successful: {result.get('inserted', 0)} inserted, "
                f"{result.get('skipped', 0)} skipped"
            )
            return result
        else:
            error_msg = f"API request failed with status {response.status_code}: {response.text}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)

    except httpx.TimeoutException as e:
        error_msg = f"API request timed out after {timeout}s: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    except httpx.RequestError as e:
        error_msg = f"API request error: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error during API import: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)


def import_events_in_chunks(
    events: List[GappyEventActivity],
    partner_id: str,
    api_base_url: str,
    api_key: str,
    chunk_size: int = 100
) -> Dict[str, Any]:
    """
    Import events to API in chunks to avoid timeout/payload limits.
    タイムアウト/ペイロード制限を回避するため、イベントをチャンクでAPIにインポートする。

    Args:
        events: List of all events to import / インポートするすべてのイベントのリスト
        partner_id: Partner organization ID / パートナー組織ID
        api_base_url: Base URL for API / APIのベースURL
        api_key: API authentication key / API認証キー
        chunk_size: Number of events per API call / API呼び出しあたりのイベント数

    Returns:
        Aggregated results from all chunks / すべてのチャンクの集計結果
    """
    total_events = len(events)
    total_inserted = 0
    total_skipped = 0
    all_errors = []

    logger.info(f"Importing {total_events} events in chunks of {chunk_size}")

    # Split events into chunks / イベントをチャンクに分割
    for i in range(0, total_events, chunk_size):
        chunk = events[i:i + chunk_size]
        chunk_num = (i // chunk_size) + 1
        total_chunks = (total_events + chunk_size - 1) // chunk_size

        logger.info(f"Processing chunk {chunk_num}/{total_chunks} ({len(chunk)} events)")

        try:
            result = import_events_via_api(
                events=chunk,
                partner_id=partner_id,
                api_base_url=api_base_url,
                api_key=api_key
            )

            # Aggregate results / 結果を集計
            total_inserted += result.get('inserted', 0)
            total_skipped += result.get('skipped', 0)

            if 'errors' in result and result['errors']:
                all_errors.extend(result['errors'])

        except RuntimeError as e:
            logger.error(f"Chunk {chunk_num} failed: {e}")
            all_errors.append({
                "chunk": chunk_num,
                "message": str(e),
                "code": "CHUNK_IMPORT_ERROR"
            })
            continue

    # Return aggregated results / 集計結果を返す
    return {
        "total_events": total_events,
        "total_chunks": total_chunks,
        "inserted": total_inserted,
        "skipped": total_skipped,
        "errors": all_errors
    }
