"""
Paper trading (dry run) script for testing strategies without real orders
"""
import asyncio
import argparse
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.logger import setup_logging
from bot.core.bot import TradingBot
from bot.strategies.trend_following import TrendFollowingStrategy
from bot.strategies.mean_reversion import MeanReversionStrategy
from bot.config import get_settings
import logging

logger = logging.getLogger(__name__)


class PaperTradingBot(TradingBot):
    """Paper trading version - logs signals without executing"""
    
    def __init__(self):
        super().__init__()
        self.paper_trades = []
        
    async def execute_signal(self, signal: dict):
        """Override to simulate order execution"""
        logger.info("=" * 80)
        logger.info("📝 PAPER TRADE SIGNAL (NOT EXECUTED)")
        logger.info("=" * 80)
        logger.info(f"Time: {datetime.now()}")
        logger.info(f"Symbol: {signal['symbol']}")
        logger.info(f"Side: {signal['side']}")
        logger.info(f"Entry Price: ${signal['entry_price']:,.2f}")
        logger.info(f"Stop Loss: ${signal['stop_loss']:,.2f}")
        logger.info(f"Take Profit: ${signal['take_profit']:,.2f}")
        logger.info(f"Position Size: {signal['position_size']:.4f}")
        logger.info(f"Reason: {signal['reason']}")
        
        # Calculate potential risk/reward
        risk = abs(signal['entry_price'] - signal['stop_loss'])
        reward = abs(signal['take_profit'] - signal['entry_price'])
        risk_reward = reward / risk if risk > 0 else 0
        
        logger.info(f"\nRisk: ${risk:,.2f}")
        logger.info(f"Reward: ${reward:,.2f}")
        logger.info(f"Risk:Reward Ratio: 1:{risk_reward:.2f}")
        logger.info("=" * 80)
        
        # Store signal
        self.paper_trades.append({
            'timestamp': datetime.now(),
            'signal': signal,
            'risk_reward': risk_reward
        })
        
        # In real bot this would place order
        # order = await self.order_manager.execute_order(signal)
        
        return {
            'success': True,
            'orderId': f"PAPER_{len(self.paper_trades)}",
            'status': 'SIMULATED'
        }


async def run_paper_trading(args):
    """Run paper trading session"""
    setup_logging()
    
    print("=" * 80)
    print("PAPER TRADING SESSION")
    print("(Signals will be generated but NO real orders will be placed)")
    print("=" * 80)
    
    settings = get_settings()
    
    print(f"\n📋 Configuration:")
    print(f"  Testnet: {settings.binance_testnet}")
    print(f"  Strategy: {args.strategy}")
    print(f"  Symbol: {args.symbol}")
    print(f"  Interval: {args.interval}")
    print(f"  Duration: {args.duration} minutes")
    print(f"  Check interval: {args.check_interval} seconds")
    
    # Initialize paper trading bot
    bot = PaperTradingBot()
    await bot.initialize()
    
    # Add strategy
    if args.strategy.lower() == 'trendfollowing':
        strategy = TrendFollowingStrategy(
            symbol=args.symbol,
            interval=args.interval
        )
    elif args.strategy.lower() == 'meanreversion':
        strategy = MeanReversionStrategy(
            symbol=args.symbol,
            interval=args.interval
        )
    else:
        print(f"Unknown strategy: {args.strategy}")
        return
        
    await bot.add_strategy(strategy)
    
    print(f"\n🤖 Starting paper trading...")
    print(f"Press Ctrl+C to stop\n")
    
    # Start monitoring
    start_time = datetime.now()
    iteration = 0
    
    try:
        while True:
            iteration += 1
            current_time = datetime.now()
            elapsed = (current_time - start_time).total_seconds() / 60
            
            # Check if duration exceeded
            if args.duration > 0 and elapsed >= args.duration:
                print(f"\n⏰ Duration of {args.duration} minutes reached")
                break
                
            print(f"\n[{current_time.strftime('%H:%M:%S')}] Check #{iteration} (elapsed: {elapsed:.1f}min)")
            
            # Check for signals
            for strategy in bot.strategies:
                signals = await strategy.analyze()
                
                if signals:
                    print(f"✨ Signal detected from {strategy.name}!")
                    for signal in signals:
                        await bot.execute_signal(signal)
                else:
                    print(f"No signals from {strategy.name}")
                    
            # Wait before next check
            await asyncio.sleep(args.check_interval)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Paper trading stopped by user")
        
    finally:
        # Summary
        print("\n" + "=" * 80)
        print("PAPER TRADING SUMMARY")
        print("=" * 80)
        print(f"Duration: {elapsed:.1f} minutes")
        print(f"Total Signals: {len(bot.paper_trades)}")
        
        if bot.paper_trades:
            print("\nGenerated Signals:")
            for i, trade in enumerate(bot.paper_trades, 1):
                signal = trade['signal']
                print(f"\n  Signal #{i} @ {trade['timestamp'].strftime('%H:%M:%S')}")
                print(f"    {signal['side']} {signal['symbol']} @ ${signal['entry_price']:,.2f}")
                print(f"    Risk:Reward = 1:{trade['risk_reward']:.2f}")
        else:
            print("\nNo signals generated during this session")
            
        print("\n" + "=" * 80)
        
        await bot.stop()


def main():
    parser = argparse.ArgumentParser(description="Paper trading (dry run)")
    
    parser.add_argument(
        '--strategy',
        type=str,
        default='trendfollowing',
        choices=['trendfollowing', 'meanreversion'],
        help='Strategy to test'
    )
    parser.add_argument(
        '--symbol',
        type=str,
        default='BTCUSDT',
        help='Trading symbol (default: BTCUSDT)'
    )
    parser.add_argument(
        '--interval',
        type=str,
        default='5m',
        choices=['1m', '3m', '5m', '15m', '30m', '1h'],
        help='Candle interval (default: 5m)'
    )
    parser.add_argument(
        '--duration',
        type=int,
        default=60,
        help='Duration in minutes (0 = infinite, default: 60)'
    )
    parser.add_argument(
        '--check-interval',
        type=int,
        default=30,
        help='Seconds between strategy checks (default: 30)'
    )
    
    args = parser.parse_args()
    
    try:
        asyncio.run(run_paper_trading(args))
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        logger.error(f"Paper trading failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
