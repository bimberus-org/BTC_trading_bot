"""
Prometheus metrics collector for trading bot
"""
import logging
from typing import Dict, Optional
from prometheus_client import Counter, Gauge, Histogram, Summary, Info, start_http_server
import time

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects and exposes Prometheus metrics"""
    
    def __init__(self, port: int = 8000):
        """
        Initialize metrics collector
        
        Args:
            port: Port for Prometheus metrics endpoint
        """
        self.port = port
        
        # ==================== COUNTERS ====================
        # Counters only go up
        
        self.signals_generated = Counter(
            'trading_signals_generated_total',
            'Total number of trading signals generated',
            ['strategy', 'symbol', 'signal_type']
        )
        
        self.signals_executed = Counter(
            'trading_signals_executed_total',
            'Total number of signals actually executed',
            ['strategy', 'symbol', 'signal_type']
        )
        
        self.signals_rejected = Counter(
            'trading_signals_rejected_total',
            'Total number of signals rejected',
            ['strategy', 'symbol', 'reason']
        )
        
        self.trades_total = Counter(
            'trading_trades_total',
            'Total number of trades executed',
            ['symbol', 'side', 'status']
        )
        
        self.positions_opened = Counter(
            'trading_positions_opened_total',
            'Total positions opened',
            ['strategy', 'symbol', 'side']
        )
        
        self.positions_closed = Counter(
            'trading_positions_closed_total',
            'Total positions closed',
            ['strategy', 'symbol', 'outcome']  # outcome: win/loss
        )
        
        self.api_calls = Counter(
            'trading_api_calls_total',
            'Total API calls to exchange',
            ['endpoint', 'method', 'status']
        )
        
        self.errors_total = Counter(
            'trading_errors_total',
            'Total errors encountered',
            ['component', 'error_type']
        )
        
        self.telegram_notifications = Counter(
            'trading_telegram_notifications_total',
            'Total Telegram notifications sent',
            ['type', 'status']  # type: info/warning/error, status: success/failed
        )
        
        # ==================== GAUGES ====================
        # Gauges can go up and down
        
        self.open_positions_count = Gauge(
            'trading_open_positions_count',
            'Current number of open positions',
            ['symbol', 'side']
        )
        
        self.account_balance = Gauge(
            'trading_account_balance',
            'Account balance in USD',
            ['asset']
        )
        
        self.unrealized_pnl = Gauge(
            'trading_unrealized_pnl',
            'Current unrealized P&L',
            ['symbol']
        )
        
        self.daily_pnl = Gauge(
            'trading_daily_pnl',
            'Daily realized P&L',
        )
        
        self.daily_volume = Gauge(
            'trading_daily_volume',
            'Total trading volume today',
            ['symbol']
        )
        
        self.win_rate = Gauge(
            'trading_win_rate',
            'Current win rate (0-1)',
            ['period']  # period: daily/weekly/monthly/all_time
        )
        
        self.risk_usage = Gauge(
            'trading_risk_usage',
            'Percentage of risk budget used (0-100)',
        )
        
        self.bot_uptime = Gauge(
            'trading_bot_uptime_seconds',
            'Bot uptime in seconds'
        )
        
        self.strategy_health = Gauge(
            'trading_strategy_health',
            'Strategy health score (0-1)',
            ['strategy']
        )
        
        self.connection_status = Gauge(
            'trading_connection_status',
            'Connection status (1=connected, 0=disconnected)',
            ['service']  # service: binance/telegram/database
        )
        
        # ==================== HISTOGRAMS ====================
        # For distributions and percentiles
        
        self.trade_pnl = Histogram(
            'trading_trade_pnl',
            'Trade P&L distribution',
            ['symbol'],
            buckets=[-1000, -500, -100, -50, -10, 0, 10, 50, 100, 500, 1000]
        )
        
        self.trade_duration = Histogram(
            'trading_trade_duration_seconds',
            'Trade duration distribution',
            ['symbol'],
            buckets=[60, 300, 900, 1800, 3600, 7200, 14400, 28800, 86400]  # 1m to 1d
        )
        
        self.api_latency = Histogram(
            'trading_api_latency_seconds',
            'API call latency',
            ['endpoint'],
            buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
        )
        
        self.strategy_execution_time = Histogram(
            'trading_strategy_execution_seconds',
            'Time to execute strategy analysis',
            ['strategy'],
            buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
        )
        
        # ==================== SUMMARIES ====================
        # Like histograms but more efficient
        
        self.signal_confidence = Summary(
            'trading_signal_confidence',
            'Signal confidence scores',
            ['strategy']
        )
        
        # ==================== INFO ====================
        # Static information
        
        self.bot_info = Info(
            'trading_bot',
            'Bot version and configuration'
        )
        
        self.start_time = time.time()
        
        logger.info(f"Metrics collector initialized on port {port}")
    
    def start_server(self):
        """Start Prometheus metrics HTTP server"""
        try:
            start_http_server(self.port)
            logger.info(f"Metrics server started on port {self.port}")
            logger.info(f"Metrics available at: http://localhost:{self.port}/metrics")
        except Exception as e:
            logger.error(f"Failed to start metrics server: {e}", exc_info=True)
    
    def update_bot_info(self, version: str, environment: str, testnet: bool):
        """Update bot static info"""
        self.bot_info.info({
            'version': version,
            'environment': environment,
            'testnet': str(testnet)
        })
    
    def update_uptime(self):
        """Update bot uptime"""
        uptime = time.time() - self.start_time
        self.bot_uptime.set(uptime)
    
    def record_signal_generated(self, strategy: str, symbol: str, signal_type: str):
        """Record a generated signal"""
        self.signals_generated.labels(
            strategy=strategy,
            symbol=symbol,
            signal_type=signal_type
        ).inc()
    
    def record_signal_executed(self, strategy: str, symbol: str, signal_type: str):
        """Record an executed signal"""
        self.signals_executed.labels(
            strategy=strategy,
            symbol=symbol,
            signal_type=signal_type
        ).inc()
    
    def record_signal_rejected(self, strategy: str, symbol: str, reason: str):
        """Record a rejected signal"""
        self.signals_rejected.labels(
            strategy=strategy,
            symbol=symbol,
            reason=reason
        ).inc()
    
    def record_trade(self, symbol: str, side: str, status: str):
        """Record a trade"""
        self.trades_total.labels(
            symbol=symbol,
            side=side,
            status=status
        ).inc()
    
    def record_position_opened(self, strategy: str, symbol: str, side: str):
        """Record position opened"""
        self.positions_opened.labels(
            strategy=strategy,
            symbol=symbol,
            side=side
        ).inc()
        
        # Update gauge
        current = self.open_positions_count.labels(symbol=symbol, side=side)._value.get()
        self.open_positions_count.labels(symbol=symbol, side=side).set(current + 1)
    
    def record_position_closed(
        self, 
        strategy: str, 
        symbol: str, 
        side: str,
        pnl: float,
        duration_seconds: int
    ):
        """Record position closed"""
        outcome = 'win' if pnl > 0 else 'loss'
        
        self.positions_closed.labels(
            strategy=strategy,
            symbol=symbol,
            outcome=outcome
        ).inc()
        
        # Update gauge
        current = self.open_positions_count.labels(symbol=symbol, side=side)._value.get()
        self.open_positions_count.labels(symbol=symbol, side=side).set(max(0, current - 1))
        
        # Record distributions
        self.trade_pnl.labels(symbol=symbol).observe(pnl)
        self.trade_duration.labels(symbol=symbol).observe(duration_seconds)
    
    def record_api_call(self, endpoint: str, method: str, status: str, latency: float):
        """Record API call"""
        self.api_calls.labels(
            endpoint=endpoint,
            method=method,
            status=status
        ).inc()
        
        self.api_latency.labels(endpoint=endpoint).observe(latency)
    
    def record_error(self, component: str, error_type: str):
        """Record an error"""
        self.errors_total.labels(
            component=component,
            error_type=error_type
        ).inc()
    
    def record_telegram_notification(self, notification_type: str, status: str):
        """Record Telegram notification"""
        self.telegram_notifications.labels(
            type=notification_type,
            status=status
        ).inc()
    
    def update_balance(self, asset: str, amount: float):
        """Update account balance"""
        self.account_balance.labels(asset=asset).set(amount)
    
    def update_daily_pnl(self, pnl: float):
        """Update daily P&L"""
        self.daily_pnl.set(pnl)
    
    def update_unrealized_pnl(self, symbol: str, pnl: float):
        """Update unrealized P&L"""
        self.unrealized_pnl.labels(symbol=symbol).set(pnl)
    
    def update_win_rate(self, period: str, win_rate: float):
        """Update win rate"""
        self.win_rate.labels(period=period).set(win_rate)
    
    def update_risk_usage(self, percentage: float):
        """Update risk usage percentage"""
        self.risk_usage.set(percentage)
    
    def update_connection_status(self, service: str, connected: bool):
        """Update connection status"""
        self.connection_status.labels(service=service).set(1 if connected else 0)
    
    def update_strategy_health(self, strategy: str, health_score: float):
        """Update strategy health score (0-1)"""
        self.strategy_health.labels(strategy=strategy).set(health_score)
    
    def record_strategy_execution_time(self, strategy: str, duration: float):
        """Record strategy execution time"""
        self.strategy_execution_time.labels(strategy=strategy).observe(duration)
    
    def record_signal_confidence(self, strategy: str, confidence: float):
        """Record signal confidence"""
        self.signal_confidence.labels(strategy=strategy).observe(confidence)
