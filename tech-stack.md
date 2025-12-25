# Stock Advisor System - Technology Stack

This document outlines the technology stack for the real-time stock advisory system, detailing the tools, libraries, and services required for implementation.

## System Architecture Overview

The stock advisor system follows a modular architecture with distinct layers for data ingestion, processing, storage, and visualization. The system is designed to be lightweight for initial development and scalable for production deployment.

## Backend Technologies

### Programming Language
- **Python 3.8+** - Primary language for data processing, algorithm implementation, and API integration

### Data Processing & Analysis
- **pandas** - Data manipulation and analysis
- **pandas-ta** - Technical analysis indicators (RSI, Bollinger Bands, VWAP, etc.)
- **NumPy** - Numerical computing for efficient calculations

### Real-time Data Handling
- **asyncio** - Asynchronous programming for non-blocking operations
- **WebSockets** - Real-time data streaming from broker APIs
- **broker-specific SDKs** - Angel One SmartAPI or Fyers WebSocket SDK

### Database
- **SQLite** - Lightweight database for storing signals and historical data
- **SQLAlchemy** - SQL toolkit and ORM (optional, for more complex queries)

## Frontend Technologies

### Web Framework
- **Streamlit** - Rapid web application development for dashboard
- **Plotly** - Interactive charting for technical analysis visualization
- **Pandas** - Data presentation in tabular format

## Development Tools

### Environment Management
- **Virtual Environment** - Isolated Python environment
- **pip** - Python package manager

### Version Control
- **Git** - Source code version control
- **GitHub/GitLab** - Code hosting and collaboration

## Deployment Options

### Local Development
- **Streamlit CLI** - `streamlit run dashboard.py` for local testing

### Cloud Deployment
- **Streamlit Sharing** - Free hosting for Streamlit apps
- **Heroku** - Cloud platform for Python applications
- **AWS/GCP/Azure** - Cloud infrastructure for production deployment

## Security Considerations

### API Security
- **Environment Variables** - Store API keys securely (use python-dotenv)
- **Encrypted Storage** - Secure credential storage in production

## Monitoring & Logging

### Application Monitoring
- **Logging Module** - Built-in Python logging for debugging
- **Custom Logging** - Track signal generation and system performance

## Dependencies Summary

### Python Packages
```txt
pandas
pandas-ta
numpy
streamlit
plotly
websocket-client (or broker-specific WebSocket library)
python-dotenv
sqlalchemy (optional)
twilio (for SMS notifications)
smtplib (for email notifications)
```

### Additional Libraries for Enhanced Features
- **Risk Management**: Custom risk calculation algorithms
- **Advanced Technical Analysis**: ATR, Stochastic Oscillator, CCI, ADX, Ichimoku Cloud, Money Flow Index
- **Backtesting Engine**: Historical data processing and performance metrics
- **Alert System**: Multi-channel notification capabilities

### External Services
- Angel One SmartAPI or Fyers API
- Internet connectivity for real-time data feeds
- Market hours availability (9:15 AM – 3:30 PM IST)

## Angel One API Configuration
- **REST API Endpoint**: `https://apiconnect.angelone.in`
- **WebSocket URL**: `wss://smartapisocket.angelone.in/smart-stream`
- **Required Credentials**:
  - `API_KEY` (from SmartAPI dashboard)
  - `CLIENT_CODE` (your Angel One client ID)
  - `PASSWORD` (your trading password)
  - `TOTP_KEY` (from Angel One mobile app settings - External TOTP section)
- **Automatically Generated**:
  - `FEED_TOKEN` (for WebSocket authentication - generated after login)
  - `JWT_TOKEN` (for REST API authentication - generated after login)