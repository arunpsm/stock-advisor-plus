# Stock Advisor System - Dependencies and Human Requirements

## Technical Dependencies

### Software Dependencies
- Python 3.8+
- Required Python packages (see requirements.txt):
  - pandas>=1.5.0
  - pandas-ta>=0.3.14 (for technical indicators)
  - numpy>=1.21.0
  - streamlit>=1.28.0 (for dashboard)
  - plotly>=5.15.0 (for charting)
  - websockets>=10.4 (for WebSocket connections)
  - python-dotenv>=1.0.0 (for configuration)
  - asyncio (for async operations)
  - sqlite3 (for database)

### External Services Required
- **Broker API Account**: Either Angel One SmartAPI or Fyers API
  - API credentials (keys, tokens, passwords)
  - Valid subscription for market data
  - WebSocket access permissions

### Hardware Requirements
- Modern computer with sufficient RAM (8GB+ recommended)
- Stable internet connection for real-time data
- Sufficient disk space for SQLite database (100MB+ for extended use)

## Human Dependencies & Requirements

### Development Team
1. **Python Developer** (1 person)
   - Experience with Python 3.8+
   - Knowledge of async programming
   - Experience with pandas and data analysis
   - Understanding of financial markets and technical indicators

2. **Frontend Developer** (Optional, 1 person)
   - Experience with Streamlit
   - Knowledge of data visualization
   - UI/UX design skills

3. **DevOps Engineer** (Optional, 1 person)
   - Experience with deployment
   - Knowledge of security best practices
   - Database management skills

### Trading Team
1. **Quantitative Analyst** (1 person)
   - Understanding of technical indicators (RSI, Bollinger Bands, VWAP, MACD, etc.)
   - Ability to validate and improve trading strategies
   - Risk management knowledge

2. **Trading Supervisor** (1 person)
   - Oversight of automated trading signals
   - Manual verification of signals before execution
   - Market knowledge and experience

### Broker Account Requirements
1. **Broker Account** (1 account minimum)
   - Active trading account with Angel One or Fyers
   - API access enabled
   - Sufficient permissions for real-time data
   - Valid API credentials (keys, tokens, passwords)
   - For Angel One: TOTP key from mobile app settings for 2FA

## Setup & Configuration Requirements

### Initial Setup Tasks
1. **Broker API Setup**
   - Create broker account (Angel One or Fyers)
   - Enable API access
   - For Angel One:
     - Get API_KEY from SmartAPI dashboard
     - Get CLIENT_CODE (your client ID)
     - Get PASSWORD (your trading password)
     - Get TOTP_KEY from Angel One mobile app settings (External TOTP section)
     - Note: FEED_TOKEN and JWT_TOKEN will be generated automatically after login
   - For Fyers:
     - Get ACCESS_TOKEN from Fyers dashboard
   - Test WebSocket connectivity

2. **Environment Configuration**
   - Create `.env` file with broker credentials
   - Configure symbols to track
   - Set up database path
   - Configure logging settings

3. **System Testing**
   - Verify data ingestion from broker
   - Test signal generation algorithms
   - Validate dashboard functionality
   - Confirm database operations

### Ongoing Maintenance
1. **Daily Tasks**
   - Monitor system operation during market hours
   - Check for connectivity issues
   - Verify signal quality and accuracy
   - Review generated signals before execution

2. **Weekly Tasks**
   - Review system logs
   - Check database size and performance
   - Validate trading strategies
   - Update configuration as needed

3. **Monthly Tasks**
   - Review system performance
   - Analyze signal accuracy
   - Update technical indicators if needed
   - Backup database

## Risk Management & Safety

### Required Human Oversight
1. **Manual Approval**: All generated signals should be reviewed by a human before actual trading execution
2. **Risk Limits**: Establish maximum position sizes and daily loss limits
3. **Market Hours**: System should only operate during specified market hours
4. **Emergency Procedures**: Define protocols for system failures or market anomalies

### Monitoring Requirements
1. **Real-time Monitoring**: System status should be monitored during operation
2. **Alert System**: Set up alerts for system failures or unusual activity
3. **Performance Tracking**: Regular review of signal accuracy and profitability
4. **Compliance**: Ensure adherence to trading regulations and broker requirements

## Running the System

### To Start the System
1. Ensure all environment variables are properly configured in `.env`
2. Install dependencies: `pip install -r requirements.txt`
3. Run the main application: `python -m src.app`
4. Or run the dashboard separately: `streamlit run src/dashboard/dashboard.py`

### To Run Tests
- Unit tests: `python -m pytest tests/test_data_models.py`
- Integration tests: `python -m pytest tests/test_integration.py`

## Security Considerations

### Credential Management
- Store API keys securely, never commit to version control
- Use environment variables for sensitive information
- For Angel One: Securely store TOTP_KEY as it's used for 2FA
- Regularly rotate API keys and passwords
- Note: FEED_TOKEN and JWT_TOKEN are generated automatically and should not be stored statically
- Limit access to system credentials

### Data Protection
- Encrypt sensitive data at rest
- Secure WebSocket connections
- Regular database backups
- Access control for the dashboard