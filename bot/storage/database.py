"""
Database manager for trading bot
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from contextlib import contextmanager
from sqlalchemy import create_engine, func, and_, or_
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

from bot.config import get_settings
from bot.storage.models import (
    Base, Signal, Trade, Position, BotState, 
    PerformanceMetric, BacktestResult,
    SignalType, TradeStatus, PositionStatus
)

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize database manager
        
        Args:
            connection_string: Database URL. If None, uses settings.
        """
        if connection_string is None:
            settings = get_settings()
            connection_string = (
                f"postgresql://{settings.postgres_user}:{settings.postgres_password}"
                f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
            )
        
        self.engine = create_engine(
            connection_string,
            poolclass=QueuePool,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,  # Test connections before using
            echo=False  # Set to True for SQL logging
        )
        
        self.SessionLocal = sessionmaker(bind=self.engine, expire_on_commit=False)
        logger.info("Database manager initialized")
    
    def init_db(self):
        """Initialize database tables"""
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created/verified")
    
    def drop_all(self):
        """Drop all tables (DANGEROUS! Use only for testing)"""
        Base.metadata.drop_all(bind=self.engine)
        logger.warning("All database tables dropped!")
    
    @contextmanager
    def get_session(self) -> Session:
        """Context manager for database sessions"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}", exc_info=True)
            raise
        finally:
            session.close()
    
    # ==================== SIGNAL OPERATIONS ====================
    
    def save_signal(self, signal_data: Dict[str, Any]) -> Signal:
        """Save a trading signal"""
        with self.get_session() as session:
            signal = Signal(**signal_data)
            session.add(signal)
            session.flush()
            session.refresh(signal)
            logger.info(f"Saved signal: {signal}")
            return signal
    
    def get_signals(
        self, 
        strategy_name: Optional[str] = None,
        symbol: Optional[str] = None,
        executed: Optional[bool] = None,
        limit: int = 100
    ) -> List[Signal]:
        """Get signals with optional filters"""
        with self.get_session() as session:
            query = session.query(Signal)
            
            if strategy_name:
                query = query.filter(Signal.strategy_name == strategy_name)
            if symbol:
                query = query.filter(Signal.symbol == symbol)
            if executed is not None:
                query = query.filter(Signal.executed == executed)
            
            return query.order_by(Signal.timestamp.desc()).limit(limit).all()
    
    def mark_signal_executed(
        self, 
        signal_id: int, 
        execution_timestamp: Optional[datetime] = None
    ):
        """Mark signal as executed"""
        with self.get_session() as session:
            signal = session.query(Signal).get(signal_id)
            if signal:
                signal.executed = True
                signal.execution_timestamp = execution_timestamp or datetime.utcnow()
                logger.info(f"Marked signal {signal_id} as executed")
    
    def mark_signal_rejected(self, signal_id: int, reason: str):
        """Mark signal as rejected"""
        with self.get_session() as session:
            signal = session.query(Signal).get(signal_id)
            if signal:
                signal.executed = False
                signal.rejection_reason = reason
                logger.info(f"Marked signal {signal_id} as rejected: {reason}")
    
    # ==================== TRADE OPERATIONS ====================
    
    def save_trade(self, trade_data: Dict[str, Any]) -> Trade:
        """Save a trade"""
        with self.get_session() as session:
            trade = Trade(**trade_data)
            session.add(trade)
            session.flush()
            session.refresh(trade)
            logger.info(f"Saved trade: {trade}")
            return trade
    
    def update_trade_status(
        self, 
        order_id: str, 
        status: TradeStatus,
        filled_quantity: Optional[float] = None,
        average_price: Optional[float] = None
    ):
        """Update trade status"""
        with self.get_session() as session:
            trade = session.query(Trade).filter(Trade.order_id == order_id).first()
            if trade:
                trade.status = status
                trade.updated_at = datetime.utcnow()
                
                if filled_quantity is not None:
                    trade.filled_quantity = filled_quantity
                    trade.remaining_quantity = trade.quantity - filled_quantity
                
                if average_price is not None:
                    trade.average_price = average_price
                
                if status == TradeStatus.FILLED:
                    trade.filled_at = datetime.utcnow()
                
                logger.info(f"Updated trade {order_id} status to {status.value}")
    
    def get_trades(
        self,
        symbol: Optional[str] = None,
        status: Optional[TradeStatus] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Trade]:
        """Get trades with optional filters"""
        with self.get_session() as session:
            query = session.query(Trade)
            
            if symbol:
                query = query.filter(Trade.symbol == symbol)
            if status:
                query = query.filter(Trade.status == status)
            if start_date:
                query = query.filter(Trade.timestamp >= start_date)
            if end_date:
                query = query.filter(Trade.timestamp <= end_date)
            
            return query.order_by(Trade.timestamp.desc()).limit(limit).all()
    
    # ==================== POSITION OPERATIONS ====================
    
    def save_position(self, position_data: Dict[str, Any]) -> Position:
        """Save a position"""
        with self.get_session() as session:
            position = Position(**position_data)
            session.add(position)
            session.flush()
            session.refresh(position)
            logger.info(f"Saved position: {position}")
            return position
    
    def update_position(self, position_id: str, updates: Dict[str, Any]):
        """Update position"""
        with self.get_session() as session:
            position = session.query(Position).filter(
                Position.position_id == position_id
            ).first()
            
            if position:
                for key, value in updates.items():
                    setattr(position, key, value)
                position.updated_at = datetime.utcnow()
                logger.info(f"Updated position {position_id}")
    
    def close_position(
        self,
        position_id: str,
        exit_trade_id: int,
        exit_price: float,
        realized_pnl: float
    ):
        """Close a position"""
        with self.get_session() as session:
            position = session.query(Position).filter(
                Position.position_id == position_id
            ).first()
            
            if position:
                position.status = PositionStatus.CLOSED
                position.exit_trade_id = exit_trade_id
                position.exit_price = exit_price
                position.exit_timestamp = datetime.utcnow()
                position.realized_pnl = realized_pnl
                
                # Calculate percentage
                if position.entry_price > 0:
                    if position.side == "LONG":
                        position.realized_pnl_percentage = (
                            (exit_price - position.entry_price) / position.entry_price * 100
                        )
                    else:  # SHORT
                        position.realized_pnl_percentage = (
                            (position.entry_price - exit_price) / position.entry_price * 100
                        )
                
                # Calculate duration
                if position.entry_timestamp:
                    duration = datetime.utcnow() - position.entry_timestamp
                    position.duration_seconds = int(duration.total_seconds())
                
                logger.info(f"Closed position {position_id} with P&L: {realized_pnl:+.2f}")
    
    def get_open_positions(self, symbol: Optional[str] = None) -> List[Position]:
        """Get all open positions"""
        with self.get_session() as session:
            query = session.query(Position).filter(Position.status == PositionStatus.OPEN)
            
            if symbol:
                query = query.filter(Position.symbol == symbol)
            
            return query.all()
    
    def get_positions(
        self,
        symbol: Optional[str] = None,
        status: Optional[PositionStatus] = None,
        strategy_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Position]:
        """Get positions with filters"""
        with self.get_session() as session:
            query = session.query(Position)
            
            if symbol:
                query = query.filter(Position.symbol == symbol)
            if status:
                query = query.filter(Position.status == status)
            if strategy_name:
                query = query.filter(Position.strategy_name == strategy_name)
            if start_date:
                query = query.filter(Position.entry_timestamp >= start_date)
            
            return query.order_by(Position.entry_timestamp.desc()).limit(limit).all()
    
    # ==================== BOT STATE OPERATIONS ====================
    
    def save_bot_state(self, state_data: Dict[str, Any]) -> BotState:
        """Save bot state"""
        with self.get_session() as session:
            state = BotState(**state_data)
            session.add(state)
            session.flush()
            session.refresh(state)
            logger.debug("Saved bot state")
            return state
    
    def get_latest_bot_state(self) -> Optional[BotState]:
        """Get most recent bot state"""
        with self.get_session() as session:
            return session.query(BotState).order_by(
                BotState.timestamp.desc()
            ).first()
    
    def update_bot_heartbeat(self):
        """Update bot heartbeat timestamp"""
        latest_state = self.get_latest_bot_state()
        if latest_state:
            with self.get_session() as session:
                state = session.query(BotState).get(latest_state.id)
                if state:
                    state.last_heartbeat = datetime.utcnow()
    
    # ==================== PERFORMANCE METRICS ====================
    
    def save_performance_metric(self, metric_data: Dict[str, Any]) -> PerformanceMetric:
        """Save performance metric"""
        with self.get_session() as session:
            metric = PerformanceMetric(**metric_data)
            session.add(metric)
            session.flush()
            session.refresh(metric)
            logger.info(f"Saved performance metric: {metric.period}")
            return metric
    
    def calculate_daily_metrics(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """Calculate performance metrics for a day"""
        if date is None:
            date = datetime.utcnow()
        
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        with self.get_session() as session:
            # Get closed positions for the day
            positions = session.query(Position).filter(
                and_(
                    Position.status == PositionStatus.CLOSED,
                    Position.exit_timestamp >= start_of_day,
                    Position.exit_timestamp < end_of_day
                )
            ).all()
            
            if not positions:
                return {
                    'period': 'daily',
                    'period_start': start_of_day,
                    'period_end': end_of_day,
                    'total_trades': 0
                }
            
            # Calculate metrics
            winning = [p for p in positions if p.realized_pnl > 0]
            losing = [p for p in positions if p.realized_pnl < 0]
            
            total_pnl = sum(p.realized_pnl for p in positions)
            gross_profit = sum(p.realized_pnl for p in winning)
            gross_loss = abs(sum(p.realized_pnl for p in losing))
            
            return {
                'period': 'daily',
                'period_start': start_of_day,
                'period_end': end_of_day,
                'total_trades': len(positions),
                'winning_trades': len(winning),
                'losing_trades': len(losing),
                'win_rate': len(winning) / len(positions) if positions else 0,
                'total_pnl': total_pnl,
                'gross_profit': gross_profit,
                'gross_loss': gross_loss,
                'profit_factor': gross_profit / gross_loss if gross_loss > 0 else 0,
                'average_win': gross_profit / len(winning) if winning else 0,
                'average_loss': gross_loss / len(losing) if losing else 0,
                'largest_win': max((p.realized_pnl for p in winning), default=0),
                'largest_loss': min((p.realized_pnl for p in losing), default=0)
            }
    
    # ==================== BACKTEST OPERATIONS ====================
    
    def save_backtest_result(self, result_data: Dict[str, Any]) -> BacktestResult:
        """Save backtest result"""
        with self.get_session() as session:
            result = BacktestResult(**result_data)
            session.add(result)
            session.flush()
            session.refresh(result)
            logger.info(f"Saved backtest result: {result}")
            return result
    
    def get_backtest_results(
        self,
        strategy_name: Optional[str] = None,
        symbol: Optional[str] = None,
        limit: int = 50
    ) -> List[BacktestResult]:
        """Get backtest results"""
        with self.get_session() as session:
            query = session.query(BacktestResult)
            
            if strategy_name:
                query = query.filter(BacktestResult.strategy_name == strategy_name)
            if symbol:
                query = query.filter(BacktestResult.symbol == symbol)
            
            return query.order_by(BacktestResult.timestamp.desc()).limit(limit).all()
    
    def get_best_backtest_results(
        self,
        strategy_name: str,
        symbol: str,
        metric: str = 'sharpe_ratio',
        limit: int = 10
    ) -> List[BacktestResult]:
        """Get best backtest results sorted by metric"""
        with self.get_session() as session:
            query = session.query(BacktestResult).filter(
                and_(
                    BacktestResult.strategy_name == strategy_name,
                    BacktestResult.symbol == symbol
                )
            )
            
            # Sort by metric
            if metric == 'sharpe_ratio':
                query = query.order_by(BacktestResult.sharpe_ratio.desc())
            elif metric == 'total_return':
                query = query.order_by(BacktestResult.total_return_percentage.desc())
            elif metric == 'profit_factor':
                query = query.order_by(BacktestResult.profit_factor.desc())
            elif metric == 'win_rate':
                query = query.order_by(BacktestResult.win_rate.desc())
            
            return query.limit(limit).all()
    
    # ==================== STATISTICS ====================
    
    def get_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get overall statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        with self.get_session() as session:
            # Total positions
            total_positions = session.query(func.count(Position.id)).scalar()
            
            # Closed positions in period
            closed_positions = session.query(Position).filter(
                and_(
                    Position.status == PositionStatus.CLOSED,
                    Position.exit_timestamp >= start_date
                )
            ).all()
            
            if not closed_positions:
                return {
                    'period_days': days,
                    'total_positions_all_time': total_positions,
                    'positions_in_period': 0
                }
            
            winning = [p for p in closed_positions if p.realized_pnl > 0]
            losing = [p for p in closed_positions if p.realized_pnl < 0]
            
            total_pnl = sum(p.realized_pnl for p in closed_positions)
            
            return {
                'period_days': days,
                'total_positions_all_time': total_positions,
                'positions_in_period': len(closed_positions),
                'winning_positions': len(winning),
                'losing_positions': len(losing),
                'win_rate': len(winning) / len(closed_positions),
                'total_pnl': total_pnl,
                'average_pnl_per_trade': total_pnl / len(closed_positions),
                'best_trade': max((p.realized_pnl for p in closed_positions)),
                'worst_trade': min((p.realized_pnl for p in closed_positions)),
                'average_duration_hours': sum(
                    p.duration_seconds for p in closed_positions if p.duration_seconds
                ) / len(closed_positions) / 3600
            }
