"""
Backtesting engine for strategy validation
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from dataclasses import dataclass, field

from bot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


@dataclass
class Trade:
    """Individual trade record"""
    entry_time: datetime
    exit_time: Optional[datetime]
    symbol: str
    side: str
    entry_price: float
    exit_price: Optional[float]
    quantity: float
    stop_loss: float
    take_profit: float
    pnl: float = 0.0
    pnl_percentage: float = 0.0
    commission: float = 0.0
    reason: str = ""
    status: str = "open"  # open, closed, stopped_out, take_profit


@dataclass
class BacktestResult:
    """Backtesting results and metrics"""
    strategy_name: str
    symbol: str
    start_date: datetime
    end_date: datetime
    initial_capital: float
    final_capital: float
    
    # Trade statistics
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    
    # P&L metrics
    total_pnl: float = 0.0
    total_pnl_percentage: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    
    # Risk metrics
    max_drawdown: float = 0.0
    max_drawdown_percentage: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    profit_factor: float = 0.0
    
    # Additional metrics
    avg_trade_duration: timedelta = field(default_factory=lambda: timedelta(0))
    total_commission: float = 0.0
    trades: List[Trade] = field(default_factory=list)
    equity_curve: List[Dict] = field(default_factory=list)


class BacktestEngine:
    """
    Backtesting engine for trading strategies
    
    Features:
    - Historical data replay
    - Commission modeling
    - Slippage simulation
    - Performance metrics calculation
    """
    
    def __init__(
        self,
        initial_capital: float = 10000.0,
        commission_rate: float = 0.0004,  # 0.04% Binance futures
        slippage: float = 0.0001  # 0.01% slippage
    ):
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate
        self.slippage = slippage
        
        self.capital = initial_capital
        self.equity_curve = []
        self.trades: List[Trade] = []
        self.open_positions: Dict[str, Trade] = {}
        
    async def run(
        self,
        strategy: BaseStrategy,
        data: pd.DataFrame,
        symbol: str = "BTCUSDT"
    ) -> BacktestResult:
        """
        Run backtest on historical data
        
        Args:
            strategy: Trading strategy to test
            data: Historical OHLCV data
            symbol: Trading symbol
            
        Returns:
            BacktestResult with performance metrics
        """
        logger.info(f"Starting backtest for {strategy.name} on {symbol}")
        logger.info(f"Data range: {data.iloc[0]['timestamp']} to {data.iloc[-1]['timestamp']}")
        logger.info(f"Total bars: {len(data)}")
        
        # Reset state
        self.capital = self.initial_capital
        self.equity_curve = []
        self.trades = []
        self.open_positions = {}
        
        # Process each bar
        for idx in range(len(data)):
            current_bar = data.iloc[idx]
            timestamp = current_bar['timestamp']
            
            # Check open positions for exit conditions
            await self._check_exits(current_bar, strategy)
            
            # Check for new entry signals (only if no open position)
            if symbol not in self.open_positions:
                await self._check_entries(current_bar, data.iloc[:idx+1], strategy)
            
            # Record equity
            equity = self._calculate_equity(current_bar)
            self.equity_curve.append({
                'timestamp': timestamp,
                'equity': equity,
                'drawdown': self._calculate_current_drawdown()
            })
        
        # Close any remaining positions
        if self.open_positions:
            final_bar = data.iloc[-1]
            for symbol in list(self.open_positions.keys()):
                await self._close_position(symbol, final_bar, "backtest_end")
        
        # Calculate results
        result = self._calculate_results(strategy, data)
        
        logger.info(f"Backtest complete: {result.total_trades} trades, "
                   f"Win rate: {result.win_rate:.2f}%, "
                   f"Total P&L: {result.total_pnl:.2f} ({result.total_pnl_percentage:.2f}%)")
        
        return result
        
    async def _check_entries(
        self,
        current_bar: pd.Series,
        historical_data: pd.DataFrame,
        strategy: BaseStrategy
    ):
        """Check for entry signals"""
        try:
            # Prepare data for strategy
            df = historical_data.copy()
            
            # Check if strategy generates signal
            if await strategy.should_enter(df):
                signals = await strategy.analyze()
                
                for signal in signals:
                    if signal['symbol'] not in self.open_positions:
                        await self._open_position(signal, current_bar)
                        
        except Exception as e:
            logger.error(f"Error checking entries: {e}", exc_info=True)
            
    async def _check_exits(self, current_bar: pd.Series, strategy: BaseStrategy):
        """Check exit conditions for open positions"""
        for symbol in list(self.open_positions.keys()):
            position = self.open_positions[symbol]
            current_price = current_bar['close']
            
            # Check stop loss
            if position.side == 'BUY' and current_price <= position.stop_loss:
                await self._close_position(symbol, current_bar, "stop_loss")
                continue
            elif position.side == 'SELL' and current_price >= position.stop_loss:
                await self._close_position(symbol, current_bar, "stop_loss")
                continue
                
            # Check take profit
            if position.side == 'BUY' and current_price >= position.take_profit:
                await self._close_position(symbol, current_bar, "take_profit")
                continue
            elif position.side == 'SELL' and current_price <= position.take_profit:
                await self._close_position(symbol, current_bar, "take_profit")
                continue
                
            # Check strategy exit signal
            if await strategy.should_exit({'symbol': symbol, 'side': position.side}):
                await self._close_position(symbol, current_bar, "strategy_exit")
                
    async def _open_position(self, signal: Dict, current_bar: pd.Series):
        """Open a new position"""
        symbol = signal['symbol']
        side = signal['side']
        
        # Apply slippage
        entry_price = current_bar['close']
        if side == 'BUY':
            entry_price *= (1 + self.slippage)
        else:
            entry_price *= (1 - self.slippage)
            
        # Calculate position size based on available capital
        position_value = signal.get('position_size', 0.01) * entry_price
        if position_value > self.capital * 0.95:  # Max 95% of capital
            logger.warning("Insufficient capital for trade")
            return
            
        # Calculate commission
        commission = position_value * self.commission_rate
        
        trade = Trade(
            entry_time=current_bar['timestamp'],
            exit_time=None,
            symbol=symbol,
            side=side,
            entry_price=entry_price,
            exit_price=None,
            quantity=signal.get('position_size', 0.01),
            stop_loss=signal['stop_loss'],
            take_profit=signal['take_profit'],
            commission=commission,
            reason=signal.get('reason', 'strategy_signal')
        )
        
        self.open_positions[symbol] = trade
        self.capital -= commission  # Deduct entry commission
        
        logger.debug(f"Opened {side} position: {symbol} @ {entry_price:.2f}")
        
    async def _close_position(self, symbol: str, current_bar: pd.Series, reason: str):
        """Close an open position"""
        position = self.open_positions[symbol]
        
        # Apply slippage
        exit_price = current_bar['close']
        if position.side == 'BUY':
            exit_price *= (1 - self.slippage)
        else:
            exit_price *= (1 + self.slippage)
            
        # Calculate P&L
        if position.side == 'BUY':
            pnl = (exit_price - position.entry_price) * position.quantity
        else:
            pnl = (position.entry_price - exit_price) * position.quantity
            
        # Deduct exit commission
        exit_commission = exit_price * position.quantity * self.commission_rate
        pnl -= exit_commission
        
        position.exit_time = current_bar['timestamp']
        position.exit_price = exit_price
        position.pnl = pnl
        position.pnl_percentage = (pnl / (position.entry_price * position.quantity)) * 100
        position.commission += exit_commission
        position.status = reason
        
        self.capital += pnl
        self.trades.append(position)
        del self.open_positions[symbol]
        
        logger.debug(f"Closed {position.side} position: {symbol} @ {exit_price:.2f}, "
                    f"P&L: {pnl:.2f} ({position.pnl_percentage:.2f}%)")
        
    def _calculate_equity(self, current_bar: pd.Series) -> float:
        """Calculate current equity including unrealized P&L"""
        equity = self.capital
        
        # Add unrealized P&L from open positions
        for position in self.open_positions.values():
            current_price = current_bar['close']
            if position.side == 'BUY':
                unrealized_pnl = (current_price - position.entry_price) * position.quantity
            else:
                unrealized_pnl = (position.entry_price - current_price) * position.quantity
            equity += unrealized_pnl
            
        return equity
        
    def _calculate_current_drawdown(self) -> float:
        """Calculate current drawdown"""
        if not self.equity_curve:
            return 0.0
            
        peak = max([e['equity'] for e in self.equity_curve])
        current = self.equity_curve[-1]['equity']
        drawdown = ((peak - current) / peak) * 100 if peak > 0 else 0.0
        
        return drawdown
        
    def _calculate_results(self, strategy: BaseStrategy, data: pd.DataFrame) -> BacktestResult:
        """Calculate comprehensive backtest results"""
        if not self.trades:
            logger.warning("No trades executed during backtest")
            return BacktestResult(
                strategy_name=strategy.name,
                symbol=strategy.symbol,
                start_date=data.iloc[0]['timestamp'],
                end_date=data.iloc[-1]['timestamp'],
                initial_capital=self.initial_capital,
                final_capital=self.capital
            )
            
        # Basic stats
        winning_trades = [t for t in self.trades if t.pnl > 0]
        losing_trades = [t for t in self.trades if t.pnl <= 0]
        
        total_trades = len(self.trades)
        win_count = len(winning_trades)
        loss_count = len(losing_trades)
        win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0
        
        # P&L metrics
        total_pnl = sum(t.pnl for t in self.trades)
        total_pnl_pct = ((self.capital - self.initial_capital) / self.initial_capital) * 100
        
        avg_win = np.mean([t.pnl for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t.pnl for t in losing_trades]) if losing_trades else 0
        largest_win = max([t.pnl for t in self.trades]) if self.trades else 0
        largest_loss = min([t.pnl for t in self.trades]) if self.trades else 0
        
        # Risk metrics
        returns = [t.pnl_percentage for t in self.trades]
        sharpe = self._calculate_sharpe_ratio(returns)
        sortino = self._calculate_sortino_ratio(returns)
        
        max_dd, max_dd_pct = self._calculate_max_drawdown()
        
        total_wins = sum(t.pnl for t in winning_trades)
        total_losses = abs(sum(t.pnl for t in losing_trades))
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        # Duration
        durations = [(t.exit_time - t.entry_time) for t in self.trades if t.exit_time]
        avg_duration = sum(durations, timedelta(0)) / len(durations) if durations else timedelta(0)
        
        total_commission = sum(t.commission for t in self.trades)
        
        result = BacktestResult(
            strategy_name=strategy.name,
            symbol=strategy.symbol,
            start_date=data.iloc[0]['timestamp'],
            end_date=data.iloc[-1]['timestamp'],
            initial_capital=self.initial_capital,
            final_capital=self.capital,
            total_trades=total_trades,
            winning_trades=win_count,
            losing_trades=loss_count,
            win_rate=win_rate,
            total_pnl=total_pnl,
            total_pnl_percentage=total_pnl_pct,
            avg_win=avg_win,
            avg_loss=avg_loss,
            largest_win=largest_win,
            largest_loss=largest_loss,
            max_drawdown=max_dd,
            max_drawdown_percentage=max_dd_pct,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            profit_factor=profit_factor,
            avg_trade_duration=avg_duration,
            total_commission=total_commission,
            trades=self.trades,
            equity_curve=self.equity_curve
        )
        
        return result
        
    def _calculate_sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.0) -> float:
        """Calculate Sharpe ratio"""
        if not returns or len(returns) < 2:
            return 0.0
            
        returns_array = np.array(returns)
        excess_returns = returns_array - risk_free_rate
        
        if np.std(excess_returns) == 0:
            return 0.0
            
        sharpe = np.mean(excess_returns) / np.std(excess_returns)
        # Annualize (assuming daily returns)
        sharpe_annualized = sharpe * np.sqrt(252)
        
        return sharpe_annualized
        
    def _calculate_sortino_ratio(self, returns: List[float], risk_free_rate: float = 0.0) -> float:
        """Calculate Sortino ratio (only penalizes downside volatility)"""
        if not returns or len(returns) < 2:
            return 0.0
            
        returns_array = np.array(returns)
        excess_returns = returns_array - risk_free_rate
        
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0:
            return 0.0
            
        downside_std = np.std(downside_returns)
        if downside_std == 0:
            return 0.0
            
        sortino = np.mean(excess_returns) / downside_std
        sortino_annualized = sortino * np.sqrt(252)
        
        return sortino_annualized
        
    def _calculate_max_drawdown(self) -> tuple:
        """Calculate maximum drawdown"""
        if not self.equity_curve:
            return 0.0, 0.0
            
        equity = [e['equity'] for e in self.equity_curve]
        peak = equity[0]
        max_dd = 0.0
        max_dd_pct = 0.0
        
        for value in equity:
            if value > peak:
                peak = value
            dd = peak - value
            dd_pct = (dd / peak * 100) if peak > 0 else 0
            
            if dd > max_dd:
                max_dd = dd
                max_dd_pct = dd_pct
                
        return max_dd, max_dd_pct
