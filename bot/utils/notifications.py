"""
Notification system (Telegram, Email, etc.)
"""
import logging
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError

from bot.config import get_settings

logger = logging.getLogger(__name__)


class NotificationManager:
    """Manage notifications to various channels"""
    
    def __init__(self):
        self.settings = get_settings()
        self.telegram_bot: Optional[Bot] = None
        self._setup_telegram()
        
    def _setup_telegram(self):
        """Setup Telegram bot"""
        if self.settings.telegram_bot_token and self.settings.telegram_chat_id:
            try:
                self.telegram_bot = Bot(token=self.settings.telegram_bot_token)
                logger.info("Telegram bot initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Telegram bot: {e}")
                
    async def send_message(self, message: str, priority: str = "info"):
        """
        Send notification message
        
        Args:
            message: Message to send
            priority: Message priority (info, warning, error)
        """
        # Add emoji based on priority
        emoji_map = {
            "info": "ℹ️",
            "warning": "⚠️",
            "error": "🚨",
            "success": "✅"
        }
        emoji = emoji_map.get(priority, "ℹ️")
        formatted_message = f"{emoji} {message}"
        
        # Send to Telegram
        if self.telegram_bot and self.settings.telegram_chat_id:
            try:
                await self.telegram_bot.send_message(
                    chat_id=self.settings.telegram_chat_id,
                    text=formatted_message,
                    parse_mode='HTML'
                )
            except TelegramError as e:
                logger.error(f"Failed to send Telegram message: {e}")
                
        # Log the message
        log_method = getattr(logger, priority, logger.info)
        log_method(message)
        
    async def send_trade_notification(self, signal: dict, order: dict):
        """Send notification about executed trade"""
        message = f"""
<b>Trade Executed</b>
Symbol: {signal['symbol']}
Side: {signal['side']}
Entry: {signal['entry_price']:.2f}
Stop Loss: {signal['stop_loss']:.2f}
Take Profit: {signal['take_profit']:.2f}
Size: {signal['position_size']:.4f}
Order ID: {order.get('orderId', 'N/A')}
"""
        await self.send_message(message, priority="success")
        
    async def send_error(self, context: str, error: str):
        """Send error notification"""
        message = f"<b>Error:</b> {context}\n{error}"
        await self.send_message(message, priority="error")
        
    async def send_daily_summary(self, stats: dict):
        """Send daily performance summary"""
        message = f"""
<b>Daily Summary</b>
Total Trades: {stats.get('total_trades', 0)}
Winning Trades: {stats.get('winning_trades', 0)}
Losing Trades: {stats.get('losing_trades', 0)}
Win Rate: {stats.get('win_rate', 0):.2f}%
Total P&L: {stats.get('total_pnl', 0):.2f} USDT
"""
        await self.send_message(message, priority="info")
