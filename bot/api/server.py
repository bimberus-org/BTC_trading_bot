"""
FastAPI server for bot control and monitoring
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import logging

from bot.config import get_settings
from bot.core.bot import TradingBot

logger = logging.getLogger(__name__)

app = FastAPI(
    title="BTC Trading Bot API",
    description="REST API for controlling and monitoring the trading bot",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global bot instance
bot_instance: Optional[TradingBot] = None


# Request models
class StrategyConfig(BaseModel):
    name: str
    symbol: str
    interval: str = "5m"
    parameters: Optional[Dict] = None


class OrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    order_type: str = "MARKET"


# Dependency to get bot instance
async def get_bot() -> TradingBot:
    global bot_instance
    if bot_instance is None:
        raise HTTPException(status_code=503, detail="Bot not initialized")
    return bot_instance


@app.on_event("startup")
async def startup_event():
    """Initialize bot on startup"""
    global bot_instance
    try:
        bot_instance = TradingBot()
        await bot_instance.initialize()
        logger.info("API server started")
    except Exception as e:
        logger.error(f"Failed to initialize bot: {e}", exc_info=True)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global bot_instance
    if bot_instance:
        await bot_instance.stop()
    logger.info("API server stopped")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with HTML dashboard"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>BTC Trading Bot</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            .status { padding: 20px; background: #f0f0f0; border-radius: 5px; margin: 20px 0; }
            .endpoint { background: #e8f4f8; padding: 10px; margin: 10px 0; border-left: 4px solid #2196F3; }
            .method { font-weight: bold; color: #2196F3; }
        </style>
    </head>
    <body>
        <h1>🤖 BTC Trading Bot API</h1>
        <div class="status">
            <h2>Status: Running</h2>
            <p>Bot is operational and ready to trade</p>
        </div>
        
        <h2>Available Endpoints:</h2>
        
        <div class="endpoint">
            <span class="method">GET</span> /status - Get bot status
        </div>
        
        <div class="endpoint">
            <span class="method">POST</span> /start - Start trading bot
        </div>
        
        <div class="endpoint">
            <span class="method">POST</span> /stop - Stop trading bot
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /positions - Get current positions
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /balance - Get account balance
        </div>
        
        <div class="endpoint">
            <span class="method">POST</span> /strategy - Add trading strategy
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /docs - Interactive API documentation
        </div>
    </body>
    </html>
    """


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/status")
async def get_status(bot: TradingBot = Depends(get_bot)):
    """Get current bot status"""
    try:
        status = await bot.get_status()
        return status
    except Exception as e:
        logger.error(f"Error getting status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/start")
async def start_bot(bot: TradingBot = Depends(get_bot)):
    """Start the trading bot"""
    try:
        await bot.start()
        return {"message": "Bot started successfully", "status": "running"}
    except Exception as e:
        logger.error(f"Error starting bot: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/stop")
async def stop_bot(bot: TradingBot = Depends(get_bot)):
    """Stop the trading bot"""
    try:
        await bot.stop()
        return {"message": "Bot stopped successfully", "status": "stopped"}
    except Exception as e:
        logger.error(f"Error stopping bot: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/positions")
async def get_positions(bot: TradingBot = Depends(get_bot)):
    """Get current open positions"""
    try:
        if not bot.exchange:
            raise HTTPException(status_code=503, detail="Exchange not connected")
        positions = await bot.exchange.get_positions()
        return {"positions": positions}
    except Exception as e:
        logger.error(f"Error getting positions: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/balance")
async def get_balance(bot: TradingBot = Depends(get_bot)):
    """Get account balance"""
    try:
        if not bot.exchange:
            raise HTTPException(status_code=503, detail="Exchange not connected")
        balance = await bot.exchange.get_balance()
        return {"balance": balance}
    except Exception as e:
        logger.error(f"Error getting balance: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/strategy")
async def add_strategy(config: StrategyConfig, bot: TradingBot = Depends(get_bot)):
    """Add a new trading strategy"""
    try:
        # Import strategy dynamically
        if config.name.lower() == "trendfollowing":
            from bot.strategies.trend_following import TrendFollowingStrategy
            strategy = TrendFollowingStrategy(
                symbol=config.symbol,
                interval=config.interval
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unknown strategy: {config.name}")
        
        await bot.add_strategy(strategy)
        return {
            "message": f"Strategy {config.name} added successfully",
            "strategy": config.name,
            "symbol": config.symbol
        }
    except Exception as e:
        logger.error(f"Error adding strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/order")
async def place_order(order: OrderRequest, bot: TradingBot = Depends(get_bot)):
    """Manually place an order"""
    try:
        if not bot.exchange:
            raise HTTPException(status_code=503, detail="Exchange not connected")
            
        result = await bot.exchange.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity
        )
        
        if not result:
            raise HTTPException(status_code=500, detail="Order placement failed")
            
        return {"message": "Order placed successfully", "order": result}
    except Exception as e:
        logger.error(f"Error placing order: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/performance")
async def get_performance():
    """Get performance metrics"""
    # TODO: Implement performance tracking
    return {
        "total_trades": 0,
        "winning_trades": 0,
        "losing_trades": 0,
        "win_rate": 0.0,
        "total_pnl": 0.0,
        "sharpe_ratio": 0.0
    }
