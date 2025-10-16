"""
Grid Trading Strategy
"""
import logging
from typing import List, Dict
import pandas as pd
import numpy as np

from bot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class GridTradingStrategy(BaseStrategy):
    """
    Grid trading strategy:
    - Places buy orders below current price
    - Places sell orders above current price
    - Profits from oscillations in range-bound markets
    """
    
    def __init__(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "5m",
        grid_levels: int = 10,
        grid_spacing: float = 0.5,  # Percentage
        take_profit_per_grid: float = 1.0  # Percentage per grid level
    ):
        super().__init__(name="GridTrading", symbol=symbol, interval=interval)
        self.grid_levels = grid_levels
        self.grid_spacing = grid_spacing
        self.take_profit_per_grid = take_profit_per_grid
        self.grids: List[Dict] = []
        
    async def analyze(self) -> List[Dict]:
        """Analyze market and generate grid signals"""
        try:
            data = await self.get_market_data()
            if len(data) < 50:
                logger.warning("Not enough data for grid analysis")
                return []
                
            df = pd.DataFrame(data)
            current_price = df.iloc[-1]['close']
            
            # Initialize grids if not already done
            if not self.grids:
                self._initialize_grids(current_price)
                
            # Check for grid execution opportunities
            signals = await self._check_grid_triggers(current_price)
            
            return signals
            
        except Exception as e:
            logger.error(f"Error in grid trading analysis: {e}", exc_info=True)
            return []
            
    async def should_enter(self, data: Dict) -> bool:
        """Grid always looks for entry opportunities"""
        return True
        
    async def should_exit(self, position: Dict) -> bool:
        """Grid manages exits via take profit levels"""
        return False  # Managed by grid logic
        
    def _initialize_grids(self, base_price: float):
        """Initialize grid levels"""
        self.grids = []
        
        # Create buy grids below current price
        for i in range(1, self.grid_levels + 1):
            buy_price = base_price * (1 - (self.grid_spacing / 100) * i)
            sell_price = buy_price * (1 + self.take_profit_per_grid / 100)
            
            self.grids.append({
                'level': -i,
                'buy_price': buy_price,
                'sell_price': sell_price,
                'active': False,
                'quantity': 0.0
            })
            
        # Create sell grids above current price
        for i in range(1, self.grid_levels + 1):
            sell_price = base_price * (1 + (self.grid_spacing / 100) * i)
            buy_price = sell_price * (1 - self.take_profit_per_grid / 100)
            
            self.grids.append({
                'level': i,
                'buy_price': buy_price,
                'sell_price': sell_price,
                'active': False,
                'quantity': 0.0
            })
            
        logger.info(f"Initialized {len(self.grids)} grid levels around {base_price}")
        
    async def _check_grid_triggers(self, current_price: float) -> List[Dict]:
        """Check if current price triggers any grid levels"""
        signals = []
        
        for grid in self.grids:
            # Check buy trigger
            if not grid['active'] and current_price <= grid['buy_price']:
                signal = self._create_buy_signal(grid, current_price)
                signals.append(signal)
                grid['active'] = True
                
            # Check sell trigger (if grid is active)
            elif grid['active'] and current_price >= grid['sell_price']:
                signal = self._create_sell_signal(grid, current_price)
                signals.append(signal)
                grid['active'] = False
                
        return signals
        
    def _create_buy_signal(self, grid: Dict, current_price: float) -> Dict:
        """Create buy signal for grid level"""
        entry_price = grid['buy_price']
        take_profit = grid['sell_price']
        
        # Stop loss below buy price
        stop_loss = entry_price * (1 - self.grid_spacing / 100)
        
        # Position size based on grid level
        base_size = 0.001
        position_size = base_size
        
        signal = {
            'symbol': self.symbol,
            'side': 'BUY',
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_size,
            'reason': f"Grid level {grid['level']} triggered at {current_price:.2f}"
        }
        
        grid['quantity'] = position_size
        logger.info(f"Grid BUY signal: Level {grid['level']} @ {entry_price:.2f}")
        
        return signal
        
    def _create_sell_signal(self, grid: Dict, current_price: float) -> Dict:
        """Create sell signal to close grid position"""
        signal = {
            'symbol': self.symbol,
            'side': 'SELL',
            'entry_price': grid['sell_price'],
            'stop_loss': grid['sell_price'] * 1.02,  # Minimal stop
            'take_profit': grid['sell_price'],
            'position_size': grid['quantity'],
            'reason': f"Grid level {grid['level']} take profit at {current_price:.2f}"
        }
        
        logger.info(f"Grid SELL signal: Level {grid['level']} @ {grid['sell_price']:.2f}")
        
        return signal
