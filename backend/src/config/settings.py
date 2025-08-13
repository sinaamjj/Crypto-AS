"""
Configuration settings for the Trading Signal System
"""
import os
from dataclasses import dataclass
from typing import List

@dataclass
class TradingConfig:
    """Configuration for trading signal parameters"""
    wallet_count: int = 5  # Min. wallets for a signal
    time_window_min: int = 10  # Timeframe for detection in minutes
    default_sl_percent: float = -2.5  # Stop loss in %
    tps_percent: List[float] = None  # Target profit levels
    
    def __post_init__(self):
        if self.tps_percent is None:
            self.tps_percent = [2.0, 3.5, 5.0]

@dataclass
class TelegramConfig:
    """Configuration for Telegram Bot"""
    bot_token: str = os.getenv('TELEGRAM_BOT_TOKEN', '')
    default_parse_mode: str = 'HTML'
    disable_notification: bool = False
    max_message_length: int = 4096

@dataclass
class APIConfig:
    """Configuration for external APIs"""
    telegram_token: str = os.getenv('TELEGRAM_BOT_TOKEN', '')
    kucoin_api_key: str = os.getenv('KUCOIN_API_KEY', '')
    kucoin_api_secret: str = os.getenv('KUCOIN_API_SECRET', '')
    kucoin_api_passphrase: str = os.getenv('KUCOIN_API_PASSPHRASE', '')
    hypurrscan_base_url: str = 'https://hypurrscan.io'

@dataclass
class DatabaseConfig:
    """Database configuration"""
    database_url: str = os.getenv('DATABASE_URL', 'sqlite:///app.db')

# Default wallet addresses to track
DEFAULT_WALLETS = [
    "0xecb63caa47c7c4e77f60f1ce858cf28dc2b82b00",
    "0x00c511ab1b583f4efab3608d0897d377c4de47a6",
    "0x023a3d058020fb76cca98f01b3c48c8938a22355",
    "0x2ba553d9f990a3b66b03b2dc0d030dfc1c061036",
    "0x7b7f72a28fe109fa703eeed7984f2a8a68fedee2",
    "0x183d0567c33e7591c22540e45d2f74730b42a0ca"
]

# Initialize configuration instances
trading_config = TradingConfig()
telegram_config = TelegramConfig()
api_config = APIConfig()
db_config = DatabaseConfig()

