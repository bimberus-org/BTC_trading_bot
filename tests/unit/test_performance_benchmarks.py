"""
Unit tests for Performance Benchmarks

Tests the benchmarking system functionality without running full backtests.
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from tests.backtests.performance_benchmarks import (
    PerformanceBenchmark,
    StrategyBenchmarkResult,
    ComparisonReport
)
from bot.backtesting.enhanced_backtest import BacktestMetrics


@pytest.fixture
def mock_metrics():
    """Create mock backtest metrics"""
    return BacktestMetrics(
        initial_capital=10000,
        final_capital=12000,
        total_return=2000,
        total_return_pct=20.0,
        total_trades=100,
        winning_trades=60,
        losing_trades=40,
        win_rate=60.0,
        gross_profit=3000,
        gross_loss=-1000,
        profit_factor=3.0,
        average_win=50,
        average_loss=-25,
        largest_win=200,
        largest_loss=-100,
        max_drawdown=-500,
        max_drawdown_pct=-5.0,
        sharpe_ratio=1.5,
        sortino_ratio=2.0,
        calmar_ratio=4.0,
        total_duration_days=30,
        avg_trade_duration_hours=7.2,
        max_consecutive_wins=10,
        max_consecutive_losses=5
    )


@pytest.fixture
def sample_market_data():
    """Create sample market data"""
    dates = pd.date_range(start='2024-01-01', periods=720, freq='1h')
    
    # Generate realistic price data
    np.random.seed(42)
    price = 50000
    prices = [price]
    
    for _ in range(len(dates) - 1):
        change = np.random.randn() * 100  # $100 std dev
        price += change
        prices.append(price)
    
    df = pd.DataFrame({
        'timestamp': dates,
        'open': prices,
        'high': [p * 1.01 for p in prices],
        'low': [p * 0.99 for p in prices],
        'close': prices,
        'volume': np.random.randint(100, 1000, len(dates))
    })
    
    return df


@pytest.fixture
def benchmark():
    """Create benchmark instance with mocked DB"""
    with patch('tests.backtests.performance_benchmarks.DatabaseManager'):
        return PerformanceBenchmark(save_to_db=False)


class TestPerformanceBenchmark:
    """Test PerformanceBenchmark class"""
    
    def test_initialization(self, benchmark):
        """Test benchmark initialization"""
        assert benchmark is not None
        assert len(benchmark.strategies) == 4  # We have 4 strategies
        assert 'TrendFollowing' in benchmark.strategies
        assert 'MeanReversion' in benchmark.strategies
        assert 'GridTrading' in benchmark.strategies
        assert 'MLStrategy' in benchmark.strategies
        
    def test_calculate_buy_hold_return(self, benchmark, sample_market_data):
        """Test buy and hold return calculation"""
        return_pct = benchmark._calculate_buy_hold_return(
            sample_market_data, 
            10000
        )
        
        assert isinstance(return_pct, float)
        # Return should be calculated from first to last price
        
    def test_calculate_buy_hold_return_empty_data(self, benchmark):
        """Test buy hold calculation with empty data"""
        empty_df = pd.DataFrame()
        return_pct = benchmark._calculate_buy_hold_return(empty_df, 10000)
        
        assert return_pct == 0.0
        
    def test_calculate_best_overall(self, benchmark, mock_metrics):
        """Test best overall strategy calculation"""
        results = [
            StrategyBenchmarkResult(
                strategy_name='Strategy1',
                symbol='BTCUSDT',
                period_start=datetime.now() - timedelta(days=30),
                period_end=datetime.now(),
                initial_capital=10000,
                metrics=mock_metrics,
                execution_time_seconds=10.0,
                trades_per_day=3.3,
                avg_trade_duration_hours=7.2,
                max_concurrent_trades=1,
                buy_and_hold_return=15.0,
                alpha=5.0
            ),
            StrategyBenchmarkResult(
                strategy_name='Strategy2',
                symbol='BTCUSDT',
                period_start=datetime.now() - timedelta(days=30),
                period_end=datetime.now(),
                initial_capital=10000,
                metrics=mock_metrics,
                execution_time_seconds=12.0,
                trades_per_day=2.5,
                avg_trade_duration_hours=9.6,
                max_concurrent_trades=1,
                buy_and_hold_return=15.0,
                alpha=5.0
            )
        ]
        
        best = benchmark._calculate_best_overall(results)
        
        assert best in ['Strategy1', 'Strategy2']
        
    def test_calculate_best_overall_empty(self, benchmark):
        """Test best overall with empty results"""
        best = benchmark._calculate_best_overall([])
        assert best == "N/A"
        
    def test_generate_comparison_report(self, benchmark, mock_metrics):
        """Test comparison report generation"""
        results = [
            StrategyBenchmarkResult(
                strategy_name='Strategy1',
                symbol='BTCUSDT',
                period_start=datetime.now() - timedelta(days=30),
                period_end=datetime.now(),
                initial_capital=10000,
                metrics=mock_metrics,
                execution_time_seconds=10.0,
                trades_per_day=3.3,
                avg_trade_duration_hours=7.2,
                max_concurrent_trades=1,
                buy_and_hold_return=15.0,
                alpha=5.0
            )
        ]
        
        report = benchmark._generate_comparison_report(
            results=results,
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            total_execution_time=10.0
        )
        
        assert isinstance(report, ComparisonReport)
        assert report.symbol == 'BTCUSDT'
        assert report.period_days == 30
        assert len(report.results) == 1
        assert len(report.ranked_by_return) == 1
        assert report.best_overall_strategy == 'Strategy1'


class TestStrategyBenchmarkResult:
    """Test StrategyBenchmarkResult dataclass"""
    
    def test_to_dict(self, mock_metrics):
        """Test conversion to dictionary"""
        result = StrategyBenchmarkResult(
            strategy_name='TestStrategy',
            symbol='BTCUSDT',
            period_start=datetime(2024, 1, 1),
            period_end=datetime(2024, 1, 31),
            initial_capital=10000,
            metrics=mock_metrics,
            execution_time_seconds=10.0,
            trades_per_day=3.3,
            avg_trade_duration_hours=7.2,
            max_concurrent_trades=1,
            buy_and_hold_return=15.0,
            alpha=5.0
        )
        
        result_dict = result.to_dict()
        
        assert isinstance(result_dict, dict)
        assert result_dict['strategy_name'] == 'TestStrategy'
        assert result_dict['symbol'] == 'BTCUSDT'
        assert 'metrics' in result_dict
        assert isinstance(result_dict['metrics'], dict)
        assert isinstance(result_dict['period_start'], str)  # Should be ISO format


class TestReportFormatting:
    """Test report formatting and export"""
    
    def test_print_report(self, benchmark, mock_metrics, capsys):
        """Test report printing"""
        result = StrategyBenchmarkResult(
            strategy_name='TestStrategy',
            symbol='BTCUSDT',
            period_start=datetime.now() - timedelta(days=30),
            period_end=datetime.now(),
            initial_capital=10000,
            metrics=mock_metrics,
            execution_time_seconds=10.0,
            trades_per_day=3.3,
            avg_trade_duration_hours=7.2,
            max_concurrent_trades=1,
            buy_and_hold_return=15.0,
            alpha=5.0
        )
        
        report = benchmark._generate_comparison_report(
            results=[result],
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            total_execution_time=10.0
        )
        
        # Should not raise exception
        benchmark.print_report(report)
        
        captured = capsys.readouterr()
        assert 'PERFORMANCE BENCHMARK REPORT' in captured.out
        assert 'TestStrategy' in captured.out
        
    def test_export_to_json(self, benchmark, mock_metrics, tmp_path):
        """Test JSON export"""
        result = StrategyBenchmarkResult(
            strategy_name='TestStrategy',
            symbol='BTCUSDT',
            period_start=datetime.now() - timedelta(days=30),
            period_end=datetime.now(),
            initial_capital=10000,
            metrics=mock_metrics,
            execution_time_seconds=10.0,
            trades_per_day=3.3,
            avg_trade_duration_hours=7.2,
            max_concurrent_trades=1,
            buy_and_hold_return=15.0,
            alpha=5.0
        )
        
        report = benchmark._generate_comparison_report(
            results=[result],
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            total_execution_time=10.0
        )
        
        output_file = tmp_path / "test_report.json"
        benchmark.export_to_json(report, str(output_file))
        
        assert output_file.exists()
        
        # Verify content
        import json
        with open(output_file) as f:
            data = json.load(f)
        
        assert data['symbol'] == 'BTCUSDT'
        assert data['best_overall_strategy'] == 'TestStrategy'
        assert len(data['results']) == 1
        
    def test_export_to_csv(self, benchmark, mock_metrics, tmp_path):
        """Test CSV export"""
        result = StrategyBenchmarkResult(
            strategy_name='TestStrategy',
            symbol='BTCUSDT',
            period_start=datetime.now() - timedelta(days=30),
            period_end=datetime.now(),
            initial_capital=10000,
            metrics=mock_metrics,
            execution_time_seconds=10.0,
            trades_per_day=3.3,
            avg_trade_duration_hours=7.2,
            max_concurrent_trades=1,
            buy_and_hold_return=15.0,
            alpha=5.0
        )
        
        report = benchmark._generate_comparison_report(
            results=[result],
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            total_execution_time=10.0
        )
        
        output_file = tmp_path / "test_report.csv"
        benchmark.export_to_csv(report, str(output_file))
        
        assert output_file.exists()
        
        # Verify content
        df = pd.read_csv(output_file)
        assert len(df) == 1
        assert df['strategy'].iloc[0] == 'TestStrategy'
        assert df['symbol'].iloc[0] == 'BTCUSDT'


class TestRanking:
    """Test strategy ranking logic"""
    
    def test_return_ranking(self, benchmark):
        """Test ranking by return"""
        metrics1 = BacktestMetrics(
            initial_capital=10000, final_capital=12000, total_return=2000,
            total_return_pct=20.0, total_trades=100, winning_trades=60,
            losing_trades=40, win_rate=60.0, gross_profit=3000,
            gross_loss=-1000, profit_factor=3.0, average_win=50,
            average_loss=-25, largest_win=200, largest_loss=-100,
            max_drawdown=-500, max_drawdown_pct=-5.0, sharpe_ratio=1.5,
            sortino_ratio=2.0, calmar_ratio=4.0, total_duration_days=30,
            avg_trade_duration_hours=7.2, max_consecutive_wins=10,
            max_consecutive_losses=5
        )
        
        metrics2 = BacktestMetrics(
            initial_capital=10000, final_capital=11500, total_return=1500,
            total_return_pct=15.0, total_trades=80, winning_trades=55,
            losing_trades=25, win_rate=68.75, gross_profit=2500,
            gross_loss=-1000, profit_factor=2.5, average_win=45,
            average_loss=-40, largest_win=180, largest_loss=-120,
            max_drawdown=-400, max_drawdown_pct=-4.0, sharpe_ratio=1.8,
            sortino_ratio=2.2, calmar_ratio=3.75, total_duration_days=30,
            avg_trade_duration_hours=9.0, max_consecutive_wins=8,
            max_consecutive_losses=3
        )
        
        results = [
            StrategyBenchmarkResult(
                strategy_name='Strategy1',
                symbol='BTCUSDT',
                period_start=datetime.now() - timedelta(days=30),
                period_end=datetime.now(),
                initial_capital=10000,
                metrics=metrics1,
                execution_time_seconds=10.0,
                trades_per_day=3.3,
                avg_trade_duration_hours=7.2,
                max_concurrent_trades=1,
                buy_and_hold_return=10.0,
                alpha=10.0
            ),
            StrategyBenchmarkResult(
                strategy_name='Strategy2',
                symbol='BTCUSDT',
                period_start=datetime.now() - timedelta(days=30),
                period_end=datetime.now(),
                initial_capital=10000,
                metrics=metrics2,
                execution_time_seconds=12.0,
                trades_per_day=2.7,
                avg_trade_duration_hours=9.0,
                max_concurrent_trades=1,
                buy_and_hold_return=10.0,
                alpha=5.0
            )
        ]
        
        report = benchmark._generate_comparison_report(
            results=results,
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            total_execution_time=22.0
        )
        
        # Strategy1 should rank first by return (20% > 15%)
        assert report.ranked_by_return[0][0] == 'Strategy1'
        assert report.ranked_by_return[1][0] == 'Strategy2'
        
        # Strategy2 should rank first by Sharpe (1.8 > 1.5)
        assert report.ranked_by_sharpe[0][0] == 'Strategy2'
        assert report.ranked_by_sharpe[1][0] == 'Strategy1'


@pytest.mark.asyncio
class TestAsyncOperations:
    """Test async operations"""
    
    @patch('tests.backtests.performance_benchmarks.DataLoader')
    @patch('tests.backtests.performance_benchmarks.EnhancedBacktest')
    async def test_run_all_strategies_mock(
        self, 
        mock_backtest_class,
        mock_data_loader_class,
        benchmark,
        sample_market_data,
        mock_metrics
    ):
        """Test running all strategies with mocked components"""
        
        # Mock data loader
        mock_data_loader = AsyncMock()
        mock_data_loader.load_data.return_value = sample_market_data
        mock_data_loader_class.return_value = mock_data_loader
        
        # Mock backtest
        mock_backtest = AsyncMock()
        mock_backtest.run.return_value = mock_metrics
        mock_backtest_class.return_value = mock_backtest
        
        # Run benchmark
        report = await benchmark.run_all_strategies(
            symbol='BTCUSDT',
            period_days=30,
            initial_capital=10000,
            strategies_to_test=['TrendFollowing']  # Test just one for speed
        )
        
        assert isinstance(report, ComparisonReport)
        assert len(report.results) == 1
        assert report.results[0].strategy_name == 'TrendFollowing'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
