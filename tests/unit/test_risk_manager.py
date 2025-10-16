"""
Unit tests for RiskManager
"""
import pytest
from decimal import Decimal
from bot.core.risk_manager import RiskManager


@pytest.fixture
def risk_manager():
    return RiskManager()


def test_calculate_position_size(risk_manager):
    """Test position size calculation"""
    balance = 1000.0
    entry_price = 50000.0
    stop_loss_price = 49000.0
    
    position_size = risk_manager.calculate_position_size(
        balance=balance,
        entry_price=entry_price,
        stop_loss_price=stop_loss_price,
        risk_percentage=1.0
    )
    
    # Risk amount = 1000 * 0.01 = 10
    # Stop distance = 50000 - 49000 = 1000
    # Position size = 10 / 1000 = 0.01
    assert position_size == 0.01


def test_calculate_kelly_criterion(risk_manager):
    """Test Kelly Criterion calculation"""
    win_rate = 0.6
    avg_win = 100.0
    avg_loss = 50.0
    
    kelly = risk_manager.calculate_kelly_criterion(win_rate, avg_win, avg_loss)
    
    # R = 100 / 50 = 2
    # Kelly = 0.6 - (0.4 / 2) = 0.4
    # Quarter Kelly = 0.4 * 0.25 = 0.1
    assert kelly == pytest.approx(0.1, rel=1e-2)


def test_daily_loss_limit(risk_manager):
    """Test daily loss limit check"""
    # Simulate losses
    risk_manager.update_daily_loss(-3.0)
    assert risk_manager._check_daily_loss_limit() is True
    
    # Exceed limit
    risk_manager.update_daily_loss(-3.0)
    assert risk_manager._check_daily_loss_limit() is False


def test_position_management(risk_manager):
    """Test position tracking"""
    symbol = "BTCUSDT"
    position_data = {"entry_price": 50000, "quantity": 0.01}
    
    # Add position
    risk_manager.add_position(symbol, position_data)
    assert symbol in risk_manager.active_positions
    
    # Remove position
    risk_manager.remove_position(symbol)
    assert symbol not in risk_manager.active_positions
