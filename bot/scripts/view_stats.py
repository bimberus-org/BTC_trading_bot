#!/usr/bin/env python3
"""
View trading statistics from database
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.storage.database import DatabaseManager
from bot.utils.logger import setup_logging
import logging

logger = logging.getLogger(__name__)


def main():
    """Display statistics"""
    setup_logging()
    
    print("=" * 80)
    print("TRADING STATISTICS")
    print("=" * 80)
    
    try:
        db = DatabaseManager()
        
        # Overall statistics
        print("\n📊 Overall Statistics (Last 30 days)")
        print("-" * 80)
        stats = db.get_statistics(days=30)
        
        print(f"Total Positions (All Time): {stats['total_positions_all_time']}")
        print(f"Positions in Period: {stats['positions_in_period']}")
        
        if stats['positions_in_period'] > 0:
            print(f"Win Rate: {stats['win_rate']:.1%}")
            print(f"Total P&L: ${stats['total_pnl']:,.2f}")
            print(f"Average P&L per Trade: ${stats['average_pnl_per_trade']:,.2f}")
            print(f"Best Trade: ${stats['best_trade']:,.2f}")
            print(f"Worst Trade: ${stats['worst_trade']:,.2f}")
            print(f"Average Duration: {stats['average_duration_hours']:.1f} hours")
        
        # Recent signals
        print("\n📡 Recent Signals (Last 10)")
        print("-" * 80)
        signals = db.get_signals(limit=10)
        
        if signals:
            for sig in signals:
                status = "✅ EXECUTED" if sig.executed else "⏳ PENDING"
                print(f"{sig.timestamp.strftime('%Y-%m-%d %H:%M')} | "
                      f"{sig.strategy_name:15s} | {sig.signal_type.value:10s} | "
                      f"{sig.symbol:10s} @ ${sig.entry_price:10,.2f} | {status}")
        else:
            print("No signals yet")
        
        # Recent positions
        print("\n💼 Recent Positions (Last 10)")
        print("-" * 80)
        positions = db.get_positions(limit=10)
        
        if positions:
            for pos in positions:
                status_emoji = "🟢" if pos.status.value == "OPEN" else "🔴"
                pnl_str = f"${pos.realized_pnl:+,.2f}" if pos.realized_pnl else "Open"
                print(f"{status_emoji} {pos.entry_timestamp.strftime('%Y-%m-%d %H:%M')} | "
                      f"{pos.strategy_name:15s} | {pos.side:5s} {pos.symbol:10s} | "
                      f"Entry: ${pos.entry_price:10,.2f} | {pnl_str}")
        else:
            print("No positions yet")
        
        # Open positions
        print("\n🎯 Open Positions")
        print("-" * 80)
        open_pos = db.get_open_positions()
        
        if open_pos:
            for pos in open_pos:
                duration = datetime.utcnow() - pos.entry_timestamp
                hours = duration.total_seconds() / 3600
                print(f"  {pos.side:5s} {pos.symbol:10s} | "
                      f"Entry: ${pos.entry_price:10,.2f} | "
                      f"Strategy: {pos.strategy_name:15s} | "
                      f"Open for: {hours:.1f}h")
        else:
            print("No open positions")
        
        # Daily metrics
        print("\n📈 Today's Performance")
        print("-" * 80)
        today_metrics = db.calculate_daily_metrics()
        
        if today_metrics['total_trades'] > 0:
            print(f"Trades: {today_metrics['total_trades']}")
            print(f"Win Rate: {today_metrics['win_rate']:.1%}")
            print(f"Total P&L: ${today_metrics['total_pnl']:+,.2f}")
            print(f"Gross Profit: ${today_metrics['gross_profit']:,.2f}")
            print(f"Gross Loss: ${today_metrics['gross_loss']:,.2f}")
            print(f"Profit Factor: {today_metrics['profit_factor']:.2f}")
        else:
            print("No trades today")
        
        # Backtests
        print("\n🧪 Recent Backtest Results (Last 5)")
        print("-" * 80)
        backtests = db.get_backtest_results(limit=5)
        
        if backtests:
            for bt in backtests:
                print(f"{bt.timestamp.strftime('%Y-%m-%d %H:%M')} | "
                      f"{bt.strategy_name:15s} | {bt.symbol:10s} | "
                      f"Return: {bt.total_return_percentage:+.2f}% | "
                      f"Sharpe: {bt.sharpe_ratio:.2f} | "
                      f"Trades: {bt.total_trades}")
        else:
            print("No backtests yet")
        
        print("\n" + "=" * 80)
        
    except Exception as e:
        logger.error(f"Failed to get statistics: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
