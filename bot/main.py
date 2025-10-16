"""
Main entry point for the trading bot
"""
import asyncio
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.utils.logger import setup_logging
from bot.core.bot import TradingBot
from bot.strategies.trend_following import TrendFollowingStrategy
from bot.config import get_settings
import logging

logger = logging.getLogger(__name__)


async def main():
    """Main bot execution"""
    # Setup logging
    setup_logging()
    logger.info("Starting BTC Trading Bot...")
    
    # Load settings
    settings = get_settings()
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Testnet: {settings.binance_testnet}")
    
    # Create bot instance
    bot = TradingBot()
    
    # Initialize bot
    await bot.initialize()
    
    # Add strategies
    trend_strategy = TrendFollowingStrategy(
        symbol="BTCUSDT",
        interval="5m"
    )
    await bot.add_strategy(trend_strategy)
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(sig, frame):
        logger.info("Shutdown signal received")
        asyncio.create_task(bot.stop())
        
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start bot
    await bot.start()
    
    # Keep running
    try:
        while bot.is_running:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    finally:
        await bot.stop()
        logger.info("Bot shutdown complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
