#!/usr/bin/env python3
"""
Script to get your Telegram Chat ID - using standard library only
"""
import sys
from pathlib import Path
import json
import urllib.request
import urllib.parse
import os

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Try to load .env file (try .env.demo, .env.testnet, and .env)
try:
    from dotenv import load_dotenv
    base_path = Path(__file__).parent.parent.parent
    env_files = [
        base_path / '.env.demo',
        base_path / '.env.testnet',
        base_path / '.env'
    ]
    
    loaded = False
    for env_file in env_files:
        if env_file.exists():
            load_dotenv(env_file)
            print(f"✅ Loaded config from {env_file.name}")
            loaded = True
            break
    
    if not loaded:
        print("⚠️  No .env file found!")
except ImportError:
    print("⚠️  python-dotenv not installed, reading .env manually...")
    # Manual .env loading
    base_path = Path(__file__).parent.parent.parent
    env_files = [
        base_path / '.env.demo',
        base_path / '.env.testnet',
        base_path / '.env'
    ]
    
    for env_file in env_files:
        if env_file.exists():
            print(f"✅ Loading config from {env_file.name}")
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
            break


def get_chat_id():
    """Get Telegram Chat ID from bot"""
    
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN not found!")
        print("\nChecked files:")
        print("  - .env.demo")
        print("  - .env.testnet")
        print("  - .env")
        print("\nPlease add your bot token to one of these files:")
        print("TELEGRAM_BOT_TOKEN=your_token_here")
        return
    
    print("=" * 80)
    print("TELEGRAM CHAT ID FINDER")
    print("=" * 80)
    print(f"\n✅ Bot Token found: {token[:10]}...{token[-5:]}")
    
    print("\n📋 INSTRUCTIONS:")
    print("-" * 80)
    print("1. Open Telegram app")
    print("2. Search for your bot by username")
    print("3. Start a chat with the bot (click START or send /start)")
    print("4. Send ANY message to your bot (e.g., 'Hello')")
    print("5. Come back here and press ENTER")
    print("-" * 80)
    
    input("\n⏸️  Press ENTER after you've sent a message to your bot...")
    
    print("\n🔍 Checking for messages...")
    
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status != 200:
                print(f"❌ Error: HTTP {response.status}")
                text = response.read().decode('utf-8')
                print(f"Response: {text}")
                return
            
            data = json.loads(response.read().decode('utf-8'))
            
            if not data.get('ok'):
                print(f"❌ API Error: {data.get('description', 'Unknown error')}")
                return
            
            updates = data.get('result', [])
            
            if not updates:
                print("\n⚠️  No messages found!")
                print("\nMake sure you:")
                print("  1. Started a chat with your bot in Telegram")
                print("  2. Sent at least one message")
                print("  3. Used the correct bot token")
                print("\nTry again after sending a message!")
                return
            
            print(f"\n✅ Found {len(updates)} message(s)!")
            print("\n" + "=" * 80)
            print("YOUR CHAT INFORMATION")
            print("=" * 80)
            
            # Show all unique chats
            seen_chats = set()
            
            for update in updates:
                message = update.get('message', {})
                chat = message.get('chat', {})
                from_user = message.get('from', {})
                
                chat_id = chat.get('id')
                if chat_id and chat_id not in seen_chats:
                    seen_chats.add(chat_id)
                    
                    chat_type = chat.get('type', 'unknown')
                    first_name = from_user.get('first_name', 'Unknown')
                    username = from_user.get('username', 'no username')
                    
                    print(f"\n📱 Chat #{len(seen_chats)}:")
                    print(f"   Chat ID: {chat_id}")
                    print(f"   Type: {chat_type}")
                    print(f"   Name: {first_name}")
                    print(f"   Username: @{username}")
                    print(f"   Message: {message.get('text', 'N/A')}")
            
            if seen_chats:
                main_chat_id = list(seen_chats)[0]
                
                print("\n" + "=" * 80)
                print("💾 ADD THIS TO YOUR .env FILE:")
                print("=" * 80)
                print(f"\nTELEGRAM_CHAT_ID={main_chat_id}")
                
                print("\n" + "=" * 80)
                print("✅ DONE!")
                print("=" * 80)
                
                # Test sending a message
                print("\n🧪 Testing notification...")
                
                test_url = f"https://api.telegram.org/bot{token}/sendMessage"
                test_data = {
                    'chat_id': main_chat_id,
                    'text': '✅ Success! Your BTC Trading Bot can now send you notifications!\n\n🤖 Bot is configured correctly.',
                    'parse_mode': 'HTML'
                }
                
                try:
                    data = urllib.parse.urlencode(test_data).encode('utf-8')
                    req = urllib.request.Request(test_url, data=data)
                    with urllib.request.urlopen(req, timeout=10) as test_response:
                        if test_response.status == 200:
                            print("✅ Test message sent! Check your Telegram!")
                        else:
                            print("⚠️  Could not send test message")
                except Exception as e:
                    print(f"⚠️  Could not send test message: {e}")
                
    except urllib.error.HTTPError as e:
        print(f"\n❌ HTTP Error: {e.code} - {e.reason}")
        print(f"Response: {e.read().decode('utf-8')}")
    except urllib.error.URLError as e:
        print(f"\n❌ Connection Error: {e.reason}")
        print("\nCheck your internet connection!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nCheck your internet connection and bot token!")


def main():
    print("\n" + "=" * 80)
    print("   🤖 TELEGRAM CHAT ID FINDER FOR BTC TRADING BOT")
    print("=" * 80)
    
    try:
        get_chat_id()
    except KeyboardInterrupt:
        print("\n\n⏹️  Cancelled by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
