"""
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        # Try multiple .env files in order of priority
        env_file=[".env.demo", ".env.testnet", ".env"],
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Exchange Configuration
    binance_api_key: str = Field(..., description="Binance API Key")
    binance_secret_key: str = Field(..., description="Binance Secret Key")
    binance_testnet: bool = Field(default=True, description="Use Binance Testnet")
    binance_testnet_type: str = Field(
        default="demo", 
        description="Testnet type: 'demo' (demo.binance.com) or 'vision' (testnet.binance.vision)"
    )
    
    bybit_api_key: Optional[str] = Field(default=None, description="Bybit API Key")
    bybit_secret_key: Optional[str] = Field(default=None, description="Bybit Secret Key")
    
    # Database Configuration
    redis_host: str = Field(default="localhost", description="Redis Host")
    redis_port: int = Field(default=6379, description="Redis Port")
    redis_db: int = Field(default=0, description="Redis Database")
    redis_password: Optional[str] = Field(default=None, description="Redis Password")
    
    postgres_host: str = Field(default="localhost", description="PostgreSQL Host")
    postgres_port: int = Field(default=5432, description="PostgreSQL Port")
    postgres_db: str = Field(default="trading_bot", description="PostgreSQL Database")
    postgres_user: str = Field(default="trading_bot", description="PostgreSQL User")
    postgres_password: str = Field(..., description="PostgreSQL Password")
    
    # Telegram Configuration
    telegram_bot_token: Optional[str] = Field(default=None, description="Telegram Bot Token")
    telegram_chat_id: Optional[str] = Field(default=None, description="Telegram Chat ID")
    
    # Trading Configuration
    max_position_size: float = Field(default=0.1, description="Maximum position size (BTC)")
    risk_percentage: float = Field(default=1.0, description="Risk percentage per trade")
    max_daily_loss: float = Field(default=5.0, description="Maximum daily loss percentage")
    stop_loss_percentage: float = Field(default=2.0, description="Default stop loss percentage")
    take_profit_percentage: float = Field(default=5.0, description="Default take profit percentage")
    
    # Application Settings
    environment: str = Field(default="development", description="Environment (development/production)")
    log_level: str = Field(default="INFO", description="Logging level")
    api_host: str = Field(default="0.0.0.0", description="API Host")
    api_port: int = Field(default=8000, description="API Port")
    
    # Machine Learning
    ml_model_path: str = Field(default="models/ml_model.h5", description="ML Model Path")
    ml_enabled: bool = Field(default=False, description="Enable ML predictions")
    
    @property
    def postgres_url(self) -> str:
        """Get PostgreSQL connection URL"""
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def redis_url(self) -> str:
        """Get Redis connection URL"""
        password_part = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{password_part}{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() == "production"


# Global settings instance
settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings instance"""
    global settings
    if settings is None:
        settings = Settings()
    return settings
