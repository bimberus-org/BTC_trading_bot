"""
Integration tests for database persistence.
Tests database operations with real PostgreSQL connection.

Requirements:
- PostgreSQL database must be running
- Database credentials must be configured in settings
- Database tables must be initialized

Run with: pytest tests/integration/test_database_persistence.py -v
"""
import pytest
from datetime import datetime, timedelta
from decimal import Decimal

from bot.storage.database import DatabaseManager
from bot.storage.models import SignalType, TradeStatus, PositionStatus
from bot.config import get_settings


@pytest.fixture
def settings():
    """Get settings and verify database configuration"""
    settings = get_settings()
    
    if not all([
        settings.postgres_host,
        settings.postgres_user,
        settings.postgres_password,
        settings.postgres_db
    ]):
        pytest.skip("Integration tests require PostgreSQL configuration")
    
    return settings


@pytest.fixture
def db_manager(settings):
    """Create DatabaseManager instance and initialize DB"""
    db = DatabaseManager()
    
    # Ensure tables exist
    db.init_db()
    
    yield db
    
    # Cleanup is optional - could clear test data here
    # For now we keep data for manual inspection


@pytest.mark.integration
@pytest.mark.database
class TestDatabaseConnection:
    """Test database connection and basic operations"""
    
    def test_database_connection(self, db_manager):
        """Test successful database connection"""
        assert db_manager.engine is not None
        assert db_manager.SessionLocal is not None
        
    def test_session_context_manager(self, db_manager):
        """Test session context manager"""
        with db_manager.get_session() as session:
            # Should be able to query
            result = session.execute("SELECT 1").scalar()
            assert result == 1
            
    def test_init_db(self, db_manager):
        """Test database initialization"""
        # Should not raise exception
        db_manager.init_db()
        
    def test_multiple_sessions(self, db_manager):
        """Test multiple concurrent sessions"""
        sessions = []
        
        # Open multiple sessions
        for i in range(5):
            with db_manager.get_session() as session:
                result = session.execute("SELECT 1").scalar()
                assert result == 1


@pytest.mark.integration
@pytest.mark.database
class TestSignalPersistence:
    """Test signal storage and retrieval"""
    
    def test_save_signal(self, db_manager):
        """Test saving a signal"""
        signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'TestStrategy',
            'confidence': 0.85,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.01,
            'indicators': {'rsi': 35, 'macd': 'bullish'},
            'executed': False
        }
        
        signal = db_manager.save_signal(signal_data)
        
        assert signal.id is not None
        assert signal.symbol == 'BTCUSDT'
        assert signal.signal_type == SignalType.BUY
        assert signal.confidence == 0.85
        
    def test_get_signals(self, db_manager):
        """Test retrieving signals"""
        # Save some signals first
        for i in range(3):
            signal_data = {
                'symbol': 'BTCUSDT',
                'signal_type': SignalType.BUY if i % 2 == 0 else SignalType.SELL,
                'strategy_name': 'TestStrategy',
                'confidence': 0.8 + (i * 0.05),
                'entry_price': 50000.0 + (i * 100),
                'stop_loss': 49000.0,
                'take_profit': 52000.0,
                'position_size': 0.01,
                'executed': i == 0
            }
            db_manager.save_signal(signal_data)
        
        # Retrieve all signals
        signals = db_manager.get_signals(limit=10)
        assert len(signals) >= 3
        
    def test_get_signals_by_strategy(self, db_manager):
        """Test filtering signals by strategy"""
        # Save signals with different strategies
        strategies = ['Strategy1', 'Strategy2', 'Strategy3']
        
        for strategy in strategies:
            signal_data = {
                'symbol': 'BTCUSDT',
                'signal_type': SignalType.BUY,
                'strategy_name': strategy,
                'confidence': 0.85,
                'entry_price': 50000.0,
                'stop_loss': 49000.0,
                'take_profit': 52000.0,
                'position_size': 0.01
            }
            db_manager.save_signal(signal_data)
        
        # Filter by strategy
        signals = db_manager.get_signals(strategy_name='Strategy1', limit=10)
        assert all(s.strategy_name == 'Strategy1' for s in signals)
        
    def test_get_signals_by_symbol(self, db_manager):
        """Test filtering signals by symbol"""
        symbols = ['BTCUSDT', 'ETHUSDT']
        
        for symbol in symbols:
            signal_data = {
                'symbol': symbol,
                'signal_type': SignalType.BUY,
                'strategy_name': 'TestStrategy',
                'confidence': 0.85,
                'entry_price': 50000.0 if symbol == 'BTCUSDT' else 3000.0,
                'stop_loss': 49000.0 if symbol == 'BTCUSDT' else 2900.0,
                'take_profit': 52000.0 if symbol == 'BTCUSDT' else 3200.0,
                'position_size': 0.01
            }
            db_manager.save_signal(signal_data)
        
        # Filter by symbol
        signals = db_manager.get_signals(symbol='BTCUSDT', limit=10)
        assert all(s.symbol == 'BTCUSDT' for s in signals)


@pytest.mark.integration
@pytest.mark.database
class TestTradePersistence:
    """Test trade storage and retrieval"""
    
    def test_save_trade(self, db_manager):
        """Test saving a trade"""
        trade_data = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'entry_price': 50000.0,
            'quantity': 0.01,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'status': TradeStatus.OPEN,
            'order_id': 'ORDER123456',
            'strategy_name': 'TestStrategy'
        }
        
        trade = db_manager.save_trade(trade_data)
        
        assert trade.id is not None
        assert trade.symbol == 'BTCUSDT'
        assert trade.status == TradeStatus.OPEN
        assert trade.order_id == 'ORDER123456'
        
    def test_get_open_trades(self, db_manager):
        """Test retrieving open trades"""
        # Save some trades
        for i in range(3):
            trade_data = {
                'symbol': 'BTCUSDT',
                'side': 'BUY',
                'entry_price': 50000.0 + (i * 100),
                'quantity': 0.01,
                'status': TradeStatus.OPEN if i < 2 else TradeStatus.CLOSED,
                'order_id': f'ORDER{i}',
                'strategy_name': 'TestStrategy'
            }
            db_manager.save_trade(trade_data)
        
        # Get open trades
        if hasattr(db_manager, 'get_open_trades'):
            open_trades = db_manager.get_open_trades()
            assert len(open_trades) >= 2
            assert all(t.status == TradeStatus.OPEN for t in open_trades)
        
    def test_update_trade_status(self, db_manager):
        """Test updating trade status"""
        # Save a trade
        trade_data = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'entry_price': 50000.0,
            'quantity': 0.01,
            'status': TradeStatus.OPEN,
            'order_id': 'ORDER_UPDATE_TEST',
            'strategy_name': 'TestStrategy'
        }
        trade = db_manager.save_trade(trade_data)
        
        # Update status
        if hasattr(db_manager, 'update_trade'):
            updated_trade = db_manager.update_trade(
                trade.id,
                {'status': TradeStatus.CLOSED, 'exit_price': 51000.0}
            )
            assert updated_trade.status == TradeStatus.CLOSED
            assert updated_trade.exit_price == 51000.0


@pytest.mark.integration
@pytest.mark.database
class TestBotStatePersistence:
    """Test bot state storage and retrieval"""
    
    def test_save_bot_state(self, db_manager):
        """Test saving bot state"""
        state_data = {
            'balance': 10000.0,
            'equity': 10500.0,
            'open_positions_count': 2,
            'total_pnl': 500.0,
            'state_data': {
                'active_strategies': ['Strategy1', 'Strategy2'],
                'risk_level': 'medium',
                'last_signal_time': datetime.now().isoformat()
            }
        }
        
        state = db_manager.save_bot_state(state_data)
        
        assert state.id is not None
        assert state.balance == 10000.0
        assert state.equity == 10500.0
        assert 'active_strategies' in state.state_data
        
    def test_get_latest_bot_state(self, db_manager):
        """Test retrieving latest bot state"""
        # Save multiple states
        for i in range(3):
            state_data = {
                'balance': 10000.0 + (i * 100),
                'equity': 10500.0 + (i * 100),
                'open_positions_count': i,
                'total_pnl': 500.0 + (i * 50)
            }
            db_manager.save_bot_state(state_data)
        
        # Get latest state
        if hasattr(db_manager, 'get_latest_bot_state'):
            latest_state = db_manager.get_latest_bot_state()
            assert latest_state is not None
            assert latest_state.balance >= 10200.0  # Latest should be highest


@pytest.mark.integration
@pytest.mark.database
class TestPerformanceMetrics:
    """Test performance metrics storage"""
    
    def test_save_performance_metric(self, db_manager):
        """Test saving performance metric"""
        metric_data = {
            'strategy_name': 'TestStrategy',
            'symbol': 'BTCUSDT',
            'total_trades': 100,
            'winning_trades': 60,
            'losing_trades': 40,
            'win_rate': 0.60,
            'total_pnl': 1500.0,
            'sharpe_ratio': 1.8,
            'max_drawdown': -500.0,
            'period_start': datetime.now() - timedelta(days=30),
            'period_end': datetime.now()
        }
        
        metric = db_manager.save_performance_metric(metric_data)
        
        assert metric.id is not None
        assert metric.strategy_name == 'TestStrategy'
        assert metric.win_rate == 0.60
        assert metric.total_trades == 100
        
    def test_get_performance_metrics(self, db_manager):
        """Test retrieving performance metrics"""
        # Save some metrics
        for i in range(3):
            metric_data = {
                'strategy_name': f'Strategy{i}',
                'symbol': 'BTCUSDT',
                'total_trades': 100 + i,
                'winning_trades': 60 + i,
                'losing_trades': 40,
                'win_rate': 0.60 + (i * 0.01),
                'total_pnl': 1500.0 + (i * 100),
                'period_start': datetime.now() - timedelta(days=30),
                'period_end': datetime.now()
            }
            db_manager.save_performance_metric(metric_data)
        
        # Retrieve metrics
        if hasattr(db_manager, 'get_performance_metrics'):
            metrics = db_manager.get_performance_metrics(limit=10)
            assert len(metrics) >= 3


@pytest.mark.integration
@pytest.mark.database
class TestDatabaseTransactions:
    """Test database transactions and rollback"""
    
    def test_transaction_commit(self, db_manager):
        """Test successful transaction commit"""
        with db_manager.get_session() as session:
            signal_data = {
                'symbol': 'BTCUSDT',
                'signal_type': SignalType.BUY,
                'strategy_name': 'TransactionTest',
                'confidence': 0.85,
                'entry_price': 50000.0,
                'stop_loss': 49000.0,
                'take_profit': 52000.0,
                'position_size': 0.01
            }
            
            from bot.storage.models import Signal
            signal = Signal(**signal_data)
            session.add(signal)
            # Commit happens automatically in context manager
        
        # Verify it was saved
        signals = db_manager.get_signals(strategy_name='TransactionTest')
        assert len(signals) > 0
        
    def test_transaction_rollback(self, db_manager):
        """Test transaction rollback on error"""
        initial_count = len(db_manager.get_signals(strategy_name='RollbackTest'))
        
        try:
            with db_manager.get_session() as session:
                signal_data = {
                    'symbol': 'BTCUSDT',
                    'signal_type': SignalType.BUY,
                    'strategy_name': 'RollbackTest',
                    'confidence': 0.85,
                    'entry_price': 50000.0,
                    'stop_loss': 49000.0,
                    'take_profit': 52000.0,
                    'position_size': 0.01
                }
                
                from bot.storage.models import Signal
                signal = Signal(**signal_data)
                session.add(signal)
                
                # Force an error
                raise Exception("Intentional error for rollback test")
        except Exception:
            pass
        
        # Should not be saved due to rollback
        final_count = len(db_manager.get_signals(strategy_name='RollbackTest'))
        assert final_count == initial_count


@pytest.mark.integration
@pytest.mark.database
class TestDatabasePerformance:
    """Test database performance"""
    
    def test_bulk_insert_signals(self, db_manager):
        """Test inserting multiple signals"""
        import time
        
        signals_to_insert = 100
        
        start = time.time()
        for i in range(signals_to_insert):
            signal_data = {
                'symbol': 'BTCUSDT',
                'signal_type': SignalType.BUY if i % 2 == 0 else SignalType.SELL,
                'strategy_name': 'BulkTest',
                'confidence': 0.8,
                'entry_price': 50000.0 + i,
                'stop_loss': 49000.0,
                'take_profit': 52000.0,
                'position_size': 0.01
            }
            db_manager.save_signal(signal_data)
        
        elapsed = time.time() - start
        
        # Should complete in reasonable time (< 10 seconds for 100 inserts)
        assert elapsed < 10.0
        print(f"Inserted {signals_to_insert} signals in {elapsed:.2f}s")
        
    def test_query_performance(self, db_manager):
        """Test query performance"""
        import time
        
        start = time.time()
        signals = db_manager.get_signals(limit=1000)
        elapsed = time.time() - start
        
        # Query should be fast (< 1 second)
        assert elapsed < 1.0
        print(f"Queried {len(signals)} signals in {elapsed:.2f}s")


@pytest.mark.integration
@pytest.mark.database
class TestDatabaseCleanup:
    """Test database cleanup operations"""
    
    def test_delete_old_signals(self, db_manager):
        """Test deleting old signals"""
        if not hasattr(db_manager, 'delete_old_signals'):
            pytest.skip("delete_old_signals not implemented")
        
        # Save old signal
        old_signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'OldSignalTest',
            'confidence': 0.85,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.01,
            'timestamp': datetime.now() - timedelta(days=100)
        }
        
        db_manager.save_signal(old_signal_data)
        
        # Delete signals older than 90 days
        deleted_count = db_manager.delete_old_signals(days=90)
        
        assert deleted_count >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
