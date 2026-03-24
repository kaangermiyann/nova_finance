"""Data loading and saving utilities for stock market data."""
from pathlib import Path
from typing import Dict, List, Optional, Union
import pandas as pd
from loguru import logger


class DataLoadError(Exception):
    """Custom exception for data loading errors."""
    pass


class DataSaveError(Exception):
    """Custom exception for data saving errors."""
    pass


class DataLoader:
    """Utilities for loading and saving stock market data."""

    SUPPORTED_FORMATS = ['.csv', '.parquet', '.json']

    @staticmethod
    def load_stock_data(
        filepath: Union[str, Path],
        parse_dates: bool = True,
        index_col: Optional[Union[int, str]] = None,
        validate: bool = True,
        **kwargs
    ) -> pd.DataFrame:
        """Load stock data from a file.

        Args:
            filepath: Path to the data file
            parse_dates: Whether to parse date columns
            index_col: Column to use as index (None, int, or column name)
            validate: Whether to validate loaded data
            **kwargs: Additional arguments passed to pandas read function

        Returns:
            DataFrame containing stock data

        Raises:
            DataLoadError: If file doesn't exist, is empty, or has invalid format
            ValueError: If loaded data is invalid and validate=True

        Supported formats: .csv, .parquet, .json
        """
        filepath = Path(filepath)

        # Check file exists
        if not filepath.exists():
            raise DataLoadError(f"File not found: {filepath}")

        # Check file is not empty
        if filepath.stat().st_size == 0:
            raise DataLoadError(f"File is empty: {filepath}")

        # Check supported format
        file_ext = filepath.suffix.lower()
        if file_ext not in DataLoader.SUPPORTED_FORMATS:
            raise DataLoadError(
                f"Unsupported file format: {file_ext}. "
                f"Supported formats: {DataLoader.SUPPORTED_FORMATS}"
            )

        try:
            logger.info(f"Loading data from {filepath}")

            # Load based on file format
            if file_ext == '.csv':
                df = pd.read_csv(
                    filepath,
                    parse_dates=parse_dates,
                    index_col=index_col,
                    **kwargs
                )
            elif file_ext == '.parquet':
                df = pd.read_parquet(filepath, **kwargs)
            elif file_ext == '.json':
                df = pd.read_json(filepath, **kwargs)

            # Validate loaded data
            if df.empty:
                raise DataLoadError(f"Loaded DataFrame is empty: {filepath}")

            if validate:
                DataLoader._validate_stock_data(df)

            logger.info(
                f"Successfully loaded {len(df)} rows, {len(df.columns)} columns from {filepath}"
            )
            return df

        except pd.errors.EmptyDataError:
            raise DataLoadError(f"No data in file: {filepath}")
        except pd.errors.ParserError as e:
            raise DataLoadError(f"Failed to parse file {filepath}: {str(e)}")
        except Exception as e:
            if isinstance(e, DataLoadError):
                raise
            raise DataLoadError(f"Error loading data from {filepath}: {str(e)}")

    @staticmethod
    def load_multiple_stocks(
        directory: Union[str, Path],
        pattern: str = "*.csv",
        combine: bool = False,
        parse_dates: bool = True,
        validate: bool = True,
        **kwargs
    ) -> Union[Dict[str, pd.DataFrame], pd.DataFrame]:
        """Load multiple stock data files from a directory.

        Args:
            directory: Path to directory containing data files
            pattern: Glob pattern for matching files (default: "*.csv")
            combine: If True, combine all DataFrames into one. If False, return dict.
            parse_dates: Whether to parse date columns
            validate: Whether to validate loaded data
            **kwargs: Additional arguments passed to load_stock_data

        Returns:
            If combine=False: Dictionary mapping filenames to DataFrames
            If combine=True: Single combined DataFrame

        Raises:
            DataLoadError: If directory doesn't exist or no files found
        """
        directory = Path(directory)

        # Check directory exists
        if not directory.exists():
            raise DataLoadError(f"Directory not found: {directory}")

        if not directory.is_dir():
            raise DataLoadError(f"Path is not a directory: {directory}")

        # Find matching files
        files = list(directory.glob(pattern))
        if not files:
            raise DataLoadError(
                f"No files matching pattern '{pattern}' found in {directory}"
            )

        logger.info(f"Found {len(files)} files matching '{pattern}' in {directory}")

        # Load all files
        data_dict = {}
        failed_files = []

        for filepath in files:
            try:
                df = DataLoader.load_stock_data(
                    filepath,
                    parse_dates=parse_dates,
                    validate=validate,
                    **kwargs
                )
                data_dict[filepath.name] = df
            except DataLoadError as e:
                logger.warning(f"Failed to load {filepath}: {str(e)}")
                failed_files.append(filepath.name)

        if not data_dict:
            raise DataLoadError(
                f"Failed to load any files. Failed files: {failed_files}"
            )

        logger.info(
            f"Successfully loaded {len(data_dict)}/{len(files)} files. "
            f"Failed: {len(failed_files)}"
        )

        # Return combined or dict
        if combine:
            logger.info("Combining all DataFrames")
            combined_df = pd.concat(data_dict.values(), ignore_index=True)
            logger.info(f"Combined DataFrame has {len(combined_df)} rows")
            return combined_df
        else:
            return data_dict

    @staticmethod
    def save_dataframe(
        df: pd.DataFrame,
        filepath: Union[str, Path],
        format: Optional[str] = None,
        create_dirs: bool = True,
        overwrite: bool = True,
        **kwargs
    ) -> Path:
        """Save DataFrame to file.

        Args:
            df: DataFrame to save
            filepath: Path where to save the file
            format: File format ('csv', 'parquet', 'json'). If None, inferred from filepath.
            create_dirs: Create parent directories if they don't exist
            overwrite: Whether to overwrite existing file
            **kwargs: Additional arguments passed to pandas save function
                     For CSV: index=True, compression=None, etc.

        Returns:
            Path object pointing to saved file

        Raises:
            DataSaveError: If save operation fails
            ValueError: If DataFrame is empty or invalid

        Supported formats: csv, parquet, json
        """
        if df is None or df.empty:
            raise ValueError("Cannot save None or empty DataFrame")

        filepath = Path(filepath)

        # Determine format
        if format is None:
            format = filepath.suffix.lower().lstrip('.')

        if not format:
            raise DataSaveError(
                "Could not determine file format. Specify format parameter or use file extension."
            )

        format = format.lower()
        if f'.{format}' not in DataLoader.SUPPORTED_FORMATS:
            raise DataSaveError(
                f"Unsupported format: {format}. "
                f"Supported: {[f.lstrip('.') for f in DataLoader.SUPPORTED_FORMATS]}"
            )

        # Check if file exists
        if filepath.exists() and not overwrite:
            raise DataSaveError(
                f"File already exists and overwrite=False: {filepath}"
            )

        # Create parent directories
        if create_dirs and not filepath.parent.exists():
            logger.info(f"Creating directories: {filepath.parent}")
            filepath.parent.mkdir(parents=True, exist_ok=True)

        try:
            logger.info(f"Saving {len(df)} rows to {filepath}")

            # Save based on format
            if format == 'csv':
                # Default to saving index for CSV
                if 'index' not in kwargs:
                    kwargs['index'] = True
                df.to_csv(filepath, **kwargs)

            elif format == 'parquet':
                df.to_parquet(filepath, **kwargs)

            elif format == 'json':
                df.to_json(filepath, **kwargs)

            logger.info(f"Successfully saved to {filepath}")
            return filepath

        except Exception as e:
            raise DataSaveError(f"Error saving DataFrame to {filepath}: {str(e)}")

    @staticmethod
    def _validate_stock_data(df: pd.DataFrame) -> None:
        """Basic validation of stock data.

        Args:
            df: DataFrame to validate

        Raises:
            ValueError: If data is invalid
        """
        # Check for completely empty DataFrame
        if df.empty:
            raise ValueError("DataFrame is empty")

        # Check for at least some numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) == 0:
            logger.warning("No numeric columns found in DataFrame")

        # Log data info
        logger.debug(
            f"Loaded DataFrame shape: {df.shape}, "
            f"columns: {list(df.columns)[:5]}..."
        )

    @staticmethod
    def get_file_info(filepath: Union[str, Path]) -> Dict:
        """Get information about a data file.

        Args:
            filepath: Path to the file

        Returns:
            Dictionary with file information

        Raises:
            DataLoadError: If file doesn't exist
        """
        filepath = Path(filepath)

        if not filepath.exists():
            raise DataLoadError(f"File not found: {filepath}")

        info = {
            'name': filepath.name,
            'path': str(filepath.absolute()),
            'size_bytes': filepath.stat().st_size,
            'size_mb': filepath.stat().st_size / (1024 * 1024),
            'extension': filepath.suffix,
            'exists': filepath.exists(),
            'is_file': filepath.is_file(),
        }

        # Try to get row/column count without loading entire file
        try:
            if filepath.suffix == '.csv':
                # Quick row count for CSV
                with open(filepath, 'r') as f:
                    row_count = sum(1 for _ in f) - 1  # Subtract header
                info['estimated_rows'] = row_count
        except Exception:
            pass

        return info

    @staticmethod
    def list_data_files(
        directory: Union[str, Path],
        pattern: str = "*.csv",
        detailed: bool = False
    ) -> Union[List[Path], List[Dict]]:
        """List data files in a directory.

        Args:
            directory: Path to directory
            pattern: Glob pattern for matching files
            detailed: If True, return detailed info for each file

        Returns:
            List of file paths or list of file info dicts

        Raises:
            DataLoadError: If directory doesn't exist
        """
        directory = Path(directory)

        if not directory.exists():
            raise DataLoadError(f"Directory not found: {directory}")

        files = sorted(directory.glob(pattern))

        if detailed:
            return [DataLoader.get_file_info(f) for f in files]
        else:
            return files
