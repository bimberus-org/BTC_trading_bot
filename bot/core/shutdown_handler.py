"""
Graceful shutdown handler for trading bot
"""
import logging
import signal
import sys
import asyncio
from typing import Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)


class ShutdownHandler:
    """Handles graceful shutdown of the trading bot"""
    
    def __init__(self):
        self.shutdown_requested = False
        self.shutdown_complete = False
        self.cleanup_tasks = []
        
        # Register signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)
        
        logger.info("Shutdown handler initialized")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        signal_name = signal.Signals(signum).name
        logger.warning(f"Received signal {signal_name}, initiating graceful shutdown...")
        self.shutdown_requested = True
    
    def register_cleanup(self, cleanup_func: Callable, name: str):
        """
        Register a cleanup function to be called on shutdown
        
        Args:
            cleanup_func: Async function to call on shutdown
            name: Name of the cleanup task
        """
        self.cleanup_tasks.append({
            'func': cleanup_func,
            'name': name
        })
        logger.debug(f"Registered cleanup task: {name}")
    
    async def shutdown(
        self,
        bot=None,
        database_manager=None,
        notification_manager=None,
        metrics_collector=None
    ):
        """
        Execute graceful shutdown
        
        Steps:
        1. Stop accepting new signals
        2. Close all open positions
        3. Save final state to database
        4. Disconnect from exchange
        5. Close database connections
        6. Send final notification
        
        Args:
            bot: TradingBot instance
            database_manager: DatabaseManager instance
            notification_manager: NotificationManager instance
            metrics_collector: MetricsCollector instance
        """
        if self.shutdown_complete:
            logger.warning("Shutdown already completed")
            return
        
        logger.info("=" * 80)
        logger.info("GRACEFUL SHUTDOWN INITIATED")
        logger.info("=" * 80)
        
        start_time = datetime.utcnow()
        errors = []
        
        try:
            # 1. Stop accepting new signals
            if bot:
                logger.info("Step 1/6: Stopping bot from accepting new signals...")
                try:
                    bot.running = False
                    await asyncio.sleep(1)  # Give time for current operations to finish
                    logger.info("✓ Bot stopped accepting new signals")
                except Exception as e:
                    error = f"Failed to stop bot: {e}"
                    logger.error(error)
                    errors.append(error)
            
            # 2. Close all open positions
            if bot and hasattr(bot, 'exchange_client') and hasattr(bot, 'order_manager'):
                logger.info("Step 2/6: Closing all open positions...")
                try:
                    await self._close_all_positions(bot, database_manager)
                    logger.info("✓ All positions closed")
                except Exception as e:
                    error = f"Failed to close positions: {e}"
                    logger.error(error)
                    errors.append(error)
            
            # 3. Save final state to database
            if database_manager and bot:
                logger.info("Step 3/6: Saving final state to database...")
                try:
                    await self._save_final_state(bot, database_manager)
                    logger.info("✓ Final state saved")
                except Exception as e:
                    error = f"Failed to save state: {e}"
                    logger.error(error)
                    errors.append(error)
            
            # 4. Execute custom cleanup tasks
            if self.cleanup_tasks:
                logger.info(f"Step 4/6: Executing {len(self.cleanup_tasks)} cleanup tasks...")
                for task in self.cleanup_tasks:
                    try:
                        logger.info(f"  - Executing: {task['name']}")
                        if asyncio.iscoroutinefunction(task['func']):
                            await task['func']()
                        else:
                            task['func']()
                        logger.info(f"  ✓ Completed: {task['name']}")
                    except Exception as e:
                        error = f"Cleanup task '{task['name']}' failed: {e}"
                        logger.error(error)
                        errors.append(error)
            
            # 5. Disconnect from exchange
            if bot and hasattr(bot, 'exchange_client'):
                logger.info("Step 5/6: Disconnecting from exchange...")
                try:
                    if hasattr(bot.exchange_client, 'close'):
                        await bot.exchange_client.close()
                    logger.info("✓ Disconnected from exchange")
                except Exception as e:
                    error = f"Failed to disconnect from exchange: {e}"
                    logger.error(error)
                    errors.append(error)
            
            # 6. Send final notification
            if notification_manager:
                logger.info("Step 6/6: Sending shutdown notification...")
                try:
                    duration = (datetime.utcnow() - start_time).total_seconds()
                    message = self._create_shutdown_message(duration, errors)
                    await notification_manager.send_message(message)
                    logger.info("✓ Shutdown notification sent")
                except Exception as e:
                    logger.error(f"Failed to send notification: {e}")
            
            # Mark as complete
            self.shutdown_complete = True
            
            duration = (datetime.utcnow() - start_time).total_seconds()
            logger.info("=" * 80)
            if errors:
                logger.warning(f"SHUTDOWN COMPLETED WITH {len(errors)} ERRORS in {duration:.2f}s")
                for error in errors:
                    logger.warning(f"  - {error}")
            else:
                logger.info(f"GRACEFUL SHUTDOWN COMPLETED SUCCESSFULLY in {duration:.2f}s")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.critical(f"Critical error during shutdown: {e}", exc_info=True)
            raise
    
    async def _close_all_positions(self, bot, database_manager):
        """Close all open positions"""
        if not database_manager:
            return
        
        try:
            open_positions = database_manager.get_open_positions()
            
            if not open_positions:
                logger.info("  No open positions to close")
                return
            
            logger.info(f"  Found {len(open_positions)} open positions")
            
            for position in open_positions:
                try:
                    logger.info(f"  Closing position: {position.position_id} "
                              f"({position.side} {position.symbol})")
                    
                    # Get current price
                    ticker = await bot.exchange_client.get_ticker(position.symbol)
                    current_price = float(ticker['lastPrice'])
                    
                    # Create market order to close
                    side = 'SELL' if position.side == 'LONG' else 'BUY'
                    
                    # Place order
                    order = await bot.order_manager.place_order(
                        symbol=position.symbol,
                        side=side,
                        order_type='MARKET',
                        quantity=position.quantity
                    )
                    
                    if order:
                        # Calculate P&L
                        if position.side == 'LONG':
                            pnl = (current_price - position.entry_price) * position.quantity
                        else:
                            pnl = (position.entry_price - current_price) * position.quantity
                        
                        # Update position in database
                        database_manager.close_position(
                            position_id=position.position_id,
                            exit_trade_id=order.get('orderId'),
                            exit_price=current_price,
                            realized_pnl=pnl
                        )
                        
                        logger.info(f"  ✓ Position closed with P&L: ${pnl:+.2f}")
                    
                except Exception as e:
                    logger.error(f"  Failed to close position {position.position_id}: {e}")
                    # Mark as error but continue with other positions
                    
        except Exception as e:
            logger.error(f"Error getting open positions: {e}")
            raise
    
    async def _save_final_state(self, bot, database_manager):
        """Save final bot state to database"""
        try:
            # Get current balances
            balances = {}
            if hasattr(bot, 'exchange_client'):
                try:
                    account = await bot.exchange_client.get_account()
                    for balance in account.get('balances', []):
                        asset = balance['asset']
                        free = float(balance['free'])
                        locked = float(balance['locked'])
                        if free > 0 or locked > 0:
                            balances[asset] = {
                                'free': free,
                                'locked': locked,
                                'total': free + locked
                            }
                except Exception as e:
                    logger.warning(f"Could not fetch balances: {e}")
            
            # Calculate metrics
            stats = database_manager.get_statistics(days=1)  # Today's stats
            
            # Save state
            state_data = {
                'timestamp': datetime.utcnow(),
                'is_running': False,
                'environment': bot.settings.environment if hasattr(bot, 'settings') else 'unknown',
                'balances': balances,
                'daily_pnl': stats.get('total_pnl', 0.0),
                'open_positions_count': 0,  # All closed during shutdown
                'total_trades_today': stats.get('positions_in_period', 0),
                'win_rate': stats.get('win_rate', 0.0),
                'notes': 'Graceful shutdown'
            }
            
            database_manager.save_bot_state(state_data)
            logger.info("  Final state saved to database")
            
        except Exception as e:
            logger.error(f"Error saving final state: {e}")
            raise
    
    def _create_shutdown_message(self, duration: float, errors: list) -> str:
        """Create shutdown notification message"""
        lines = [
            "🛑 *Bot Shutdown Complete*",
            "",
            f"Duration: {duration:.2f}s",
            f"Status: {'⚠️ With Errors' if errors else '✅ Clean'}",
        ]
        
        if errors:
            lines.append("")
            lines.append("*Errors:*")
            for error in errors[:5]:  # Limit to 5 errors
                lines.append(f"• {error}")
        
        lines.append("")
        lines.append(f"Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        return "\n".join(lines)
    
    def should_shutdown(self) -> bool:
        """Check if shutdown has been requested"""
        return self.shutdown_requested


# Global instance
_shutdown_handler: Optional[ShutdownHandler] = None


def get_shutdown_handler() -> ShutdownHandler:
    """Get or create global shutdown handler"""
    global _shutdown_handler
    if _shutdown_handler is None:
        _shutdown_handler = ShutdownHandler()
    return _shutdown_handler


async def wait_for_shutdown():
    """Wait for shutdown signal"""
    handler = get_shutdown_handler()
    while not handler.should_shutdown():
        await asyncio.sleep(1)
