# FEED_TOKEN and Other Tokens Creation for Angel One SmartAPI

## Overview
This document explains how to properly implement the FEED_TOKEN and other authentication tokens for the Angel One SmartAPI integration with the stock-advisor-plus system.

## Token Generation Process

### Step 1: Required Credentials
To authenticate with Angel One SmartAPI, you need the following credentials:
- `API_KEY`: From the SmartAPI dashboard
- `CLIENT_CODE`: Your Angel One client ID
- `PASSWORD`: Your trading password
- `TOTP_KEY`: From the Angel One mobile app settings (External TOTP section)

### Step 2: Session Generation Flow
The system follows this specific "chained" authentication flow:

1. **Import Required Libraries**:
   ```python
   from SmartApi import SmartConnect
   import pyotp
   ```

2. **Initialize SmartAPI Object**:
   ```python
   obj = SmartConnect(api_key=api_key)
   ```

3. **Generate TOTP**:
   ```python
   curr_totp = pyotp.TOTP(totp_key).now()
   ```

4. **Generate Session**:
   ```python
   login_data = obj.generateSession(client_code, password, curr_totp)
   ```

5. **Extract JWT Token (for REST APIs)**:
   ```python
   jwt_token = login_data['data']['jwtToken']
   ```

6. **Generate Feed Token (for WebSockets)**:
   ```python
   feed_token = obj.getfeedToken()
   ```

### Step 3: WebSocket Authentication
Use the generated `feed_token` to authenticate WebSocket connections:
```python
auth_payload = {
    "action": 1,  # SUBSCRIBE_ACTION
    "params": {
        "api_key": api_key,
        "client_code": client_code,
        "feed_token": feed_token
    }
}
```

## Implementation in stock-advisor-plus

### Configuration
In the `.env` file, include:
```
ANGELONE_API_KEY=your_api_key
ANGELONE_CLIENT_CODE=your_client_code
ANGELONE_PASSWORD=your_password
ANGELONE_TOTP_KEY=your_totp_key
```

### Code Implementation
The `AngelOneProvider` class in `src/data_ingestion/market_data_provider.py` implements this flow:

```python
class AngelOneProvider(MarketDataProvider):
    def __init__(self, api_key: str, client_code: str, password: str, 
                 totp_key: str, websocket_url: str = "wss://smartapisocket.angelone.in/smart-stream"):
        self.api_key = api_key
        self.client_code = client_code
        self.password = password
        self.totp_key = totp_key  # TOTP key for generating TOTP
        self.feed_token = None  # Will be generated after login
        self.auth_token = None  # JWT token for REST API calls
        # ... other initialization
```

The `connect()` method handles the complete authentication flow:
1. Creates SmartAPI object
2. Generates TOTP using pyotp
3. Generates session with TOTP
4. Extracts JWT token
5. Gets feed token for WebSocket
6. Authenticates WebSocket connection

## Critical 2025 Compliance Note
As of August 2025, SEBI guidelines require Static IP Whitelisting for order placement.
- Ensure the server's IP is added to "Whitelisted IPs" section in the SmartAPI dashboard
- If the IP isn't whitelisted, REST calls for orders will return "Access Denied: Unregistered IP" error

## Dependencies
The system requires these additional packages:
- `smartapi-python`: For Angel One SmartAPI integration
- `pyotp`: For TOTP generation

Add to requirements.txt:
```
smartapi-python>=1.0.0
pyotp>=2.9.0
```

## Error Handling
- Handle ImportError if required packages are missing
- Provide clear error messages for missing dependencies
- Log authentication failures for debugging
- Implement retry logic for connection failures