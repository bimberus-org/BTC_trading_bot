"""
Structured logging with JSON format and critical alerts
"""
import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional
import traceback


class JSONFormatter(logging.Formatter):
    """Format log records as JSON"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format a log record as JSON"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': traceback.format_exception(*record.exc_info)
            }
        
        # Add extra fields if present
        if hasattr(record, 'extra'):
            log_data['extra'] = record.extra
        
        # Add custom fields from record
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'created', 'filename', 'funcName', 
                          'levelname', 'levelno', 'lineno', 'module', 'msecs', 
                          'message', 'pathname', 'process', 'processName', 
                          'relativeCreated', 'stack_info', 'thread', 'threadName',
                          'exc_info', 'exc_text', 'extra']:
                try:
                    if isinstance(value, (str, int, float, bool, type(None))):
                        log_data[key] = value
                    elif isinstance(value, (dict, list)):
                        log_data[key] = value
                except:
                    pass
        
        return json.dumps(log_data, default=str)


class CriticalAlertHandler(logging.Handler):
    """Handler that sends critical logs to Telegram"""
    
    def __init__(self, notification_manager=None, min_interval_seconds: int = 300):
        """
        Initialize critical alert handler
        
        Args:
            notification_manager: NotificationManager instance
            min_interval_seconds: Minimum seconds between same alerts (anti-spam)
        """
        super().__init__(level=logging.ERROR)
        self.notification_manager = notification_manager
        self.min_interval = min_interval_seconds
        self.last_alerts: Dict[str, datetime] = {}
        
    def emit(self, record: logging.LogRecord):
        """Send critical log to Telegram"""
        if not self.notification_manager:
            return
        
        try:
            # Create alert key (to prevent spam)
            alert_key = f"{record.module}:{record.funcName}:{record.levelname}"
            
            # Check if we sent this alert recently
            now = datetime.utcnow()
            if alert_key in self.last_alerts:
                last_sent = self.last_alerts[alert_key]
                if (now - last_sent).total_seconds() < self.min_interval:
                    return  # Skip duplicate alert
            
            # Create alert message
            message = self._format_alert(record)
            
            # Send async (don't block logging)
            import asyncio
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(
                        self.notification_manager.send_message(message)
                    )
            except:
                # If no loop, just skip
                pass
            
            # Update last sent time
            self.last_alerts[alert_key] = now
            
        except Exception as e:
            # Don't let alert failure break logging
            sys.stderr.write(f"Failed to send alert: {e}\n")
    
    def _format_alert(self, record: logging.LogRecord) -> str:
        """Format alert message for Telegram"""
        emoji = {
            'ERROR': '⚠️',
            'CRITICAL': '🚨',
            'WARNING': '⚡'
        }.get(record.levelname, '❗')
        
        lines = [
            f"{emoji} *{record.levelname}*",
            "",
            f"*Module:* `{record.module}`",
            f"*Function:* `{record.funcName}`",
            f"*Line:* {record.lineno}",
            "",
            f"*Message:*",
            f"```",
            record.getMessage()[:500],  # Limit message length
            f"```"
        ]
        
        if record.exc_info:
            lines.append("")
            lines.append("*Exception:*")
            lines.append(f"```")
            lines.append(str(record.exc_info[1])[:300])
            lines.append(f"```")
        
        lines.append("")
        lines.append(f"🕐 {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        return "\n".join(lines)


def setup_structured_logging(
    level: str = "INFO",
    json_format: bool = True,
    log_file: Optional[str] = None,
    notification_manager=None
):
    """
    Setup structured logging for the application
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_format: Use JSON formatter
        log_file: Optional log file path
        notification_manager: NotificationManager for critical alerts
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    if json_format:
        console_handler.setFormatter(JSONFormatter())
    else:
        console_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        )
    
    root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(JSONFormatter())
        root_logger.addHandler(file_handler)
    
    # Critical alert handler (if notification manager provided)
    if notification_manager:
        alert_handler = CriticalAlertHandler(notification_manager)
        root_logger.addHandler(alert_handler)
        logging.info("Critical alert handler enabled")
    
    logging.info(f"Structured logging configured: level={level}, json={json_format}")


class StructuredLogger:
    """Helper class for structured logging with context"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def log(
        self, 
        level: str, 
        message: str, 
        **context
    ):
        """
        Log with structured context
        
        Args:
            level: Log level (debug, info, warning, error, critical)
            message: Log message
            **context: Additional context fields
        """
        log_func = getattr(self.logger, level.lower())
        
        # Add context as extra
        if context:
            log_func(message, extra=context)
        else:
            log_func(message)
    
    def debug(self, message: str, **context):
        self.log('debug', message, **context)
    
    def info(self, message: str, **context):
        self.log('info', message, **context)
    
    def warning(self, message: str, **context):
        self.log('warning', message, **context)
    
    def error(self, message: str, **context):
        self.log('error', message, **context)
    
    def critical(self, message: str, **context):
        self.log('critical', message, **context)
    
    # Trading-specific log methods
    
    def signal_generated(
        self, 
        strategy: str, 
        symbol: str, 
        signal_type: str,
        price: float,
        confidence: Optional[float] = None
    ):
        """Log trading signal generation"""
        self.info(
            f"Signal generated: {signal_type} {symbol}",
            strategy=strategy,
            symbol=symbol,
            signal_type=signal_type,
            price=price,
            confidence=confidence,
            event_type='signal_generated'
        )
    
    def trade_executed(
        self,
        order_id: str,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        status: str
    ):
        """Log trade execution"""
        self.info(
            f"Trade executed: {side} {quantity} {symbol} @ {price}",
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,
            status=status,
            event_type='trade_executed'
        )
    
    def position_closed(
        self,
        position_id: str,
        symbol: str,
        side: str,
        pnl: float,
        duration_seconds: int
    ):
        """Log position closure"""
        self.info(
            f"Position closed: {side} {symbol} P&L: ${pnl:+.2f}",
            position_id=position_id,
            symbol=symbol,
            side=side,
            pnl=pnl,
            duration_seconds=duration_seconds,
            event_type='position_closed'
        )
    
    def exchange_error(
        self,
        operation: str,
        error_code: Optional[str] = None,
        error_message: Optional[str] = None
    ):
        """Log exchange API error"""
        self.error(
            f"Exchange error during {operation}",
            operation=operation,
            error_code=error_code,
            error_message=error_message,
            event_type='exchange_error'
        )
    
    def database_error(
        self,
        operation: str,
        error_message: str
    ):
        """Log database error"""
        self.error(
            f"Database error during {operation}",
            operation=operation,
            error_message=error_message,
            event_type='database_error'
        )
    
    def health_check_failed(
        self,
        component: str,
        reason: str
    ):
        """Log health check failure"""
        self.warning(
            f"Health check failed: {component}",
            component=component,
            reason=reason,
            event_type='health_check_failed'
        )


def get_structured_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance"""
    return StructuredLogger(name)
