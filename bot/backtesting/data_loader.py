"""
Historical data loader for backtesting
"""
import logging
from typing import Optional
from datetime import datetime, timedelta
import pandas as pd
from pathlib import Path

from bot.exchanges.binance_client import BinanceClient

logger = logging.getLogger(__name__)


class DataLoader:
    """Load and cache historical market data"""
    
    def __init__(self, cache_dir: str = "data/historical"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.exchange: Optional[BinanceClient] = None
        
    async def load_data(
        self,
        symbol: str,
        interval: str,
        start_date: datetime,
        end_date: datetime,
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Load historical data from cache or download from exchange
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            interval: Timeframe (1m, 5m, 15m, 1h, 4h, 1d)
            start_date: Start date
            end_date: End date
            use_cache: Use cached data if available
            
        Returns:
            DataFrame with OHLCV data
        """
        cache_file = self._get_cache_filename(symbol, interval, start_date, end_date)
        
        # Try to load from cache
        if use_cache and cache_file.exists():
            logger.info(f"Loading data from cache: {cache_file}")
            df = pd.read_csv(cache_file)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
            
        # Download from exchange
        logger.info(f"Downloading data for {symbol} {interval} from {start_date} to {end_date}")
        df = await self._download_data(symbol, interval, start_date, end_date)
        
        # Save to cache
        if not df.empty:
            df.to_csv(cache_file, index=False)
            logger.info(f"Data cached to: {cache_file}")
            
        return df
        
    async def _download_data(
        self,
        symbol: str,
        interval: str,
        start_date: datetime,
        end_date: datetime
    ) -> pd.DataFrame:
        """Download historical data from Binance"""
        if self.exchange is None:
            self.exchange = BinanceClient()
            await self.exchange.connect()
            
        all_data = []
        current_date = start_date
        
        # Binance limits to 1500 candles per request
        interval_minutes = self._interval_to_minutes(interval)
        chunk_size = timedelta(minutes=interval_minutes * 1500)
        
        while current_date < end_date:
            chunk_end = min(current_date + chunk_size, end_date)
            
            try:
                # Get klines from Binance
                klines = await self.exchange.client.futures_klines(
                    symbol=symbol,
                    interval=interval,
                    startTime=int(current_date.timestamp() * 1000),
                    endTime=int(chunk_end.timestamp() * 1000),
                    limit=1500
                )
                
                if klines:
                    df_chunk = pd.DataFrame(klines, columns=[
                        'timestamp', 'open', 'high', 'low', 'close', 'volume',
                        'close_time', 'quote_volume', 'trades',
                        'taker_buy_base', 'taker_buy_quote', 'ignore'
                    ])
                    
                    # Convert types
                    for col in ['open', 'high', 'low', 'close', 'volume']:
                        df_chunk[col] = df_chunk[col].astype(float)
                        
                    df_chunk['timestamp'] = pd.to_datetime(df_chunk['timestamp'], unit='ms')
                    
                    all_data.append(df_chunk)
                    logger.debug(f"Downloaded {len(df_chunk)} candles from {current_date} to {chunk_end}")
                    
            except Exception as e:
                logger.error(f"Error downloading data chunk: {e}")
                
            current_date = chunk_end
            
        if not all_data:
            logger.warning("No data downloaded")
            return pd.DataFrame()
            
        # Combine all chunks
        df = pd.concat(all_data, ignore_index=True)
        df = df.drop_duplicates(subset=['timestamp'])
        df = df.sort_values('timestamp')
        
        logger.info(f"Downloaded {len(df)} total candles")
        return df
        
    def _get_cache_filename(
        self,
        symbol: str,
        interval: str,
        start_date: datetime,
        end_date: datetime
    ) -> Path:
        """Generate cache filename"""
        start_str = start_date.strftime("%Y%m%d")
        end_str = end_date.strftime("%Y%m%d")
        filename = f"{symbol}_{interval}_{start_str}_{end_str}.csv"
        return self.cache_dir / filename
        
    def _interval_to_minutes(self, interval: str) -> int:
        """Convert interval string to minutes"""
        mapping = {
            '1m': 1,
            '3m': 3,
            '5m': 5,
            '15m': 15,
            '30m': 30,
            '1h': 60,
            '2h': 120,
            '4h': 240,
            '6h': 360,
            '8h': 480,
            '12h': 720,
            '1d': 1440,
            '3d': 4320,
            '1w': 10080,
        }
        return mapping.get(interval, 5)
