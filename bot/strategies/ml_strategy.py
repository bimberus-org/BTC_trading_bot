"""
ML-based Trading Strategy using LSTM predictions
"""
import logging
from typing import List, Dict
import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator

from bot.strategies.base import BaseStrategy
from bot.ml.lstm_predictor import LSTMPredictor

logger = logging.getLogger(__name__)


class MLStrategy(BaseStrategy):
    """
    Machine Learning strategy using LSTM predictions
    Combined with technical indicators for confirmation
    """
    
    def __init__(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "15m",
        model_path: str = "models/lstm_model.h5",
        confidence_threshold: float = 0.6,
        use_confirmation: bool = True
    ):
        super().__init__(name="ML_LSTM", symbol=symbol, interval=interval)
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.use_confirmation = use_confirmation
        
        try:
            self.predictor = LSTMPredictor(model_path=model_path)
            self.predictor.load_model()
            logger.info("LSTM model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load LSTM model: {e}")
            self.predictor = None
            
    async def analyze(self) -> List[Dict]:
        """Analyze market using ML predictions"""
        try:
            if self.predictor is None:
                logger.warning("ML predictor not available")
                return []
                
            data = await self.get_market_data()
            if len(data) < 100:
                logger.warning("Not enough data for ML analysis")
                return []
                
            df = pd.DataFrame(data)
            
            # Get ML prediction
            direction, confidence = self.predictor.predict_direction(df)
            
            # Check confidence threshold
            if confidence < self.confidence_threshold:
                logger.debug(f"Confidence {confidence:.2f} below threshold {self.confidence_threshold}")
                return []
                
            # Add technical confirmation if enabled
            if self.use_confirmation:
                df = self._calculate_indicators(df)
                if not self._confirm_with_technicals(df, direction):
                    logger.debug("ML signal not confirmed by technical indicators")
                    return []
                    
            # Generate signal
            if await self.should_enter(df):
                signal = await self._generate_signal(df, direction, confidence)
                if signal:
                    return [signal]
                    
            return []
            
        except Exception as e:
            logger.error(f"Error in ML strategy: {e}", exc_info=True)
            return []
            
    async def should_enter(self, df: pd.DataFrame) -> bool:
        """ML always ready to enter if prediction is confident"""
        return True
        
    async def should_exit(self, position: Dict) -> bool:
        """Check exit conditions using ML prediction"""
        try:
            data = await self.get_market_data()
            if not data:
                return False
                
            df = pd.DataFrame(data)
            direction, confidence = self.predictor.predict_direction(df)
            
            # Exit if prediction reverses with high confidence
            if position['side'] == 'BUY' and direction == 'DOWN' and confidence > 0.7:
                return True
            elif position['side'] == 'SELL' and direction == 'UP' and confidence > 0.7:
                return True
                
            return False
            
        except Exception as e:
            logger.error(f"Error checking ML exit: {e}")
            return False
            
    async def _generate_signal(self, df: pd.DataFrame, direction: str, confidence: float) -> Dict:
        """Generate trading signal based on ML prediction"""
        current = df.iloc[-1]
        entry_price = current['close']
        
        # Predict price movement
        predicted_prices = self.predictor.predict(df, steps=3)
        predicted_price = predicted_prices[-1]
        
        side = 'BUY' if direction == 'UP' else 'SELL'
        
        # Calculate stop loss based on volatility
        atr = current.get('atr', entry_price * 0.02)  # Use 2% if ATR not available
        stop_loss = self.calculate_stop_loss(entry_price, side, atr)
        
        # Take profit at predicted price
        if side == 'BUY':
            take_profit = max(predicted_price, entry_price * 1.015)  # Min 1.5% profit
        else:
            take_profit = min(predicted_price, entry_price * 0.985)
            
        # Position size
        if self.risk_manager:
            balance = await self.exchange.get_balance()
            usdt_balance = balance.get('USDT', {}).get('available', 0)
            
            # Scale position size by confidence
            base_position = self.risk_manager.calculate_position_size(
                balance=usdt_balance,
                entry_price=entry_price,
                stop_loss_price=stop_loss
            )
            position_size = base_position * confidence
        else:
            position_size = 0.001 * confidence
            
        signal = {
            'symbol': self.symbol,
            'side': side,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_size,
            'reason': f"ML Prediction: {direction} (confidence: {confidence:.2%}, target: {predicted_price:.2f})"
        }
        
        logger.info(f"Generated ML signal: {signal}")
        return signal
        
    def _calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators for confirmation"""
        # EMA
        ema_fast = EMAIndicator(close=df['close'], window=9)
        ema_slow = EMAIndicator(close=df['close'], window=21)
        df['ema_fast'] = ema_fast.ema_indicator()
        df['ema_slow'] = ema_slow.ema_indicator()
        
        # RSI
        rsi = RSIIndicator(close=df['close'], window=14)
        df['rsi'] = rsi.rsi()
        
        return df
        
    def _confirm_with_technicals(self, df: pd.DataFrame, ml_direction: str) -> bool:
        """Confirm ML prediction with technical indicators"""
        current = df.iloc[-1]
        
        # Check trend alignment
        trend_up = current['ema_fast'] > current['ema_slow']
        trend_down = current['ema_fast'] < current['ema_slow']
        
        # Check RSI (not extreme)
        rsi_ok = 30 < current['rsi'] < 70
        
        # Confirm direction matches trend
        if ml_direction == 'UP':
            return trend_up and rsi_ok
        else:
            return trend_down and rsi_ok
