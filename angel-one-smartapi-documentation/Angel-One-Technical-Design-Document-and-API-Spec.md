# Angel One SmartAPI - Technical Design Document and API Specification

## Table of Contents
1. [Overview](#overview)
2. [Authentication Flow](#authentication-flow)
3. [WebSocket API Specification](#websocket-api-specification)
4. [REST API Specification](#rest-api-specification)
5. [Data Models](#data-models)
6. [Error Handling](#error-handling)
7. [Rate Limits](#rate-limits)
8. [Integration Guidelines](#integration-guidelines)

## Overview

The Angel One SmartAPI provides access to real-time market data, trading capabilities, and account information. The API consists of two main components:
- **REST API**: For account information, placing orders, managing positions, etc.
- **WebSocket API**: For real-time market data streaming

### Key Features
- Real-time market data streaming
- Order placement and management
- Position and holding tracking
- Historical data access
- Margin and exposure information

## Authentication Flow

### Step 1: Session Generation
```python
from SmartApi import SmartConnect
import pyotp

# Initialize SmartAPI
obj = SmartConnect(api_key=API_KEY)

# Generate TOTP from your TOTP_KEY
totp = pyotp.TOTP(TOTP_KEY).now()

# Generate session
login_data = obj.generateSession(client_code=CLIENT_CODE, password=PASSWORD, totp=totp)
```

### Step 2: Token Extraction
- **JWT Token**: `login_data['data']['jwtToken']` - Used for REST API calls
- **Feed Token**: `obj.getfeedToken()` - Used for WebSocket authentication

### Step 3: WebSocket Connection
```python
import websockets
import json

# WebSocket URL
ws_url = "wss://smartapisocket.angelone.in/smart-stream"

# Authentication payload
auth_payload = {
    "action": 1,
    "params": {
        "api_key": API_KEY,
        "client_code": CLIENT_CODE,
        "feed_token": FEED_TOKEN
    }
}
```

## WebSocket API Specification

### Connection Details
- **URL**: `wss://smartapisocket.angelone.in/smart-stream`
- **Protocol**: WebSocket
- **Authentication**: Required (JWT token in connection or separate auth message)

### Authentication Message Format
```json
{
  "action": 1,
  "params": {
    "api_key": "your_api_key",
    "client_code": "your_client_code",
    "feed_token": "your_feed_token"
  }
}
```

### Subscription Message Format
```json
{
  "action": 1,
  "params": {
    "mode": 2,
    "token": "token1,token2,token3"
  }
}
```

### Modes
- **Mode 1**: LTP (Last Traded Price) - 1 byte
- **Mode 2**: Quote - 13 bytes  
- **Mode 3**: Snap Quote - 50 bytes
- **Mode 4**: Depth - 13 bytes + 10 bytes per depth level

### Token Format
Tokens are numeric identifiers for instruments. Format: `exchange:token`
- Example: `NSE:22`
- For F&O: `NFO:13004`
- For CDS: `CDS:1`

### Response Format
```json
{
  "subscription_mode": 2,
  "exchange_type": 1,
  "token": "22",
  "sequence_number": 1234567890,
  "trading_symbol": "RELIANCE-EQ",
  "exchange": "NSE",
  "ltp": 2500.00,
  "close": 2495.00,
  "open": 2498.00,
  "high": 2505.00,
  "low": 2490.00,
  "vwap": 2499.50,
  "ltq": 1,
  "ltt": "10:15:30",
  "volume": 1000000,
  "best_bid_price": 2499.95,
  "best_bid_quantity": 100,
  "best_ask_price": 2500.00,
  "best_ask_quantity": 200,
  "total_buy_quantity": 50000,
  "total_sell_quantity": 45000,
  "atp": 2500.50,
  "open_interest": 1500000,
  "oi_day_high": 1505000,
  "oi_day_low": 1495000,
  "instrument_type": "EQ",
  "last_traded_time": "10:15:30",
  "upper_circuit": 2744.50,
  "lower_circuit": 2245.50,
  "yearly_high": 2600.00,
  "yearly_low": 2000.00
}
```

### Subscription Modes
| Mode | Name | Size (bytes) | Description |
|------|------|--------------|-------------|
| 1 | LTP | 1 | Last Traded Price only |
| 2 | Quote | 13 | Basic quote data |
| 3 | Snap Quote | 50 | Detailed snapshot |
| 4 | Depth | 13 + 10*n | Market depth (n = levels) |

### Exchange Types
- 1: NSE
- 2: BSE
- 3: NFO
- 4: CDS
- 5: MCX
- 7: BFO

## REST API Specification

### Base URL
- **Production**: `https://apiconnect.angelone.in`
- **API Version**: `/rest/` prefix

### Authentication Header
```
Authorization: Bearer {jwtToken}
Content-Type: application/json
```

### 1. Order Placement API

#### Endpoint: `/rest/secure/angelbroking/order/v1/placeOrder`
- **Method**: POST
- **Purpose**: Place a new order

##### Request Body
```json
{
  "variety": "NORMAL",
  "tradingsymbol": "RELIANCE-EQ",
  "symboltoken": "22",
  "transactiontype": "BUY",
  "exchange": "NSE",
  "ordertype": "LIMIT",
  "producttype": "DELIVERY",
  "duration": "DAY",
  "price": "2500.00",
  "quantity": "1",
  "disclosedquantity": "0",
  "triggerprice": "0.00",
  "squareoff": "0.00",
  "stoploss": "0.00",
  "trailingstoploss": "0.00",
  "bookprofit": "0.00"
}
```

##### Request Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| variety | string | Yes | Order variety (NORMAL, STOPLOSS, AMO) |
| tradingsymbol | string | Yes | Trading symbol |
| symboltoken | string | Yes | Symbol token |
| transactiontype | string | Yes | BUY or SELL |
| exchange | string | Yes | Exchange (NSE, BSE, NFO, CDS, MCX) |
| ordertype | string | Yes | ORDER_TYPE (LIMIT, MARKET, STOPLOSS_LIMIT, STOPLOSS_MARKET) |
| producttype | string | Yes | PRODUCT_TYPE (DELIVERY, MARGIN, MS, BRACKET, COVER) |
| duration | string | Yes | Validity (DAY, IOC, EOS) |
| price | string | Yes | Order price |
| quantity | string | Yes | Order quantity |
| disclosedquantity | string | No | Quantity to be disclosed |
| triggerprice | string | No | Trigger price for stoploss orders |
| squareoff | string | No | Square off value for bracket orders |
| stoploss | string | No | Stop loss value for bracket orders |
| trailingstoploss | string | No | Trailing stop loss for bracket orders |
| bookprofit | string | No | Book profit value for bracket orders |

##### Response
```json
{
  "status": true,
  "data": {
    "orderid": "201020000000001"
  }
}
```

### 2. Modify Order API

#### Endpoint: `/rest/secure/angelbroking/order/v1/modifyOrder`
- **Method**: POST
- **Purpose**: Modify an existing order

##### Request Body
```json
{
  "orderid": "201020000000001",
  "variety": "NORMAL",
  "tradingsymbol": "RELIANCE-EQ",
  "symboltoken": "22",
  "transactiontype": "BUY",
  "exchange": "NSE",
  "ordertype": "LIMIT",
  "producttype": "DELIVERY",
  "duration": "DAY",
  "price": "2505.00",
  "quantity": "2",
  "disclosedquantity": "0",
  "triggerprice": "0.00"
}
```

### 3. Cancel Order API

#### Endpoint: `/rest/secure/angelbroking/order/v1/cancelOrder`
- **Method**: POST
- **Purpose**: Cancel an existing order

##### Request Body
```json
{
  "variety": "NORMAL",
  "orderid": "201020000000001"
}
```

### 4. Get Order Book API

#### Endpoint: `/rest/secure/angelbroking/order/v1/getOrderBook`
- **Method**: GET
- **Purpose**: Get all orders for the user

##### Response
```json
{
  "status": true,
  "data": [
    {
      "orderid": "201020000000001",
      "orderstatus": "OPEN",
      "orderdatetime": "2023-01-01 10:15:30",
      "exchange": "NSE",
      "trading_symbol": "RELIANCE-EQ",
      "symboltoken": "22",
      "producttype": "DELIVERY",
      "transactiontype": "BUY",
      "ordertype": "LIMIT",
      "quantity": "1",
      "disclosedquantity": "0",
      "price": "2500.00",
      "triggerprice": "0.00",
      "squareoff": "0.00",
      "stoploss": "0.00",
      "trailingstoploss": "0.00",
      "bookprofit": "0.00",
      "orderamount": "2500.00",
      "fillshares": "0",
      "avgprice": "0.00",
      "netqty": "0",
      "cancelsize": "0",
      "duration": "DAY",
      "price": "2500.00",
      "triggerprice": "0.00"
    }
  ]
}
```

### 5. Get Trade Book API

#### Endpoint: `/rest/secure/angelbroking/order/v1/getTradeBook`
- **Method**: GET
- **Purpose**: Get all trades for the user

##### Response
```json
{
  "status": true,
  "data": [
    {
      "orderid": "201020000000001",
      "tradedatetime": "2023-01-01 10:15:30",
      "exchange": "NSE",
      "trading_symbol": "RELIANCE-EQ",
      "symboltoken": "22",
      "producttype": "DELIVERY",
      "transactiontype": "BUY",
      "fillshares": "1",
      "fillprice": "2500.00",
      "fillsize": "1",
      "orderamount": "2500.00"
    }
  ]
}
```

### 6. Get Holdings API

#### Endpoint: `/rest/secure/angelbroking/portfolio/v1/getHolding`
- **Method**: GET
- **Purpose**: Get user's holdings

##### Response
```json
{
  "status": true,
  "data": [
    {
      "holdingname": "RELIANCE",
      "isin": "INE002A01018",
      "quantity": "10",
      "t1quantity": "0",
      "realisedquantity": "0",
      "collateralquantity": "0",
      "collateraltype": "",
      "price": "2500.00"
    }
  ]
}
```

### 7. Get Positions API

#### Endpoint: `/rest/secure/angelbroking/portfolio/v1/getPosition`
- **Method**: GET
- **Purpose**: Get user's positions

##### Response
```json
{
  "status": true,
  "data": {
    "net": [
      {
        "symboltoken": "22",
        "tradingsymbol": "RELIANCE-EQ",
        "exchange": "NSE",
        "producttype": "DELIVERY",
        "tradingsymbol": "RELIANCE-EQ",
        "symboltoken": "22",
        "producttype": "DELIVERY",
        "netquantity": "0",
        "netvalue": "0.00",
        "netprice": "0.00",
        "buyquantity": "0",
        "buyamount": "0.00",
        "buyprice": "0.00",
        "sellquantity": "0",
        "sellamount": "0.00",
        "sellprice": "0.00"
      }
    ],
    "day": [
      {
        "symboltoken": "22",
        "tradingsymbol": "RELIANCE-EQ",
        "exchange": "NSE",
        "producttype": "DELIVERY",
        "daybuyquantity": "0",
        "daybuyamount": "0.00",
        "daybuyavgprice": "0.00",
        "daysellquantity": "0",
        "daysellamount": "0.00",
        "daysellavgprice": "0.00"
      }
    ]
  }
}
```

### 8. Get LTP API

#### Endpoint: `/rest/secure/angelbroking/order/v1/getLtp`
- **Method**: POST
- **Purpose**: Get Last Traded Price for a symbol

##### Request Body
```json
{
  "exchange": "NSE",
  "tradingsymbol": "RELIANCE-EQ",
  "symboltoken": "22"
}
```

##### Response
```json
{
  "status": true,
  "data": {
    "exchange": "NSE",
    "tradingsymbol": "RELIANCE-EQ",
    "symboltoken": "22",
    "ltp": "2500.00"
  }
}
```

### 9. Get Quote API

#### Endpoint: `/rest/secure/angelbroking/order/v1/getQuote`
- **Method**: GET
- **Purpose**: Get detailed quote for a symbol

##### Query Parameters
- `exchange`: Exchange (NSE, BSE, NFO, CDS, MCX)
- `tradingsymbol`: Trading symbol
- `symboltoken`: Symbol token

##### Response
```json
{
  "status": true,
  "data": {
    "feedtime": "20-07-2023 10:15:30",
    "symbol": "RELIANCE-EQ",
    "exchange": "NSE",
    "open": "2495.00",
    "high": "2505.00",
    "low": "2490.00",
    "ltp": "2500.00",
    "close": "2495.00",
    "vwap": "2499.50",
    "volume": "1000000",
    "last_quantity_traded": "1",
    "average_price": "2499.50",
    "total_buy_quantity": "50000",
    "total_sell_quantity": "45000",
    "market_depth": {
      "buy": [
        {
          "quantity": 100,
          "price": "2499.95",
          "orders": 5
        }
      ],
      "sell": [
        {
          "quantity": 200,
          "price": "2500.00",
          "orders": 8
        }
      ]
    }
  }
}
```

### 10. Get Historical Data API

#### Endpoint: `/rest/secure/angelbroking/historical/v1/getCandleData`
- **Method**: GET
- **Purpose**: Get historical candle data

##### Query Parameters
- `exchange`: Exchange (NSE, BSE, NFO, CDS, MCX)
- `symboltoken`: Symbol token
- `interval`: Data interval (ONE_MINUTE, TWO_MINUTE, THREE_MINUTE, FIVE_MINUTE, TEN_MINUTE, FIFTEEN_MINUTE, THIRTY_MINUTE, ONE_HOUR, ONE_DAY)
- `fromdate`: Start date (YYYY-MM-DD HH:MM:SS)
- `todate`: End date (YYYY-MM-DD HH:MM:SS)

##### Response
```json
{
  "status": true,
  "data": {
    "candles": [
      ["2023-01-01 09:15:00", 2490.00, 2505.00, 2485.00, 2500.00, 1000000],
      ["2023-01-01 09:16:00", 2500.00, 2510.00, 2495.00, 2508.00, 800000]
    ]
  }
}
```
Candle format: [timestamp, open, high, low, close, volume]

## Data Models

### Order Types
- **LIMIT**: Order at specified price
- **MARKET**: Order at market price
- **STOPLOSS_LIMIT**: Stop loss at specified price
- **STOPLOSS_MARKET**: Stop loss at market price

### Product Types
- **DELIVERY**: Delivery trading
- **MARGIN**: Margin trading
- **MS**: Margin Square-off
- **BRACKET**: Bracket order
- **COVER**: Cover order

### Transaction Types
- **BUY**: Buy order
- **SELL**: Sell order

### Validity Types
- **DAY**: Valid for the day
- **IOC**: Immediate or cancel
- **EOS**: End of session

### Order Varieties
- **NORMAL**: Regular order
- **STOPLOSS**: Stop loss order
- **AMO**: After market order

## Error Handling

### Common Error Codes
| Code | Message | Description |
|------|---------|-------------|
| 1001 | Invalid Client Code | Client code not found or invalid |
| 1002 | Invalid Password | Password is incorrect |
| 1003 | Invalid TOTP | TOTP is incorrect |
| 1004 | Session Expired | JWT token has expired |
| 1005 | Invalid Symbol Token | Symbol token is invalid |
| 1006 | Invalid Order Type | Order type is invalid |
| 1007 | Invalid Transaction Type | Transaction type is invalid |
| 1008 | Invalid Product Type | Product type is invalid |
| 1009 | Invalid Price | Price is invalid |
| 1010 | Invalid Quantity | Quantity is invalid |

### Error Response Format
```json
{
  "status": false,
  "errorcode": "1001",
  "message": "Invalid Client Code"
}
```

## Rate Limits

### REST API Limits
- **Order Placement**: 600 calls per minute per API key
- **Get Order Book**: 120 calls per minute per API key
- **Get Holdings/Positions**: 120 calls per minute per API key
- **Get Quote**: 120 calls per minute per API key
- **Get Historical Data**: 60 calls per minute per API key

### WebSocket Limits
- **Subscriptions**: Up to 50 tokens per connection
- **Connection Limit**: Multiple connections allowed per API key

## Integration Guidelines

### For Stock Advisor Plus Integration

#### 1. Market Data Integration
- Use WebSocket for real-time price data
- Subscribe to required symbols with appropriate mode
- Handle reconnection logic for network failures
- Implement proper error handling for authentication failures

#### 2. Order Management Integration
- Use REST API for order placement
- Implement proper position sizing based on risk parameters
- Use appropriate product types (DELIVERY for long-term, MARGIN for intraday)
- Implement stop-loss and take-profit mechanisms

#### 3. Security Best Practices
- Store TOTP_KEY securely (not in version control)
- Implement IP whitelisting as required by SEBI
- Use secure connections (HTTPS/WSS)
- Implement proper session management
- Log authentication failures for security monitoring

#### 4. Performance Considerations
- Cache frequently accessed data (holdings, positions)
- Implement smart subscription management for WebSocket
- Use pagination for large datasets
- Implement proper data retention policies

#### 5. Error Recovery
- Implement retry mechanisms with exponential backoff
- Handle session expiration automatically
- Implement fallback mechanisms for critical operations
- Log errors for monitoring and debugging