"""Base collector class for data collection."""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import pandas as pd


class BaseCollector(ABC):
    """Abstract base class for data collectors."""

    def __init__(self, data_dir: Optional[Path] = None):
        """Initialize the collector.

        Args:
            data_dir: Directory to save collected data. Defaults to 'data/raw'.
        """
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent.parent / "data" / "raw"
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def download_and_save(self, *args, **kwargs) -> None:
        """Download data and save to disk.

        This method should be implemented by subclasses to define
        how data is downloaded and saved.
        """
        pass

    def _validate_dataframe(self, df: pd.DataFrame, required_columns: list) -> bool:
        """Validate that DataFrame contains required columns.

        Args:
            df: DataFrame to validate
            required_columns: List of required column names

        Returns:
            True if DataFrame is valid, False otherwise
        """
        if df is None or df.empty:
            return False
        return all(col in df.columns for col in required_columns)
