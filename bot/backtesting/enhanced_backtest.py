"""
Enhanced backtesting with advanced features:
- Walk-forward analysis
- Monte Carlo simulation
- Multi-strategy comparison
- Parameter optimization
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from dataclasses import dataclass, asdict
import json

logger = logging.getLogger(__name__)


@dataclass
class BacktestMetrics:
    """Comprehensive backtest metrics"""
    # Basic metrics
    initial_capital: float
    final_capital: float
    total_return: float
    total_return_pct: float
    
    # Trade statistics
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    
    # P&L metrics
    gross_profit: float
    gross_loss: float
    profit_factor: float
    average_win: float
    average_loss: float
    largest_win: float
    largest_loss: float
    
    # Risk metrics
    max_drawdown: float
    max_drawdown_pct: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    
    # Time metrics
    total_days: int
    average_holding_period_hours: float
    
    # Costs
    total_commission: float
    
    # Additional
    expectancy: float  # Average $ per trade
    risk_reward_ratio: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


class EnhancedBacktest:
    """Enhanced backtesting engine"""
    
    def __init__(
        self,
        initial_capital: float = 10000.0,
        commission_rate: float = 0.001,  # 0.1%
        slippage_pct: float = 0.05  # 0.05%
    ):
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate
        self.slippage_pct = slippage_pct
    
    def run_backtest(
        self,
        strategy,
        data: pd.DataFrame,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Tuple[BacktestMetrics, List[Dict], pd.DataFrame]:
        """
        Run single backtest
        
        Returns:
            (metrics, trades, equity_curve)
        """
        # Filter data by date range
        if start_date:
            data = data[data['timestamp'] >= start_date]
        if end_date:
            data = data[data['timestamp'] <= end_date]
        
        capital = self.initial_capital
        equity_curve = [{'timestamp': data.iloc[0]['timestamp'], 'equity': capital}]
        trades = []
        open_position = None
        
        # Run through data
        for i in range(len(data)):
            current_bar = data.iloc[i]
            
            # Check for entry signal
            if open_position is None:
                signal = self._check_entry_signal(strategy, data, i)
                
                if signal:
                    # Open position
                    entry_price = self._apply_slippage(
                        current_bar['close'], 
                        signal['side']
                    )
                    
                    position_size = signal.get('position_size', 0.1)
                    quantity = (capital * position_size) / entry_price
                    commission = quantity * entry_price * self.commission_rate
                    
                    open_position = {
                        'entry_time': current_bar['timestamp'],
                        'entry_price': entry_price,
                        'quantity': quantity,
                        'side': signal['side'],
                        'stop_loss': signal.get('stop_loss'),
                        'take_profit': signal.get('take_profit'),
                        'commission_entry': commission
                    }
            
            # Check for exit
            elif open_position:
                exit_signal = self._check_exit_signal(
                    open_position, 
                    current_bar
                )
                
                if exit_signal:
                    # Close position
                    exit_price = self._apply_slippage(
                        exit_signal['price'],
                        'SELL' if open_position['side'] == 'BUY' else 'BUY'
                    )
                    
                    commission_exit = open_position['quantity'] * exit_price * self.commission_rate
                    
                    # Calculate P&L
                    if open_position['side'] == 'BUY':
                        pnl = (exit_price - open_position['entry_price']) * open_position['quantity']
                    else:
                        pnl = (open_position['entry_price'] - exit_price) * open_position['quantity']
                    
                    pnl -= (open_position['commission_entry'] + commission_exit)
                    
                    capital += pnl
                    
                    # Record trade
                    trade = {
                        'entry_time': open_position['entry_time'],
                        'exit_time': current_bar['timestamp'],
                        'entry_price': open_position['entry_price'],
                        'exit_price': exit_price,
                        'quantity': open_position['quantity'],
                        'side': open_position['side'],
                        'pnl': pnl,
                        'pnl_pct': (pnl / (open_position['entry_price'] * open_position['quantity'])) * 100,
                        'exit_reason': exit_signal['reason'],
                        'duration_hours': (current_bar['timestamp'] - open_position['entry_time']).total_seconds() / 3600
                    }
                    trades.append(trade)
                    
                    open_position = None
            
            # Update equity curve
            current_equity = capital
            if open_position:
                # Add unrealized P&L
                if open_position['side'] == 'BUY':
                    unrealized = (current_bar['close'] - open_position['entry_price']) * open_position['quantity']
                else:
                    unrealized = (open_position['entry_price'] - current_bar['close']) * open_position['quantity']
                current_equity += unrealized
            
            equity_curve.append({
                'timestamp': current_bar['timestamp'],
                'equity': current_equity
            })
        
        # Calculate metrics
        metrics = self._calculate_metrics(
            self.initial_capital,
            capital,
            trades,
            equity_curve
        )
        
        equity_df = pd.DataFrame(equity_curve)
        
        return metrics, trades, equity_df
    
    def walk_forward_analysis(
        self,
        strategy,
        data: pd.DataFrame,
        train_period_days: int = 180,
        test_period_days: int = 30,
        step_days: int = 30
    ) -> Dict[str, Any]:
        """
        Perform walk-forward analysis
        
        Splits data into training and testing windows that roll forward
        """
        results = []
        
        start_date = data.iloc[0]['timestamp']
        end_date = data.iloc[-1]['timestamp']
        
        current_date = start_date
        
        while current_date + timedelta(days=train_period_days + test_period_days) <= end_date:
            train_start = current_date
            train_end = current_date + timedelta(days=train_period_days)
            test_start = train_end
            test_end = test_start + timedelta(days=test_period_days)
            
            logger.info(f"Walk-forward: Train {train_start.date()} to {train_end.date()}, "
                       f"Test {test_start.date()} to {test_end.date()}")
            
            # Get training data
            train_data = data[
                (data['timestamp'] >= train_start) &
                (data['timestamp'] < train_end)
            ]
            
            # TODO: Optimize strategy parameters on training data
            # For now, use default parameters
            
            # Test on testing data
            test_data = data[
                (data['timestamp'] >= test_start) &
                (data['timestamp'] < test_end)
            ]
            
            metrics, trades, equity_curve = self.run_backtest(
                strategy,
                test_data,
                test_start,
                test_end
            )
            
            results.append({
                'train_start': train_start,
                'train_end': train_end,
                'test_start': test_start,
                'test_end': test_end,
                'metrics': metrics.to_dict(),
                'num_trades': len(trades)
            })
            
            current_date += timedelta(days=step_days)
        
        # Aggregate results
        avg_return = np.mean([r['metrics']['total_return_pct'] for r in results])
        avg_sharpe = np.mean([r['metrics']['sharpe_ratio'] for r in results if r['metrics']['sharpe_ratio']])
        avg_win_rate = np.mean([r['metrics']['win_rate'] for r in results])
        
        return {
            'periods': len(results),
            'results': results,
            'average_return_pct': avg_return,
            'average_sharpe': avg_sharpe,
            'average_win_rate': avg_win_rate,
            'consistent_profit': sum(1 for r in results if r['metrics']['total_return'] > 0) / len(results)
        }
    
    def monte_carlo_simulation(
        self,
        trades: List[Dict],
        num_simulations: int = 1000,
        confidence_level: float = 0.95
    ) -> Dict[str, Any]:
        """
        Run Monte Carlo simulation on trade results
        
        Randomly reorders trades to simulate different market conditions
        """
        if not trades:
            return {'error': 'No trades to simulate'}
        
        trade_returns = [t['pnl'] for t in trades]
        
        simulation_results = []
        
        for _ in range(num_simulations):
            # Randomly sample trades with replacement
            simulated_trades = np.random.choice(trade_returns, size=len(trade_returns), replace=True)
            
            # Calculate cumulative return
            capital = self.initial_capital
            max_drawdown = 0
            peak = capital
            
            for pnl in simulated_trades:
                capital += pnl
                
                if capital > peak:
                    peak = capital
                
                drawdown = (peak - capital) / peak if peak > 0 else 0
                max_drawdown = max(max_drawdown, drawdown)
            
            total_return = ((capital - self.initial_capital) / self.initial_capital) * 100
            
            simulation_results.append({
                'final_capital': capital,
                'total_return_pct': total_return,
                'max_drawdown_pct': max_drawdown * 100
            })
        
        # Calculate statistics
        returns = [s['total_return_pct'] for s in simulation_results]
        drawdowns = [s['max_drawdown_pct'] for s in simulation_results]
        
        # Confidence intervals
        returns_sorted = sorted(returns)
        lower_idx = int((1 - confidence_level) / 2 * len(returns_sorted))
        upper_idx = int((1 + confidence_level) / 2 * len(returns_sorted))
        
        return {
            'num_simulations': num_simulations,
            'confidence_level': confidence_level,
            'expected_return_pct': np.mean(returns),
            'median_return_pct': np.median(returns),
            'return_std_pct': np.std(returns),
            'confidence_interval': {
                'lower': returns_sorted[lower_idx],
                'upper': returns_sorted[upper_idx]
            },
            'probability_of_profit': sum(1 for r in returns if r > 0) / len(returns),
            'worst_case_return_pct': min(returns),
            'best_case_return_pct': max(returns),
            'average_max_drawdown_pct': np.mean(drawdowns),
            'worst_max_drawdown_pct': max(drawdowns)
        }
    
    def _check_entry_signal(self, strategy, data: pd.DataFrame, index: int) -> Optional[Dict]:
        """Check if strategy generates entry signal"""
        # This is a placeholder - actual implementation depends on strategy
        # In real use, call strategy.analyze() on historical data
        return None
    
    def _check_exit_signal(self, position: Dict, current_bar) -> Optional[Dict]:
        """Check if position should be exited"""
        price = current_bar['close']
        
        # Check stop loss
        if position['stop_loss']:
            if position['side'] == 'BUY' and price <= position['stop_loss']:
                return {'price': price, 'reason': 'stop_loss'}
            elif position['side'] == 'SELL' and price >= position['stop_loss']:
                return {'price': price, 'reason': 'stop_loss'}
        
        # Check take profit
        if position['take_profit']:
            if position['side'] == 'BUY' and price >= position['take_profit']:
                return {'price': price, 'reason': 'take_profit'}
            elif position['side'] == 'SELL' and price <= position['take_profit']:
                return {'price': price, 'reason': 'take_profit'}
        
        return None
    
    def _apply_slippage(self, price: float, side: str) -> float:
        """Apply slippage to price"""
        if side == 'BUY':
            return price * (1 + self.slippage_pct / 100)
        else:
            return price * (1 - self.slippage_pct / 100)
    
    def _calculate_metrics(
        self,
        initial_capital: float,
        final_capital: float,
        trades: List[Dict],
        equity_curve: List[Dict]
    ) -> BacktestMetrics:
        """Calculate comprehensive metrics"""
        if not trades:
            return BacktestMetrics(
                initial_capital=initial_capital,
                final_capital=final_capital,
                total_return=0,
                total_return_pct=0,
                total_trades=0,
                winning_trades=0,
                losing_trades=0,
                win_rate=0,
                gross_profit=0,
                gross_loss=0,
                profit_factor=0,
                average_win=0,
                average_loss=0,
                largest_win=0,
                largest_loss=0,
                max_drawdown=0,
                max_drawdown_pct=0,
                sharpe_ratio=0,
                sortino_ratio=0,
                calmar_ratio=0,
                total_days=0,
                average_holding_period_hours=0,
                total_commission=0,
                expectancy=0,
                risk_reward_ratio=0
            )
        
        # Basic metrics
        total_return = final_capital - initial_capital
        total_return_pct = (total_return / initial_capital) * 100
        
        # Trade statistics
        winning_trades = [t for t in trades if t['pnl'] > 0]
        losing_trades = [t for t in trades if t['pnl'] < 0]
        
        win_rate = len(winning_trades) / len(trades) if trades else 0
        
        # P&L
        gross_profit = sum(t['pnl'] for t in winning_trades)
        gross_loss = abs(sum(t['pnl'] for t in losing_trades))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        average_win = gross_profit / len(winning_trades) if winning_trades else 0
        average_loss = gross_loss / len(losing_trades) if losing_trades else 0
        
        largest_win = max((t['pnl'] for t in trades), default=0)
        largest_loss = min((t['pnl'] for t in trades), default=0)
        
        # Risk metrics
        equity_series = pd.Series([e['equity'] for e in equity_curve])
        max_equity = equity_series.expanding().max()
        drawdown = max_equity - equity_series
        max_drawdown = drawdown.max()
        max_drawdown_pct = (max_drawdown / max_equity.max()) * 100 if max_equity.max() > 0 else 0
        
        # Returns for Sharpe/Sortino
        returns = equity_series.pct_change().dropna()
        
        sharpe_ratio = 0
        if len(returns) > 0 and returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252)  # Annualized
        
        sortino_ratio = 0
        negative_returns = returns[returns < 0]
        if len(negative_returns) > 0 and negative_returns.std() > 0:
            sortino_ratio = (returns.mean() / negative_returns.std()) * np.sqrt(252)
        
        calmar_ratio = 0
        if max_drawdown_pct > 0:
            calmar_ratio = total_return_pct / max_drawdown_pct
        
        # Time metrics
        if len(equity_curve) > 1:
            total_days = (equity_curve[-1]['timestamp'] - equity_curve[0]['timestamp']).days
        else:
            total_days = 0
        
        average_holding_period = np.mean([t['duration_hours'] for t in trades])
        
        # Other metrics
        expectancy = total_return / len(trades) if trades else 0
        risk_reward_ratio = average_win / average_loss if average_loss > 0 else 0
        
        return BacktestMetrics(
            initial_capital=initial_capital,
            final_capital=final_capital,
            total_return=total_return,
            total_return_pct=total_return_pct,
            total_trades=len(trades),
            winning_trades=len(winning_trades),
            losing_trades=len(losing_trades),
            win_rate=win_rate,
            gross_profit=gross_profit,
            gross_loss=gross_loss,
            profit_factor=profit_factor,
            average_win=average_win,
            average_loss=average_loss,
            largest_win=largest_win,
            largest_loss=largest_loss,
            max_drawdown=max_drawdown,
            max_drawdown_pct=max_drawdown_pct,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            calmar_ratio=calmar_ratio,
            total_days=total_days,
            average_holding_period_hours=average_holding_period,
            total_commission=0,  # TODO: Track this
            expectancy=expectancy,
            risk_reward_ratio=risk_reward_ratio
        )
