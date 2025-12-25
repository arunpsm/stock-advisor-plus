"""
Configuration Management
Handles application configuration using environment variables
"""
import os
from typing import Optional
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Configuration class to manage application settings
    """
    
    # Market Data Provider Settings
    @staticmethod
    def get_broker_type() -> str:
        """Get the broker type (AngelOne, Fyers, etc.)"""
        return os.getenv('BROKER_TYPE', 'AngelOne').strip().lower()
    
    @staticmethod
    def get_angelone_api_key() -> Optional[str]:
        """Get Angel One API key"""
        return os.getenv('ANGELONE_API_KEY')
    
    @staticmethod
    def get_angelone_client_code() -> Optional[str]:
        """Get Angel One client code"""
        return os.getenv('ANGELONE_CLIENT_CODE')
    
    @staticmethod
    def get_angelone_password() -> Optional[str]:
        """Get Angel One password"""
        return os.getenv('ANGELONE_PASSWORD')
    
    @staticmethod
    def get_angelone_feed_token() -> Optional[str]:
        """Get Angel One feed token"""
        return os.getenv('ANGELONE_FEED_TOKEN')

    @staticmethod
    def get_angelone_totp_key() -> Optional[str]:
        """Get Angel One TOTP key for generating TOTP"""
        return os.getenv('ANGELONE_TOTP_KEY')
    
    @staticmethod
    def get_fyers_access_token() -> Optional[str]:
        """Get Fyers access token"""
        return os.getenv('FYERS_ACCESS_TOKEN')
    
    @staticmethod
    def get_websocket_url() -> str:
        """Get WebSocket URL (can be overridden per broker)"""
        return os.getenv('WEBSOCKET_URL', '')
    
    # Application Settings
    @staticmethod
    def get_database_path() -> str:
        """Get database file path"""
        return os.getenv('DATABASE_PATH', 'stock_advisor.db')
    
    @staticmethod
    def get_symbols() -> str:
        """Get comma-separated list of symbols to track"""
        return os.getenv('SYMBOLS', 'RELIANCE-EQ,TCS-EQ,HDFCBANK-EQ')
    
    @staticmethod
    def get_symbols_list() -> list:
        """Get list of symbols to track"""
        symbols_str = Config.get_symbols()
        return [symbol.strip() for symbol in symbols_str.split(',')]
    
    @staticmethod
    def get_buffer_size() -> int:
        """Get tick buffer size"""
        try:
            return int(os.getenv('BUFFER_SIZE', '10000'))
        except ValueError:
            return 10000
    
    @staticmethod
    def get_min_ticks_for_analysis() -> int:
        """Get minimum ticks required for analysis"""
        try:
            return int(os.getenv('MIN_TICKS_FOR_ANALYSIS', '20'))
        except ValueError:
            return 20
    
    @staticmethod
    def get_refresh_interval() -> int:
        """Get dashboard refresh interval in seconds"""
        try:
            return int(os.getenv('REFRESH_INTERVAL', '5'))
        except ValueError:
            return 5
    
    # Technical Analysis Settings
    @staticmethod
    def get_rsi_period() -> int:
        """Get RSI calculation period"""
        try:
            return int(os.getenv('RSI_PERIOD', '14'))
        except ValueError:
            return 14
    
    @staticmethod
    def get_bollinger_period() -> int:
        """Get Bollinger Bands calculation period"""
        try:
            return int(os.getenv('BOLLINGER_PERIOD', '20'))
        except ValueError:
            return 20
    
    @staticmethod
    def get_vwap_period() -> int:
        """Get VWAP calculation period"""
        try:
            return int(os.getenv('VWAP_PERIOD', '20'))
        except ValueError:
            return 20
    
    # Logging Settings
    @staticmethod
    def get_log_level() -> str:
        """Get logging level"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()
    
    @staticmethod
    def get_log_file() -> str:
        """Get log file path"""
        return os.getenv('LOG_FILE', 'stock_advisor.log')
    
    # Dashboard Settings
    @staticmethod
    def get_dashboard_host() -> str:
        """Get dashboard host"""
        return os.getenv('DASHBOARD_HOST', 'localhost')
    
    @staticmethod
    def get_dashboard_port() -> int:
        """Get dashboard port"""
        try:
            return int(os.getenv('DASHBOARD_PORT', '8501'))
        except ValueError:
            return 8501
    
    # Validation
    @staticmethod
    def validate_config() -> bool:
        """Validate that required configuration is present"""
        broker_type = Config.get_broker_type()

        if broker_type == 'angelone':
            # Check if using mock credentials
            api_key = Config.get_angelone_api_key()
            if api_key and 'mock' in api_key.lower():
                # If using mock credentials, validation passes
                return True
            else:
                # For real Angel One API, we need API key, client code, password, and TOTP key
                required_fields = [
                    Config.get_angelone_api_key(),
                    Config.get_angelone_client_code(),
                    Config.get_angelone_password(),
                    Config.get_angelone_totp_key()
                ]

                for field in required_fields:
                    if not field:
                        return False
        elif broker_type == 'fyers':
            required_fields = [
                Config.get_fyers_access_token()
            ]

            for field in required_fields:
                if not field:
                    return False
        elif broker_type == 'mock':
            # Mock broker doesn't require credentials
            return True
        else:
            print(f"Unsupported broker type: {broker_type}")
            return False

        return True


# Create a global config instance
app_config = Config()