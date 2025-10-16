"""
Base exchange interface
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class BaseExchange(ABC):
    """Abstract base class for exchange connectors"""
    
    @abstractmethod
    async def connect(self):
        """Establish connection to exchange"""
        pass
        
    @abstractmethod
    async def disconnect(self):
        """Close connection to exchange"""
        pass
        
    @abstractmethod
    async def get_balance(self) -> Dict:
        """Get account balance"""
        pass
        
    @abstractmethod
    async def get_positions(self) -> List[Dict]:
        """Get open positions"""
        pass
        
    @abstractmethod
    async def get_position(self, symbol: str) -> Optional[Dict]:
        """Get position for specific symbol"""
        pass
        
    @abstractmethod
    async def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Optional[Dict]:
        """Place an order"""
        pass
        
    @abstractmethod
    async def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel an order"""
        pass
        
    @abstractmethod
    async def get_ticker(self, symbol: str) -> Dict:
        """Get current ticker data"""
        pass
        
    @abstractmethod
    async def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 100
    ) -> List[Dict]:
        """Get candlestick data"""
        pass
        
    @abstractmethod
    async def subscribe_klines(self, symbol: str, interval: str, callback):
        """Subscribe to real-time candlestick data"""
        pass
        
    @abstractmethod
    async def subscribe_trades(self, symbol: str, callback):
        """Subscribe to real-time trades"""
        pass
