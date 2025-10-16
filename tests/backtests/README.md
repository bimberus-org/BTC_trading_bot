# Backtests

Performance benchmarking and backtesting utilities.

## Files

- **performance_benchmarks.py** - Strategy comparison and benchmarking system
- **__init__.py** - Package initialization

## Quick Start

```bash
# Run standard 30-day benchmark
./run_benchmark.sh standard

# Or use Python directly
python3 -m tests.backtests.performance_benchmarks --period 30
```

## Available Presets

- `quick` - 7 days (fast testing)
- `standard` - 30 days (recommended)
- `extended` - 90 days (comprehensive)
- `full` - 180 days (complete analysis)

## Documentation

See [PERFORMANCE_BENCHMARKS_GUIDE.md](../../PERFORMANCE_BENCHMARKS_GUIDE.md) for complete documentation.

## Features

✅ Compare 4 trading strategies  
✅ 20+ metrics per strategy  
✅ Multiple ranking criteria  
✅ Database persistence  
✅ JSON/CSV export  
✅ CLI interface  

## Strategies Tested

1. **TrendFollowing** - Momentum strategy
2. **MeanReversion** - Contrarian strategy
3. **GridTrading** - Range-bound strategy
4. **MLStrategy** - Machine learning strategy

## Sample Output

```
🏆 RANKINGS
Best Overall: MLStrategy
Best Return: MLStrategy
Best Risk-Adjusted: MLStrategy
Best Consistency: MLStrategy
```

For full output examples and usage, see the guide.
