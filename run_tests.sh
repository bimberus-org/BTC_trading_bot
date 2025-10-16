#!/bin/bash
# Test runner script for BTC Trading Bot
# Provides convenient shortcuts for running different test suites

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if pytest is available
if ! command -v pytest &> /dev/null; then
    print_error "pytest not found. Installing..."
    pip install pytest pytest-asyncio pytest-cov pytest-mock
fi

# Parse command line arguments
TEST_TYPE="${1:-all}"
COVERAGE="${2:-}"

case "$TEST_TYPE" in
    unit)
        print_info "Running unit tests..."
        if [ "$COVERAGE" == "--cov" ]; then
            pytest tests/unit/ -v --cov=bot --cov-report=html --cov-report=term-missing
        else
            pytest tests/unit/ -v
        fi
        ;;
        
    integration)
        print_info "Running integration tests..."
        print_warning "Make sure external services are configured (Binance Testnet, Database, Telegram)"
        if [ "$COVERAGE" == "--cov" ]; then
            pytest tests/integration/ -v --cov=bot --cov-report=html --cov-report=term-missing
        else
            pytest tests/integration/ -v
        fi
        ;;
        
    e2e)
        print_info "Running end-to-end tests..."
        pytest tests/integration/test_full_workflow.py -v -m e2e
        ;;
        
    database)
        print_info "Running database tests..."
        pytest tests/integration/test_database_persistence.py -v -m database
        ;;
        
    binance)
        print_info "Running Binance integration tests..."
        pytest tests/integration/test_binance_client.py -v
        ;;
        
    telegram)
        print_info "Running Telegram integration tests..."
        pytest tests/integration/test_telegram_notifications.py -v
        ;;
        
    fast)
        print_info "Running fast tests only (unit tests)..."
        pytest tests/unit/ -v --durations=10
        ;;
        
    slow)
        print_info "Running slow tests (integration + e2e)..."
        pytest tests/integration/ -v -m "integration or e2e"
        ;;
        
    all)
        print_info "Running all tests..."
        if [ "$COVERAGE" == "--cov" ]; then
            pytest tests/ -v --cov=bot --cov-report=html --cov-report=term-missing
        else
            pytest tests/ -v
        fi
        ;;
        
    coverage)
        print_info "Running all tests with coverage report..."
        pytest tests/ -v --cov=bot --cov-report=html --cov-report=term-missing
        print_info "Coverage report generated in htmlcov/index.html"
        ;;
        
    quick)
        print_info "Running quick check (unit tests + basic integration)..."
        pytest tests/unit/ -v -x
        pytest tests/integration/test_database_persistence.py::TestDatabaseConnection -v
        ;;
        
    ci)
        print_info "Running CI test suite..."
        pytest tests/ -v --maxfail=5 --tb=short
        ;;
        
    help|--help|-h)
        echo "BTC Trading Bot Test Runner"
        echo ""
        echo "Usage: ./run_tests.sh [TEST_TYPE] [--cov]"
        echo ""
        echo "TEST_TYPE options:"
        echo "  unit         - Run unit tests only (fast)"
        echo "  integration  - Run integration tests (requires external services)"
        echo "  e2e          - Run end-to-end workflow tests"
        echo "  database     - Run database tests only"
        echo "  binance      - Run Binance API tests only"
        echo "  telegram     - Run Telegram bot tests only"
        echo "  fast         - Run fast tests (unit tests)"
        echo "  slow         - Run slow tests (integration + e2e)"
        echo "  all          - Run all tests (default)"
        echo "  coverage     - Run all tests with coverage report"
        echo "  quick        - Quick check (unit + basic integration)"
        echo "  ci           - CI test suite (fail fast)"
        echo "  help         - Show this help message"
        echo ""
        echo "Optional flags:"
        echo "  --cov        - Enable coverage reporting"
        echo ""
        echo "Examples:"
        echo "  ./run_tests.sh                  # Run all tests"
        echo "  ./run_tests.sh unit            # Run unit tests"
        echo "  ./run_tests.sh integration      # Run integration tests"
        echo "  ./run_tests.sh all --cov       # Run all tests with coverage"
        echo "  ./run_tests.sh quick           # Quick check"
        echo ""
        exit 0
        ;;
        
    *)
        print_error "Unknown test type: $TEST_TYPE"
        echo "Run './run_tests.sh help' for usage information"
        exit 1
        ;;
esac

# Print summary
echo ""
print_info "Test run completed!"
echo ""
