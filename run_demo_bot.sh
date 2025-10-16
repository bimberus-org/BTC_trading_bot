#!/bin/bash
# Quick script to run bot with demo configuration

echo "=========================================="
echo "Starting BTC Trading Bot - DEMO MODE"
echo "=========================================="
echo ""
echo "Using configuration: .env.demo"
echo "Testnet: demo.binance.com"
echo ""
echo "Press Ctrl+C to stop the bot"
echo ""

cd "$(dirname "$0")"
source venv/bin/activate
ENV_FILE=.env.demo python3 -m bot.main
