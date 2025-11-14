"""
Configuration handling for CSV mapping.
CSV マッピングの設定処理。
"""

from typing import Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel, Field
import yaml


class CsvMappingConfig(BaseModel):
    """
    Configuration for mapping CSV columns to GappyEventActivity fields.
    CSV列をGappyEventActivityフィールドにマッピングするための設定。
    """

    column_mapping: Dict[str, str] = Field(
        default_factory=dict,
        description="Maps Gappy field names to CSV column names / Gappyフィールド名とCSV列名のマッピング"
    )
    defaults: Dict[str, Any] = Field(
        default_factory=dict,
        description="Default values for fields if not present in CSV / CSVにない場合のデフォルト値"
    )
    transforms: Dict[str, Dict[str, str]] = Field(
        default_factory=dict,
        description="Field transformation rules / フィールド変換ルール"
    )

    @classmethod
    def from_yaml_file(cls, path: Path) -> "CsvMappingConfig":
        """
        Load mapping configuration from YAML file.
        YAMLファイルからマッピング設定を読み込む。

        Args:
            path: Path to YAML mapping configuration file / YAML設定ファイルのパス

        Returns:
            CsvMappingConfig instance / CsvMappingConfigインスタンス

        Raises:
            FileNotFoundError: If file doesn't exist / ファイルが存在しない場合
            yaml.YAMLError: If YAML is invalid / YAMLが無効な場合
        """
        if not path.exists():
            raise FileNotFoundError(f"Mapping configuration file not found: {path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        if not data:
            raise ValueError(f"Empty mapping configuration: {path}")

        return cls(
            column_mapping=data.get('column_mapping', {}),
            defaults=data.get('defaults', {}),
            transforms=data.get('transforms', {})
        )

    def get_csv_column(self, gappy_field: str) -> Optional[str]:
        """
        Get CSV column name for a given Gappy field.
        Gappyフィールドに対応するCSV列名を取得する。

        Args:
            gappy_field: Name of the Gappy field / Gappyフィールド名

        Returns:
            CSV column name or None if not mapped / CSV列名（マッピングがない場合はNone）
        """
        return self.column_mapping.get(gappy_field)

    def get_default(self, gappy_field: str) -> Any:
        """
        Get default value for a Gappy field.
        Gappyフィールドのデフォルト値を取得する。

        Args:
            gappy_field: Name of the Gappy field / Gappyフィールド名

        Returns:
            Default value or None / デフォルト値（ない場合はNone）
        """
        return self.defaults.get(gappy_field)

    def get_transform(self, gappy_field: str) -> Optional[Dict[str, str]]:
        """
        Get transformation config for a Gappy field.
        Gappyフィールドの変換設定を取得する。

        Args:
            gappy_field: Name of the Gappy field / Gappyフィールド名

        Returns:
            Transform config dict or None / 変換設定辞書（ない場合はNone）
        """
        return self.transforms.get(gappy_field)
