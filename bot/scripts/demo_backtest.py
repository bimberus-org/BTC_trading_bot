"""
Demo backtest with mock data - no API keys needed!
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.logger import setup_logging
from bot.backtesting.engine import BacktestEngine
from bot.strategies.trend_following import TrendFollowingStrategy
from bot.strategies.mean_reversion import MeanReversionStrategy
import logging

logger = logging.getLogger(__name__)


def generate_mock_data(days=30, interval_minutes=5):
    """Generate realistic mock OHLCV data"""
    logger.info(f"Generating {days} days of mock data...")
    
    # Calculate number of candles
    candles_per_day = (24 * 60) // interval_minutes
    total_candles = days * candles_per_day
    
    # Start price
    base_price = 67000.0
    
    # Generate timestamps
    start_date = datetime.now() - timedelta(days=days)
    timestamps = [start_date + timedelta(minutes=i*interval_minutes) for i in range(total_candles)]
    
    # Generate price data with trend and volatility
    data = []
    price = base_price
    
    for i, ts in enumerate(timestamps):
        # Add trend (slight upward bias)
        trend = np.sin(i / 100) * 500
        
        # Add random walk
        price_change = np.random.randn() * 100
        price = price + price_change + (trend * 0.1)
        
        # Keep price in reasonable range
        price = max(50000, min(85000, price))
        
        # Generate OHLC from close
        volatility = 0.002
        high = price * (1 + abs(np.random.randn()) * volatility)
        low = price * (1 - abs(np.random.randn()) * volatility)
        open_price = price + np.random.randn() * 50
        
        # Volume
        volume = abs(np.random.randn() * 50) + 100
        
        data.append({
            'timestamp': ts,
            'open': open_price,
            'high': max(open_price, high, price),
            'low': min(open_price, low, price),
            'close': price,
            'volume': volume
        })
    
    df = pd.DataFrame(data)
    logger.info(f"Generated {len(df)} candles from {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    return df


async def run_demo():
    """Run demo backtest with mock data"""
    setup_logging()
    
    print("=" * 80)
    print("DEMO BACKTEST - NO API KEYS NEEDED")
    print("Using mock data to demonstrate backtesting capabilities")
    print("=" * 80)
    
    # Generate mock data
    print("\n📊 Generating mock market data...")
    data = generate_mock_data(days=30, interval_minutes=5)
    
    print(f"Generated {len(data)} candles")
    print(f"Price range: ${data['close'].min():,.2f} - ${data['close'].max():,.2f}")
    print(f"Period: {data['timestamp'].min()} to {data['timestamp'].max()}")
    
    # Test both strategies
    strategies = [
        TrendFollowingStrategy(symbol="BTCUSDT", interval="5m"),
        MeanReversionStrategy(symbol="BTCUSDT", interval="5m")
    ]
    
    results = []
    
    for strategy in strategies:
        print(f"\n{'=' * 80}")
        print(f"Testing Strategy: {strategy.name}")
        print(f"{'=' * 80}")
        
        # Initialize backtest engine
        engine = BacktestEngine(
            initial_capital=10000.0,
            commission_rate=0.0004,
            slippage=0.0001
        )
        
        # Run backtest
        result = await engine.run(strategy, data, "BTCUSDT")
        results.append((strategy.name, result))
        
        # Display results
        print(f"\n📈 Results for {strategy.name}:")
        print(f"{'─' * 80}")
        print(f"Total Trades: {result.total_trades}")
        print(f"Win Rate: {result.win_rate:.2f}%")
        print(f"Total P&L: ${result.total_pnl:,.2f} ({result.total_pnl_percentage:+.2f}%)")
        print(f"Sharpe Ratio: {result.sharpe_ratio:.2f}")
        print(f"Max Drawdown: {result.max_drawdown_percentage:.2f}%")
        print(f"Profit Factor: {result.profit_factor:.2f}")
        
        if result.trades:
            print(f"\nSample Trades (last 3):")
            for trade in result.trades[-3:]:
                profit_symbol = "✅" if trade.pnl > 0 else "❌"
                print(f"  {profit_symbol} {trade.side} @ ${trade.entry_price:,.2f} → "
                      f"${trade.exit_price:,.2f} = ${trade.pnl:+,.2f} "
                      f"({trade.pnl_percentage:+.2f}%)")
    
    # Comparison
    print(f"\n{'=' * 80}")
    print("STRATEGY COMPARISON")
    print(f"{'=' * 80}")
    
    print(f"\n{'Strategy':<20} {'Trades':<10} {'Win Rate':<12} {'P&L %':<12} {'Sharpe':<10}")
    print("─" * 80)
    
    for name, result in results:
        print(f"{name:<20} {result.total_trades:<10} "
              f"{result.win_rate:>8.1f}%   "
              f"{result.total_pnl_percentage:>+8.1f}%   "
              f"{result.sharpe_ratio:>6.2f}")
    
    # Determine winner
    if len(results) > 1:
        winner = max(results, key=lambda x: x[1].total_pnl_percentage)
        print(f"\n🏆 Best Performer: {winner[0]} with {winner[1].total_pnl_percentage:+.2f}% return")
    
    print(f"\n{'=' * 80}")
    print("DEMO COMPLETE")
    print(f"{'=' * 80}")
    print("\nTo run with real data:")
    print("  1. Get Binance testnet API keys")
    print("  2. Configure .env file")
    print("  3. Run: python -m bot.scripts.run_backtest --strategy trendfollowing")
    print("")


def main():
    try:
        asyncio.run(run_demo())
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
