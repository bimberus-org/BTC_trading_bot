"""
Base strategy interface
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class BaseStrategy(ABC):
    """Abstract base class for trading strategies"""
    
    def __init__(self, name: str, symbol: str, interval: str = "1m"):
        self.name = name
        self.symbol = symbol
        self.interval = interval
        self.exchange = None
        self.risk_manager = None
        self.enabled = True
        
    def set_exchange(self, exchange):
        """Set exchange client"""
        self.exchange = exchange
        
    def set_risk_manager(self, risk_manager):
        """Set risk manager"""
        self.risk_manager = risk_manager
        
    @abstractmethod
    async def analyze(self) -> List[Dict]:
        """
        Analyze market and generate trading signals
        
        Returns:
            List of signals: [{
                'symbol': str,
                'side': 'BUY' or 'SELL',
                'entry_price': float,
                'stop_loss': float,
                'take_profit': float,
                'position_size': float,
                'reason': str
            }]
        """
        pass
        
    @abstractmethod
    async def should_enter(self, data: Dict) -> bool:
        """
        Determine if entry conditions are met
        
        Args:
            data: Market data
            
        Returns:
            bool: True if should enter trade
        """
        pass
        
    @abstractmethod
    async def should_exit(self, position: Dict) -> bool:
        """
        Determine if exit conditions are met
        
        Args:
            position: Current position data
            
        Returns:
            bool: True if should exit trade
        """
        pass
        
    async def get_market_data(self) -> List[Dict]:
        """Get market data for analysis"""
        if not self.exchange:
            logger.error("Exchange not set")
            return []
            
        return await self.exchange.get_klines(
            symbol=self.symbol,
            interval=self.interval,
            limit=500  # Get more data for indicators
        )
        
    def calculate_stop_loss(self, entry_price: float, side: str, atr: float = None) -> float:
        """
        Calculate stop loss price
        
        Args:
            entry_price: Entry price
            side: 'BUY' or 'SELL'
            atr: Average True Range (optional)
            
        Returns:
            Stop loss price
        """
        from bot.config import get_settings
        settings = get_settings()
        
        if atr:
            # Use ATR-based stop loss (2x ATR)
            stop_distance = atr * 2
        else:
            # Use percentage-based stop loss
            stop_distance = entry_price * (settings.stop_loss_percentage / 100)
            
        if side == 'BUY':
            return entry_price - stop_distance
        else:
            return entry_price + stop_distance
            
    def calculate_take_profit(self, entry_price: float, side: str, risk: float = None) -> float:
        """
        Calculate take profit price
        
        Args:
            entry_price: Entry price
            side: 'BUY' or 'SELL'
            risk: Risk amount (for risk:reward ratio)
            
        Returns:
            Take profit price
        """
        from bot.config import get_settings
        settings = get_settings()
        
        # Use 2:1 risk-reward ratio
        if risk:
            tp_distance = risk * 2
        else:
            tp_distance = entry_price * (settings.take_profit_percentage / 100)
            
        if side == 'BUY':
            return entry_price + tp_distance
        else:
            return entry_price - tp_distance
