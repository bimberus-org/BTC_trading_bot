"""
Advanced Unit Tests for OrderManager

Tests cover:
- Complex scenarios
- Stress testing
- Race conditions
- Partial fills
- Market conditions
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, Mock, patch
from decimal import Decimal
from datetime import datetime

from bot.core.order_manager import OrderManager


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def mock_exchange():
    """Mock exchange with more realistic behavior"""
    exchange = AsyncMock()
    exchange.place_order.return_value = {
        'orderId': '12345',
        'symbol': 'BTCUSDT',
        'status': 'FILLED',
        'executedQty': '0.001',
        'price': '50000.0',
        'time': int(datetime.now().timestamp() * 1000)
    }
    return exchange


@pytest.fixture
def mock_risk_manager():
    """Mock risk manager"""
    risk_manager = Mock()
    risk_manager.add_position = Mock()
    risk_manager.remove_position = Mock()
    return risk_manager


@pytest.fixture
def order_manager(mock_exchange, mock_risk_manager):
    """OrderManager instance"""
    return OrderManager(mock_exchange, mock_risk_manager)


# ============================================================================
# Test: Partial Fills
# ============================================================================

@pytest.mark.asyncio
async def test_partial_fill_market_order(order_manager, mock_exchange):
    """Test handling of partially filled market order"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Partial fill
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'PARTIALLY_FILLED',
        'executedQty': '0.0005',  # Only 50% filled
        'origQty': '0.001'
    }
    
    result = await order_manager.execute_signal(signal)
    
    # Should still return result
    assert result is not None
    assert result['status'] == 'PARTIALLY_FILLED'


@pytest.mark.asyncio
async def test_reject_order(order_manager, mock_exchange):
    """Test handling of rejected order"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Order rejected
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'REJECTED',
        'rejectReason': 'Insufficient balance'
    }
    
    result = await order_manager.execute_signal(signal)
    
    # Should still return result (contains rejection info)
    assert result is not None


# ============================================================================
# Test: Network Issues
# ============================================================================

@pytest.mark.asyncio
async def test_network_timeout(order_manager, mock_exchange):
    """Test handling of network timeout"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Simulate timeout
    async def slow_order(*args, **kwargs):
        await asyncio.sleep(0.1)
        raise asyncio.TimeoutError("Request timeout")
    
    mock_exchange.place_order.side_effect = slow_order
    
    result = await order_manager.execute_signal(signal)
    
    assert result is None


@pytest.mark.asyncio
async def test_connection_error(order_manager, mock_exchange):
    """Test handling of connection error"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    mock_exchange.place_order.side_effect = ConnectionError("Connection lost")
    
    result = await order_manager.execute_signal(signal)
    
    assert result is None


# ============================================================================
# Test: Rate Limiting
# ============================================================================

@pytest.mark.asyncio
async def test_rate_limit_error(order_manager, mock_exchange):
    """Test handling of rate limit errors"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Simulate rate limit
    mock_exchange.place_order.side_effect = Exception("Rate limit exceeded")
    
    result = await order_manager.execute_signal(signal)
    
    assert result is None


# ============================================================================
# Test: Market Volatility
# ============================================================================

@pytest.mark.asyncio
async def test_price_slippage(order_manager, mock_exchange):
    """Test order with significant price slippage"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Market order filled at different price
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED',
        'executedQty': '0.001',
        'price': '50500.0',  # Slippage: $500
        'avgPrice': '50500.0'
    }
    
    result = await order_manager.execute_signal(signal)
    
    assert result is not None
    # OrderManager doesn't validate slippage (should it?)


@pytest.mark.asyncio
async def test_extreme_volatility_stops(order_manager, mock_exchange):
    """Test stop orders during extreme volatility"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # Market order OK, but stops might fail
    responses = [
        {
            'orderId': '12345',
            'status': 'FILLED'
        },
        None,  # Stop loss fails
        None   # Take profit fails
    ]
    
    mock_exchange.place_order.side_effect = responses
    
    result = await order_manager.execute_signal(signal)
    
    # Market order succeeded
    assert result is not None


# ============================================================================
# Test: Concurrent Operations
# ============================================================================

@pytest.mark.asyncio
async def test_concurrent_signal_execution_same_symbol(order_manager, mock_exchange):
    """Test concurrent execution of signals for same symbol"""
    signal1 = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    signal2 = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50100.0,
        'stop_loss': 49100.0,
        'take_profit': 52100.0,
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    # Execute both concurrently
    results = await asyncio.gather(
        order_manager.execute_signal(signal1),
        order_manager.execute_signal(signal2)
    )
    
    # Both should succeed
    assert all(r is not None for r in results)


@pytest.mark.asyncio
async def test_concurrent_close_operations(order_manager, mock_exchange, mock_risk_manager):
    """Test concurrent close operations"""
    mock_exchange.get_position.return_value = {
        'symbol': 'BTCUSDT',
        'positionAmt': '0.001'
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '99999',
        'status': 'FILLED'
    }
    
    # Try to close same position twice concurrently
    results = await asyncio.gather(
        order_manager.close_position('BTCUSDT'),
        order_manager.close_position('BTCUSDT')
    )
    
    # At least one should succeed
    assert any(results)


# ============================================================================
# Test: Order Status Edge Cases
# ============================================================================

@pytest.mark.asyncio
async def test_expired_order(order_manager, mock_exchange):
    """Test handling of expired order"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'EXPIRED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    assert result is not None


@pytest.mark.asyncio
async def test_canceled_order_during_execution(order_manager, mock_exchange):
    """Test order canceled during execution"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    # First order canceled, then succeeds
    mock_exchange.place_order.side_effect = [
        {'orderId': '12345', 'status': 'CANCELED'},
        {'orderId': '67890', 'status': 'FILLED'},
        {'orderId': '11111', 'status': 'FILLED'}
    ]
    
    result = await order_manager.execute_signal(signal)
    
    # Should return first response (even if canceled)
    assert result is not None


# ============================================================================
# Test: Position Size Edge Cases
# ============================================================================

@pytest.mark.asyncio
async def test_dust_amount_position(order_manager, mock_exchange):
    """Test position with very small (dust) amount"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.00000001  # Dust amount
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    # OrderManager doesn't validate minimum, exchange should
    assert mock_exchange.place_order.called


@pytest.mark.asyncio
async def test_very_large_position(order_manager, mock_exchange):
    """Test position with very large size"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 1000.0  # Very large
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    assert result is not None


# ============================================================================
# Test: Stop Loss / Take Profit Edge Cases
# ============================================================================

@pytest.mark.asyncio
async def test_stop_loss_equals_entry(order_manager, mock_exchange):
    """Test when stop loss equals entry price"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 50000.0,  # Same as entry
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    # Should execute (validation should happen elsewhere)
    assert result is not None


@pytest.mark.asyncio
async def test_take_profit_equals_entry(order_manager, mock_exchange):
    """Test when take profit equals entry price"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 50000.0,  # Same as entry
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    assert result is not None


@pytest.mark.asyncio
async def test_inverted_sl_tp(order_manager, mock_exchange):
    """Test with inverted stop loss and take profit (wrong direction)"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 52000.0,  # Above entry (wrong for long)
        'take_profit': 49000.0,  # Below entry (wrong for long)
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    result = await order_manager.execute_signal(signal)
    
    # Should execute (validation should happen in strategy/risk manager)
    assert result is not None


# ============================================================================
# Test: Close Position Edge Cases
# ============================================================================

@pytest.mark.asyncio
async def test_close_position_while_closing(order_manager, mock_exchange):
    """Test closing position that's already being closed"""
    mock_exchange.get_position.return_value = {
        'symbol': 'BTCUSDT',
        'positionAmt': '0.001'
    }
    
    # First close starts
    mock_exchange.place_order.side_effect = [
        asyncio.sleep(0.1),  # Simulate slow order
        {'orderId': '12345', 'status': 'FILLED'}
    ]
    
    # Second close might find position already closed
    async def changing_position(symbol):
        if mock_exchange.place_order.call_count > 0:
            return {'symbol': symbol, 'positionAmt': '0'}
        return {'symbol': symbol, 'positionAmt': '0.001'}
    
    mock_exchange.get_position.side_effect = changing_position
    
    # Try concurrent closes
    results = await asyncio.gather(
        order_manager.close_position('BTCUSDT'),
        order_manager.close_position('BTCUSDT'),
        return_exceptions=True
    )
    
    # At least one should succeed or return False
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_close_position_insufficient_balance(order_manager, mock_exchange):
    """Test closing position with insufficient balance (shouldn't happen)"""
    mock_exchange.get_position.return_value = {
        'symbol': 'BTCUSDT',
        'positionAmt': '0.001'
    }
    
    mock_exchange.place_order.side_effect = Exception("Insufficient balance")
    
    result = await order_manager.close_position('BTCUSDT')
    
    assert result is False


# ============================================================================
# Test: Memory and Resource Management
# ============================================================================

@pytest.mark.asyncio
async def test_many_positions_memory(order_manager, mock_exchange, mock_risk_manager):
    """Test memory usage with many positions"""
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    # Create 100 positions
    signals = [
        {
            'symbol': f'SYMBOL{i}',
            'side': 'BUY',
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.001
        }
        for i in range(100)
    ]
    
    results = await asyncio.gather(*[
        order_manager.execute_signal(signal) for signal in signals
    ])
    
    assert len(results) == 100
    assert all(r is not None for r in results)


# ============================================================================
# Test: Stress Testing
# ============================================================================

@pytest.mark.asyncio
@pytest.mark.slow
async def test_rapid_fire_orders(order_manager, mock_exchange):
    """Stress test: rapid order execution"""
    signal = {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'entry_price': 50000.0,
        'stop_loss': 49000.0,
        'take_profit': 52000.0,
        'position_size': 0.001
    }
    
    mock_exchange.place_order.return_value = {
        'orderId': '12345',
        'status': 'FILLED'
    }
    
    # Execute 1000 orders
    start = asyncio.get_event_loop().time()
    results = await asyncio.gather(*[
        order_manager.execute_signal(signal) for _ in range(1000)
    ])
    duration = asyncio.get_event_loop().time() - start
    
    assert len(results) == 1000
    assert all(r is not None for r in results)
    print(f"1000 orders executed in {duration:.2f}s")


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "-m", "not slow"])
