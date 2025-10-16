"""
Performance Benchmarks for Trading Bot Strategies

This module provides comprehensive performance benchmarking for all trading strategies,
comparing them on the same dataset with consistent parameters.

Features:
- Strategy comparison (head-to-head)
- Performance metrics calculation
- Statistical analysis
- Report generation
- Database persistence
- Visualization support

Usage:
    python -m tests.backtests.performance_benchmarks --period 30d --symbol BTCUSDT
    
    Or programmatically:
    
    from tests.backtests.performance_benchmarks import PerformanceBenchmark
    
    benchmark = PerformanceBenchmark()
    results = benchmark.run_all_strategies(
        symbol='BTCUSDT',
        period_days=30,
        initial_capital=10000
    )
    benchmark.generate_report(results)
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import time
import json

import pandas as pd
import numpy as np
from tabulate import tabulate

from bot.backtesting.enhanced_backtest import EnhancedBacktest, BacktestMetrics
from bot.backtesting.data_loader import DataLoader
from bot.strategies.trend_following import TrendFollowingStrategy
from bot.strategies.mean_reversion import MeanReversionStrategy
from bot.strategies.grid_trading import GridTradingStrategy
from bot.strategies.ml_strategy import MLStrategy
from bot.storage.database import DatabaseManager
from bot.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class StrategyBenchmarkResult:
    """Results for a single strategy benchmark"""
    strategy_name: str
    symbol: str
    period_start: datetime
    period_end: datetime
    initial_capital: float
    
    # Performance metrics
    metrics: BacktestMetrics
    
    # Execution time
    execution_time_seconds: float
    
    # Additional statistics
    trades_per_day: float
    avg_trade_duration_hours: float
    max_concurrent_trades: int
    
    # Comparison metrics (vs buy-and-hold)
    buy_and_hold_return: float
    alpha: float  # Excess return vs buy-and-hold
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = asdict(self)
        result['metrics'] = asdict(self.metrics)
        result['period_start'] = self.period_start.isoformat()
        result['period_end'] = self.period_end.isoformat()
        return result


@dataclass
class ComparisonReport:
    """Comparison report for all strategies"""
    benchmark_date: datetime
    symbol: str
    period_days: int
    initial_capital: float
    
    # Strategy results
    results: List[StrategyBenchmarkResult]
    
    # Rankings
    ranked_by_return: List[Tuple[str, float]]
    ranked_by_sharpe: List[Tuple[str, float]]
    ranked_by_win_rate: List[Tuple[str, float]]
    ranked_by_drawdown: List[Tuple[str, float]]
    
    # Best strategy determination
    best_overall_strategy: str
    best_return_strategy: str
    best_risk_adjusted_strategy: str
    best_consistency_strategy: str
    
    # Summary statistics
    total_execution_time: float
    avg_trades_per_strategy: float


class PerformanceBenchmark:
    """
    Main class for running performance benchmarks across all strategies
    """
    
    def __init__(self, save_to_db: bool = True):
        """
        Initialize benchmark runner
        
        Args:
            save_to_db: Whether to save results to database
        """
        self.settings = get_settings()
        self.save_to_db = save_to_db
        
        if save_to_db:
            self.db_manager = DatabaseManager()
        
        # Available strategies
        self.strategies = {
            'TrendFollowing': TrendFollowingStrategy,
            'MeanReversion': MeanReversionStrategy,
            'GridTrading': GridTradingStrategy,
            'MLStrategy': MLStrategy
        }
        
        logger.info(f"Performance Benchmark initialized with {len(self.strategies)} strategies")
    
    async def run_all_strategies(
        self,
        symbol: str = 'BTCUSDT',
        period_days: int = 30,
        initial_capital: float = 10000,
        strategies_to_test: Optional[List[str]] = None
    ) -> ComparisonReport:
        """
        Run all strategies on the same dataset and compare
        
        Args:
            symbol: Trading symbol
            period_days: Number of days to test
            initial_capital: Starting capital
            strategies_to_test: List of strategy names to test (None = all)
            
        Returns:
            ComparisonReport with all results
        """
        logger.info(f"Starting benchmark for {symbol} over {period_days} days")
        
        # Load data once for all strategies
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)
        
        logger.info("Loading market data...")
        data_loader = DataLoader()
        market_data = await data_loader.load_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            interval='1h'
        )
        
        if market_data.empty:
            raise ValueError(f"No data available for {symbol}")
        
        logger.info(f"Loaded {len(market_data)} data points")
        
        # Calculate buy-and-hold return for comparison
        buy_and_hold_return = self._calculate_buy_hold_return(market_data, initial_capital)
        
        # Test each strategy
        results = []
        strategies_to_run = strategies_to_test or list(self.strategies.keys())
        
        total_start_time = time.time()
        
        for strategy_name in strategies_to_run:
            if strategy_name not in self.strategies:
                logger.warning(f"Strategy {strategy_name} not found, skipping")
                continue
            
            logger.info(f"Testing strategy: {strategy_name}")
            
            result = await self._run_single_strategy(
                strategy_name=strategy_name,
                strategy_class=self.strategies[strategy_name],
                market_data=market_data,
                symbol=symbol,
                initial_capital=initial_capital,
                start_date=start_date,
                end_date=end_date,
                buy_and_hold_return=buy_and_hold_return
            )
            
            results.append(result)
            
            logger.info(
                f"{strategy_name}: Return={result.metrics.total_return_pct:.2f}%, "
                f"Sharpe={result.metrics.sharpe_ratio:.2f}, "
                f"WinRate={result.metrics.win_rate:.2f}%"
            )
        
        total_execution_time = time.time() - total_start_time
        
        # Generate comparison report
        report = self._generate_comparison_report(
            results=results,
            symbol=symbol,
            period_days=period_days,
            initial_capital=initial_capital,
            total_execution_time=total_execution_time
        )
        
        # Save to database if enabled
        if self.save_to_db:
            await self._save_to_database(report)
        
        logger.info(f"Benchmark completed in {total_execution_time:.2f}s")
        logger.info(f"Best overall strategy: {report.best_overall_strategy}")
        
        return report
    
    async def _run_single_strategy(
        self,
        strategy_name: str,
        strategy_class: type,
        market_data: pd.DataFrame,
        symbol: str,
        initial_capital: float,
        start_date: datetime,
        end_date: datetime,
        buy_and_hold_return: float
    ) -> StrategyBenchmarkResult:
        """Run a single strategy and collect metrics"""
        
        start_time = time.time()
        
        # Initialize strategy
        strategy = strategy_class(symbol=symbol)
        
        # Run backtest
        backtest = EnhancedBacktest(
            strategy=strategy,
            initial_capital=initial_capital
        )
        
        metrics = await backtest.run(
            data=market_data,
            start_date=start_date,
            end_date=end_date
        )
        
        execution_time = time.time() - start_time
        
        # Calculate additional statistics
        trades_per_day = metrics.total_trades / ((end_date - start_date).days or 1)
        
        # Calculate average trade duration
        if metrics.total_trades > 0:
            # Estimate based on data points and trades
            avg_trade_duration_hours = (len(market_data) / metrics.total_trades) if metrics.total_trades > 0 else 0
        else:
            avg_trade_duration_hours = 0
        
        # Alpha calculation (excess return vs buy-and-hold)
        alpha = metrics.total_return_pct - buy_and_hold_return
        
        return StrategyBenchmarkResult(
            strategy_name=strategy_name,
            symbol=symbol,
            period_start=start_date,
            period_end=end_date,
            initial_capital=initial_capital,
            metrics=metrics,
            execution_time_seconds=execution_time,
            trades_per_day=trades_per_day,
            avg_trade_duration_hours=avg_trade_duration_hours,
            max_concurrent_trades=1,  # TODO: Calculate from backtest engine
            buy_and_hold_return=buy_and_hold_return,
            alpha=alpha
        )
    
    def _calculate_buy_hold_return(self, data: pd.DataFrame, capital: float) -> float:
        """Calculate simple buy and hold return"""
        if data.empty or 'close' not in data.columns:
            return 0.0
        
        first_price = data['close'].iloc[0]
        last_price = data['close'].iloc[-1]
        
        return_pct = ((last_price - first_price) / first_price) * 100
        return return_pct
    
    def _generate_comparison_report(
        self,
        results: List[StrategyBenchmarkResult],
        symbol: str,
        period_days: int,
        initial_capital: float,
        total_execution_time: float
    ) -> ComparisonReport:
        """Generate comprehensive comparison report"""
        
        # Rank strategies by different metrics
        ranked_by_return = sorted(
            [(r.strategy_name, r.metrics.total_return_pct) for r in results],
            key=lambda x: x[1],
            reverse=True
        )
        
        ranked_by_sharpe = sorted(
            [(r.strategy_name, r.metrics.sharpe_ratio) for r in results],
            key=lambda x: x[1],
            reverse=True
        )
        
        ranked_by_win_rate = sorted(
            [(r.strategy_name, r.metrics.win_rate) for r in results],
            key=lambda x: x[1],
            reverse=True
        )
        
        ranked_by_drawdown = sorted(
            [(r.strategy_name, abs(r.metrics.max_drawdown_pct)) for r in results],
            key=lambda x: x[1]  # Lower is better
        )
        
        # Determine best strategies
        best_return = ranked_by_return[0][0] if ranked_by_return else "N/A"
        best_sharpe = ranked_by_sharpe[0][0] if ranked_by_sharpe else "N/A"
        best_win_rate = ranked_by_win_rate[0][0] if ranked_by_win_rate else "N/A"
        
        # Calculate overall best (weighted score)
        best_overall = self._calculate_best_overall(results)
        
        # Calculate average trades
        avg_trades = np.mean([r.metrics.total_trades for r in results]) if results else 0
        
        return ComparisonReport(
            benchmark_date=datetime.now(),
            symbol=symbol,
            period_days=period_days,
            initial_capital=initial_capital,
            results=results,
            ranked_by_return=ranked_by_return,
            ranked_by_sharpe=ranked_by_sharpe,
            ranked_by_win_rate=ranked_by_win_rate,
            ranked_by_drawdown=ranked_by_drawdown,
            best_overall_strategy=best_overall,
            best_return_strategy=best_return,
            best_risk_adjusted_strategy=best_sharpe,
            best_consistency_strategy=best_win_rate,
            total_execution_time=total_execution_time,
            avg_trades_per_strategy=avg_trades
        )
    
    def _calculate_best_overall(self, results: List[StrategyBenchmarkResult]) -> str:
        """
        Calculate best overall strategy using weighted scoring
        
        Weights:
        - Return: 30%
        - Sharpe Ratio: 30%
        - Win Rate: 20%
        - Max Drawdown: 20%
        """
        if not results:
            return "N/A"
        
        scores = {}
        
        for result in results:
            # Normalize each metric to 0-100 scale
            # This is simplified - in production would use proper normalization
            score = (
                result.metrics.total_return_pct * 0.3 +
                result.metrics.sharpe_ratio * 10 * 0.3 +  # Scale Sharpe to similar range
                result.metrics.win_rate * 0.2 +
                (100 - abs(result.metrics.max_drawdown_pct)) * 0.2  # Lower drawdown is better
            )
            
            scores[result.strategy_name] = score
        
        best = max(scores.items(), key=lambda x: x[1])
        return best[0]
    
    async def _save_to_database(self, report: ComparisonReport):
        """Save benchmark results to database"""
        try:
            for result in report.results:
                metric_data = {
                    'strategy_name': result.strategy_name,
                    'symbol': result.symbol,
                    'total_trades': result.metrics.total_trades,
                    'winning_trades': result.metrics.winning_trades,
                    'losing_trades': result.metrics.losing_trades,
                    'win_rate': result.metrics.win_rate / 100,  # Convert to decimal
                    'total_pnl': result.metrics.total_return,
                    'sharpe_ratio': result.metrics.sharpe_ratio,
                    'max_drawdown': result.metrics.max_drawdown,
                    'period_start': result.period_start,
                    'period_end': result.period_end
                }
                
                self.db_manager.save_performance_metric(metric_data)
            
            logger.info("Benchmark results saved to database")
        except Exception as e:
            logger.error(f"Failed to save to database: {e}", exc_info=True)
    
    def print_report(self, report: ComparisonReport):
        """Print formatted report to console"""
        
        print("\n" + "=" * 80)
        print(f"PERFORMANCE BENCHMARK REPORT")
        print("=" * 80)
        print(f"Symbol: {report.symbol}")
        print(f"Period: {report.period_days} days")
        print(f"Initial Capital: ${report.initial_capital:,.2f}")
        print(f"Benchmark Date: {report.benchmark_date.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total Execution Time: {report.total_execution_time:.2f}s")
        print("=" * 80)
        
        # Summary table
        print("\n📊 STRATEGY PERFORMANCE SUMMARY")
        print("-" * 80)
        
        table_data = []
        for result in report.results:
            table_data.append([
                result.strategy_name,
                f"${result.metrics.final_capital:,.2f}",
                f"{result.metrics.total_return_pct:+.2f}%",
                f"{result.alpha:+.2f}%",
                result.metrics.sharpe_ratio,
                f"{result.metrics.win_rate:.1f}%",
                f"{result.metrics.max_drawdown_pct:+.2f}%",
                result.metrics.total_trades,
                f"{result.execution_time_seconds:.2f}s"
            ])
        
        headers = [
            "Strategy",
            "Final Capital",
            "Return",
            "Alpha",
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
        print(f"Best Overall: {report.best_overall_strategy}")
        print(f"Best Return: {report.best_return_strategy}")
        print(f"Best Risk-Adjusted: {report.best_risk_adjusted_strategy}")
        print(f"Best Consistency: {report.best_consistency_strategy}")
        
        # Detailed rankings
        print("\n📈 RETURN RANKINGS")
        for i, (strategy, return_pct) in enumerate(report.ranked_by_return, 1):
            print(f"  {i}. {strategy}: {return_pct:+.2f}%")
        
        print("\n📊 SHARPE RATIO RANKINGS")
        for i, (strategy, sharpe) in enumerate(report.ranked_by_sharpe, 1):
            print(f"  {i}. {strategy}: {sharpe:.2f}")
        
        print("\n🎯 WIN RATE RANKINGS")
        for i, (strategy, win_rate) in enumerate(report.ranked_by_win_rate, 1):
            print(f"  {i}. {strategy}: {win_rate:.1f}%")
        
        print("\n📉 DRAWDOWN RANKINGS (Lower is better)")
        for i, (strategy, dd) in enumerate(report.ranked_by_drawdown, 1):
            print(f"  {i}. {strategy}: {dd:+.2f}%")
        
        print("\n" + "=" * 80)
    
    def export_to_json(self, report: ComparisonReport, filename: str):
        """Export report to JSON file"""
        data = {
            'benchmark_date': report.benchmark_date.isoformat(),
            'symbol': report.symbol,
            'period_days': report.period_days,
            'initial_capital': report.initial_capital,
            'best_overall_strategy': report.best_overall_strategy,
            'best_return_strategy': report.best_return_strategy,
            'best_risk_adjusted_strategy': report.best_risk_adjusted_strategy,
            'best_consistency_strategy': report.best_consistency_strategy,
            'total_execution_time': report.total_execution_time,
            'results': [r.to_dict() for r in report.results]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Report exported to {filename}")
    
    def export_to_csv(self, report: ComparisonReport, filename: str):
        """Export results to CSV file"""
        data = []
        for result in report.results:
            row = {
                'strategy': result.strategy_name,
                'symbol': result.symbol,
                'initial_capital': result.initial_capital,
                'final_capital': result.metrics.final_capital,
                'total_return': result.metrics.total_return,
                'return_pct': result.metrics.total_return_pct,
                'alpha': result.alpha,
                'sharpe_ratio': result.metrics.sharpe_ratio,
                'sortino_ratio': result.metrics.sortino_ratio,
                'win_rate': result.metrics.win_rate,
                'total_trades': result.metrics.total_trades,
                'winning_trades': result.metrics.winning_trades,
                'losing_trades': result.metrics.losing_trades,
                'max_drawdown': result.metrics.max_drawdown,
                'max_drawdown_pct': result.metrics.max_drawdown_pct,
                'profit_factor': result.metrics.profit_factor,
                'execution_time': result.execution_time_seconds
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
        logger.info(f"Results exported to {filename}")


async def main():
    """Main function for running benchmarks from command line"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run performance benchmarks for trading strategies')
    parser.add_argument('--symbol', default='BTCUSDT', help='Trading symbol (default: BTCUSDT)')
    parser.add_argument('--period', type=int, default=30, help='Period in days (default: 30)')
    parser.add_argument('--capital', type=float, default=10000, help='Initial capital (default: 10000)')
    parser.add_argument('--strategies', nargs='+', help='Specific strategies to test (default: all)')
    parser.add_argument('--output', help='Output filename for JSON report')
    parser.add_argument('--csv', help='Output filename for CSV export')
    parser.add_argument('--no-db', action='store_true', help='Disable database saving')
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s'
    )
    
    # Run benchmark
    benchmark = PerformanceBenchmark(save_to_db=not args.no_db)
    
    report = await benchmark.run_all_strategies(
        symbol=args.symbol,
        period_days=args.period,
        initial_capital=args.capital,
        strategies_to_test=args.strategies
    )
    
    # Print report
    benchmark.print_report(report)
    
    # Export if requested
    if args.output:
        benchmark.export_to_json(report, args.output)
    
    if args.csv:
        benchmark.export_to_csv(report, args.csv)


if __name__ == '__main__':
    asyncio.run(main())
