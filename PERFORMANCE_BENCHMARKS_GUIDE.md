# 📊 Performance Benchmarks Guide

Complete guide to running and analyzing performance benchmarks for trading strategies.

## 🎯 Overview

Performance benchmarks allow you to:
- **Compare all strategies** on the same dataset
- **Measure performance** with consistent metrics
- **Identify best strategy** for your trading style
- **Track improvements** over time
- **Make data-driven decisions** about strategy selection

## 🚀 Quick Start

### 1. Run Standard Benchmark (30 days)

```bash
./run_benchmark.sh standard
```

This will:
- Test all 4 strategies (TrendFollowing, MeanReversion, GridTrading, MLStrategy)
- Use 30 days of historical data
- Start with $10,000 capital
- Generate JSON and CSV reports
- Save results to database

### 2. View Results

The script will print a detailed report to console:

```
================================================================================
PERFORMANCE BENCHMARK REPORT
================================================================================
Symbol: BTCUSDT
Period: 30 days
Initial Capital: $10,000.00
...
```

## 📋 Available Presets

### Quick (7 days) - Fast Testing
```bash
./run_benchmark.sh quick
```
Best for: Quick validation, development, testing

### Standard (30 days) - Recommended
```bash
./run_benchmark.sh standard
```
Best for: Regular performance monitoring, strategy selection

### Extended (90 days) - Comprehensive
```bash
./run_benchmark.sh extended
```
Best for: Robust statistical analysis, long-term performance

### Full (180 days) - Complete Analysis
```bash
./run_benchmark.sh full
```
Best for: Maximum confidence, production deployment decisions

## 🎛️ Custom Benchmarks

### Test Specific Symbol
```bash
./run_benchmark.sh custom ETHUSDT 60 20000
# Symbol: ETHUSDT
# Period: 60 days
# Capital: $20,000
```

### Test Single Strategy
```bash
./run_benchmark.sh strategy TrendFollowing 30
# Tests only TrendFollowing strategy
```

### Compare Multiple Symbols
```bash
./run_benchmark.sh compare
# Tests all strategies on BTC, ETH, BNB
```

## 🔧 Advanced Usage

### Using Python Directly

```python
from tests.backtests.performance_benchmarks import PerformanceBenchmark

# Initialize
benchmark = PerformanceBenchmark(save_to_db=True)

# Run benchmark
report = await benchmark.run_all_strategies(
    symbol='BTCUSDT',
    period_days=30,
    initial_capital=10000,
    strategies_to_test=['TrendFollowing', 'MeanReversion']  # Optional filter
)

# Print results
benchmark.print_report(report)

# Export results
benchmark.export_to_json(report, 'my_benchmark.json')
benchmark.export_to_csv(report, 'my_benchmark.csv')
```

### Command Line Arguments

```bash
python3 -m tests.backtests.performance_benchmarks \
    --symbol BTCUSDT \
    --period 30 \
    --capital 10000 \
    --strategies TrendFollowing MeanReversion \
    --output benchmark.json \
    --csv benchmark.csv \
    --no-db  # Don't save to database
```

## 📊 Understanding the Results

### Performance Summary Table

```
┌─────────────────┬─────────────────┬──────────┬─────────┬────────┬──────────┬─────────┬────────┬────────┐
│ Strategy        │ Final Capital   │ Return   │ Alpha   │ Sharpe │ Win Rate │ Max DD  │ Trades │ Time   │
├─────────────────┼─────────────────┼──────────┼─────────┼────────┼──────────┼─────────┼────────┼────────┤
│ TrendFollowing  │ $12,500.00      │ +25.00%  │ +10.00% │ 1.85   │ 62.5%    │ -8.50%  │ 45     │ 12.3s  │
│ MeanReversion   │ $11,800.00      │ +18.00%  │ +3.00%  │ 1.45   │ 58.3%    │ -12.30% │ 78     │ 15.2s  │
│ GridTrading     │ $11,200.00      │ +12.00%  │ -3.00%  │ 1.12   │ 55.0%    │ -15.80% │ 120    │ 18.5s  │
│ MLStrategy      │ $13,200.00      │ +32.00%  │ +17.00% │ 2.15   │ 65.8%    │ -6.20%  │ 32     │ 25.7s  │
└─────────────────┴─────────────────┴──────────┴─────────┴────────┴──────────┴─────────┴────────┴────────┘
```

#### Columns Explained

- **Final Capital**: End balance after period
- **Return**: Total percentage return
- **Alpha**: Excess return vs buy-and-hold
- **Sharpe**: Risk-adjusted return (higher is better)
- **Win Rate**: Percentage of profitable trades
- **Max DD**: Maximum drawdown (lower is better)
- **Trades**: Total number of trades executed
- **Time**: Benchmark execution time

### Rankings

```
🏆 RANKINGS
Best Overall: MLStrategy
Best Return: MLStrategy
Best Risk-Adjusted: MLStrategy
Best Consistency: MLStrategy
```

### Detailed Rankings

Shows each strategy ranked by different criteria:
- **Return** - Raw profitability
- **Sharpe Ratio** - Risk-adjusted returns
- **Win Rate** - Trading consistency
- **Drawdown** - Risk management

## 📈 Key Metrics Explained

### Return Metrics

**Total Return %**
- Percentage profit/loss over period
- Formula: `(Final - Initial) / Initial * 100`
- Example: 25% means turned $10k into $12.5k

**Alpha**
- Excess return compared to buy-and-hold
- Positive = outperformed market
- Example: +10% means beat buy-hold by 10%

### Risk Metrics

**Sharpe Ratio**
- Risk-adjusted return measurement
- Formula: `(Return - Risk-Free Rate) / Volatility`
- > 1.0 = Good, > 2.0 = Excellent, > 3.0 = Outstanding

**Maximum Drawdown**
- Largest peak-to-trough decline
- Example: -8.5% means max loss from peak was 8.5%
- Lower is better (less risky)

**Sortino Ratio**
- Like Sharpe but only considers downside volatility
- Better measure for asymmetric returns

### Trade Metrics

**Win Rate**
- Percentage of profitable trades
- Formula: `Winning Trades / Total Trades * 100`
- 60%+ is generally good

**Profit Factor**
- Ratio of gross profit to gross loss
- Formula: `Gross Profit / |Gross Loss|`
- > 1.5 = Good, > 2.0 = Excellent

**Average Win/Loss**
- Average size of winning and losing trades
- Look for avg win > avg loss

## 🎯 Interpreting Results

### Choosing Best Strategy

Consider your priorities:

**For Maximum Profit**
- Look at: Return %
- Choose: Highest return strategy
- Risk: May have higher volatility

**For Stable Income**
- Look at: Win Rate, Max Drawdown
- Choose: Highest win rate, lowest drawdown
- Trade-off: Lower absolute returns

**For Risk-Adjusted Returns**
- Look at: Sharpe Ratio, Sortino Ratio
- Choose: Highest Sharpe/Sortino
- Best: Balance of return and risk

**For Consistency**
- Look at: Win Rate, Profit Factor
- Choose: Highest win rate, lowest variance
- Best: Regular, predictable performance

### Red Flags

⚠️ **High Return but Low Sharpe**
- Strategy may be taking excessive risk
- Check max drawdown

⚠️ **High Win Rate but Low Return**
- Small wins, big losses
- Check average win vs loss ratio

⚠️ **Very Few Trades**
- Insufficient data for confidence
- May miss opportunities

⚠️ **Very Many Trades**
- High transaction costs
- May be overtrading

## 📁 Output Files

### JSON Report
```json
{
  "benchmark_date": "2024-10-16T14:00:00",
  "symbol": "BTCUSDT",
  "period_days": 30,
  "best_overall_strategy": "MLStrategy",
  "results": [
    {
      "strategy_name": "TrendFollowing",
      "metrics": {
        "total_return_pct": 25.0,
        "sharpe_ratio": 1.85,
        ...
      }
    }
  ]
}
```

### CSV Export
Spreadsheet-compatible format with all metrics for easy analysis in Excel/Google Sheets.

## 🔄 Regular Benchmarking

### Weekly Benchmarks
```bash
# Add to crontab for weekly runs
0 0 * * 0 cd /path/to/bot && ./run_benchmark.sh standard
```

### Monthly Comprehensive
```bash
# First day of month
0 0 1 * * cd /path/to/bot && ./run_benchmark.sh extended
```

## 🗃️ Database Storage

Results are automatically saved to database (unless --no-db flag):

```python
# Query historical benchmarks
from bot.storage.database import DatabaseManager

db = DatabaseManager()
metrics = db.get_performance_metrics(
    strategy_name='TrendFollowing',
    symbol='BTCUSDT',
    limit=10
)
```

## 📊 Visualization (Future Enhancement)

Future versions will include:
- Interactive charts (Plotly)
- Equity curves
- Drawdown visualizations
- Comparative plots
- Web dashboard

## 🐛 Troubleshooting

### "No data available"
- Check internet connection
- Verify symbol exists
- Try shorter period

### "Strategy X not found"
- Check spelling (case-sensitive)
- Available: TrendFollowing, MeanReversion, GridTrading, MLStrategy

### Slow execution
- Reduce period days
- Test single strategy
- Check system resources

### Memory errors
- Reduce period
- Close other applications
- Reduce data granularity

## 💡 Best Practices

1. **Start with quick preset** - Validate setup
2. **Run standard regularly** - Weekly monitoring
3. **Extended before deployment** - Confidence building
4. **Save all results** - Track improvements
5. **Compare symbols** - Find best markets
6. **Test after changes** - Verify improvements
7. **Use consistent periods** - Fair comparison

## 🎓 Tips

- **Run benchmarks on similar market conditions** for fair comparison
- **Consider transaction costs** in real trading
- **Past performance ≠ future results** but is good indicator
- **Test on multiple time periods** for robustness
- **Combine strategies** if one excels in different conditions
- **Update benchmarks** after strategy modifications

## 📚 Next Steps

After benchmarking:

1. ✅ **Choose best strategy** based on your risk tolerance
2. ✅ **Start paper trading** with selected strategy
3. ✅ **Monitor live performance** vs benchmark
4. ✅ **Adjust if needed** based on results
5. ✅ **Re-benchmark periodically** to track improvements

---

**Happy Benchmarking! 📊✨**
