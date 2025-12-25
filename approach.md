# Stock Advisor Plus - Implementation Approach

This document outlines the step-by-step approach for building a real-time stock advisory system that connects to Indian stock market data feeds and generates buy/sell signals based on technical indicators with comprehensive risk management.

## Step 1: Broker Account & API Setup (Data Source)

### Problem
Scraping stock data from websites is fragile and unreliable for real-time applications.

### Solution
Open an account with a broker that provides reliable API access for retail users.

### Recommended Brokers
- **Angel One (SmartAPI)** - Free API access for retail users
- **Fyers** - Free API access for retail users
- *Note: Zerodha charges ₹2,000/month for API access*

### Angel One API Configuration
- **REST API Endpoint**: `https://apiconnect.angelone.in`
- **WebSocket URL**: `wss://smartapisocket.angelone.in/smart-stream`
- **Required Credentials**:
  - `API_KEY` (from SmartAPI dashboard)
  - `CLIENT_CODE` (your Angel One client ID)
  - `PASSWORD` (your trading password)
  - `TOTP_KEY` (for generating TOTP - found in Angel One mobile app settings)
- **Automatically Generated**:
  - `FEED_TOKEN` (generated programmatically after successful login)
  - `JWT_TOKEN` (for REST API authentication)

### Action Items
- Register for an account with either Angel One or Fyers
- Generate your API credentials: API Key, API Secret, and Client ID
- For Angel One: Generate Feed Token from SmartAPI dashboard
- Test API connectivity with basic endpoints

## Step 2: Real-time Data Ingestion Layer

### Objective
Create a persistent connection to receive real-time stock price updates (ticks) during market hours.

### Technical Requirements
- **Market Hours**: 9:15 AM – 3:30 PM (Indian Standard Time)
- **Connection Type**: WebSocket for real-time data streaming
- **Technology**: Python with asyncio for non-blocking operations

### Implementation
- Write a Python script using the broker's WebSocket SDK
- Subscribe to specific stock symbols (e.g., "NSE:RELIANCE-EQ", "NSE:TCS-EQ")
- Implement reconnection logic for network interruptions
- Use asyncio to handle concurrent operations without blocking

## Step 3: Advisory Logic Engine ("The Brain")

### Purpose
Implement technical analysis algorithms to generate buy/sell signals based on market indicators.

### Technical Stack
- **Library**: pandas-ta for technical indicator calculations
- **Indicators**: RSI, Bollinger Bands, VWAP, Moving Averages, etc.
- **Data Structure**: Pandas DataFrame for efficient data manipulation

### Logic Flow
1. Store the last N price ticks in a Pandas DataFrame (e.g., last 50 ticks)
2. On each new tick arrival, recalculate relevant technical indicators
3. Apply trading logic: `if rsi < 30 and price > vwap: print("BUY ALERT")`
4. Store generated signals for historical analysis

## Step 4: Risk Management System

### Purpose
Implement comprehensive risk management to protect capital and optimize position sizing.

### Components
- **Risk Calculator**: Calculates volatility, Value at Risk (VaR), maximum drawdown, Sharpe ratio
- **Position Risk Manager**: Evaluates signals against risk parameters before execution
- **Stop-Loss and Take-Profit**: Automatic calculation based on risk percentage and reward-to-risk ratios
- **Position Sizing**: Calculate optimal position size based on account balance and risk tolerance

### Risk Parameters
- Maximum risk per trade: 1-2% of account
- Maximum position size: 5-10% of account
- Maximum portfolio risk: 20% of account

## Step 5: Portfolio Management System

### Purpose
Track and manage the trading portfolio with real-time performance metrics.

### Features
- **Position Tracking**: Monitor open and closed positions
- **Portfolio Metrics**: Calculate total value, returns, win rate, and risk metrics
- **Cash Management**: Track available cash and invested capital
- **Performance Analytics**: Detailed P&L analysis for individual positions and overall portfolio

## Step 6: Advanced Technical Indicators

### Purpose
Enhance signal generation with additional sophisticated indicators.

### Indicators Added
- **Average True Range (ATR)**: Measure of volatility
- **Stochastic Oscillator**: Momentum indicator comparing closing price to price range
- **Commodity Channel Index (CCI)**: Identifies new trends or overbought/oversold conditions
- **Average Directional Index (ADX)**: Measures trend strength
- **Ichimoku Cloud**: Comprehensive indicator for support/resistance, trend direction, and momentum
- **Money Flow Index (MFI)**: Volume-based RSI alternative

## Step 7: Backtesting and Validation

### Purpose
Validate trading strategies using historical data before live deployment.

### Features
- **Backtesting Engine**: Test strategies on historical data
- **Performance Metrics**: Total return, Sharpe ratio, max drawdown, win rate
- **Walk-Forward Analysis**: Validate strategy robustness across different market conditions
- **Risk-Adjusted Returns**: Account for risk in performance evaluation

## Step 8: Data Persistence Layer ("The State")

### Requirement
Maintain historical record of all generated signals for analysis and audit purposes.

### Solution
- **Database**: SQLite (single file, zero setup, built into Python)
- **Table Structure**: `signals` table with columns:
  - `timestamp`: When the signal was generated
  - `symbol`: The stock symbol (e.g., "NSE:RELIANCE-EQ")
  - `price`: Current price when signal was triggered
  - `action`: "BUY", "SELL", or "HOLD" recommendation
  - `indicators`: JSON string of indicator values at signal time
  - `confidence`: Signal confidence level
  - `position_size`: Calculated position size
  - `stop_loss`: Calculated stop-loss price
  - `take_profit`: Calculated take-profit price

### Benefits
- Lightweight and portable
- No external database server required
- Built-in Python support
- Sufficient for demo and small-scale production

## Step 9: Alert and Notification System

### Purpose
Provide real-time notifications for signals, risk events, and portfolio changes.

### Features
- **Multi-channel Notifications**: Email and SMS alerts
- **Alert Types**: Signal alerts, risk alerts, portfolio alerts, price alerts
- **Severity Levels**: Critical, high, medium, and low severity classification
- **Custom Price Watches**: Set custom price targets with automated alerts

## Step 10: User Interface ("The Demo")

### Objective
Create a comprehensive dashboard to visualize real-time signals, portfolio metrics, and risk management.

### Technology Choice
- **Framework**: Streamlit (Python-based web app framework)
- **Rationale**: Avoid complexity of React/Node.js for initial demo
- **Development Speed**: 10 lines of Streamlit code can create functional UI

### Dashboard Features
- **Real-time signals table** showing latest buy/sell recommendations
- **Interactive price charts** with technical indicators
- **Portfolio overview** with allocation charts and metrics
- **Risk metrics display** with volatility, drawdown, and exposure
- **Symbol selection dropdown**
- **Historical signal performance metrics**
- **Command to run**: `streamlit run dashboard.py`

### Deployment
- Local development: `streamlit run dashboard.py`
- Cloud deployment: Streamlit Sharing or similar platforms