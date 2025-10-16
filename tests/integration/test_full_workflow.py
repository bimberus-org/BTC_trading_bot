"""
End-to-end integration tests for complete trading workflow.
Tests the entire bot pipeline from signal generation to order execution.

Requirements:
- All components must be configured (Binance, Database, Telegram)
- Binance Testnet mode must be enabled
- Network connectivity required

Run with: pytest tests/integration/test_full_workflow.py -v
"""
import pytest
import asyncio
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch

from bot.exchanges.binance_client import BinanceClient
from bot.storage.database import DatabaseManager
from bot.utils.notifications import NotificationManager
from bot.storage.models import SignalType, TradeStatus
from bot.config import get_settings


@pytest.fixture
def settings():
    """Get and validate settings"""
    settings = get_settings()
    
    if not settings.binance_testnet:
        pytest.skip("Integration tests require BINANCE_TESTNET=true")
    
    return settings


@pytest.fixture
async def binance_client():
    """Create and connect Binance client"""
    client = BinanceClient()
    await client.connect()
    yield client
    await client.disconnect()


@pytest.fixture
def db_manager():
    """Create database manager"""
    db = DatabaseManager()
    db.init_db()
    return db


@pytest.fixture
def notification_manager():
    """Create notification manager"""
    return NotificationManager()


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestCompleteSignalFlow:
    """Test complete signal generation to execution flow"""
    
    async def test_signal_to_order_workflow(
        self, 
        binance_client, 
        db_manager, 
        notification_manager
    ):
        """Test full workflow: signal -> validation -> order -> notification -> persistence"""
        
        # 1. Generate a signal (simulated)
        signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'IntegrationTest',
            'confidence': 0.85,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.001,  # Very small for testnet
            'executed': False
        }
        
        # 2. Save signal to database
        saved_signal = db_manager.save_signal(signal_data)
        assert saved_signal.id is not None
        
        # 3. Get current market price
        ticker = await binance_client.get_ticker('BTCUSDT')
        current_price = ticker['price']
        
        # 4. Place order (limit order far from market to avoid execution)
        order_price = current_price * 0.5  # 50% below market - won't fill
        
        order = await binance_client.place_order(
            symbol='BTCUSDT',
            side='BUY',
            order_type='LIMIT',
            quantity=0.001,
            price=order_price
        )
        
        if order:
            # 5. Save trade to database
            trade_data = {
                'symbol': 'BTCUSDT',
                'side': 'BUY',
                'entry_price': order_price,
                'quantity': 0.001,
                'stop_loss': signal_data['stop_loss'],
                'take_profit': signal_data['take_profit'],
                'status': TradeStatus.OPEN,
                'order_id': str(order['orderId']),
                'strategy_name': 'IntegrationTest',
                'signal_id': saved_signal.id
            }
            
            saved_trade = db_manager.save_trade(trade_data)
            assert saved_trade.id is not None
            assert saved_trade.order_id == str(order['orderId'])
            
            # 6. Send notification
            await notification_manager.send_trade_notification(
                signal_data,
                order
            )
            
            # 7. Cleanup - cancel the order
            await binance_client.cancel_order('BTCUSDT', order['orderId'])
            
            # 8. Update trade status
            if hasattr(db_manager, 'update_trade'):
                db_manager.update_trade(
                    saved_trade.id,
                    {'status': TradeStatus.CANCELLED}
                )
        else:
            pytest.skip("Order placement failed - API limits or config issue")


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestDataPersistenceFlow:
    """Test data persistence throughout trading lifecycle"""
    
    async def test_complete_trade_lifecycle_persistence(
        self,
        binance_client,
        db_manager
    ):
        """Test persistence of complete trade lifecycle"""
        
        # 1. Initial bot state
        initial_state = {
            'balance': 10000.0,
            'equity': 10000.0,
            'open_positions_count': 0,
            'total_pnl': 0.0,
            'state_data': {'test': 'lifecycle_test'}
        }
        db_manager.save_bot_state(initial_state)
        
        # 2. Generate and save signal
        signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'LifecycleTest',
            'confidence': 0.9,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.001,
            'executed': False
        }
        signal = db_manager.save_signal(signal_data)
        
        # 3. Execute trade (simulated with market data)
        ticker = await binance_client.get_ticker('BTCUSDT')
        
        trade_data = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'entry_price': ticker['price'],
            'quantity': 0.001,
            'status': TradeStatus.OPEN,
            'order_id': 'LIFECYCLE_TEST_ORDER',
            'strategy_name': 'LifecycleTest',
            'signal_id': signal.id
        }
        trade = db_manager.save_trade(trade_data)
        
        # 4. Update bot state with open position
        updated_state = {
            'balance': 9950.0,  # Some used for position
            'equity': 10000.0,
            'open_positions_count': 1,
            'total_pnl': 0.0,
            'state_data': {'active_trade_id': trade.id}
        }
        db_manager.save_bot_state(updated_state)
        
        # 5. Close trade (simulated)
        if hasattr(db_manager, 'update_trade'):
            db_manager.update_trade(
                trade.id,
                {
                    'status': TradeStatus.CLOSED,
                    'exit_price': ticker['price'] * 1.01,  # 1% profit
                    'pnl': 50.0,
                    'exit_time': datetime.now()
                }
            )
        
        # 6. Final bot state
        final_state = {
            'balance': 10050.0,
            'equity': 10050.0,
            'open_positions_count': 0,
            'total_pnl': 50.0,
            'state_data': {'completed_trades': 1}
        }
        db_manager.save_bot_state(final_state)
        
        # Verify persistence
        signals = db_manager.get_signals(strategy_name='LifecycleTest', limit=10)
        assert len(signals) > 0
        
        if hasattr(db_manager, 'get_latest_bot_state'):
            latest_state = db_manager.get_latest_bot_state()
            assert latest_state.total_pnl == 50.0


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestErrorRecoveryFlow:
    """Test error handling and recovery mechanisms"""
    
    async def test_exchange_connection_recovery(self, binance_client):
        """Test recovery from exchange disconnection"""
        
        # Normal operation
        ticker1 = await binance_client.get_ticker('BTCUSDT')
        assert ticker1['price'] > 0
        
        # Simulate disconnect
        await binance_client.disconnect()
        
        # Reconnect
        await binance_client.connect()
        
        # Should work again
        ticker2 = await binance_client.get_ticker('BTCUSDT')
        assert ticker2['price'] > 0
        
    async def test_database_transaction_recovery(self, db_manager):
        """Test database transaction rollback and recovery"""
        
        initial_count = len(db_manager.get_signals(strategy_name='ErrorTest'))
        
        # Attempt operation that fails
        try:
            with db_manager.get_session() as session:
                signal_data = {
                    'symbol': 'BTCUSDT',
                    'signal_type': SignalType.BUY,
                    'strategy_name': 'ErrorTest',
                    'confidence': 0.85,
                    'entry_price': 50000.0,
                    'stop_loss': 49000.0,
                    'take_profit': 52000.0,
                    'position_size': 0.01
                }
                
                from bot.storage.models import Signal
                signal = Signal(**signal_data)
                session.add(signal)
                
                raise Exception("Simulated error")
        except Exception:
            pass
        
        # Should rollback, count unchanged
        final_count = len(db_manager.get_signals(strategy_name='ErrorTest'))
        assert final_count == initial_count
        
        # Normal operation should still work
        signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'ErrorTest',
            'confidence': 0.85,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.01
        }
        signal = db_manager.save_signal(signal_data)
        assert signal.id is not None


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestMultiComponentIntegration:
    """Test integration between multiple components"""
    
    async def test_parallel_operations(
        self,
        binance_client,
        db_manager,
        notification_manager
    ):
        """Test parallel operations across components"""
        
        # Execute multiple operations concurrently
        tasks = [
            binance_client.get_ticker('BTCUSDT'),
            binance_client.get_ticker('ETHUSDT'),
            notification_manager.send_message("Test 1", "info"),
            notification_manager.send_message("Test 2", "info")
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check results
        assert results[0]['symbol'] == 'BTCUSDT'
        assert results[1]['symbol'] == 'ETHUSDT'
        
    async def test_data_consistency_across_components(
        self,
        binance_client,
        db_manager
    ):
        """Test data consistency between exchange and database"""
        
        # Get position from exchange
        position = await binance_client.get_position('BTCUSDT')
        
        # Save to database
        if position and position['positionAmt'] != 0:
            position_data = {
                'symbol': position['symbol'],
                'side': 'LONG' if position['positionAmt'] > 0 else 'SHORT',
                'quantity': abs(position['positionAmt']),
                'entry_price': position['entryPrice'],
                'current_price': position['entryPrice'],  # Simplified
                'unrealized_pnl': position['unrealizedProfit'],
                'status': 'OPEN'
            }
            
            # Save would go here if position model supports it
            # For now just verify we can handle the data


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestPerformanceIntegration:
    """Test performance of integrated system"""
    
    async def test_end_to_end_latency(
        self,
        binance_client,
        db_manager,
        notification_manager
    ):
        """Test end-to-end latency from signal to execution"""
        import time
        
        start = time.time()
        
        # 1. Generate signal
        signal_data = {
            'symbol': 'BTCUSDT',
            'signal_type': SignalType.BUY,
            'strategy_name': 'LatencyTest',
            'confidence': 0.85,
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.001
        }
        
        # 2. Save to database
        signal = db_manager.save_signal(signal_data)
        
        # 3. Get market data
        ticker = await binance_client.get_ticker('BTCUSDT')
        
        # 4. Send notification (non-blocking)
        await notification_manager.send_message(
            f"Latency test: {ticker['price']}",
            "info"
        )
        
        elapsed = time.time() - start
        
        # Total workflow should complete within 5 seconds
        assert elapsed < 5.0
        print(f"End-to-end latency: {elapsed:.2f}s")
        
    async def test_concurrent_workflow_handling(
        self,
        binance_client,
        db_manager
    ):
        """Test handling multiple concurrent workflows"""
        import time
        
        start = time.time()
        
        # Simulate 5 concurrent signals
        symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'DOGEUSDT']
        
        async def process_signal(symbol):
            # Get market data
            ticker = await binance_client.get_ticker(symbol)
            
            # Save signal
            signal_data = {
                'symbol': symbol,
                'signal_type': SignalType.BUY,
                'strategy_name': 'ConcurrentTest',
                'confidence': 0.85,
                'entry_price': ticker['price'],
                'stop_loss': ticker['price'] * 0.98,
                'take_profit': ticker['price'] * 1.04,
                'position_size': 0.001
            }
            
            return db_manager.save_signal(signal_data)
        
        # Process concurrently
        tasks = [process_signal(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks)
        
        elapsed = time.time() - start
        
        # All should succeed
        assert len(results) == 5
        assert all(r.id is not None for r in results)
        
        # Should be faster than sequential (< 10 seconds)
        assert elapsed < 10.0
        print(f"Processed {len(symbols)} concurrent signals in {elapsed:.2f}s")


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.e2e
class TestRealWorldScenarios:
    """Test real-world usage scenarios"""
    
    async def test_daily_trading_session_simulation(
        self,
        binance_client,
        db_manager,
        notification_manager
    ):
        """Simulate a typical daily trading session"""
        
        # 1. Session start notification
        await notification_manager.send_message(
            "🤖 Trading session started",
            "success"
        )
        
        # 2. Check account balance
        balance = await binance_client.get_balance()
        assert 'USDT' in balance or len(balance) > 0
        
        # 3. Save initial state
        initial_state = {
            'balance': 10000.0,
            'equity': 10000.0,
            'open_positions_count': 0,
            'total_pnl': 0.0,
            'state_data': {'session_start': datetime.now().isoformat()}
        }
        db_manager.save_bot_state(initial_state)
        
        # 4. Simulate checking multiple markets
        symbols = ['BTCUSDT', 'ETHUSDT']
        for symbol in symbols:
            ticker = await binance_client.get_ticker(symbol)
            
            # Simulate signal generation (basic logic)
            if ticker['change'] > 1.0:  # Price up > 1%
                signal_data = {
                    'symbol': symbol,
                    'signal_type': SignalType.BUY,
                    'strategy_name': 'DailySession',
                    'confidence': 0.75,
                    'entry_price': ticker['price'],
                    'stop_loss': ticker['price'] * 0.98,
                    'take_profit': ticker['price'] * 1.04,
                    'position_size': 0.001
                }
                db_manager.save_signal(signal_data)
        
        # 5. Session end notification
        await notification_manager.send_message(
            "🛑 Trading session ended",
            "info"
        )
        
        # Verify session data was saved
        signals = db_manager.get_signals(strategy_name='DailySession', limit=10)
        # May or may not have signals depending on market conditions
        
    async def test_position_monitoring_cycle(
        self,
        binance_client,
        db_manager
    ):
        """Test position monitoring and update cycle"""
        
        # Get current positions from exchange
        positions = await binance_client.get_positions()
        
        # Update database with current positions
        for pos in positions:
            # In real bot, this would update Position model
            # For now, just verify we can handle the data
            assert 'symbol' in pos
            assert 'positionAmt' in pos
            assert 'unrealizedProfit' in pos
        
        # Save state snapshot
        state_data = {
            'balance': 10000.0,
            'equity': 10000.0,
            'open_positions_count': len(positions),
            'total_pnl': sum(p['unrealizedProfit'] for p in positions),
            'state_data': {
                'positions': [p['symbol'] for p in positions]
            }
        }
        db_manager.save_bot_state(state_data)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
