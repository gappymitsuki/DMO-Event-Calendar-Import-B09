"""
CSV event calendar parser.
CSVイベントカレンダーのパーサー。
"""

import csv
from typing import Iterator, Dict
from pathlib import Path
import logging

logger = logging.getLogger("gappy_dmo_import")


def read_csv_rows(path: Path, encoding: str = "utf-8") -> Iterator[Dict[str, str]]:
    """
    Read CSV file and yield each row as a dictionary.
    CSVファイルを読み込み、各行を辞書として返す。

    Args:
        path: Path to CSV file / CSVファイルのパス
        encoding: File encoding / ファイルエンコーディング

    Yields:
        Dictionary with CSV header names as keys / CSV列名をキーとした辞書

    Raises:
        FileNotFoundError: If CSV file doesn't exist / CSVファイルが存在しない場合
        csv.Error: If CSV is malformed / CSVの形式が不正な場合
    """
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    logger.info(f"Reading CSV file: {path}")

    try:
        with open(path, 'r', encoding=encoding, newline='') as csvfile:
            # Auto-detect dialect / 方言を自動検出
            sample = csvfile.read(1024)
            csvfile.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample)
            except csv.Error:
                # Fallback to excel dialect / Excel方言にフォールバック
                dialect = csv.excel

            reader = csv.DictReader(csvfile, dialect=dialect)

            # Validate headers exist / ヘッダーの存在を検証
            if not reader.fieldnames:
                raise ValueError(f"CSV file has no headers: {path}")

            logger.info(f"CSV columns found: {reader.fieldnames}")

            row_count = 0
            for row in reader:
                row_count += 1
                yield row

            logger.info(f"Finished reading {row_count} rows from CSV")

    except UnicodeDecodeError as e:
        logger.error(f"Encoding error reading CSV. Try different encoding. Error: {e}")
        raise
    except csv.Error as e:
        logger.error(f"CSV parsing error: {e}")
        raise
