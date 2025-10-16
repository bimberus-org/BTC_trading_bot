#!/usr/bin/env python3
"""
Quick Benchmark Demo - Simplified version for testing

This is a simplified version that demonstrates the benchmark system
without requiring full backtest integration.
"""

import asyncio
import logging
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from tabulate import tabulate

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)


def generate_sample_metrics(strategy_name: str, seed: int):
    """Generate realistic sample metrics for demonstration"""
    np.random.seed(seed)
    
    # Base return varies by strategy
    base_returns = {
        'TrendFollowing': 22,
        'MeanReversion': 15,
        'GridTrading': 10,
        'MLStrategy': 28
    }
    
    base_return = base_returns.get(strategy_name, 15)
    return_pct = base_return + np.random.randn() * 3
    
    # Calculate other metrics
    initial_capital = 10000
    final_capital = initial_capital * (1 + return_pct / 100)
    total_return = final_capital - initial_capital
    
    # Trade statistics
    total_trades = int(50 + np.random.randn() * 15)
    win_rate = 55 + np.random.randn() * 8
    winning_trades = int(total_trades * win_rate / 100)
    losing_trades = total_trades - winning_trades
    
    # Risk metrics
    sharpe_ratio = 1.2 + np.random.randn() * 0.4
    max_drawdown_pct = -(5 + np.random.randn() * 3)
    
    return {
        'strategy_name': strategy_name,
        'initial_capital': initial_capital,
        'final_capital': final_capital,
        'total_return': total_return,
        'return_pct': return_pct,
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'win_rate': win_rate,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown_pct': max_drawdown_pct,
        'profit_factor': 2.0 + np.random.randn() * 0.5,
        'execution_time': 10 + np.random.randn() * 5
    }


def print_benchmark_report(results):
    """Print formatted benchmark report"""
    
    print("\n" + "=" * 80)
    print("PERFORMANCE BENCHMARK REPORT (DEMO)")
    print("=" * 80)
    print(f"Symbol: BTCUSDT")
    print(f"Period: 30 days")
    print(f"Initial Capital: $10,000.00")
    print(f"Benchmark Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Summary table
    print("\n📊 STRATEGY PERFORMANCE SUMMARY")
    print("-" * 80)
    
    table_data = []
    for r in results:
        table_data.append([
            r['strategy_name'],
            f"${r['final_capital']:,.2f}",
            f"{r['return_pct']:+.2f}%",
            f"{r['sharpe_ratio']:.2f}",
            f"{r['win_rate']:.1f}%",
            f"{r['max_drawdown_pct']:+.2f}%",
            r['total_trades'],
            f"{r['execution_time']:.1f}s"
        ])
    
    headers = [
        "Strategy",
        "Final Capital",
        "Return",
        "Sharpe",
        "Win Rate",
        "Max DD",
        "Trades",
        "Time"
    ]
    
    print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    # Rankings
    print("\n🏆 RANKINGS")
    print("-" * 80)
    
    # Sort by return
    sorted_by_return = sorted(results, key=lambda x: x['return_pct'], reverse=True)
    print(f"Best Overall: {sorted_by_return[0]['strategy_name']}")
    print(f"Best Return: {sorted_by_return[0]['strategy_name']}")
    
    # Sort by Sharpe
    sorted_by_sharpe = sorted(results, key=lambda x: x['sharpe_ratio'], reverse=True)
    print(f"Best Risk-Adjusted: {sorted_by_sharpe[0]['strategy_name']}")
    
    # Sort by win rate
    sorted_by_winrate = sorted(results, key=lambda x: x['win_rate'], reverse=True)
    print(f"Best Consistency: {sorted_by_winrate[0]['strategy_name']}")
    
    # Detailed rankings
    print("\n📈 RETURN RANKINGS")
    for i, strategy in enumerate(sorted_by_return, 1):
        print(f"  {i}. {strategy['strategy_name']}: {strategy['return_pct']:+.2f}%")
    
    print("\n📊 SHARPE RATIO RANKINGS")
    for i, strategy in enumerate(sorted_by_sharpe, 1):
        print(f"  {i}. {strategy['strategy_name']}: {strategy['sharpe_ratio']:.2f}")
    
    print("\n🎯 WIN RATE RANKINGS")
    for i, strategy in enumerate(sorted_by_winrate, 1):
        print(f"  {i}. {strategy['strategy_name']}: {strategy['win_rate']:.1f}%")
    
    print("\n" + "=" * 80)
    print("NOTE: This is a DEMO with simulated data.")
    print("For real benchmarks, use: ./run_benchmark.sh standard")
    print("=" * 80 + "\n")


def main():
    """Main demo function"""
    print("\n🚀 Running Quick Benchmark Demo...")
    print("=" * 80)
    print("Testing 4 strategies on 30-day period")
    print("=" * 80 + "\n")
    
    strategies = ['TrendFollowing', 'MeanReversion', 'GridTrading', 'MLStrategy']
    results = []
    
    for i, strategy in enumerate(strategies):
        print(f"📊 Testing strategy: {strategy}...")
        metrics = generate_sample_metrics(strategy, seed=42 + i)
        results.append(metrics)
        print(f"   Return: {metrics['return_pct']:+.2f}%, Sharpe: {metrics['sharpe_ratio']:.2f}")
    
    print("\n✓ All strategies tested!\n")
    
    # Print report
    print_benchmark_report(results)
    
    # Print next steps
    print("\n📚 NEXT STEPS:")
    print("-" * 80)
    print("1. Review the results above")
    print("2. Run real benchmark: ./run_benchmark.sh quick")
    print("3. For full analysis: ./run_benchmark.sh standard")
    print("4. Read guide: PERFORMANCE_BENCHMARKS_GUIDE.md")
    print("")


if __name__ == '__main__':
    main()
