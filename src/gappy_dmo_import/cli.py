"""
CLI interface for DMO event calendar importer.
DMOイベントカレンダーインポータのCLIインターフェース。
"""

import argparse
import sys
import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

from .models import GappyEventActivity
from .config import CsvMappingConfig
from .csv_parser import read_csv_rows
from .ics_parser import parse_ics_file
from .normalizer import map_csv_row_to_event, RowMappingError
from .exporter import export_events_to_json, import_events_in_chunks
from .log_utils import setup_logger, print_summary, print_event_sample

# Load environment variables / 環境変数を読み込む
load_dotenv()

logger = setup_logger()


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    コマンドライン引数を解析する。

    Returns:
        Parsed arguments / 解析済みの引数
    """
    parser = argparse.ArgumentParser(
        description="Gappy DMO Event Calendar Importer - Convert CSV/ICS to Gappy JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # CSV → JSON (dry-run)
  %(prog)s --csv events.csv --mapping mapping.yml --partner-id osaka --output out.json --dry-run

  # ICS → JSON (dry-run)
  %(prog)s --ics events.ics --partner-id osaka --output out.json --dry-run

  # CSV → JSON + API import
  %(prog)s --csv events.csv --mapping mapping.yml --partner-id osaka --import-api

For more information, see README.md
        """
    )

    # Input source (mutually exclusive) / 入力ソース（相互排他）
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--csv',
        type=Path,
        help='Path to CSV event calendar file / CSVイベントカレンダーファイルのパス'
    )
    input_group.add_argument(
        '--ics',
        type=Path,
        help='Path to ICS event calendar file / ICSイベントカレンダーファイルのパス'
    )

    # CSV-specific options / CSV固有のオプション
    parser.add_argument(
        '--mapping',
        type=Path,
        help='Path to CSV mapping YAML config (required for CSV) / CSVマッピングYAML設定のパス（CSV用に必須）'
    )

    # Required parameters / 必須パラメータ
    parser.add_argument(
        '--partner-id',
        required=True,
        help='Partner organization ID / パートナー組織ID'
    )

    # Output options / 出力オプション
    parser.add_argument(
        '--output',
        type=Path,
        default=Path('out/gappy_events.json'),
        help='Output JSON file path (default: out/gappy_events.json) / 出力JSONファイルのパス'
    )

    # API options / APIオプション
    parser.add_argument(
        '--api-base-url',
        default=os.getenv('GAPPY_BASE_URL', 'https://api.gappy.jp'),
        help='Gappy API base URL (default: from GAPPY_BASE_URL env or https://api.gappy.jp)'
    )
    parser.add_argument(
        '--api-key',
        default=os.getenv('GAPPY_API_KEY'),
        help='Gappy API key (default: from GAPPY_API_KEY env) / Gappy APIキー'
    )
    parser.add_argument(
        '--chunk-size',
        type=int,
        default=100,
        help='Number of events per API call (default: 100) / API呼び出しあたりのイベント数'
    )
    parser.add_argument(
        '--import-api',
        action='store_true',
        help='Import events to API in addition to JSON output / JSON出力に加えてAPIにイベントをインポート'
    )

    # Processing options / 処理オプション
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Dry-run: output JSON only, do not call API / ドライラン：JSONのみ出力、APIを呼び出さない'
    )
    parser.add_argument(
        '--max-events',
        type=int,
        help='Maximum number of events to process (for testing) / 処理する最大イベント数（テスト用）'
    )

    # ICS-specific defaults / ICS固有のデフォルト
    parser.add_argument(
        '--default-city',
        help='Default city for ICS events / ICSイベントのデフォルト都市'
    )
    parser.add_argument(
        '--default-prefecture',
        help='Default prefecture for ICS events / ICSイベントのデフォルト都道府県'
    )
    parser.add_argument(
        '--default-country',
        default='Japan',
        help='Default country for ICS events (default: Japan) / ICSイベントのデフォルト国'
    )
    parser.add_argument(
        '--default-language',
        default='en',
        help='Default language for ICS events (default: en) / ICSイベントのデフォルト言語'
    )
    parser.add_argument(
        '--default-timezone',
        default='Asia/Tokyo',
        help='Default timezone for ICS events (default: Asia/Tokyo) / ICSイベントのデフォルトタイムゾーン'
    )

    # Verbose logging / 詳細ログ
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose logging / 詳細ログ'
    )

    return parser.parse_args()


def process_csv(
    csv_path: Path,
    mapping: CsvMappingConfig,
    partner_id: str,
    max_events: Optional[int] = None
) -> tuple[List[GappyEventActivity], int, int]:
    """
    Process CSV file and return list of events.
    CSVファイルを処理してイベントのリストを返す。

    Args:
        csv_path: Path to CSV file / CSVファイルのパス
        mapping: CSV mapping configuration / CSVマッピング設定
        partner_id: Partner organization ID / パートナー組織ID
        max_events: Maximum events to process / 処理する最大イベント数

    Returns:
        Tuple of (events list, total processed, skipped count) / (イベントリスト、処理総数、スキップ数)のタプル
    """
    events: List[GappyEventActivity] = []
    total = 0
    skipped = 0

    logger.info(f"Processing CSV: {csv_path}")

    for row_num, row in enumerate(read_csv_rows(csv_path), start=1):
        total += 1

        # Check max_events limit / max_events制限を確認
        if max_events and total > max_events:
            logger.info(f"Reached max_events limit ({max_events}), stopping")
            break

        try:
            event = map_csv_row_to_event(row, mapping, partner_id, row_num)
            events.append(event)
        except RowMappingError as e:
            logger.warning(f"Skipping row {row_num}: {e}")
            skipped += 1
        except Exception as e:
            logger.error(f"Unexpected error at row {row_num}: {e}")
            skipped += 1

    return events, total, skipped


def process_ics(
    ics_path: Path,
    partner_id: str,
    default_city: Optional[str],
    default_prefecture: Optional[str],
    default_country: str,
    default_language: str,
    default_timezone: str,
    max_events: Optional[int] = None
) -> tuple[List[GappyEventActivity], int, int]:
    """
    Process ICS file and return list of events.
    ICSファイルを処理してイベントのリストを返す。

    Args:
        ics_path: Path to ICS file / ICSファイルのパス
        partner_id: Partner organization ID / パートナー組織ID
        default_city: Default city / デフォルト都市
        default_prefecture: Default prefecture / デフォルト都道府県
        default_country: Default country / デフォルト国
        default_language: Default language / デフォルト言語
        default_timezone: Default timezone / デフォルトタイムゾーン
        max_events: Maximum events to process / 処理する最大イベント数

    Returns:
        Tuple of (events list, total processed, skipped count) / (イベントリスト、処理総数、スキップ数)のタプル
    """
    events: List[GappyEventActivity] = []
    total = 0

    logger.info(f"Processing ICS: {ics_path}")

    for event in parse_ics_file(
        ics_path,
        partner_id=partner_id,
        default_city=default_city,
        default_prefecture=default_prefecture,
        default_country=default_country,
        default_language=default_language,
        default_timezone=default_timezone
    ):
        total += 1
        events.append(event)

        # Check max_events limit / max_events制限を確認
        if max_events and total >= max_events:
            logger.info(f"Reached max_events limit ({max_events}), stopping")
            break

    # For ICS, skipped events are already filtered out by parser
    # ICSの場合、スキップされたイベントはすでにパーサーでフィルタリング済み
    skipped = 0

    return events, total, skipped


def main() -> int:
    """
    Main CLI entrypoint.
    メインCLIエントリポイント。

    Returns:
        Exit code (0 for success, 1 for error) / 終了コード（成功:0、エラー:1）
    """
    args = parse_arguments()

    # Set verbose logging if requested / 詳細ログを設定
    if args.verbose:
        import logging
        logger.setLevel(logging.DEBUG)

    logger.info("Gappy DMO Event Calendar Importer starting...")

    try:
        # Determine input mode and process / 入力モードを判定して処理
        if args.csv:
            # CSV mode / CSVモード
            if not args.mapping:
                logger.error("--mapping is required when using --csv")
                return 1

            # Load mapping configuration / マッピング設定を読み込む
            try:
                mapping = CsvMappingConfig.from_yaml_file(args.mapping)
            except Exception as e:
                logger.error(f"Failed to load mapping config: {e}")
                return 1

            # Process CSV / CSVを処理
            events, total, skipped = process_csv(
                args.csv,
                mapping,
                args.partner_id,
                args.max_events
            )

        elif args.ics:
            # ICS mode / ICSモード
            events, total, skipped = process_ics(
                args.ics,
                args.partner_id,
                args.default_city,
                args.default_prefecture,
                args.default_country,
                args.default_language,
                args.default_timezone,
                args.max_events
            )

        else:
            logger.error("Either --csv or --ics must be specified")
            return 1

        # Check if we have any events / イベントがあるか確認
        if not events:
            logger.warning("No valid events found")
            print_summary(total, 0, skipped)
            return 0

        valid = len(events)
        logger.info(f"Successfully processed {valid} valid events")

        # Export to JSON / JSONにエクスポート
        export_events_to_json(events, args.output)

        # Optional: Print sample events in dry-run mode / オプション: ドライランモードでサンプルイベントを表示
        if args.dry_run:
            events_dict = [e.model_dump(exclude_none=True) for e in events]
            print_event_sample(events_dict, num=3)

        # Optional: Import to API / オプション: APIにインポート
        api_imported = None
        if args.import_api and not args.dry_run:
            if not args.api_key:
                logger.error("--api-key or GAPPY_API_KEY environment variable required for API import")
                return 1

            logger.info("Starting API import...")
            try:
                result = import_events_in_chunks(
                    events,
                    args.partner_id,
                    args.api_base_url,
                    args.api_key,
                    args.chunk_size
                )
                api_imported = result.get('inserted', 0)

                if result.get('errors'):
                    logger.warning(f"API import completed with {len(result['errors'])} errors")
                    for error in result['errors'][:5]:  # Show first 5 errors
                        logger.warning(f"  - {error}")

            except Exception as e:
                logger.error(f"API import failed: {e}")
                # Don't fail entirely, we still have JSON output
                # 完全に失敗しない、JSON出力は残っている

        # Print summary / サマリーを表示
        print_summary(total, valid, skipped, str(args.output), api_imported)

        logger.info("Import completed successfully!")
        return 0

    except KeyboardInterrupt:
        logger.warning("\nImport interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=args.verbose)
        return 1


if __name__ == '__main__':
    sys.exit(main())
