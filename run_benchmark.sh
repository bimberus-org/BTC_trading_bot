#!/bin/bash
# Quick benchmark runner script
# Runs performance benchmarks with preset configurations

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Trading Bot Performance Benchmark Runner      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if required packages are installed
if ! python3 -c "import tabulate" 2>/dev/null; then
    echo -e "${YELLOW}Installing required package: tabulate${NC}"
    pip install -q tabulate
fi

# Parse arguments
PRESET="${1:-quick}"

case "$PRESET" in
    quick)
        echo -e "${GREEN}Running QUICK benchmark (7 days)...${NC}"
        python3 -m tests.backtests.performance_benchmarks \
            --period 7 \
            --capital 10000 \
            --output "benchmark_quick_$(date +%Y%m%d_%H%M%S).json"
        ;;
        
    standard)
        echo -e "${GREEN}Running STANDARD benchmark (30 days)...${NC}"
        python3 -m tests.backtests.performance_benchmarks \
            --period 30 \
            --capital 10000 \
            --output "benchmark_standard_$(date +%Y%m%d_%H%M%S).json" \
            --csv "benchmark_standard_$(date +%Y%m%d_%H%M%S).csv"
        ;;
        
    extended)
        echo -e "${GREEN}Running EXTENDED benchmark (90 days)...${NC}"
        python3 -m tests.backtests.performance_benchmarks \
            --period 90 \
            --capital 10000 \
            --output "benchmark_extended_$(date +%Y%m%d_%H%M%S).json" \
            --csv "benchmark_extended_$(date +%Y%m%d_%H%M%S).csv"
        ;;
        
    full)
        echo -e "${GREEN}Running FULL benchmark (180 days)...${NC}"
        python3 -m tests.backtests.performance_benchmarks \
            --period 180 \
            --capital 10000 \
            --output "benchmark_full_$(date +%Y%m%d_%H%M%S).json" \
            --csv "benchmark_full_$(date +%Y%m%d_%H%M%S).csv"
        ;;
        
    custom)
        echo -e "${GREEN}Running CUSTOM benchmark...${NC}"
        echo -e "${YELLOW}Usage: ./run_benchmark.sh custom [symbol] [days] [capital]${NC}"
        SYMBOL="${2:-BTCUSDT}"
        DAYS="${3:-30}"
        CAPITAL="${4:-10000}"
        
        echo "Symbol: $SYMBOL, Period: $DAYS days, Capital: \$$CAPITAL"
        
        python3 -m tests.backtests.performance_benchmarks \
            --symbol "$SYMBOL" \
            --period "$DAYS" \
            --capital "$CAPITAL" \
            --output "benchmark_custom_$(date +%Y%m%d_%H%M%S).json" \
            --csv "benchmark_custom_$(date +%Y%m%d_%H%M%S).csv"
        ;;
        
    strategy)
        echo -e "${GREEN}Running SINGLE STRATEGY benchmark...${NC}"
        STRATEGY="${2:-TrendFollowing}"
        DAYS="${3:-30}"
        
        echo "Testing strategy: $STRATEGY over $DAYS days"
        
        python3 -m tests.backtests.performance_benchmarks \
            --period "$DAYS" \
            --capital 10000 \
            --strategies "$STRATEGY" \
            --output "benchmark_${STRATEGY}_$(date +%Y%m%d_%H%M%S).json"
        ;;
        
    compare)
        echo -e "${GREEN}Running COMPARISON benchmark (multiple symbols)...${NC}"
        
        for SYMBOL in BTCUSDT ETHUSDT BNBUSDT; do
            echo -e "${BLUE}Testing $SYMBOL...${NC}"
            python3 -m tests.backtests.performance_benchmarks \
                --symbol "$SYMBOL" \
                --period 30 \
                --capital 10000 \
                --output "benchmark_${SYMBOL}_$(date +%Y%m%d_%H%M%S).json" \
                --no-db
        done
        ;;
        
    help|--help|-h)
        echo "Usage: ./run_benchmark.sh [PRESET]"
        echo ""
        echo "Presets:"
        echo "  quick      - 7 day benchmark (fast)"
        echo "  standard   - 30 day benchmark (default)"
        echo "  extended   - 90 day benchmark"
        echo "  full       - 180 day benchmark"
        echo "  custom     - Custom parameters"
        echo "               Usage: ./run_benchmark.sh custom SYMBOL DAYS CAPITAL"
        echo "  strategy   - Single strategy test"
        echo "               Usage: ./run_benchmark.sh strategy STRATEGY_NAME DAYS"
        echo "  compare    - Compare across multiple symbols"
        echo "  help       - Show this help"
        echo ""
        echo "Examples:"
        echo "  ./run_benchmark.sh quick"
        echo "  ./run_benchmark.sh standard"
        echo "  ./run_benchmark.sh custom ETHUSDT 60 20000"
        echo "  ./run_benchmark.sh strategy TrendFollowing 30"
        echo ""
        exit 0
        ;;
        
    *)
        echo -e "${YELLOW}Unknown preset: $PRESET${NC}"
        echo "Run './run_benchmark.sh help' for usage"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}✓ Benchmark completed!${NC}"
echo ""
