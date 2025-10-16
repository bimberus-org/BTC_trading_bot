"""
Integration tests for Telegram notifications.
Tests real Telegram bot interactions.

Requirements:
- Telegram bot token must be configured
- Telegram chat ID must be configured
- Network connectivity to Telegram API

Run with: pytest tests/integration/test_telegram_notifications.py -v
"""
import pytest
import asyncio
from datetime import datetime

from bot.utils.notifications import NotificationManager
from bot.config import get_settings


@pytest.fixture
def settings():
    """Get settings and verify Telegram configuration"""
    settings = get_settings()
    
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        pytest.skip("Integration tests require Telegram credentials")
    
    return settings


@pytest.fixture
def notification_manager(settings):
    """Create NotificationManager instance"""
    return NotificationManager()


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramNotificationBasics:
    """Test basic Telegram notification functionality"""
    
    async def test_send_info_message(self, notification_manager):
        """Test sending info message"""
        message = f"Test info message - {datetime.now().isoformat()}"
        
        # Should not raise exception
        await notification_manager.send_message(message, priority="info")
        
        # Give Telegram API time to process
        await asyncio.sleep(1)
        
    async def test_send_warning_message(self, notification_manager):
        """Test sending warning message"""
        message = f"Test warning message - {datetime.now().isoformat()}"
        await notification_manager.send_message(message, priority="warning")
        await asyncio.sleep(1)
        
    async def test_send_error_message(self, notification_manager):
        """Test sending error message"""
        message = f"Test error message - {datetime.now().isoformat()}"
        await notification_manager.send_message(message, priority="error")
        await asyncio.sleep(1)
        
    async def test_send_success_message(self, notification_manager):
        """Test sending success message"""
        message = f"Test success message - {datetime.now().isoformat()}"
        await notification_manager.send_message(message, priority="success")
        await asyncio.sleep(1)


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramTradeNotifications:
    """Test trade-specific notification functionality"""
    
    async def test_send_trade_notification(self, notification_manager):
        """Test sending trade execution notification"""
        signal = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.01
        }
        
        order = {
            'orderId': '12345678',
            'symbol': 'BTCUSDT',
            'status': 'FILLED'
        }
        
        await notification_manager.send_trade_notification(signal, order)
        await asyncio.sleep(1)
        
    async def test_send_multiple_trade_notifications(self, notification_manager):
        """Test sending multiple trade notifications"""
        trades = [
            {
                'signal': {
                    'symbol': 'BTCUSDT',
                    'side': 'BUY',
                    'entry_price': 50000.0,
                    'stop_loss': 49000.0,
                    'take_profit': 52000.0,
                    'position_size': 0.01
                },
                'order': {'orderId': '111', 'status': 'FILLED'}
            },
            {
                'signal': {
                    'symbol': 'ETHUSDT',
                    'side': 'SELL',
                    'entry_price': 3000.0,
                    'stop_loss': 3100.0,
                    'take_profit': 2800.0,
                    'position_size': 0.1
                },
                'order': {'orderId': '222', 'status': 'FILLED'}
            }
        ]
        
        for trade in trades:
            await notification_manager.send_trade_notification(
                trade['signal'], 
                trade['order']
            )
            await asyncio.sleep(1)


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramErrorNotifications:
    """Test error notification functionality"""
    
    async def test_send_error_notification(self, notification_manager):
        """Test sending error notification"""
        context = "Order Execution"
        error = "Insufficient balance to place order"
        
        await notification_manager.send_error(context, error)
        await asyncio.sleep(1)
        
    async def test_send_critical_alert(self, notification_manager):
        """Test sending critical alert"""
        if not hasattr(notification_manager, 'send_critical_alert'):
            pytest.skip("send_critical_alert not implemented")
            
        alert = "Exchange connection lost!"
        await notification_manager.send_critical_alert(alert)
        await asyncio.sleep(1)


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramMessageFormatting:
    """Test message formatting and special characters"""
    
    async def test_html_formatting(self, notification_manager):
        """Test HTML formatted message"""
        message = "<b>Bold</b> <i>Italic</i> <code>Code</code>"
        await notification_manager.send_message(message, priority="info")
        await asyncio.sleep(1)
        
    async def test_special_characters(self, notification_manager):
        """Test message with special characters"""
        message = "Test with special chars: & < > \" ' $ % #"
        await notification_manager.send_message(message, priority="info")
        await asyncio.sleep(1)
        
    async def test_long_message(self, notification_manager):
        """Test sending long message"""
        message = "Long message: " + "x" * 500
        await notification_manager.send_message(message, priority="info")
        await asyncio.sleep(1)
        
    async def test_multiline_message(self, notification_manager):
        """Test multiline message"""
        message = """Line 1
Line 2
Line 3
Line 4"""
        await notification_manager.send_message(message, priority="info")
        await asyncio.sleep(1)


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramPerformance:
    """Test notification performance"""
    
    async def test_message_latency(self, notification_manager):
        """Test message sending latency"""
        import time
        
        start = time.time()
        await notification_manager.send_message("Latency test", priority="info")
        latency = time.time() - start
        
        # Should send within 3 seconds
        assert latency < 3.0
        
    async def test_concurrent_messages(self, notification_manager):
        """Test sending multiple messages concurrently"""
        messages = [
            f"Concurrent message {i}" for i in range(5)
        ]
        
        tasks = [
            notification_manager.send_message(msg, priority="info")
            for msg in messages
        ]
        
        # All should complete without errors
        await asyncio.gather(*tasks)
        
    async def test_rate_limiting(self, notification_manager):
        """Test handling of rate limits"""
        # Send many messages quickly
        for i in range(20):
            await notification_manager.send_message(
                f"Rate limit test {i}", 
                priority="info"
            )
            await asyncio.sleep(0.1)  # Small delay to avoid instant rate limit


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramErrorHandling:
    """Test error handling in notifications"""
    
    async def test_invalid_message_format(self, notification_manager):
        """Test handling of invalid message format"""
        # Invalid HTML
        message = "<b>Unclosed tag"
        
        # Should handle gracefully without raising exception
        try:
            await notification_manager.send_message(message, priority="info")
            await asyncio.sleep(1)
        except Exception as e:
            pytest.fail(f"Should handle invalid format gracefully: {e}")
            
    async def test_empty_message(self, notification_manager):
        """Test handling of empty message"""
        message = ""
        
        # Should handle gracefully
        try:
            await notification_manager.send_message(message, priority="info")
            await asyncio.sleep(1)
        except Exception as e:
            pytest.fail(f"Should handle empty message gracefully: {e}")
            
    async def test_none_message(self, notification_manager):
        """Test handling of None message"""
        # Should handle gracefully
        try:
            await notification_manager.send_message(None, priority="info")
            await asyncio.sleep(1)
        except (Exception, TypeError):
            # Expected to fail with TypeError, but should not crash app
            pass


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramBotStatus:
    """Test Telegram bot status and connectivity"""
    
    async def test_bot_initialized(self, notification_manager):
        """Test that bot is properly initialized"""
        assert notification_manager.telegram_bot is not None
        assert notification_manager.settings.telegram_chat_id is not None
        
    async def test_get_bot_info(self, notification_manager):
        """Test getting bot information"""
        if notification_manager.telegram_bot:
            bot_info = await notification_manager.telegram_bot.get_me()
            
            assert bot_info.username is not None
            assert bot_info.id is not None
            
    async def test_check_chat_exists(self, notification_manager):
        """Test checking if chat exists and is accessible"""
        if notification_manager.telegram_bot:
            try:
                chat = await notification_manager.telegram_bot.get_chat(
                    chat_id=notification_manager.settings.telegram_chat_id
                )
                assert chat is not None
            except Exception as e:
                pytest.fail(f"Chat not accessible: {e}")


@pytest.mark.asyncio
@pytest.mark.integration
class TestTelegramIntegrationScenarios:
    """Test real-world integration scenarios"""
    
    async def test_trading_session_notifications(self, notification_manager):
        """Test complete trading session notification flow"""
        # Session start
        await notification_manager.send_message(
            "🤖 Trading bot started",
            priority="success"
        )
        await asyncio.sleep(1)
        
        # Signal detected
        await notification_manager.send_message(
            "📊 Trading signal detected: BUY BTCUSDT",
            priority="info"
        )
        await asyncio.sleep(1)
        
        # Trade executed
        signal = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'entry_price': 50000.0,
            'stop_loss': 49000.0,
            'take_profit': 52000.0,
            'position_size': 0.01
        }
        order = {'orderId': '123456', 'status': 'FILLED'}
        await notification_manager.send_trade_notification(signal, order)
        await asyncio.sleep(1)
        
        # Session end
        await notification_manager.send_message(
            "🛑 Trading bot stopped",
            priority="info"
        )
        await asyncio.sleep(1)
        
    async def test_error_recovery_notifications(self, notification_manager):
        """Test error and recovery notification flow"""
        # Error occurred
        await notification_manager.send_error(
            "Exchange Connection",
            "Connection timeout"
        )
        await asyncio.sleep(1)
        
        # Retry attempt
        await notification_manager.send_message(
            "🔄 Retrying connection...",
            priority="warning"
        )
        await asyncio.sleep(1)
        
        # Recovery successful
        await notification_manager.send_message(
            "✅ Connection restored",
            priority="success"
        )
        await asyncio.sleep(1)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
