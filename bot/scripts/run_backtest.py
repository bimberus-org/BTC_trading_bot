"""
Backtest runner script
"""
import asyncio
import argparse
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.logger import setup_logging
from bot.backtesting.engine import BacktestEngine
from bot.backtesting.data_loader import DataLoader
from bot.strategies.trend_following import TrendFollowingStrategy
from bot.strategies.mean_reversion import MeanReversionStrategy
from bot.strategies.grid_trading import GridTradingStrategy
import logging

logger = logging.getLogger(__name__)


async def run_backtest(args):
    """Run backtest with specified parameters"""
    setup_logging()
    
    logger.info("=" * 80)
    logger.info("BACKTESTING ENGINE")
    logger.info("=" * 80)
    
    # Parse dates
    start_date = datetime.strptime(args.start_date, "%Y-%m-%d")
    end_date = datetime.strptime(args.end_date, "%Y-%m-%d")
    
    # Initialize data loader
    data_loader = DataLoader()
    
    logger.info(f"Loading data for {args.symbol} {args.interval}")
    logger.info(f"Period: {start_date} to {end_date}")
    
    # Load historical data
    data = await data_loader.load_data(
        symbol=args.symbol,
        interval=args.interval,
        start_date=start_date,
        end_date=end_date,
        use_cache=not args.no_cache
    )
    
    if data.empty:
        logger.error("No data loaded. Exiting.")
        return
        
    logger.info(f"Loaded {len(data)} candles")
    
    # Initialize strategy
    if args.strategy.lower() == "trendfollowing":
        strategy = TrendFollowingStrategy(
            symbol=args.symbol,
            interval=args.interval
        )
    elif args.strategy.lower() == "meanreversion":
        strategy = MeanReversionStrategy(
            symbol=args.symbol,
            interval=args.interval
        )
    elif args.strategy.lower() == "grid":
        strategy = GridTradingStrategy(
            symbol=args.symbol,
            interval=args.interval
        )
    else:
        logger.error(f"Unknown strategy: {args.strategy}")
        return
        
    logger.info(f"Strategy: {strategy.name}")
    
    # Initialize backtest engine
    engine = BacktestEngine(
        initial_capital=args.capital,
        commission_rate=args.commission,
        slippage=args.slippage
    )
    
    logger.info(f"Initial capital: ${args.capital:,.2f}")
    logger.info(f"Commission: {args.commission*100:.2f}%")
    logger.info(f"Slippage: {args.slippage*100:.2f}%")
    logger.info("")
    
    # Run backtest
    logger.info("Running backtest...")
    result = await engine.run(strategy, data, args.symbol)
    
    # Display results
    print("\n" + "=" * 80)
    print("BACKTEST RESULTS")
    print("=" * 80)
    print(f"\nStrategy: {result.strategy_name}")
    print(f"Symbol: {result.symbol}")
    print(f"Period: {result.start_date} to {result.end_date}")
    print(f"\nCAPITAL:")
    print(f"  Initial: ${result.initial_capital:,.2f}")
    print(f"  Final:   ${result.final_capital:,.2f}")
    print(f"  P&L:     ${result.total_pnl:,.2f} ({result.total_pnl_percentage:+.2f}%)")
    
    print(f"\nTRADES:")
    print(f"  Total:   {result.total_trades}")
    print(f"  Winners: {result.winning_trades} ({result.win_rate:.2f}%)")
    print(f"  Losers:  {result.losing_trades}")
    
    print(f"\nP&L STATISTICS:")
    print(f"  Avg Win:      ${result.avg_win:,.2f}")
    print(f"  Avg Loss:     ${result.avg_loss:,.2f}")
    print(f"  Largest Win:  ${result.largest_win:,.2f}")
    print(f"  Largest Loss: ${result.largest_loss:,.2f}")
    print(f"  Profit Factor: {result.profit_factor:.2f}")
    
    print(f"\nRISK METRICS:")
    print(f"  Max Drawdown:    ${result.max_drawdown:,.2f} ({result.max_drawdown_percentage:.2f}%)")
    print(f"  Sharpe Ratio:    {result.sharpe_ratio:.2f}")
    print(f"  Sortino Ratio:   {result.sortino_ratio:.2f}")
    
    print(f"\nOTHER:")
    print(f"  Avg Trade Duration: {result.avg_trade_duration}")
    print(f"  Total Commission:   ${result.total_commission:,.2f}")
    
    # Show last 10 trades
    if args.show_trades and result.trades:
        print(f"\nLAST 10 TRADES:")
        print("-" * 80)
        for trade in result.trades[-10:]:
            status_symbol = "✓" if trade.pnl > 0 else "✗"
            print(f"{status_symbol} {trade.entry_time.strftime('%Y-%m-%d %H:%M')} "
                  f"{trade.side:4s} @ ${trade.entry_price:,.2f} -> ${trade.exit_price:,.2f} "
                  f"P&L: ${trade.pnl:+,.2f} ({trade.pnl_percentage:+.2f}%) "
                  f"[{trade.status}]")
    
    print("\n" + "=" * 80)
    
    # Save results to file if requested
    if args.output:
        import json
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        results_dict = {
            'strategy': result.strategy_name,
            'symbol': result.symbol,
            'start_date': result.start_date.isoformat(),
            'end_date': result.end_date.isoformat(),
            'initial_capital': result.initial_capital,
            'final_capital': result.final_capital,
            'total_pnl': result.total_pnl,
            'total_pnl_percentage': result.total_pnl_percentage,
            'total_trades': result.total_trades,
            'winning_trades': result.winning_trades,
            'losing_trades': result.losing_trades,
            'win_rate': result.win_rate,
            'sharpe_ratio': result.sharpe_ratio,
            'max_drawdown_percentage': result.max_drawdown_percentage,
            'profit_factor': result.profit_factor
        }
        
        with open(output_path, 'w') as f:
            json.dump(results_dict, f, indent=2)
            
        logger.info(f"Results saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Backtest trading strategies")
    
    parser.add_argument(
        '--strategy',
        type=str,
        required=True,
        choices=['trendfollowing', 'meanreversion', 'grid'],
        help='Strategy to backtest'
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
        choices=['1m', '3m', '5m', '15m', '30m', '1h', '4h', '1d'],
        help='Candle interval (default: 5m)'
    )
    parser.add_argument(
        '--start-date',
        type=str,
        default=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
        help='Start date YYYY-MM-DD (default: 30 days ago)'
    )
    parser.add_argument(
        '--end-date',
        type=str,
        default=datetime.now().strftime('%Y-%m-%d'),
        help='End date YYYY-MM-DD (default: today)'
    )
    parser.add_argument(
        '--capital',
        type=float,
        default=10000.0,
        help='Initial capital (default: 10000)'
    )
    parser.add_argument(
        '--commission',
        type=float,
        default=0.0004,
        help='Commission rate (default: 0.0004 = 0.04%%)'
    )
    parser.add_argument(
        '--slippage',
        type=float,
        default=0.0001,
        help='Slippage rate (default: 0.0001 = 0.01%%)'
    )
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Download fresh data instead of using cache'
    )
    parser.add_argument(
        '--show-trades',
        action='store_true',
        help='Show individual trades'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Save results to JSON file'
    )
    
    args = parser.parse_args()
    
    try:
        asyncio.run(run_backtest(args))
    except KeyboardInterrupt:
        logger.info("Backtest interrupted by user")
    except Exception as e:
        logger.error(f"Backtest failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
