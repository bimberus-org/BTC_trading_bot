"""
Trend Following Strategy using EMA crossover and RSI
"""
import logging
from typing import List, Dict
import pandas as pd
import numpy as np
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange

from bot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class TrendFollowingStrategy(BaseStrategy):
    """
    Trend following strategy using:
    - EMA crossover (fast/slow)
    - RSI for confirmation
    - ATR for stop loss
    """
    
    def __init__(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "5m",
        fast_ema: int = 9,
        slow_ema: int = 21,
        rsi_period: int = 14,
        rsi_overbought: float = 70,
        rsi_oversold: float = 30
    ):
        super().__init__(name="TrendFollowing", symbol=symbol, interval=interval)
        self.fast_ema = fast_ema
        self.slow_ema = slow_ema
        self.rsi_period = rsi_period
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        
    async def analyze(self) -> List[Dict]:
        """Analyze market and generate signals"""
        try:
            # Get market data
            data = await self.get_market_data()
            if len(data) < self.slow_ema + 10:
                logger.warning("Not enough data for analysis")
                return []
                
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Calculate indicators
            df = self._calculate_indicators(df)
            
            # Check for signals
            signals = []
            if await self.should_enter(df):
                signal = await self._generate_signal(df)
                if signal:
                    signals.append(signal)
                    
            return signals
            
        except Exception as e:
            logger.error(f"Error in strategy analysis: {e}", exc_info=True)
            return []
            
    async def should_enter(self, df: pd.DataFrame) -> bool:
        """Check if entry conditions are met"""
        if df.empty or len(df) < 2:
            return False
            
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Bullish signal: Fast EMA crosses above Slow EMA + RSI not overbought
        bullish = (
            previous['fast_ema'] <= previous['slow_ema'] and
            current['fast_ema'] > current['slow_ema'] and
            current['rsi'] < self.rsi_overbought and
            current['rsi'] > 40  # Avoid extreme oversold
        )
        
        # Bearish signal: Fast EMA crosses below Slow EMA + RSI not oversold
        bearish = (
            previous['fast_ema'] >= previous['slow_ema'] and
            current['fast_ema'] < current['slow_ema'] and
            current['rsi'] > self.rsi_oversold and
            current['rsi'] < 60  # Avoid extreme overbought
        )
        
        return bullish or bearish
        
    async def should_exit(self, position: Dict) -> bool:
        """Check if exit conditions are met"""
        # Get current market data
        data = await self.get_market_data()
        if not data:
            return False
            
        df = pd.DataFrame(data)
        df = self._calculate_indicators(df)
        current = df.iloc[-1]
        
        # Exit long if fast EMA crosses below slow EMA
        if position['side'] == 'BUY':
            return current['fast_ema'] < current['slow_ema']
            
        # Exit short if fast EMA crosses above slow EMA
        if position['side'] == 'SELL':
            return current['fast_ema'] > current['slow_ema']
            
        return False
        
    async def _generate_signal(self, df: pd.DataFrame) -> Dict:
        """Generate trading signal with entry, stop loss, and take profit"""
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Determine side
        if current['fast_ema'] > current['slow_ema']:
            side = 'BUY'
        else:
            side = 'SELL'
            
        entry_price = current['close']
        atr = current['atr']
        
        # Calculate stop loss using ATR
        stop_loss = self.calculate_stop_loss(entry_price, side, atr)
        
        # Calculate position size based on risk
        if self.risk_manager:
            balance = await self.exchange.get_balance()
            usdt_balance = balance.get('USDT', {}).get('available', 0)
            
            position_size = self.risk_manager.calculate_position_size(
                balance=usdt_balance,
                entry_price=entry_price,
                stop_loss_price=stop_loss
            )
        else:
            position_size = 0.001  # Default minimal size
            
        # Calculate take profit (2:1 risk-reward)
        risk = abs(entry_price - stop_loss)
        take_profit = self.calculate_take_profit(entry_price, side, risk)
        
        signal = {
            'symbol': self.symbol,
            'side': side,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_size,
            'reason': f"EMA crossover - Fast: {current['fast_ema']:.2f}, Slow: {current['slow_ema']:.2f}, RSI: {current['rsi']:.2f}"
        }
        
        logger.info(f"Generated signal: {signal}")
        return signal
        
    def _calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators"""
        # EMA
        fast_ema = EMAIndicator(close=df['close'], window=self.fast_ema)
        slow_ema = EMAIndicator(close=df['close'], window=self.slow_ema)
        df['fast_ema'] = fast_ema.ema_indicator()
        df['slow_ema'] = slow_ema.ema_indicator()
        
        # RSI
        rsi = RSIIndicator(close=df['close'], window=self.rsi_period)
        df['rsi'] = rsi.rsi()
        
        # ATR for stop loss
        atr = AverageTrueRange(
            high=df['high'],
            low=df['low'],
            close=df['close'],
            window=14
        )
        df['atr'] = atr.average_true_range()
        
        return df
