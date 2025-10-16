"""
Risk management system
"""
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta
from decimal import Decimal

from bot.config import get_settings

logger = logging.getLogger(__name__)


class RiskManager:
    """Manages trading risk and position sizing"""
    
    def __init__(self):
        self.settings = get_settings()
        self.daily_loss = Decimal(0)
        self.daily_reset_time = datetime.utcnow().replace(hour=0, minute=0, second=0)
        self.active_positions: Dict[str, Dict] = {}
        
    async def check_risk(self, signal: Dict) -> bool:
        """
        Check if trade meets risk criteria
        
        Args:
            signal: Trading signal with symbol, side, entry, stop_loss, etc.
            
        Returns:
            bool: True if trade passes risk checks
        """
        # Reset daily loss if new day
        self._check_daily_reset()
        
        # Check daily loss limit
        if not self._check_daily_loss_limit():
            logger.warning("Daily loss limit reached, rejecting trade")
            return False
            
        # Check max positions
        if not self._check_max_positions(signal["symbol"]):
            logger.warning("Maximum positions reached, rejecting trade")
            return False
            
        # Check position size
        if not self._check_position_size(signal):
            logger.warning("Position size too large, rejecting trade")
            return False
            
        return True
        
    def calculate_position_size(
        self, 
        balance: float, 
        entry_price: float, 
        stop_loss_price: float,
        risk_percentage: Optional[float] = None
    ) -> float:
        """
        Calculate position size based on risk
        
        Uses fixed fractional position sizing
        Risk per trade = Account Balance * Risk Percentage / Stop Loss Distance
        """
        risk_pct = risk_percentage or self.settings.risk_percentage
        
        # Calculate risk amount
        risk_amount = balance * (risk_pct / 100)
        
        # Calculate stop loss distance
        stop_loss_distance = abs(entry_price - stop_loss_price)
        
        if stop_loss_distance == 0:
            logger.error("Stop loss distance is zero")
            return 0.0
            
        # Calculate position size
        position_size = risk_amount / stop_loss_distance
        
        # Apply max position size limit
        max_size = self.settings.max_position_size
        if position_size > max_size:
            logger.warning(f"Position size {position_size} exceeds max {max_size}, using max")
            position_size = max_size
            
        return position_size
        
    def calculate_kelly_criterion(
        self,
        win_rate: float,
        avg_win: float,
        avg_loss: float
    ) -> float:
        """
        Calculate optimal position size using Kelly Criterion
        
        Kelly % = W - [(1 - W) / R]
        W = win rate
        R = avg win / avg loss
        """
        if avg_loss == 0:
            return 0.0
            
        r = avg_win / abs(avg_loss)
        kelly = win_rate - ((1 - win_rate) / r)
        
        # Use fraction of Kelly (0.25 = quarter Kelly) for safety
        return max(0.0, kelly * 0.25)
        
    def update_daily_loss(self, pnl: float):
        """Update daily loss tracker"""
        self._check_daily_reset()
        self.daily_loss += Decimal(str(pnl))
        logger.info(f"Daily P&L: {self.daily_loss}")
        
    def add_position(self, symbol: str, position_data: Dict):
        """Register an active position"""
        self.active_positions[symbol] = position_data
        
    def remove_position(self, symbol: str):
        """Remove a closed position"""
        if symbol in self.active_positions:
            del self.active_positions[symbol]
            
    def _check_daily_reset(self):
        """Reset daily loss if new day"""
        now = datetime.utcnow()
        if now.date() > self.daily_reset_time.date():
            logger.info("Resetting daily loss counter")
            self.daily_loss = Decimal(0)
            self.daily_reset_time = now.replace(hour=0, minute=0, second=0)
            
    def _check_daily_loss_limit(self) -> bool:
        """Check if daily loss limit is exceeded"""
        max_daily_loss = Decimal(str(self.settings.max_daily_loss))
        return self.daily_loss > -max_daily_loss
        
    def _check_max_positions(self, symbol: str) -> bool:
        """Check if we can open more positions"""
        # For now, limit to 1 position per symbol
        return symbol not in self.active_positions
        
    def _check_position_size(self, signal: Dict) -> bool:
        """Validate position size"""
        position_size = signal.get("position_size", 0)
        return 0 < position_size <= self.settings.max_position_size
