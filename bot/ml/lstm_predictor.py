"""
LSTM-based price prediction model
"""
import logging
import numpy as np
import pandas as pd
from typing import Optional, Tuple
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from sklearn.preprocessing import MinMaxScaler
import joblib

logger = logging.getLogger(__name__)


class LSTMPredictor:
    """
    LSTM model for Bitcoin price prediction
    
    Architecture:
    - Multiple LSTM layers with dropout
    - Batch normalization
    - Dense output layer
    """
    
    def __init__(
        self,
        sequence_length: int = 60,
        features: int = 5,  # OHLCV
        lstm_units: int = 128,
        dropout_rate: float = 0.2,
        model_path: str = "models/lstm_model.h5"
    ):
        self.sequence_length = sequence_length
        self.features = features
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate
        self.model_path = Path(model_path)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.model: Optional[Sequential] = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.scaler_path = self.model_path.parent / "scaler.pkl"
        
    def build_model(self):
        """Build LSTM model architecture"""
        model = Sequential([
            # First LSTM layer
            LSTM(
                units=self.lstm_units,
                return_sequences=True,
                input_shape=(self.sequence_length, self.features)
            ),
            Dropout(self.dropout_rate),
            BatchNormalization(),
            
            # Second LSTM layer
            LSTM(units=self.lstm_units // 2, return_sequences=True),
            Dropout(self.dropout_rate),
            BatchNormalization(),
            
            # Third LSTM layer
            LSTM(units=self.lstm_units // 4, return_sequences=False),
            Dropout(self.dropout_rate),
            BatchNormalization(),
            
            # Dense layers
            Dense(units=64, activation='relu'),
            Dropout(self.dropout_rate),
            Dense(units=32, activation='relu'),
            Dense(units=1)  # Predict next close price
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='huber',  # Robust to outliers
            metrics=['mae', 'mse']
        )
        
        self.model = model
        logger.info(f"Built LSTM model with {model.count_params()} parameters")
        return model
        
    def prepare_data(
        self,
        data: pd.DataFrame,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare and normalize data for training
        
        Args:
            data: DataFrame with OHLCV data
            test_size: Fraction of data to use for testing
            
        Returns:
            X_train, X_test, y_train, y_test
        """
        # Select features
        feature_columns = ['open', 'high', 'low', 'close', 'volume']
        df = data[feature_columns].copy()
        
        # Normalize data
        scaled_data = self.scaler.fit_transform(df)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i])
            y.append(scaled_data[i, 3])  # Close price (index 3)
            
        X, y = np.array(X), np.array(y)
        
        # Split train/test
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        logger.info(f"Training data: {X_train.shape}, Test data: {X_test.shape}")
        
        return X_train, X_test, y_train, y_test
        
    def train(
        self,
        data: pd.DataFrame,
        epochs: int = 100,
        batch_size: int = 32,
        validation_split: float = 0.1
    ):
        """
        Train the LSTM model
        
        Args:
            data: Historical OHLCV data
            epochs: Number of training epochs
            batch_size: Training batch size
            validation_split: Fraction for validation
        """
        if self.model is None:
            self.build_model()
            
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_data(data)
        
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=15,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                filepath=str(self.model_path),
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        
        # Train
        logger.info("Starting model training...")
        history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate on test set
        test_loss, test_mae, test_mse = self.model.evaluate(X_test, y_test, verbose=0)
        logger.info(f"Test Loss: {test_loss:.4f}, MAE: {test_mae:.4f}, MSE: {test_mse:.4f}")
        
        # Save scaler
        joblib.dump(self.scaler, self.scaler_path)
        logger.info(f"Model and scaler saved to {self.model_path.parent}")
        
        return history
        
    def predict(self, data: pd.DataFrame, steps: int = 1) -> np.ndarray:
        """
        Predict future prices
        
        Args:
            data: Recent OHLCV data (at least sequence_length rows)
            steps: Number of steps to predict ahead
            
        Returns:
            Array of predicted prices
        """
        if self.model is None:
            self.load_model()
            
        if len(data) < self.sequence_length:
            raise ValueError(f"Need at least {self.sequence_length} data points")
            
        # Prepare input
        feature_columns = ['open', 'high', 'low', 'close', 'volume']
        df = data[feature_columns].tail(self.sequence_length).copy()
        
        # Scale
        scaled_data = self.scaler.transform(df)
        
        predictions = []
        current_sequence = scaled_data.copy()
        
        for _ in range(steps):
            # Reshape for prediction
            X = current_sequence.reshape(1, self.sequence_length, self.features)
            
            # Predict
            pred_scaled = self.model.predict(X, verbose=0)[0, 0]
            
            # Inverse transform to get actual price
            # Create dummy array with all features
            dummy = np.zeros((1, self.features))
            dummy[0, 3] = pred_scaled  # Close price at index 3
            pred_price = self.scaler.inverse_transform(dummy)[0, 3]
            
            predictions.append(pred_price)
            
            # Update sequence for next prediction
            new_row = np.array([pred_scaled, pred_scaled, pred_scaled, pred_scaled, scaled_data[-1, 4]])
            current_sequence = np.vstack([current_sequence[1:], new_row])
            
        return np.array(predictions)
        
    def predict_direction(self, data: pd.DataFrame) -> Tuple[str, float]:
        """
        Predict price direction (UP/DOWN) with confidence
        
        Args:
            data: Recent OHLCV data
            
        Returns:
            Tuple of (direction, confidence)
        """
        current_price = data['close'].iloc[-1]
        predicted_price = self.predict(data, steps=1)[0]
        
        price_change = (predicted_price - current_price) / current_price * 100
        
        # Direction
        direction = "UP" if predicted_price > current_price else "DOWN"
        
        # Confidence based on magnitude of change
        confidence = min(abs(price_change) / 2.0, 1.0)  # Normalize to 0-1
        
        logger.info(f"Prediction: {direction} ({predicted_price:.2f}), "
                   f"Current: {current_price:.2f}, "
                   f"Change: {price_change:.2f}%, "
                   f"Confidence: {confidence:.2f}")
        
        return direction, confidence
        
    def load_model(self):
        """Load saved model and scaler"""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {self.model_path}")
            
        self.model = keras.models.load_model(str(self.model_path))
        self.scaler = joblib.load(self.scaler_path)
        logger.info(f"Loaded model from {self.model_path}")
        
    def save_model(self):
        """Save model and scaler"""
        if self.model is None:
            raise ValueError("No model to save")
            
        self.model.save(str(self.model_path))
        joblib.dump(self.scaler, self.scaler_path)
        logger.info(f"Model saved to {self.model_path}")
