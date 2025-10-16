"""
Order execution and management
"""
import logging
from typing import Dict, Optional
from decimal import Decimal

logger = logging.getLogger(__name__)


class OrderManager:
    """Manages order execution and lifecycle"""
    
    def __init__(self, exchange, risk_manager):
        self.exchange = exchange
        self.risk_manager = risk_manager
        self.pending_orders: Dict[str, Dict] = {}
        
    async def execute_signal(self, signal: Dict) -> Optional[Dict]:
        """
        Execute a trading signal
        
        Args:
            signal: {
                'symbol': 'BTCUSDT',
                'side': 'BUY' or 'SELL',
                'entry_price': float,
                'stop_loss': float,
                'take_profit': float,
                'position_size': float
            }
            
        Returns:
            Order result or None if failed
        """
        try:
            symbol = signal['symbol']
            side = signal['side']
            quantity = signal['position_size']
            
            logger.info(f"Executing {side} order for {symbol}, quantity: {quantity}")
            
            # Place market order
            order = await self.exchange.place_order(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=quantity
            )
            
            if not order:
                logger.error("Failed to place order")
                return None
                
            # Place stop loss
            stop_side = 'SELL' if side == 'BUY' else 'BUY'
            stop_order = await self.exchange.place_order(
                symbol=symbol,
                side=stop_side,
                order_type='STOP_MARKET',
                quantity=quantity,
                stop_price=signal['stop_loss']
            )
            
            # Place take profit
            tp_order = await self.exchange.place_order(
                symbol=symbol,
                side=stop_side,
                order_type='TAKE_PROFIT_MARKET',
                quantity=quantity,
                stop_price=signal['take_profit']
            )
            
            # Register position
            self.risk_manager.add_position(symbol, {
                'entry_order': order,
                'stop_loss_order': stop_order,
                'take_profit_order': tp_order,
                'entry_price': signal['entry_price'],
                'quantity': quantity,
                'side': side
            })
            
            logger.info(f"Order executed successfully: {order['orderId']}")
            return order
            
        except Exception as e:
            logger.error(f"Error executing signal: {e}", exc_info=True)
            return None
            
    async def check_position_exits(self, position: Dict):
        """Check and manage position exits (trailing stop, etc.)"""
        # TODO: Implement trailing stop loss
        # TODO: Implement partial take profits
        pass
        
    async def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel a pending order"""
        try:
            result = await self.exchange.cancel_order(symbol, order_id)
            logger.info(f"Cancelled order {order_id} for {symbol}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order: {e}", exc_info=True)
            return False
            
    async def close_position(self, symbol: str) -> bool:
        """Close an open position"""
        try:
            position = await self.exchange.get_position(symbol)
            if not position or position['positionAmt'] == 0:
                logger.warning(f"No open position for {symbol}")
                return False
                
            quantity = abs(float(position['positionAmt']))
            side = 'SELL' if float(position['positionAmt']) > 0 else 'BUY'
            
            order = await self.exchange.place_order(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=quantity
            )
            
            self.risk_manager.remove_position(symbol)
            logger.info(f"Closed position for {symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Error closing position: {e}", exc_info=True)
            return False
