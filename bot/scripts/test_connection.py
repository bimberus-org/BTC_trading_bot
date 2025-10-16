"""
Test Binance Testnet connection and API keys
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.logger import setup_logging
from bot.exchanges.binance_client import BinanceClient
from bot.config import get_settings
import logging

logger = logging.getLogger(__name__)


async def test_connection():
    """Test Binance connection and display account info"""
    setup_logging()
    
    print("=" * 80)
    print("BINANCE TESTNET CONNECTION TEST")
    print("=" * 80)
    
    try:
        # Load settings
        settings = get_settings()
        
        print(f"\n📋 Configuration:")
        print(f"  Testnet: {settings.binance_testnet}")
        print(f"  API Key: {settings.binance_api_key[:10]}...")
        print(f"  Environment: {settings.environment}")
        
        # Initialize client
        print("\n🔌 Connecting to Binance...")
        client = BinanceClient()
        await client.connect()
        
        print("✅ Connected successfully!")
        
        # Test 1: Get account balance
        print("\n💰 Account Balance:")
        balance = await client.get_balance()
        
        if balance:
            for asset, info in balance.items():
                if info['total'] > 0:
                    print(f"  {asset}: {info['total']:.8f} (Available: {info['available']:.8f})")
        else:
            print("  No balance data available")
            
        # Test 2: Get current price
        print("\n📊 Current Market Prices:")
        symbols = ['BTCUSDT', 'ETHUSDT']
        
        for symbol in symbols:
            try:
                ticker = await client.client.futures_symbol_ticker(symbol=symbol)
                price = float(ticker['price'])
                print(f"  {symbol}: ${price:,.2f}")
            except Exception as e:
                print(f"  {symbol}: Error - {e}")
                
        # Test 3: Get klines data
        print("\n📈 Historical Data Test:")
        klines = await client.get_klines(
            symbol='BTCUSDT',
            interval='5m',
            limit=10
        )
        
        if klines:
            print(f"  Retrieved {len(klines)} candles")
            latest = klines[-1]
            print(f"  Latest candle:")
            print(f"    Open: ${latest['open']:,.2f}")
            print(f"    High: ${latest['high']:,.2f}")
            print(f"    Low: ${latest['low']:,.2f}")
            print(f"    Close: ${latest['close']:,.2f}")
            print(f"    Volume: {latest['volume']:,.4f}")
        else:
            print("  No kline data retrieved")
            
        # Test 4: Get open positions
        print("\n📍 Open Positions:")
        positions = await client.get_positions()
        
        if positions:
            for pos in positions:
                if float(pos.get('positionAmt', 0)) != 0:
                    print(f"  {pos['symbol']}: {pos['positionAmt']} @ ${pos['entryPrice']}")
        else:
            print("  No open positions")
            
        # Test 5: Check if testnet funds are available
        print("\n💵 Testnet Account Status:")
        usdt_balance = balance.get('USDT', {}).get('available', 0)
        
        if usdt_balance > 0:
            print(f"  ✅ Ready to trade! Available: ${usdt_balance:,.2f} USDT")
            print(f"  📝 You can place orders with this balance")
        else:
            print(f"  ⚠️  No USDT balance!")
            print(f"  📝 Get testnet funds from: https://testnet.binancefuture.com/")
            
        print("\n" + "=" * 80)
        print("CONNECTION TEST COMPLETE")
        print("=" * 80)
        
        # Cleanup
        await client.disconnect()
        
        return True
        
    except Exception as e:
        print(f"\n❌ Connection test failed!")
        print(f"Error: {e}")
        logger.error(f"Connection test error: {e}", exc_info=True)
        return False


def main():
    try:
        result = asyncio.run(test_connection())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
