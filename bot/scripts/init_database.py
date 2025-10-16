#!/usr/bin/env python3
"""
Initialize database and create tables
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.storage.database import DatabaseManager
from bot.utils.logger import setup_logging
import logging

logger = logging.getLogger(__name__)


def main():
    """Initialize database"""
    setup_logging()
    
    print("=" * 80)
    print("DATABASE INITIALIZATION")
    print("=" * 80)
    
    try:
        print("\n📦 Creating database manager...")
        db = DatabaseManager()
        
        print("🔧 Creating tables...")
        db.init_db()
        
        print("\n✅ Database initialized successfully!")
        print("\n📊 Tables created:")
        print("  • signals - Trading signals from strategies")
        print("  • trades - Executed trades")
        print("  • positions - Trading positions (entry + exit)")
        print("  • bot_state - Bot state for recovery")
        print("  • performance_metrics - Performance over time")
        print("  • backtest_results - Backtest results")
        
        print("\n💡 Next steps:")
        print("  1. Start the bot: ./run_demo_bot.sh")
        print("  2. All signals and trades will be automatically saved")
        print("  3. View stats: python3 -m bot.scripts.view_stats")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
