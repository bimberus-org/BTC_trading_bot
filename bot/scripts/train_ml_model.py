"""
ML Model training script
"""
import asyncio
import argparse
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.logger import setup_logging
from bot.backtesting.data_loader import DataLoader
from bot.ml.lstm_predictor import LSTMPredictor
import logging

logger = logging.getLogger(__name__)


async def train_model(args):
    """Train LSTM model on historical data"""
    setup_logging()
    
    logger.info("=" * 80)
    logger.info("ML MODEL TRAINING")
    logger.info("=" * 80)
    
    # Parse dates
    start_date = datetime.strptime(args.start_date, "%Y-%m-%d")
    end_date = datetime.strptime(args.end_date, "%Y-%m-%d")
    
    # Initialize data loader
    data_loader = DataLoader()
    
    logger.info(f"Loading training data for {args.symbol} {args.interval}")
    logger.info(f"Period: {start_date} to {end_date}")
    
    # Load historical data
    data = await data_loader.load_data(
        symbol=args.symbol,
        interval=args.interval,
        start_date=start_date,
        end_date=end_date,
        use_cache=not args.no_cache
    )
    
    if data.empty:
        logger.error("No data loaded. Exiting.")
        return
        
    logger.info(f"Loaded {len(data)} candles for training")
    
    # Initialize LSTM predictor
    predictor = LSTMPredictor(
        sequence_length=args.sequence_length,
        lstm_units=args.lstm_units,
        dropout_rate=args.dropout,
        model_path=args.model_path
    )
    
    logger.info(f"Model configuration:")
    logger.info(f"  Sequence length: {args.sequence_length}")
    logger.info(f"  LSTM units: {args.lstm_units}")
    logger.info(f"  Dropout: {args.dropout}")
    logger.info(f"  Epochs: {args.epochs}")
    logger.info(f"  Batch size: {args.batch_size}")
    
    # Build model
    predictor.build_model()
    print(predictor.model.summary())
    
    # Train model
    logger.info("\nStarting training...")
    history = predictor.train(
        data=data,
        epochs=args.epochs,
        batch_size=args.batch_size,
        validation_split=args.validation_split
    )
    
    logger.info("\nTraining complete!")
    logger.info(f"Model saved to: {predictor.model_path}")
    logger.info(f"Scaler saved to: {predictor.scaler_path}")
    
    # Test predictions
    if args.test_predictions:
        logger.info("\nTesting predictions on recent data...")
        test_data = data.tail(1000)
        
        for _ in range(5):
            direction, confidence = predictor.predict_direction(test_data)
            predicted_prices = predictor.predict(test_data, steps=3)
            
            current_price = test_data['close'].iloc[-1]
            logger.info(f"Current: ${current_price:.2f}")
            logger.info(f"Predicted: {direction} (confidence: {confidence:.2%})")
            logger.info(f"Future prices: {predicted_prices}")
            logger.info("")
            
            # Move window forward
            test_data = test_data.iloc[100:]
    
    print("\n" + "=" * 80)
    print("TRAINING COMPLETE")
    print("=" * 80)


def main():
    parser = argparse.ArgumentParser(description="Train ML model for price prediction")
    
    parser.add_argument(
        '--symbol',
        type=str,
        default='BTCUSDT',
        help='Trading symbol (default: BTCUSDT)'
    )
    parser.add_argument(
        '--interval',
        type=str,
        default='15m',
        choices=['1m', '3m', '5m', '15m', '30m', '1h', '4h', '1d'],
        help='Candle interval (default: 15m)'
    )
    parser.add_argument(
        '--start-date',
        type=str,
        default=(datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d'),
        help='Start date YYYY-MM-DD (default: 180 days ago)'
    )
    parser.add_argument(
        '--end-date',
        type=str,
        default=datetime.now().strftime('%Y-%m-%d'),
        help='End date YYYY-MM-DD (default: today)'
    )
    parser.add_argument(
        '--sequence-length',
        type=int,
        default=60,
        help='Sequence length for LSTM (default: 60)'
    )
    parser.add_argument(
        '--lstm-units',
        type=int,
        default=128,
        help='Number of LSTM units (default: 128)'
    )
    parser.add_argument(
        '--dropout',
        type=float,
        default=0.2,
        help='Dropout rate (default: 0.2)'
    )
    parser.add_argument(
        '--epochs',
        type=int,
        default=100,
        help='Training epochs (default: 100)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=32,
        help='Batch size (default: 32)'
    )
    parser.add_argument(
        '--validation-split',
        type=float,
        default=0.1,
        help='Validation split (default: 0.1)'
    )
    parser.add_argument(
        '--model-path',
        type=str,
        default='models/lstm_model.h5',
        help='Path to save model (default: models/lstm_model.h5)'
    )
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Download fresh data instead of using cache'
    )
    parser.add_argument(
        '--test-predictions',
        action='store_true',
        help='Test predictions after training'
    )
    
    args = parser.parse_args()
    
    try:
        asyncio.run(train_model(args))
    except KeyboardInterrupt:
        logger.info("Training interrupted by user")
    except Exception as e:
        logger.error(f"Training failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
