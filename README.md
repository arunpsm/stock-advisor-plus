# Stock Advisor System

A real-time stock advisory system that provides buy/sell signals based on technical analysis indicators for the Indian stock market.

## Features

- Real-time market data ingestion from broker APIs (Angel One or Fyers)
- Technical analysis with indicators like RSI, Bollinger Bands, VWAP, MACD
- Advanced technical indicators: ATR, Stochastic Oscillator, CCI, ADX, Ichimoku Cloud, Money Flow Index
- Automated signal generation (BUY/SELL/HOLD)
- Comprehensive risk management with volatility, Value at Risk (VaR), and maximum drawdown calculations
- Position sizing algorithms with automatic stop-loss and take-profit calculations
- Portfolio management with position tracking and performance metrics
- Backtesting engine for strategy validation and walk-forward analysis
- Multi-channel alert system (email and SMS) for signals and risk events
- Historical data storage and retrieval
- Interactive dashboard with real-time charts, portfolio overview, and risk metrics
- Configurable trading parameters and risk management

## Architecture

The system follows a modular, event-driven architecture with comprehensive risk management:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Broker APIs   │───▶│ Data Ingestion   │───▶│ Signal Engine   │
│ (Angel One/     │    │ Layer            │    │                 │
│  Fyers)         │    │ - WebSocket      │    │ - Technical     │
│                 │    │ - AsyncIO        │    │   Analysis      │
│                 │    │ - Tick Storage   │    │ - Signal Gen.   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                          │
                              ▼                          ▼
                    ┌──────────────────┐    ┌─────────────────┐
                    │ Risk Management  │    │ Dashboard UI    │
                    │ Layer            │    │ (Streamlit)     │
                    │ - Risk Calculator│◀───│                 │
                    │ - Position Risk  │    │ - Real-time     │
                    │   Manager        │    │   Charts        │
                    │ - Portfolio      │    │ - Signal Table  │
                    │   Manager        │    │ - Portfolio     │
                    └──────────────────┘    │   Overview      │
                              │             └─────────────────┘
                              ▼
                    ┌──────────────────┐
                    │ Data Persistence │
                    │ Layer            │
                    │ - SQLite         │
                    │ - Signal Storage │
                    │ - Position &     │
                    │   Performance    │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ Alert &          │
                    │ Notification     │
                    │ System           │
                    │ - Email Alerts   │
                    │ - SMS Alerts     │
                    │ - Risk Events    │
                    └──────────────────┘
```

## Requirements

- Python 3.8+
- Broker API account (Angel One SmartAPI or Fyers)
- Stable internet connection

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your broker credentials (use `.env.example` as template)
4. Run the application:
   ```bash
   python -m src.app
   ```
5. Or run the dashboard separately:
   ```bash
   streamlit run src/dashboard/dashboard.py
   ```

## Configuration

Copy `.env.example` to `.env` and fill in your broker credentials:

```bash
# Choose broker type: AngelOne or Fyers
BROKER_TYPE=AngelOne

# Angel One credentials
# Get these from Angel One SmartAPI dashboard: https://smartapi.angelbroking.com/
# TOTP_KEY is found in Angel One mobile app settings (External TOTP)
# REST API Endpoint: https://apiconnect.angelone.in
# WebSocket URL: wss://smartapisocket.angelone.in/smart-stream
ANGELONE_API_KEY=your_api_key
ANGELONE_CLIENT_CODE=your_client_code
ANGELONE_PASSWORD=your_password
ANGELONE_TOTP_KEY=your_totp_key
# FEED_TOKEN is now generated automatically after login

# Fyers credentials
FYERS_ACCESS_TOKEN=your_access_token

# Other settings
SYMBOLS=RELIANCE-EQ,TCS-EQ,HDFCBANK-EQ
```

### Angel One API Setup

1. **Register for Angel One SmartAPI**: Visit https://smartapi.angelbroking.com/
2. **Get your credentials**:
   - API_KEY: From SmartAPI dashboard
   - CLIENT_CODE: Your Angel One client ID
   - PASSWORD: Your trading password
   - TOTP_KEY: From Angel One mobile app settings (External TOTP section)
3. **System automatically generates**:
   - FEED_TOKEN: For WebSocket authentication (generated after login)
   - JWT_TOKEN: For REST API authentication (generated after login)
4. **REST API Endpoint**: `https://apiconnect.angelone.in`
5. **WebSocket URL**: `wss://smartapisocket.angelone.in/smart-stream`

## Modules

### 1. Data Models (`src/data_models/`)
- `TickData`: Represents market tick data
- `SignalData`: Represents trading signals
- `PerformanceData`: Represents performance metrics

### 2. Data Ingestion (`src/data_ingestion/`)
- `market_data_provider.py`: Broker API integrations
- `data_ingestion.py`: Data validation and buffering

### 3. Signal Engine (`src/signal_engine/`)
- `technical_analyzer.py`: Technical indicator calculations
- `signal_engine.py`: Signal generation logic

### 4. Persistence (`src/persistence/`)
- `data_persistence.py`: Database operations

### 5. Dashboard (`src/dashboard/`)
- `dashboard.py`: Streamlit-based UI

### 6. Risk Management (`src/risk_management/`)
- `risk_calculator.py`: Risk metric calculations
- `portfolio_manager.py`: Portfolio tracking and management

### 7. Backtesting (`src/backtesting/`)
- `backtesting_engine.py`: Historical strategy validation

### 8. Alerts (`src/alerts/`)
- `notification_service.py`: Alert and notification system

### 9. Utilities (`src/utils/`)
- `config.py`: Configuration management
- `logging_config.py`: Logging setup

## Testing

Run the tests:
```bash
python -m pytest tests/
```

## Running in Production

For production use:
1. Ensure proper error handling and monitoring
2. Set up proper logging
3. Implement backup strategies
4. Add additional security measures
5. Perform thorough testing with paper trading before live trading

## Risk Disclaimer

This system is for educational purposes only. Trading involves substantial risk of loss. Past performance does not guarantee future results. Always consult with a qualified financial advisor before making investment decisions.

## License

[Specify your license here]