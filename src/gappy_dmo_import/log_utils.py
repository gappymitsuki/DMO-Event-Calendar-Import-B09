"""
Logging utilities for the importer.
インポータのログユーティリティ。
"""

import logging
import sys
from typing import Optional


# ANSI color codes for terminal output
# ターミナル出力用のANSIカラーコード
class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'


def setup_logger(name: str = "gappy_dmo_import", level: int = logging.INFO) -> logging.Logger:
    """
    Set up a logger with colored output.
    カラー出力付きのロガーを設定する。

    Args:
        name: Logger name / ロガー名
        level: Logging level / ログレベル

    Returns:
        Configured logger / 設定済みロガー
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers / 重複ハンドラを避ける
    if logger.handlers:
        return logger

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    # Simple format for CLI output / CLI出力用のシンプルなフォーマット
    formatter = logging.Formatter('%(levelname)s: %(message)s')
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    return logger


def print_summary(
    total: int,
    valid: int,
    skipped: int,
    output_file: Optional[str] = None,
    api_imported: Optional[int] = None
) -> None:
    """
    Print a summary of the import operation.
    インポート操作のサマリーを表示する。

    Args:
        total: Total rows/events processed / 処理した行/イベントの総数
        valid: Number of valid events / 有効なイベント数
        skipped: Number of skipped events / スキップしたイベント数
        output_file: Output JSON file path / 出力JSONファイルのパス
        api_imported: Number of events imported via API / API経由でインポートしたイベント数
    """
    print(f"\n{Colors.BOLD}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}Import Summary / インポートサマリー{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*60}{Colors.RESET}\n")

    print(f"  Total processed / 処理総数:     {Colors.BOLD}{total}{Colors.RESET}")
    print(f"  Valid events / 有効イベント:    {Colors.BOLD}{Colors.GREEN}{valid}{Colors.RESET}")
    print(f"  Skipped / スキップ:             {Colors.BOLD}{Colors.YELLOW}{skipped}{Colors.RESET}")

    if output_file:
        print(f"\n  {Colors.BLUE}→ JSON output: {output_file}{Colors.RESET}")

    if api_imported is not None:
        print(f"  {Colors.GREEN}→ API imported: {api_imported} events{Colors.RESET}")

    print(f"\n{Colors.BOLD}{'='*60}{Colors.RESET}\n")


def print_event_sample(events: list, num: int = 3) -> None:
    """
    Print a sample of events for preview.
    イベントのサンプルをプレビュー表示する。

    Args:
        events: List of GappyEventActivity dicts / GappyEventActivity辞書のリスト
        num: Number of events to show / 表示するイベント数
    """
    import json

    if not events:
        return

    print(f"\n{Colors.BOLD}{Colors.MAGENTA}Sample Events Preview:{Colors.RESET}\n")

    for i, event in enumerate(events[:num], 1):
        print(f"{Colors.BOLD}Event {i}:{Colors.RESET}")
        print(json.dumps(event, indent=2, ensure_ascii=False))
        if i < min(num, len(events)):
            print(f"\n{Colors.CYAN}---{Colors.RESET}\n")

    if len(events) > num:
        print(f"\n{Colors.YELLOW}... and {len(events) - num} more events{Colors.RESET}\n")
