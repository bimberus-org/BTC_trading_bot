"""
Mean Reversion Strategy using Bollinger Bands and RSI
"""
import logging
from typing import List, Dict
import pandas as pd
import numpy as np
from ta.volatility import BollingerBands
from ta.momentum import RSIIndicator

from bot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class MeanReversionStrategy(BaseStrategy):
    """
    Mean reversion strategy using:
    - Bollinger Bands for overbought/oversold detection
    - RSI for confirmation
    - Price must touch outer bands
    """
    
    def __init__(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "15m",
        bb_period: int = 20,
        bb_std: float = 2.0,
        rsi_period: int = 14,
        rsi_oversold: float = 30,
        rsi_overbought: float = 70
    ):
        super().__init__(name="MeanReversion", symbol=symbol, interval=interval)
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        
    async def analyze(self) -> List[Dict]:
        """Analyze market and generate signals"""
        try:
            data = await self.get_market_data()
            if len(data) < self.bb_period + 10:
                logger.warning("Not enough data for analysis")
                return []
                
            df = pd.DataFrame(data)
            df = self._calculate_indicators(df)
            
            signals = []
            if await self.should_enter(df):
                signal = await self._generate_signal(df)
                if signal:
                    signals.append(signal)
                    
            return signals
            
        except Exception as e:
            logger.error(f"Error in mean reversion analysis: {e}", exc_info=True)
            return []
            
    async def should_enter(self, df: pd.DataFrame) -> bool:
        """Check if entry conditions are met"""
        if df.empty or len(df) < 2:
            return False
            
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Bullish signal: Price touched lower band + RSI oversold + now moving up
        bullish = (
            previous['close'] <= previous['bb_lower'] and
            current['close'] > previous['bb_lower'] and
            current['rsi'] < self.rsi_oversold and
            current['close'] > previous['close']
        )
        
        # Bearish signal: Price touched upper band + RSI overbought + now moving down
        bearish = (
            previous['close'] >= previous['bb_upper'] and
            current['close'] < previous['bb_upper'] and
            current['rsi'] > self.rsi_overbought and
            current['close'] < previous['close']
        )
        
        return bullish or bearish
        
    async def should_exit(self, position: Dict) -> bool:
        """Check if exit conditions are met"""
        data = await self.get_market_data()
        if not data:
            return False
            
        df = pd.DataFrame(data)
        df = self._calculate_indicators(df)
        current = df.iloc[-1]
        
        # Exit long when price reaches middle band (mean)
        if position['side'] == 'BUY':
            return current['close'] >= current['bb_middle']
            
        # Exit short when price reaches middle band
        if position['side'] == 'SELL':
            return current['close'] <= current['bb_middle']
            
        return False
        
    async def _generate_signal(self, df: pd.DataFrame) -> Dict:
        """Generate trading signal"""
        current = df.iloc[-1]
        
        # Determine side based on band touch
        if current['close'] < current['bb_lower']:
            side = 'BUY'
            target = current['bb_middle']  # Target is mean
        else:
            side = 'SELL'
            target = current['bb_middle']
            
        entry_price = current['close']
        
        # Stop loss beyond the band
        if side == 'BUY':
            stop_loss = current['bb_lower'] - (current['bb_middle'] - current['bb_lower']) * 0.5
        else:
            stop_loss = current['bb_upper'] + (current['bb_upper'] - current['bb_middle']) * 0.5
            
        # Calculate position size
        if self.risk_manager:
            balance = await self.exchange.get_balance()
            usdt_balance = balance.get('USDT', {}).get('available', 0)
            
            position_size = self.risk_manager.calculate_position_size(
                balance=usdt_balance,
                entry_price=entry_price,
                stop_loss_price=stop_loss
            )
        else:
            position_size = 0.001
            
        signal = {
            'symbol': self.symbol,
            'side': side,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': target,
            'position_size': position_size,
            'reason': f"Mean reversion - BB: {current['bb_lower']:.2f}/{current['bb_middle']:.2f}/{current['bb_upper']:.2f}, RSI: {current['rsi']:.2f}"
        }
        
        logger.info(f"Generated mean reversion signal: {signal}")
        return signal
        
    def _calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators"""
        # Bollinger Bands
        bb = BollingerBands(
            close=df['close'],
            window=self.bb_period,
            window_dev=self.bb_std
        )
        df['bb_upper'] = bb.bollinger_hband()
        df['bb_middle'] = bb.bollinger_mavg()
        df['bb_lower'] = bb.bollinger_lband()
        df['bb_width'] = bb.bollinger_wband()
        
        # RSI
        rsi = RSIIndicator(close=df['close'], window=self.rsi_period)
        df['rsi'] = rsi.rsi()
        
        return df
