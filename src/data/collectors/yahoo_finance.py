"""Yahoo Finance data collector."""
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union
import pandas as pd
import yfinance as yf
from loguru import logger

from .base import BaseCollector


class YahooFinanceCollector(BaseCollector):
    """Collector for Yahoo Finance stock data."""

    REQUIRED_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]

    def __init__(self, data_dir: Optional[Path] = None):
        """Initialize Yahoo Finance collector.

        Args:
            data_dir: Directory to save collected data. Defaults to 'data/raw'.
        """
        super().__init__(data_dir)
        logger.info(f"Initialized YahooFinanceCollector with data_dir: {self.data_dir}")

    def download_stock_data(
        self,
        symbol: str,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
    ) -> Optional[pd.DataFrame]:
        """Download historical stock data for a single symbol.

        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            start_date: Start date for historical data (YYYY-MM-DD or datetime)
            end_date: End date for historical data (YYYY-MM-DD or datetime)

        Returns:
            DataFrame with OHLCV data, or None if download failed

        Raises:
            ValueError: If symbol is invalid or dates are in wrong format
        """
        try:
            logger.info(f"Downloading data for {symbol} from {start_date} to {end_date}")

            # Download data using yfinance
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date)

            if df.empty:
                logger.warning(f"No data found for symbol: {symbol}")
                return None

            # Validate data
            if not self._validate_dataframe(df, self.REQUIRED_COLUMNS):
                logger.error(f"Downloaded data for {symbol} is missing required columns")
                return None

            # Add symbol column
            df["Symbol"] = symbol

            logger.info(
                f"Successfully downloaded {len(df)} rows for {symbol}"
            )
            return df

        except Exception as e:
            logger.error(f"Error downloading data for {symbol}: {str(e)}")
            return None

    def download_multiple_stocks(
        self,
        symbols: List[str],
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
    ) -> Dict[str, pd.DataFrame]:
        """Download historical stock data for multiple symbols.

        Args:
            symbols: List of stock ticker symbols
            start_date: Start date for historical data (YYYY-MM-DD or datetime)
            end_date: End date for historical data (YYYY-MM-DD or datetime)

        Returns:
            Dictionary mapping symbols to their DataFrames
        """
        logger.info(f"Downloading data for {len(symbols)} symbols")

        results = {}
        for symbol in symbols:
            df = self.download_stock_data(symbol, start_date, end_date)
            if df is not None:
                results[symbol] = df

        logger.info(
            f"Successfully downloaded data for {len(results)}/{len(symbols)} symbols"
        )
        return results

    def download_and_save(
        self,
        symbols: Union[str, List[str]],
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
        filename: Optional[str] = None,
    ) -> None:
        """Download stock data and save to CSV file.

        Args:
            symbols: Single symbol or list of symbols
            start_date: Start date for historical data (YYYY-MM-DD or datetime)
            end_date: End date for historical data (YYYY-MM-DD or datetime)
            filename: Optional filename for CSV. If None, auto-generated.

        Raises:
            ValueError: If no data was downloaded
        """
        # Convert single symbol to list
        if isinstance(symbols, str):
            symbols = [symbols]

        # Download data
        data_dict = self.download_multiple_stocks(symbols, start_date, end_date)

        if not data_dict:
            raise ValueError("No data was downloaded for any symbol")

        # Combine all dataframes
        combined_df = pd.concat(data_dict.values(), ignore_index=True)

        # Generate filename if not provided
        if filename is None:
            if len(symbols) == 1:
                filename = f"{symbols[0]}_{start_date}_{end_date}.csv"
            else:
                filename = f"multiple_stocks_{start_date}_{end_date}.csv"

        # Save to CSV
        filepath = self.data_dir / filename
        combined_df.to_csv(filepath, index=True)
        logger.info(f"Saved {len(combined_df)} rows to {filepath}")

    def get_stock_info(self, symbol: str) -> Optional[Dict]:
        """Get company metadata for a stock symbol.

        Args:
            symbol: Stock ticker symbol

        Returns:
            Dictionary with company information, or None if failed

        Example keys: longName, sector, industry, marketCap, etc.
        """
        try:
            logger.info(f"Fetching info for {symbol}")
            ticker = yf.Ticker(symbol)
            info = ticker.info

            if not info or "symbol" not in info:
                logger.warning(f"No info found for symbol: {symbol}")
                return None

            logger.info(f"Successfully fetched info for {symbol}")
            return info

        except Exception as e:
            logger.error(f"Error fetching info for {symbol}: {str(e)}")
            return None
