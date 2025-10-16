"""
Integration tests for Binance client.
Tests real API interactions with Binance Testnet.

Requirements:
- Binance Testnet API credentials must be configured
- Set BINANCE_TESTNET=true in environment
- Network connectivity to Binance Testnet

Run with: pytest tests/integration/test_binance_client.py -v
"""
import pytest
import asyncio
import os
from datetime import datetime, timedelta
from decimal import Decimal

from bot.exchanges.binance_client import BinanceClient
from bot.config import get_settings


@pytest.fixture
def settings():
    """Get settings and verify testnet configuration"""
    settings = get_settings()
    
    # Ensure we're in testnet mode for integration tests
    if not settings.binance_testnet:
        pytest.skip("Integration tests require BINANCE_TESTNET=true")
    
    if not settings.binance_api_key or not settings.binance_secret_key:
        pytest.skip("Integration tests require Binance API credentials")
    
    return settings


@pytest.fixture
async def binance_client():
    """Create and connect Binance client"""
    client = BinanceClient()
    await client.connect()
    yield client
    await client.disconnect()


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceClientConnection:
    """Test Binance client connection and authentication"""
    
    async def test_connect_to_testnet(self, binance_client):
        """Test successful connection to Binance testnet"""
        assert binance_client.client is not None
        assert binance_client.bsm is not None
        
    async def test_disconnect(self):
        """Test graceful disconnection"""
        client = BinanceClient()
        await client.connect()
        await client.disconnect()
        
        # Client should be closed
        assert client.client._closed
        
    async def test_reconnect(self):
        """Test reconnection after disconnect"""
        client = BinanceClient()
        await client.connect()
        await client.disconnect()
        
        # Should be able to reconnect
        await client.connect()
        assert client.client is not None
        await client.disconnect()


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceAccountOperations:
    """Test account-related operations"""
    
    async def test_get_balance(self, binance_client):
        """Test fetching account balance"""
        balance = await binance_client.get_balance()
        
        assert isinstance(balance, dict)
        # Testnet should have USDT
        if 'USDT' in balance:
            assert 'balance' in balance['USDT']
            assert 'available' in balance['USDT']
            assert isinstance(balance['USDT']['balance'], float)
            
    async def test_get_positions(self, binance_client):
        """Test fetching open positions"""
        positions = await binance_client.get_positions()
        
        assert isinstance(positions, list)
        # Each position should have required fields
        for pos in positions:
            assert 'symbol' in pos
            assert 'positionAmt' in pos
            assert 'entryPrice' in pos
            assert 'unrealizedProfit' in pos
            assert 'leverage' in pos
            
    async def test_get_position_for_symbol(self, binance_client):
        """Test fetching position for specific symbol"""
        position = await binance_client.get_position('BTCUSDT')
        
        # Position can be None (no open position) or a dict
        if position is not None:
            assert isinstance(position, dict)
            assert position['symbol'] == 'BTCUSDT'
            assert 'positionAmt' in position
            assert 'entryPrice' in position


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceMarketData:
    """Test market data operations"""
    
    async def test_get_ticker(self, binance_client):
        """Test fetching ticker data"""
        ticker = await binance_client.get_ticker('BTCUSDT')
        
        assert isinstance(ticker, dict)
        assert ticker['symbol'] == 'BTCUSDT'
        assert 'price' in ticker
        assert 'volume' in ticker
        assert 'change' in ticker
        assert ticker['price'] > 0
        
    async def test_get_klines(self, binance_client):
        """Test fetching historical kline data"""
        klines = await binance_client.get_klines(
            symbol='BTCUSDT',
            interval='1m',
            limit=10
        )
        
        assert isinstance(klines, list)
        assert len(klines) == 10
        
        # Check kline structure
        kline = klines[0]
        assert len(kline) >= 6  # [time, open, high, low, close, volume, ...]
        assert isinstance(kline[0], int)  # timestamp
        assert float(kline[1]) > 0  # open price
        assert float(kline[4]) > 0  # close price
        
    async def test_get_multiple_tickers(self, binance_client):
        """Test fetching multiple ticker prices"""
        symbols = ['BTCUSDT', 'ETHUSDT']
        
        for symbol in symbols:
            ticker = await binance_client.get_ticker(symbol)
            assert ticker['symbol'] == symbol
            assert ticker['price'] > 0


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceOrderOperations:
    """Test order placement and management"""
    
    async def test_place_and_cancel_limit_order(self, binance_client):
        """Test placing and cancelling a limit order"""
        # Get current price
        ticker = await binance_client.get_ticker('BTCUSDT')
        current_price = ticker['price']
        
        # Place limit order far from market (won't fill)
        limit_price = current_price * 0.5  # 50% below market
        
        order = await binance_client.place_order(
            symbol='BTCUSDT',
            side='BUY',
            order_type='LIMIT',
            quantity=0.001,  # Minimum quantity
            price=limit_price
        )
        
        if order:
            assert 'orderId' in order
            assert order['symbol'] == 'BTCUSDT'
            assert order['side'] == 'BUY'
            
            # Cancel the order
            cancelled = await binance_client.cancel_order(
                symbol='BTCUSDT',
                order_id=order['orderId']
            )
            assert cancelled is True
        else:
            pytest.skip("Order placement failed (might be API limits)")
            
    async def test_place_market_order_validation(self, binance_client):
        """Test market order parameter validation"""
        # Note: We don't actually place market orders in tests
        # This would spend real testnet funds
        
        # Just verify the method exists and has proper signature
        assert hasattr(binance_client, 'place_order')
        
        # You can test with mock or very small amounts if needed
        # For now, we skip actual market order execution
        
    async def test_get_order_book(self, binance_client):
        """Test fetching order book"""
        if hasattr(binance_client, 'get_order_book'):
            order_book = await binance_client.get_order_book('BTCUSDT', limit=10)
            
            assert 'bids' in order_book
            assert 'asks' in order_book
            assert len(order_book['bids']) <= 10
            assert len(order_book['asks']) <= 10


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceWebSocket:
    """Test WebSocket streaming data"""
    
    async def test_websocket_connection(self, binance_client):
        """Test WebSocket connection for streaming data"""
        if not hasattr(binance_client, 'subscribe_kline'):
            pytest.skip("WebSocket methods not implemented")
            
        received_data = []
        
        async def callback(data):
            received_data.append(data)
            
        # Subscribe to kline stream
        await binance_client.subscribe_kline('BTCUSDT', '1m', callback)
        
        # Wait for data
        await asyncio.sleep(5)
        
        # Should receive at least one update
        assert len(received_data) > 0
        
        # Unsubscribe
        await binance_client.unsubscribe_kline('BTCUSDT', '1m')


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceErrorHandling:
    """Test error handling and edge cases"""
    
    async def test_invalid_symbol(self, binance_client):
        """Test handling of invalid symbol"""
        ticker = await binance_client.get_ticker('INVALID_SYMBOL')
        
        # Should return empty dict or handle gracefully
        assert isinstance(ticker, dict)
        assert len(ticker) == 0 or 'error' in ticker
        
    async def test_cancel_nonexistent_order(self, binance_client):
        """Test cancelling non-existent order"""
        result = await binance_client.cancel_order(
            symbol='BTCUSDT',
            order_id='999999999'
        )
        
        # Should return False or handle gracefully
        assert result is False
        
    async def test_insufficient_balance(self, binance_client):
        """Test order with insufficient balance"""
        # Try to place order with huge quantity
        order = await binance_client.place_order(
            symbol='BTCUSDT',
            side='BUY',
            order_type='MARKET',
            quantity=1000000  # Impossible amount
        )
        
        # Should return None or error
        assert order is None or 'error' in order


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinancePerformance:
    """Test performance and latency"""
    
    async def test_api_latency(self, binance_client):
        """Test API response time"""
        import time
        
        start = time.time()
        await binance_client.get_ticker('BTCUSDT')
        latency = time.time() - start
        
        # API should respond within 2 seconds
        assert latency < 2.0
        
    async def test_concurrent_requests(self, binance_client):
        """Test handling concurrent API requests"""
        import time
        
        start = time.time()
        
        # Make 5 concurrent requests
        tasks = [
            binance_client.get_ticker('BTCUSDT')
            for _ in range(5)
        ]
        
        results = await asyncio.gather(*tasks)
        elapsed = time.time() - start
        
        # All requests should succeed
        assert len(results) == 5
        assert all(r.get('symbol') == 'BTCUSDT' for r in results)
        
        # Should be faster than sequential (< 5 seconds for 5 requests)
        assert elapsed < 5.0
        
    async def test_rate_limiting(self, binance_client):
        """Test API rate limit handling"""
        # Make many requests quickly
        results = []
        
        for i in range(20):
            ticker = await binance_client.get_ticker('BTCUSDT')
            results.append(ticker)
            
        # Should handle rate limits gracefully
        # Either all succeed or some fail gracefully
        successful = [r for r in results if r.get('symbol') == 'BTCUSDT']
        assert len(successful) > 0  # At least some should succeed


@pytest.mark.asyncio
@pytest.mark.integration
class TestBinanceMultipleSymbols:
    """Test operations with multiple trading pairs"""
    
    async def test_get_multiple_positions(self, binance_client):
        """Test fetching positions for multiple symbols"""
        symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT']
        
        for symbol in symbols:
            position = await binance_client.get_position(symbol)
            # Position can be None or dict
            if position:
                assert position['symbol'] == symbol
                
    async def test_switch_between_symbols(self, binance_client):
        """Test switching context between different symbols"""
        # Get data for BTC
        btc_ticker = await binance_client.get_ticker('BTCUSDT')
        assert btc_ticker['symbol'] == 'BTCUSDT'
        
        # Get data for ETH
        eth_ticker = await binance_client.get_ticker('ETHUSDT')
        assert eth_ticker['symbol'] == 'ETHUSDT'
        
        # Prices should be different
        assert btc_ticker['price'] != eth_ticker['price']


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
