import os
import asyncio
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import logging
from binance.client import Client as BinanceClient
from bybit import bybit
import tensorflow as tf
import pandas as pd

# Konfiguracja logowania
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Klucze API (należy zastąpić własnymi wartościami)
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "MYgXHsIKsuQsB5fBexXSK5rF1gAsYMNj4Uo2vHxDbIyrQ7yzeozJHYuf5k1WIDsL")
BINANCE_SECRET_KEY = os.getenv("BINANCE_SECRET_KEY", "py2aWab1KLeiFw48UnQbhIZ1YUmqlHSTP1j5YgCichkoqBpXbpqh3OXxg6nBg91F")
BYBIT_API_KEY = os.getenv("BYBIT_API_KEY", "twoj_bybit_api_key")
BYBIT_SECRET_KEY = os.getenv("BYBIT_SECRET_KEY", "twoj_bybit_secret_key")

# Klienci giełd
binance_client = BinanceClient(BINANCE_API_KEY, BINANCE_SECRET_KEY)
bybit_client = bybit(test=False, api_key=BYBIT_API_KEY, api_secret=BYBIT_SECRET_KEY)

# Ścieżka do modelu TensorFlow
MODEL_PATH = "ml_model.h5"

# Ładowanie modelu ML
model = None
if os.path.exists(MODEL_PATH):
    model = tf.keras.models.load_model(MODEL_PATH)
    logger.info("Model ML załadowany.")
else:
    logger.warning("Model ML nie został znaleziony.")

# FastAPI
app = FastAPI()

# Pobieranie danych z Binance
async def fetch_binance_data(symbol: str):
    try:
        klines = binance_client.futures_klines(symbol=symbol, interval='1m', limit=100)
        df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'close_time',
                                           'quote_asset_volume', 'number_of_trades',
                                           'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'])
        return df
    except Exception as e:
        logger.error(f"Błąd podczas pobierania danych z Binance: {e}")

# Zarządzanie ryzykiem
def calculate_position_size(balance, risk_percent, stop_loss_distance):
    risk_amount = balance * (risk_percent / 100)
    position_size = risk_amount / stop_loss_distance
    return position_size

# Analiza i handel
async def analyze_and_trade(symbol: str):
    data = await fetch_binance_data(symbol)
    if model and not data.empty:
        inputs = data[['open', 'high', 'low', 'close', 'volume']].astype(float).values[-60:]
        inputs = tf.expand_dims(inputs, axis=0)
        prediction = model.predict(inputs)

        if prediction[0][0] > 0.6:
            logger.info(f"Sygnał LONG dla {symbol}")
            # Dodaj logikę transakcji
        elif prediction[0][0] < 0.4:
            logger.info(f"Sygnał SHORT dla {symbol}")
            # Dodaj logikę transakcji

# Interfejs FastAPI
@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>Trading Bot</title>
        </head>
        <body>
            <h1>Trading Bot</h1>
            <p>Bot działa poprawnie.</p>
        </body>
    </html>
    """

# Główna pętla aplikacji
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
