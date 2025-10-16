"""
Binance exchange client with WebSocket support
"""
import asyncio
import logging
from typing import Dict, List, Optional, Callable
from binance.client import Client
from binance import AsyncClient, BinanceSocketManager
import pandas as pd

from bot.config import get_settings
from bot.exchanges.base import BaseExchange

logger = logging.getLogger(__name__)


class BinanceClient(BaseExchange):
    """Binance Futures exchange client"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client: Optional[AsyncClient] = None
        self.bsm: Optional[BinanceSocketManager] = None
        self.ws_connections = {}
        
    async def connect(self):
        """Connect to Binance"""
        try:
            if self.settings.binance_testnet:
                # Support for both demo.binance.com and testnet.binance.vision
                testnet_type = getattr(self.settings, 'binance_testnet_type', 'demo')
                
                if testnet_type == 'demo':
                    # Use demo.binance.com (newer testnet)
                    self.client = await AsyncClient.create(
                        api_key=self.settings.binance_api_key,
                        api_secret=self.settings.binance_secret_key,
                        testnet=False  # demo uses different URL override
                    )
                    # Override API URLs to use demo
                    self.client.API_URL = 'https://demo-api.binance.com/api'
                    self.client.FUTURES_URL = 'https://demo-fapi.binance.com/fapi'
                    logger.info("Connected to Binance Demo (demo.binance.com)")
                else:
                    # Use testnet.binance.vision (legacy testnet)
                    self.client = await AsyncClient.create(
                        api_key=self.settings.binance_api_key,
                        api_secret=self.settings.binance_secret_key,
                        testnet=True
                    )
                    logger.info("Connected to Binance Testnet (testnet.binance.vision)")
            else:
                self.client = await AsyncClient.create(
                    api_key=self.settings.binance_api_key,
                    api_secret=self.settings.binance_secret_key
                )
                logger.info("Connected to Binance Mainnet (REAL MONEY!)")
                
            self.bsm = BinanceSocketManager(self.client)
            
        except Exception as e:
            logger.error(f"Failed to connect to Binance: {e}", exc_info=True)
            raise
            
    async def disconnect(self):
        """Disconnect from Binance"""
        try:
            # Close WebSocket connections
            for ws in self.ws_connections.values():
                await ws.close()
            self.ws_connections.clear()
            
            if self.client:
                await self.client.close_connection()
                logger.info("Disconnected from Binance")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}", exc_info=True)
            
    async def get_balance(self) -> Dict:
        """Get futures account balance"""
        try:
            account = await self.client.futures_account()
            balances = {}
            
            # Handle different response formats
            for asset in account.get('assets', []):
                balance = float(asset.get('balance', asset.get('walletBalance', 0)))
                available = float(asset.get('availableBalance', asset.get('availableBalance', balance)))
                
                if balance > 0:
                    balances[asset['asset']] = {
                        'balance': balance,
                        'available': available,
                        'total': balance
                    }
            
            return balances
        except Exception as e:
            logger.error(f"Error getting balance: {e}", exc_info=True)
            return {}
            
    async def get_positions(self) -> List[Dict]:
        """Get open futures positions"""
        try:
            positions = await self.client.futures_position_information()
            return [
                {
                    'symbol': pos['symbol'],
                    'positionAmt': float(pos['positionAmt']),
                    'entryPrice': float(pos['entryPrice']),
                    'unrealizedProfit': float(pos['unrealizedProfit']),
                    'leverage': int(pos['leverage'])
                }
                for pos in positions
                if float(pos['positionAmt']) != 0
            ]
        except Exception as e:
            logger.error(f"Error getting positions: {e}", exc_info=True)
            return []
            
    async def get_position(self, symbol: str) -> Optional[Dict]:
        """Get position for specific symbol"""
        try:
            positions = await self.client.futures_position_information(symbol=symbol)
            if positions:
                pos = positions[0]
                return {
                    'symbol': pos['symbol'],
                    'positionAmt': float(pos['positionAmt']),
                    'entryPrice': float(pos['entryPrice']),
                    'unrealizedProfit': float(pos['unrealizedProfit']),
                    'leverage': int(pos['leverage'])
                }
            return None
        except Exception as e:
            logger.error(f"Error getting position for {symbol}: {e}", exc_info=True)
            return None
            
    async def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Optional[Dict]:
        """Place a futures order"""
        try:
            params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': quantity
            }
            
            if price:
                params['price'] = price
                params['timeInForce'] = 'GTC'
                
            if stop_price:
                params['stopPrice'] = stop_price
                
            order = await self.client.futures_create_order(**params)
            
            logger.info(f"Order placed: {order['orderId']} - {side} {quantity} {symbol}")
            return order
            
        except Exception as e:
            logger.error(f"Error placing order: {e}", exc_info=True)
            return None
            
    async def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel a futures order"""
        try:
            await self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order: {e}", exc_info=True)
            return False
            
    async def get_ticker(self, symbol: str) -> Dict:
        """Get current ticker"""
        try:
            ticker = await self.client.futures_ticker(symbol=symbol)
            return {
                'symbol': ticker['symbol'],
                'price': float(ticker['lastPrice']),
                'volume': float(ticker['volume']),
                'change': float(ticker['priceChangePercent'])
            }
        except Exception as e:
            logger.error(f"Error getting ticker: {e}", exc_info=True)
            return {}
            
    async def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 100
    ) -> List[Dict]:
        """Get historical candlestick data"""
        try:
            klines = await self.client.futures_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades',
                'taker_buy_base', 'taker_buy_quote', 'ignore'
            ])
            
            # Convert to float
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
                
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error getting klines: {e}", exc_info=True)
            return []
            
    async def subscribe_klines(self, symbol: str, interval: str, callback: Callable):
        """Subscribe to real-time candlestick data via WebSocket"""
        try:
            ws = self.bsm.kline_futures_socket(symbol=symbol, interval=interval)
            
            async with ws as stream:
                self.ws_connections[f"{symbol}_{interval}_klines"] = stream
                while True:
                    msg = await stream.recv()
                    if msg:
                        kline = msg['k']
                        data = {
                            'timestamp': kline['t'],
                            'open': float(kline['o']),
                            'high': float(kline['h']),
                            'low': float(kline['l']),
                            'close': float(kline['c']),
                            'volume': float(kline['v']),
                            'is_closed': kline['x']
                        }
                        await callback(data)
                        
        except Exception as e:
            logger.error(f"WebSocket error: {e}", exc_info=True)
            
    async def subscribe_trades(self, symbol: str, callback: Callable):
        """Subscribe to real-time trades via WebSocket"""
        try:
            ws = self.bsm.trade_futures_socket(symbol=symbol)
            
            async with ws as stream:
                self.ws_connections[f"{symbol}_trades"] = stream
                while True:
                    msg = await stream.recv()
                    if msg:
                        trade = {
                            'symbol': msg['s'],
                            'price': float(msg['p']),
                            'quantity': float(msg['q']),
                            'timestamp': msg['T'],
                            'is_buyer_maker': msg['m']
                        }
                        await callback(trade)
                        
        except Exception as e:
            logger.error(f"WebSocket error: {e}", exc_info=True)
