"""
Unit tests for TrendFollowingStrategy
"""
import pytest
import pandas as pd
from bot.strategies.trend_following import TrendFollowingStrategy


@pytest.fixture
def strategy():
    return TrendFollowingStrategy(symbol="BTCUSDT", interval="5m")


@pytest.mark.asyncio
async def test_calculate_indicators(strategy):
    """Test indicator calculation"""
    # Create sample data
    data = {
        'timestamp': range(100),
        'open': [50000 + i * 10 for i in range(100)],
        'high': [50100 + i * 10 for i in range(100)],
        'low': [49900 + i * 10 for i in range(100)],
        'close': [50000 + i * 10 for i in range(100)],
        'volume': [100] * 100
    }
    df = pd.DataFrame(data)
    
    # Calculate indicators
    df = strategy._calculate_indicators(df)
    
    # Check indicators exist
    assert 'fast_ema' in df.columns
    assert 'slow_ema' in df.columns
    assert 'rsi' in df.columns
    assert 'atr' in df.columns
    
    # Check values are valid
    assert not df['fast_ema'].isna().all()
    assert not df['rsi'].isna().all()


def test_stop_loss_calculation(strategy):
    """Test stop loss calculation"""
    entry_price = 50000.0
    atr = 500.0
    
    # Long position
    stop_loss_long = strategy.calculate_stop_loss(entry_price, 'BUY', atr)
    assert stop_loss_long < entry_price
    assert stop_loss_long == entry_price - (atr * 2)
    
    # Short position
    stop_loss_short = strategy.calculate_stop_loss(entry_price, 'SELL', atr)
    assert stop_loss_short > entry_price
    assert stop_loss_short == entry_price + (atr * 2)


def test_take_profit_calculation(strategy):
    """Test take profit calculation"""
    entry_price = 50000.0
    risk = 1000.0
    
    # Long position
    tp_long = strategy.calculate_take_profit(entry_price, 'BUY', risk)
    assert tp_long > entry_price
    assert tp_long == entry_price + (risk * 2)
    
    # Short position
    tp_short = strategy.calculate_take_profit(entry_price, 'SELL', risk)
    assert tp_short < entry_price
    assert tp_short == entry_price - (risk * 2)
