#!/bin/bash
# Quick test script for Binance Testnet (supports both demo and vision)

# Parse arguments
TESTNET_TYPE="${1:-demo}"  # default to demo
ENV_FILE=".env.${TESTNET_TYPE}"

echo "=========================================="
echo "BTC Trading Bot - Quick Test"
echo "=========================================="
echo ""
echo "🎯 Testnet Type: $TESTNET_TYPE"
echo "📁 Config File: $ENV_FILE"
echo ""

# Check if env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ $ENV_FILE file not found!"
    echo ""
    echo "Available options:"
    echo "  1. demo.binance.com (RECOMMENDED):"
    echo "     ./quick_test.sh demo"
    echo "     Get keys: https://demo.binance.com/en/my/settings/api-management"
    echo ""
    echo "  2. testnet.binance.vision (Legacy):"
    echo "     ./quick_test.sh vision"
    echo "     Get keys: https://testnet.binance.vision/"
    echo ""
    echo "See DEMO_BINANCE_SETUP.md for detailed setup guide"
    exit 1
fi

echo "✅ $ENV_FILE file found"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found!"
    exit 1
fi

# Check venv
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Creating venv..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

echo "Step 1: Testing connection..."
echo "------------------------------"

# Test connection using the specified env file
export ENV_FILE="$ENV_FILE"

python3 << 'PYEOF'
import os
import sys
from pathlib import Path

# Load env file
env_file = os.getenv('ENV_FILE', '.env.demo')
env_path = Path(env_file)

if not env_path.exists():
    print(f"❌ {env_file} not found!")
    sys.exit(1)

with open(env_path) as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            os.environ[key.strip()] = value.strip()

print(f"✅ Loaded config from {env_file}")
print(f"   BINANCE_TESTNET: {os.getenv('BINANCE_TESTNET', 'NOT SET')}")
print(f"   BINANCE_TESTNET_TYPE: {os.getenv('BINANCE_TESTNET_TYPE', 'NOT SET')}")
print()

try:
    from binance.client import Client
    
    testnet_enabled = os.getenv('BINANCE_TESTNET', 'false').lower() == 'true'
    testnet_type = os.getenv('BINANCE_TESTNET_TYPE', 'demo')
    
    client = Client(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_SECRET_KEY')
    )
    
    # Override URL based on testnet type
    if testnet_enabled and testnet_type == 'demo':
        client.API_URL = 'https://demo-api.binance.com/api'
        print("🌐 Using demo.binance.com")
    elif testnet_enabled and testnet_type == 'vision':
        client.API_URL = 'https://testnet.binance.vision/api'
        print("🌐 Using testnet.binance.vision")
    else:
        print("🔴 Using MAINNET (REAL MONEY!)")
    
    print()
    
    # Test connection
    account = client.get_account()
    ticker = client.get_symbol_ticker(symbol="BTCUSDT")
    btc_price = float(ticker['price'])
    
    balances = {b['asset']: float(b['free']) for b in account['balances'] if float(b['free']) > 0}
    
    print("✅ Connection successful!")
    print(f"   BTC Price: ${btc_price:,.2f}")
    print(f"   Active assets: {len(balances)}")
    print()
    
    if len(balances) > 0:
        print("💰 Top 5 balances:")
        for asset, amount in list(balances.items())[:5]:
            print(f"   {asset}: {amount:.8f}")
    
    # Send Telegram notification if configured
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if telegram_token and telegram_chat_id:
        print()
        print("📱 Sending Telegram notification...")
        
        import urllib.request
        import urllib.parse
        import json
        
        url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
        
        message = f"""✅ <b>Quick Test Passed!</b>

📊 <b>Testnet:</b> {testnet_type}
💰 <b>BTC Price:</b> ${btc_price:,.2f}
🔢 <b>Active Assets:</b> {len(balances)}

<b>Config:</b> {env_file}"""
        
        data = urllib.parse.urlencode({
            'chat_id': telegram_chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }).encode('utf-8')
        
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            if result.get('ok'):
                print("✅ Telegram notification sent!")
    
    sys.exit(0)
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print()
    print("💡 Troubleshooting:")
    print("   1. Check API keys are correct")
    print("   2. Check API keys have proper permissions")
    print("   3. For demo: Use keys from demo.binance.com")
    print("   4. For vision: Use keys from testnet.binance.vision")
    print()
    print("See DEMO_BINANCE_SETUP.md for setup guide")
    sys.exit(1)

PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Connection test failed!"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ ALL TESTS PASSED!"
echo "=========================================="
echo ""
echo "🎯 Next steps:"
echo ""
echo "  1. Paper trading (5 min test):"
echo "     ENV_FILE=$ENV_FILE python3 -m bot.scripts.paper_trade --duration 5"
echo ""
echo "  2. Run backtest:"
echo "     ENV_FILE=$ENV_FILE python3 -m bot.scripts.run_backtest --strategy trendfollowing"
echo ""
echo "  3. Start live bot:"
echo "     ENV_FILE=$ENV_FILE python3 -m bot.main"
echo ""
echo "📚 Documentation:"
echo "   Demo setup:    cat DEMO_BINANCE_SETUP.md"
echo "   Telegram:      cat TELEGRAM_SETUP.md"
echo "   Testing:       cat TESTING.md"
echo ""

