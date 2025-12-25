"""
Example .env file for Stock Advisor System
Copy this to .env and fill in your actual credentials
"""
example_env_content = """
# Broker Configuration
# Choose one: AngelOne or Fyers
BROKER_TYPE=AngelOne

# Angel One Credentials (required if BROKER_TYPE=AngelOne)
ANGELONE_API_KEY=your_angelone_api_key
ANGELONE_CLIENT_CODE=your_client_code
ANGELONE_PASSWORD=your_password
ANGELONE_FEED_TOKEN=your_feed_token

# Fyers Credentials (required if BROKER_TYPE=Fyers)
FYERS_ACCESS_TOKEN=your_fyers_access_token

# WebSocket Configuration
WEBSOCKET_URL=

# Application Settings
DATABASE_PATH=stock_advisor.db
SYMBOLS=RELIANCE-EQ,TCS-EQ,HDFCBANK-EQ,INFY-EQ,ICICIBANK-EQ
BUFFER_SIZE=10000
MIN_TICKS_FOR_ANALYSIS=20
REFRESH_INTERVAL=5

# Technical Analysis Settings
RSI_PERIOD=14
BOLLINGER_PERIOD=20
VWAP_PERIOD=20

# Logging Settings
LOG_LEVEL=INFO
LOG_FILE=stock_advisor.log

# Dashboard Settings
DASHBOARD_HOST=localhost
DASHBOARD_PORT=8501
"""

with open('C:\\Users\\arunp\\ws\\stock-advisor\\.env.example', 'w') as f:
    f.write(example_env_content)