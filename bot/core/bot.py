"""
Main trading bot orchestrator
"""
import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime

from bot.config import get_settings
from bot.exchanges.binance_client import BinanceClient
from bot.strategies.base import BaseStrategy
from bot.core.risk_manager import RiskManager
from bot.core.order_manager import OrderManager
from bot.utils.notifications import NotificationManager

logger = logging.getLogger(__name__)


def interval_to_seconds(interval: str) -> int:
    """Convert interval string (e.g., '5m', '1h') to seconds"""
    if interval.endswith('m'):
        return int(interval[:-1]) * 60
    elif interval.endswith('h'):
        return int(interval[:-1]) * 3600
    elif interval.endswith('d'):
        return int(interval[:-1]) * 86400
    elif interval.endswith('s'):
        return int(interval[:-1])
    else:
        # Assume it's already in seconds
        return int(interval)


class TradingBot:
    """Main trading bot coordinator"""
    
    def __init__(self):
        self.settings = get_settings()
        self.exchange: Optional[BinanceClient] = None
        self.strategies: List[BaseStrategy] = []
        self.risk_manager = RiskManager()
        self.order_manager: Optional[OrderManager] = None
        self.notification_manager = NotificationManager()
        self.is_running = False
        self.tasks: List[asyncio.Task] = []
        
    async def initialize(self):
        """Initialize bot components"""
        logger.info("Initializing Trading Bot...")
        
        # Initialize exchange client
        self.exchange = BinanceClient()
        await self.exchange.connect()
        
        # Initialize order manager
        self.order_manager = OrderManager(self.exchange, self.risk_manager)
        
        # Send startup notification
        await self.notification_manager.send_message("🤖 Trading Bot started successfully")
        
        logger.info("Trading Bot initialized successfully")
        
    async def add_strategy(self, strategy: BaseStrategy):
        """Add a trading strategy"""
        strategy.set_exchange(self.exchange)
        strategy.set_risk_manager(self.risk_manager)
        self.strategies.append(strategy)
        logger.info(f"Added strategy: {strategy.name}")
        
    async def start(self):
        """Start the trading bot"""
        if self.is_running:
            logger.warning("Bot is already running")
            return
            
        self.is_running = True
        logger.info("Starting Trading Bot...")
        
        # Start strategy tasks
        for strategy in self.strategies:
            task = asyncio.create_task(self._run_strategy(strategy))
            self.tasks.append(task)
            
        # Start monitoring task
        monitor_task = asyncio.create_task(self._monitor_positions())
        self.tasks.append(monitor_task)
        
        logger.info(f"Bot started with {len(self.strategies)} strategies")
        
    async def stop(self):
        """Stop the trading bot"""
        if not self.is_running:
            logger.warning("Bot is not running")
            return
            
        logger.info("Stopping Trading Bot...")
        self.is_running = False
        
        # Cancel all tasks
        for task in self.tasks:
            task.cancel()
            
        # Wait for tasks to complete
        await asyncio.gather(*self.tasks, return_exceptions=True)
        self.tasks.clear()
        
        # Close connections
        if self.exchange:
            await self.exchange.disconnect()
            
        await self.notification_manager.send_message("🛑 Trading Bot stopped")
        logger.info("Trading Bot stopped")
        
    async def _run_strategy(self, strategy: BaseStrategy):
        """Run a single strategy"""
        logger.info(f"Starting strategy: {strategy.name}")
        
        while self.is_running:
            try:
                # Analyze market
                signals = await strategy.analyze()
                
                # Process signals
                for signal in signals:
                    if await self.risk_manager.check_risk(signal):
                        await self.order_manager.execute_signal(signal)
                        
                # Wait for next cycle
                sleep_seconds = interval_to_seconds(strategy.interval)
                await asyncio.sleep(sleep_seconds)
                
            except asyncio.CancelledError:
                logger.info(f"Strategy {strategy.name} cancelled")
                break
            except Exception as e:
                logger.error(f"Error in strategy {strategy.name}: {e}", exc_info=True)
                await self.notification_manager.send_error(f"Strategy error: {strategy.name}", str(e))
                await asyncio.sleep(60)  # Wait before retry
                
    async def _monitor_positions(self):
        """Monitor open positions"""
        logger.info("Starting position monitor")
        
        while self.is_running:
            try:
                positions = await self.exchange.get_positions()
                
                for position in positions:
                    # Check stop loss and take profit
                    await self.order_manager.check_position_exits(position)
                    
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except asyncio.CancelledError:
                logger.info("Position monitor cancelled")
                break
            except Exception as e:
                logger.error(f"Error monitoring positions: {e}", exc_info=True)
                await asyncio.sleep(30)
                
    async def get_status(self) -> Dict:
        """Get bot status"""
        positions = await self.exchange.get_positions() if self.exchange else []
        balance = await self.exchange.get_balance() if self.exchange else {}
        
        return {
            "is_running": self.is_running,
            "strategies": [s.name for s in self.strategies],
            "active_positions": len(positions),
            "balance": balance,
            "timestamp": datetime.utcnow().isoformat()
        }
