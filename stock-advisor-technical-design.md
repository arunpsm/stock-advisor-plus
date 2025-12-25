# Stock Advisor Plus - Technical Design Document

## Table of Contents
1. [Introduction](#introduction)
2. [System Architecture Overview](#system-architecture-overview)
3. [Component Design](#component-design)
4. [Sequence Diagrams](#sequence-diagrams)
5. [Interaction Diagrams](#interaction-diagrams)
6. [Integration Design](#integration-design)
7. [User Interface Design](#user-interface-design)
8. [Data Flow Design](#data-flow-design)
9. [Security Design](#security-design)
10. [Deployment Architecture](#deployment-architecture)
11. [Performance Considerations](#performance-considerations)

## Introduction

The Stock Advisor Plus System is a comprehensive real-time application designed to provide buy/sell signals for Indian stock market instruments based on technical analysis indicators with advanced risk management capabilities. The system connects to broker APIs to receive live market data, processes this data through technical analysis algorithms, implements comprehensive risk management, and presents actionable insights through a web-based dashboard.

### Purpose
This document provides a comprehensive technical design for the Stock Advisor Plus System, covering architecture, components, interactions, and implementation details for the enhanced system with risk management, portfolio tracking, and advanced analytics.

### Scope
- Real-time market data ingestion
- Technical analysis and signal generation
- Advanced risk management and position sizing
- Portfolio management and performance tracking
- Historical data storage
- Backtesting and validation capabilities
- Alert and notification system
- Web-based dashboard for visualization
- Support for Indian stock market instruments (NSE, BSE)

### Technology Stack
- **Backend**: Python 3.8+
- **Data Processing**: pandas, pandas-ta, NumPy
- **Real-time Data**: WebSocket connections with asyncio
- **Database**: SQLite
- **Frontend**: Streamlit
- **Visualization**: Plotly
- **Notifications**: SMTP, Twilio

## System Architecture Overview

The system follows a modular, event-driven architecture with distinct layers for data ingestion, processing, storage, and visualization. The architecture is designed to be lightweight for initial development and scalable for production deployment with comprehensive risk management.

### High-Level Architecture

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
                    │ - Historical     │
                    │   Data           │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ Alert &          │
                    │ Notification     │
                    │ System           │
                    │ - Email Alerts   │
                    │ - SMS Alerts     │
                    │ - Price Watches  │
                    └──────────────────┘
```

### System Components

1. **Market Data Provider** - Broker APIs (Angel One SmartAPI or Fyers)
2. **Data Ingestion Layer** - WebSocket connection handler with async processing
3. **Signal Engine** - Technical analysis and signal generation module
4. **Risk Management Layer** - Risk calculation, position sizing, and risk evaluation
5. **Portfolio Management Layer** - Position tracking, performance metrics, and portfolio analytics
6. **Backtesting Engine** - Historical strategy validation and performance analysis
7. **Alert & Notification System** - Multi-channel alerts for signals and risk events
8. **Data Persistence Layer** - SQLite database with signal, position, and performance storage
9. **Dashboard UI** - Streamlit-based web interface with portfolio and risk metrics

### Detailed Component Architecture

#### 1. Market Data Provider Integration Module
- **Responsibility**: Establish and maintain connection with broker APIs
- **Technology**: WebSocket client with broker-specific SDK
- **Key Functions**:
  - Authentication with API credentials (including 2FA with TOTP)
  - Session generation and token management
  - Feed token generation for WebSocket authentication
  - Subscription management for stock symbols
  - Connection monitoring and reconnection
  - Data validation and error handling

#### 2. Data Ingestion Layer
- **Responsibility**: Process incoming market data and prepare for analysis
- **Technology**: Python asyncio with pandas for data handling
- **Key Functions**:
  - Real-time tick processing
  - Data validation and sanitization
  - Tick buffering in memory
  - Forwarding processed data to signal engine

#### 3. Signal Engine
- **Responsibility**: Perform technical analysis and generate trading signals
- **Technology**: pandas-ta for indicator calculations, NumPy for computations
- **Key Functions**:
  - Technical indicator calculations (RSI, Bollinger Bands, VWAP, etc.)
  - Signal generation logic based on indicator values
  - Historical data analysis for trend confirmation
  - Signal validation and filtering

#### 4. Risk Management Layer
- **Responsibility**: Calculate risk metrics, evaluate signals, and manage position sizing
- **Technology**: Custom risk calculation algorithms
- **Key Functions**:
  - Risk metric calculations (volatility, VaR, drawdown, Sharpe ratio)
  - Signal risk evaluation before execution
  - Stop-loss and take-profit calculations
  - Position sizing algorithms based on account balance and risk tolerance
  - Risk-based trade filtering and execution

#### 5. Portfolio Management Layer
- **Responsibility**: Track positions, calculate performance metrics, and manage portfolio allocation
- **Technology**: Custom portfolio management algorithms
- **Key Functions**:
  - Position tracking and P&L calculation
  - Portfolio allocation analysis
  - Performance metrics calculation (returns, win rate, etc.)
  - Trade execution and position management
  - Stop-loss monitoring and automatic execution

#### 6. Backtesting Engine
- **Responsibility**: Validate trading strategies using historical data
- **Technology**: Pandas for data processing and performance calculations
- **Key Functions**:
  - Historical data simulation
  - Strategy performance evaluation
  - Risk-adjusted return calculations
  - Walk-forward analysis
  - Performance metric reporting

#### 7. Alert & Notification System
- **Responsibility**: Send real-time alerts for signals, risk events, and portfolio changes
- **Technology**: SMTP for email, Twilio for SMS
- **Key Functions**:
  - Multi-channel notification delivery
  - Alert type classification and severity levels
  - Price target monitoring and alerts
  - Risk threshold monitoring
  - Custom watchlist management

#### 8. Data Persistence Layer
- **Responsibility**: Store signals, positions, and maintain historical data
- **Technology**: SQLite with optional SQLAlchemy ORM
- **Key Functions**:
  - Signal data storage with timestamp, symbol, price, action, risk parameters
  - Position data storage with entry/exit details
  - Performance data storage
  - Historical data retention and cleanup
  - Query interface for dashboard
  - Data backup and recovery

#### 9. Dashboard UI
- **Responsibility**: Visualize real-time signals, portfolio metrics, and risk management
- **Technology**: Streamlit with Plotly for charting
- **Key Functions**:
  - Real-time signal table display
  - Interactive price charts with technical indicators
  - Portfolio overview with allocation charts
  - Risk metrics dashboard
  - Symbol selection and filtering
  - Historical performance analysis

## Component Design

### 1. Market Data Provider Integration
- **Purpose**: Connect to broker APIs for real-time market data
- **Technology**: WebSocket SDK from chosen broker
- **Responsibilities**:
  - Establish and maintain WebSocket connections
  - Subscribe to required stock symbols
  - Handle reconnection logic
  - Parse incoming tick data

### 2. Data Ingestion Layer
- **Purpose**: Process incoming market data and prepare for analysis
- **Technology**: Python with asyncio
- **Responsibilities**:
  - Receive WebSocket messages
  - Validate and sanitize incoming data
  - Store recent ticks in memory
  - Forward data to signal engine

### 3. Signal Engine
- **Purpose**: Perform technical analysis and generate trading signals
- **Technology**: pandas-ta, NumPy
- **Responsibilities**:
  - Calculate technical indicators (RSI, Bollinger Bands, VWAP, etc.)
  - Apply trading logic to generate buy/sell signals
  - Store signal parameters for historical analysis

### 4. Data Persistence Layer
- **Purpose**: Store signals and historical data
- **Technology**: SQLite database
- **Responsibilities**:
  - Store generated signals with timestamp, symbol, price, action
  - Maintain historical data for analysis
  - Provide query interface for dashboard

### 5. Dashboard UI
- **Purpose**: Visualize real-time signals and market data
- **Technology**: Streamlit
- **Responsibilities**:
  - Display real-time signal table
  - Show interactive price charts with indicators
  - Allow symbol selection and filtering
  - Present historical signal performance

## Sequence Diagrams

### 1. Real-time Signal Generation Flow with Risk Management

```mermaid
sequenceDiagram
    participant BP as Broker API
    participant DI as Data Ingestion
    participant SE as Signal Engine
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant DP as Data Persistence
    participant AN as Alert System
    participant DB as Dashboard UI

    Note over BP, DB: Market Hours: 9:15 AM - 3:30 PM IST

    BP->>DI: WebSocket Tick Data
    DI->>SE: Forward Tick Data
    SE->>SE: Calculate Indicators (RSI, VWAP, etc.)
    SE->>SE: Apply Trading Logic
    alt Signal Condition Met
        SE->>RM: Evaluate Signal Risk
        RM->>RM: Calculate Risk Metrics
        RM->>RM: Check Risk Parameters
        alt Risk Criteria Met
            RM->>PM: Execute Trade
            PM->>PM: Update Position
            PM->>DP: Store Signal with Risk Data
            PM->>AN: Generate Signal Alert
            AN->>AN: Send Notifications
            DP->>DB: Update Signal Data
            DB->>DB: Refresh Dashboard Display
        else Risk Criteria Not Met
            RM->>DP: Store Rejected Signal
            RM->>AN: Generate Risk Alert
            AN->>AN: Send Risk Notification
        end
    end

    loop Every N seconds
        DB->>DP: Query Latest Signals
        DP->>DB: Return Signal Data
        DB->>DB: Update UI Components
    end
```

### 2. System Initialization Flow

```mermaid
sequenceDiagram
    participant U as User
    participant DB as Dashboard UI
    participant DI as Data Ingestion
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant AN as Alert System
    participant BP as Broker API

    U->>DB: Start Application (streamlit run dashboard.py)
    DB->>DI: Initialize Data Ingestion Service
    DB->>RM: Initialize Risk Management
    DB->>PM: Initialize Portfolio Manager
    DB->>AN: Initialize Alert System
    DI->>BP: Connect WebSocket (with API credentials)
    BP->>DI: Connection Acknowledged
    DI->>BP: Subscribe to Symbols (e.g., NSE:RELIANCE-EQ)
    BP->>DI: Subscription Confirmed
    Note over U, BP: System Ready for Signal Generation with Risk Management
```

### 3. Portfolio Management Flow

```mermaid
sequenceDiagram
    participant SE as Signal Engine
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant DP as Data Persistence
    participant DB as Dashboard UI

    SE->>RM: Signal for Execution
    RM->>RM: Evaluate Risk Criteria
    alt Signal Approved
        RM->>PM: Execute Trade
        PM->>PM: Update Position
        PM->>PM: Calculate P&L
        PM->>DP: Store Position Data
        PM->>DB: Update Portfolio Metrics
        DB->>DB: Refresh Portfolio View
    end

    loop Periodically
        PM->>PM: Check Stop-Loss Conditions
        alt Stop-Loss Triggered
            PM->>PM: Close Position
            PM->>PM: Calculate Final P&L
            PM->>DP: Update Position Status
            PM->>DB: Update Portfolio Metrics
        end
    end
```

### 4. Backtesting Flow

```mermaid
sequenceDiagram
    participant BE as Backtesting Engine
    participant HD as Historical Data
    participant SE as Signal Engine
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant AN as Analysis Module

    BE->>HD: Request Historical Data
    HD->>BE: Return Historical Ticks
    loop Process Each Historical Tick
        BE->>SE: Process Tick
        SE->>SE: Generate Signal
        alt Signal Generated
            BE->>RM: Evaluate Signal Risk
            RM->>PM: Execute Trade in Simulation
            PM->>PM: Track Simulated Position
        end
    end
    BE->>AN: Calculate Performance Metrics
    AN->>AN: Generate Backtest Report
    AN->>BE: Return Results
```

### 3. Risk Evaluation Flow

```mermaid
sequenceDiagram
    participant SE as Signal Engine
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant RC as Risk Calculator

    SE->>RM: Signal with Parameters
    RM->>RC: Calculate Risk Metrics
    RC->>RC: Compute Volatility, VaR, Drawdown
    RC->>RM: Return Risk Metrics
    RM->>RM: Evaluate Against Thresholds
    alt Risk Within Limits
        RM->>RM: Approve Signal
        RM->>SE: Signal Approved
    else Risk Exceeds Limits
        RM->>RM: Reject Signal
        RM->>SE: Signal Rejected with Reason
    end
```

### 4. Portfolio Management Flow

```mermaid
sequenceDiagram
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant DP as Data Persistence
    participant DB as Dashboard UI

    RM->>PM: Execute Trade Request
    PM->>PM: Update Position
    PM->>PM: Calculate Position Metrics
    PM->>DP: Store Position Data
    PM->>DB: Update Portfolio View
    loop Periodically Check
        PM->>PM: Monitor Stop-Loss
        alt Stop-Loss Hit
            PM->>PM: Close Position
            PM->>DP: Update Position Status
            PM->>DB: Update Portfolio Metrics
        end
    end
```

### 5. Alert Generation Flow

```mermaid
sequenceDiagram
    participant SE as Signal Engine
    participant RM as Risk Manager
    participant PM as Portfolio Manager
    participant AN as Alert Engine
    participant NS as Notification Service

    SE->>AN: Signal Generated
    AN->>AN: Create Signal Alert
    AN->>NS: Send Notification
    RM->>AN: Risk Threshold Crossed
    AN->>AN: Create Risk Alert
    AN->>NS: Send Risk Notification
    PM->>AN: Position Event
    AN->>AN: Create Portfolio Alert
    AN->>NS: Send Portfolio Notification
```

## Interaction Diagrams

### 1. Data Flow Interaction with Risk Management

```mermaid
graph LR
    A[Broker API] --> B[WebSocket Handler]
    B --> C[Data Validator]
    C --> D[In-Memory Tick Buffer]
    D --> E[Signal Engine]
    E --> F{Signal Condition?}
    F -->|Yes| G[Risk Manager]
    F -->|No| D
    G --> H{Risk Approved?}
    H -->|Yes| I[Portfolio Manager]
    H -->|No| J[Store Rejected Signal]
    I --> K[SQLite DB]
    J --> K
    K --> L[Dashboard UI]
    L --> M[Query Signals]
    M --> K

    style A fill:#e1f5fe
    style L fill:#f3e5f5
    style K fill:#e8f5e8
    style G fill:#fff3e0
    style I fill:#e8f5e8
```

### 2. Component Interaction Matrix

| Component | Receives From | Sends To | Data Format |
|-----------|---------------|----------|-------------|
| WebSocket Handler | Broker API | Data Validator | Raw tick data |
| Data Validator | WebSocket Handler | Tick Buffer | Validated ticks |
| Tick Buffer | Data Validator | Signal Engine | Pandas DataFrame |
| Signal Engine | Tick Buffer | Risk Manager | Signal with indicators |
| Risk Manager | Signal Engine | Portfolio Manager/DB | Approved/Rejected signal |
| Portfolio Manager | Risk Manager | DB/Dashboard | Position data |
| Alert Engine | Signal Engine/Risk Mgr/Portfolio Mgr | Notification Service | Alert data |
| SQLite DB | Signal Generator/Risk Mgr/Portfolio Mgr | Dashboard UI | Query results |
| Dashboard UI | SQLite DB | User | Visual components |

### 3. Real-time Processing Interaction with Risk Management

```mermaid
graph TD
    subgraph "Data Ingestion Layer"
        A[WebSocket Handler] --> B[Data Validator]
        B --> C[Tick Buffer]
    end

    subgraph "Signal Engine"
        C --> D[Indicator Calculator]
        D --> E[Signal Logic Processor]
        E --> F[Signal Validator]
    end

    subgraph "Risk Management Layer"
        F --> G[Risk Calculator]
        G --> H[Risk Evaluator]
        H --> I[Position Risk Manager]
    end

    subgraph "Portfolio Management Layer"
        I --> J[Portfolio Manager]
        J --> K[Position Tracker]
    end

    subgraph "Alert System"
        F --> L[Signal Alerts]
        H --> M[Risk Alerts]
        K --> N[Portfolio Alerts]
        L --> O[Notification Service]
        M --> O
        N --> O
    end

    subgraph "Persistence Layer"
        I --> P[SQLite Writer]
        P --> Q[Signal & Position Storage]
    end

    subgraph "UI Layer"
        Q --> R[Dashboard Reader]
        R --> S[Streamlit Components]
    end
```

### 4. Error Handling Interaction with Risk Management

```mermaid
graph TD
    A[Broker API] --> B{Connection Status}
    B -->|Success| C[Data Processing]
    B -->|Failure| D[Reconnection Handler]
    D --> E[Exponential Backoff]
    E --> A

    C --> F{Data Validation}
    F -->|Valid| G[Signal Generation]
    F -->|Invalid| H[Error Log]
    H --> I[Alert System]

    G --> J{Signal Generated}
    J -->|Yes| K[Risk Evaluation]
    J -->|No| C
    K --> L{Risk Approved?}
    L -->|Yes| M[Execute Trade]
    L -->|No| N[Log Risk Rejection]
    M --> O[Store Signal]
    N --> O
    O --> P[Dashboard Update]
```

## Integration Design

### External System Integration

#### Broker API Integration
- **Connection Type**: WebSocket
- **Authentication**: Multi-step process with API Key, Client Code, Password, and TOTP
- **Token Generation**: Automatic generation of FEED_TOKEN and JWT_TOKEN after successful login
- **Data Format**: JSON
- **Reconnection Strategy**: Exponential backoff
- **Error Handling**: Retry with fallback symbols
- **Rate Limiting**: Adhere to broker API limits
- **Heartbeat Monitoring**: Implement keepalive mechanisms

#### Database Integration
- **Technology**: SQLite
- **Connection**: Direct file access
- **Schema**: Signals, positions, and performance tables with comprehensive data
- **Backup Strategy**: Periodic dumps during market hours
- **Indexing**: Optimize queries on timestamp and symbol columns
- **Concurrency**: Handle simultaneous read/write operations

#### Notification Service Integration
- **Email**: SMTP integration for email alerts
- **SMS**: Twilio API for SMS notifications
- **Authentication**: API credentials for Twilio
- **Rate Limiting**: Adhere to service limits
- **Fallback**: Email as fallback for SMS failures

### Internal Component Integration

#### Data Flow Integration
- **Message Format**: Standardized JSON objects with risk parameters
- **Validation Layer**: Input validation at each component boundary
- **Error Propagation**: Consistent error handling across components
- **Monitoring**: Track data flow performance and latency

#### API Contracts

##### WebSocket Data Contract
```json
{
  "symbol": "NSE:RELIANCE-EQ",
  "timestamp": "2023-06-15T09:15:00.123Z",
  "price": 2547.35,
  "volume": 125000,
  "oi": 4567890
}
```

##### Signal Data Contract with Risk Parameters
```json
{
  "timestamp": "2023-06-15T09:15:05.456Z",
  "symbol": "NSE:RELIANCE-EQ",
  "price": 2547.35,
  "action": "BUY",
  "indicator_values": {
    "rsi": 28.5,
    "vwap": 2545.20,
    "bb_lower": 2540.10,
    "atr": 2.5,
    "stoch_k": 25.0,
    "stoch_d": 28.5
  },
  "risk_parameters": {
    "stop_loss": 2535.00,
    "take_profit": 2570.00,
    "position_size": 0.05,
    "volatility": 0.18,
    "value_at_risk": 127.00,
    "max_drawdown": 0.12
  },
  "confidence": 0.85
}
```

##### Portfolio Position Contract
```json
{
  "symbol": "NSE:RELIANCE-EQ",
  "quantity": 10,
  "entry_price": 2547.35,
  "current_price": 2550.50,
  "entry_time": "2023-06-15T09:15:05.456Z",
  "exit_time": null,
  "action": "BUY",
  "invested_amount": 25473.50,
  "current_value": 25505.00,
  "unrealized_pnl": 31.50,
  "unrealized_pnl_pct": 0.0012,
  "realized_pnl": 0.0,
  "realized_pnl_pct": 0.0,
  "stop_loss": 2535.00,
  "take_profit": 2570.00
}
```

##### Dashboard Query Contract
```json
{
  "request_type": "signals",
  "symbol": "NSE:RELIANCE-EQ",
  "time_range": "1D",
  "limit": 50
}
```

##### Response Contract
```json
{
  "status": "success",
  "data": [
    {
      "timestamp": "2023-06-15T09:15:05.456Z",
      "symbol": "NSE:RELIANCE-EQ",
      "price": 2547.35,
      "action": "BUY",
      "indicator_values": {
        "rsi": 28.5,
        "vwap": 2545.20,
        "bb_lower": 2540.10
      },
      "risk_parameters": {
        "stop_loss": 2535.00,
        "take_profit": 2570.00,
        "position_size": 0.05
      },
      "confidence": 0.85
    }
  ]
}
```

### Integration Architecture Views

#### 1. Component Integration View

```mermaid
graph TB
    subgraph "External Systems"
        A[Broker API]
        N[Notification Services]
    end

    subgraph "Data Ingestion Layer"
        B[WebSocket Client]
        C[Data Validator]
    end

    subgraph "Processing Layer"
        D[Tick Buffer]
        E[Signal Engine]
        F[Indicator Calculator]
    end

    subgraph "Risk Management Layer"
        R[Risk Calculator]
        S[Risk Evaluator]
        T[Position Risk Manager]
    end

    subgraph "Portfolio Management Layer"
        P[Portfolio Manager]
        O[Position Tracker]
    end

    subgraph "Backtesting Layer"
        BT[Backtesting Engine]
    end

    subgraph "Alert System"
        AL[Alert Engine]
        NS[Notification Service]
    end

    subgraph "Persistence Layer"
        G[SQLite DB]
    end

    subgraph "Presentation Layer"
        H[Dashboard API]
        I[Streamlit UI]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> S
    F --> S
    S --> R
    S --> T
    T --> P
    P --> O
    P --> G
    E --> AL
    S --> AL
    O --> AL
    AL --> NS
    NS --> N
    G --> H
    H --> I
```

#### 2. Data Integration View

```mermaid
graph LR
    A[Raw Tick Data] --> B{Data Validation}
    B -->|Valid| C[Normalized Format]
    B -->|Invalid| D[Error Log]
    C --> E[Technical Analysis]
    E --> F[Signal Generation]
    F --> G[Risk Evaluation]
    G --> H{Risk Approved?}
    H -->|Yes| I[Portfolio Management]
    H -->|No| J[Store Rejected Signal]
    I --> K[Signal Storage]
    J --> K
    K --> L[Alert Generation]
    L --> M[Notification Service]
    K --> N[Dashboard Query]
    N --> O[Visual Representation]
```

### Integration Patterns

#### 1. Publish-Subscribe Pattern
- Used for real-time tick distribution
- Allows multiple consumers of market data
- Decouples data producers from consumers

#### 2. Request-Response Pattern
- Used for dashboard queries
- Synchronous communication for immediate results
- Error handling with timeout mechanisms

#### 3. Event-Driven Architecture
- Signals trigger dashboard updates
- Asynchronous processing for non-blocking operations
- Event sourcing for historical analysis

#### 4. Circuit Breaker Pattern
- Prevents cascading failures in risk evaluation
- Temporarily stops processing when risk systems fail
- Graceful degradation of functionality

## User Interface Design

### Dashboard Views

#### 1. Real-time Signals View
- **Purpose**: Display latest buy/sell signals with risk parameters
- **Components**:
  - Signal table with timestamp, symbol, price, action, risk metrics
  - Color-coded signal indicators (Green for BUY, Red for SELL, Gray for HOLD)
  - Risk status indicators (Stop-loss, Take-profit, Position Size)
  - Symbol filter dropdown
  - Time range selector
  - Signal count and statistics panel
  - Risk rejection reasons for filtered signals

#### 2. Price Chart View
- **Purpose**: Visualize price movements with technical indicators
- **Components**:
  - Interactive candlestick chart
  - RSI indicator below main chart
  - Bollinger Bands overlay
  - Advanced indicators (ATR, Stochastic, etc.)
  - Volume bars
  - Signal markers on chart
  - Stop-loss and take-profit levels
  - Price alerts and notifications

#### 3. Historical Performance View
- **Purpose**: Analyze past signal performance
- **Components**:
  - Performance metrics table
  - Win/loss ratio chart
  - Profit/loss visualization
  - Symbol-wise performance breakdown
  - Performance comparison tools
  - Risk-adjusted returns metrics

#### 4. Portfolio Management View (NEW)
- **Purpose**: Display portfolio allocation, positions, and risk metrics
- **Components**:
  - Portfolio value and cash balance metrics
  - Position allocation pie/bar charts
  - Open positions table with P&L, stop-loss, take-profit
  - Closed positions history
  - Risk metrics dashboard (volatility, drawdown, Sharpe ratio)
  - Position exposure by symbol and sector

#### 5. Risk Management View (NEW)
- **Purpose**: Monitor risk metrics and thresholds
- **Components**:
  - Risk metrics dashboard (volatility, VaR, drawdown)
  - Position size monitoring
  - Portfolio risk exposure
  - Risk threshold alerts
  - Correlation analysis between positions
  - Stress testing scenarios

### UI/UX Design Principles

#### 1. Information Hierarchy
- Critical information (signals, positions, risk) prominently displayed
- Secondary information (indicators, metrics) accessible but not overwhelming
- Consistent visual hierarchy across all views

#### 2. Real-time Responsiveness
- Automatic refresh of data displays
- Smooth updates without UI flickering
- Visual indicators for data freshness
- Real-time P&L updates for positions

#### 3. Risk-First Design
- Risk metrics prominently displayed
- Clear visualization of stop-loss and take-profit levels
- Risk status indicators for all positions
- Alert systems for risk threshold breaches

#### 4. Accessibility
- High contrast color schemes for trading signals
- Responsive design for various screen sizes
- Keyboard navigation support where applicable
- Color-blind friendly palettes for risk indicators

### Dashboard Layout Architecture

#### 1. Header Section
- Application title and branding
- Global controls (symbol selection, time range)
- Connection status indicator
- Account balance and portfolio value
- Settings and configuration options

#### 2. Main Content Area
- Tabbed interface for different data views (signals, charts, portfolio, risk)
- Collapsible panels for focused analysis
- Responsive grid layout for multiple views

#### 3. Sidebar/Navigation
- View selection (signals, charts, portfolio, risk, backtesting)
- Symbol watchlist
- Risk threshold settings
- Quick settings access

#### 4. Footer Section
- System status information
- Timestamp of last update
- Risk warnings and alerts
- Copyright and version information

### UI Wireframes

#### Main Dashboard Layout
```
┌─────────────────────────────────────────────────────────────────┐
│  Stock Advisor Plus Dashboard              [Symbol ▼] [Time ▼] │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐    ┌─────────────────────────────┐ │
│  │      SIGNALS TABLE      │    │      PRICE CHART          │ │
│  │                         │    │                             │ │
│  │ TIMESTAMP |SYM|P|ACT|I  │    │     [Interactive Chart     │ │
│  │ 09:15:05  |R|2547|B|★   │    │      with Indicators]     │ │
│  │ 09:15:12  |T|1250|S|★   │    │        [Stop-loss,        │ │
│  │ 09:15:18  |C|3421|B|★   │    │      Take-profit]         │ │
│  │                         │    │                             │ │
│  └─────────────────────────┘    └─────────────────────────────┘ │
│                                                                 │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │                PORTFOLIO OVERVIEW                           │ │
│ │                                                             │ │
│ │ TOTAL VALUE: ₹245,678  |  CASH: ₹45,678  |  P&L: +₹12,345 │ │
│ │                                                             │ │
│ │ [Portfolio Allocation Chart]                                │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

#### Portfolio View Layout
```
┌─────────────────────────────────────────────────────────────────┐
│  Portfolio Overview                                             │
├─────────────────────────────────────────────────────────────────┤
│  TOTAL VALUE: ₹245,678        CASH: ₹45,678        P&L: +₹12,345│
│  REALIZED P&L: +₹8,901        WIN RATE: 78%                     │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  Portfolio Allocation        Risk Metrics                   │ │
│  │  [Pie Chart]                 Volatility: 18%                │ │
│  │                              Max Drawdown: 12%              │ │
│  │                              Sharpe Ratio: 1.45             │ │
│  │                              Positions: 8                   │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    OPEN POSITIONS                           │ │
│  │ SYMBOL | QTY | ENTRY | CURR | P&L  | S/L | T/P | STATUS    │ │
│  │ RELIANCE | 100 | 2547 | 2550 | +300 | 2535 | 2570 | OK     │ │
│  │ TCS      | 50  | 3200 | 3210 | +500 | 3180 | 3250 | OK     │ │
│  │ HDFCBANK | 200 | 1500 | 1495 | -100 | 1485 | 1530 | WATCH  │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### UI Component Specifications

#### 1. Signal Table Component
- **Purpose**: Display real-time trading signals with risk parameters
- **Columns**: Timestamp, Symbol, Price, Action, Confidence, Position Size, Stop Loss, Take Profit, Status
- **Features**:
  - Auto-refresh every 2 seconds
  - Color-coded actions (Green=BUY, Red=SELL, Gray=HOLD)
  - Risk status indicators (OK, REJECTED, WARNING)
  - Sortable columns
  - Filter by symbol, action, or risk status
  - Pagination for large datasets

#### 2. Portfolio Positions Component
- **Purpose**: Display current portfolio positions
- **Columns**: Symbol, Quantity, Entry Price, Current Price, P&L, P&L%, Stop Loss, Take Profit, Status
- **Features**:
  - Real-time P&L updates
  - Color-coded P&L (Green=Profit, Red=Loss)
  - Risk status indicators
  - Sortable columns
  - Filter by symbol or status

#### 3. Chart Component
- **Technology**: Plotly.js integrated with Streamlit
- **Features**:
  - Interactive zoom and pan
  - Multiple indicator overlays
  - Stop-loss and take-profit levels
  - Signal markers on chart
  - Crosshair for precise price reading
  - Export functionality
  - Responsive sizing

#### 4. Risk Metrics Component
- **Purpose**: Display portfolio risk metrics
- **Metrics**:
  - Portfolio volatility
  - Maximum drawdown
  - Value at Risk (VaR)
  - Sharpe ratio
  - Position concentration
  - Correlation matrix
- **Visualizations**: Gauges, charts, and tables

### Dashboard Interaction Patterns

#### 1. Real-time Updates
- WebSocket connection for live data
- Smooth animations for new data insertion
- Visual notifications for new signals and risk events
- Auto-scroll to latest entries

#### 2. Risk-Aware Interactions
- Visual alerts for risk threshold breaches
- Risk-based filtering of signals
- Stop-loss and take-profit visual indicators
- Risk exposure warnings

#### 3. User Controls
- Intuitive dropdowns for symbol selection
- Slider controls for risk parameters
- Toggle switches for indicator visibility
- Button groups for view selection

#### 4. Data Drill-down
- Click on signal to view risk analysis
- Drill-down from portfolio summary to individual positions
- Contextual menus for position management
- Hover tooltips for additional risk metrics

### Accessibility and Usability Considerations

#### 1. Color Scheme
- High contrast for critical information
- Risk-aware color coding (Red for high risk, Green for low risk)
- Consistent color coding across the application
- Dark/light mode options

#### 2. Responsive Design
- Adapts to different screen sizes
- Touch-friendly controls for mobile devices
- Optimized layouts for various resolutions
- Consistent experience across devices

#### 3. Performance Optimization
- Efficient data loading techniques
- Lazy loading for historical data
- Caching strategies for repeated queries
- Optimized rendering for large datasets

## Data Flow Design

### Real-time Data Pipeline

1. **Data Source**: Broker WebSocket API
2. **Data Ingestion**: Async WebSocket handler receives tick data
3. **Data Processing**: Validation, normalization, and enrichment
4. **Indicator Calculation**: Technical analysis on recent ticks
5. **Signal Generation**: Trading logic application
6. **Signal Storage**: Persist signals in SQLite database
7. **Dashboard Update**: Streamlit UI refreshes with new data

### Data Models

#### Tick Data Model
```python
class TickData:
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    open_interest: int
    high: float
    low: float
    open: float
    close: float
```

#### Signal Data Model
```python
class SignalData:
    timestamp: datetime
    symbol: str
    price: float
    action: str  # "BUY", "SELL", "HOLD"
    indicators: dict
    confidence: float
    position_size: float
```

#### Performance Data Model
```python
class PerformanceData:
    period: str  # "1D", "1W", "1M", "YTD", "ALL"
    win_rate: float
    total_pnl: float
    avg_pnl: float
    max_drawdown: float
    sharpe_ratio: float
    trade_count: int
```

### Data Flow Architecture

#### 1. Ingestion Pipeline
- **Input**: Raw WebSocket tick data from broker
- **Processing**: Validation → Normalization → Buffering
- **Output**: Validated tick data to processing layer
- **Technology**: asyncio, pandas DataFrame

#### 2. Processing Pipeline
- **Input**: Buffered tick data
- **Processing**: Indicator calculation → Signal logic → Validation
- **Output**: Trading signals with metadata
- **Technology**: pandas-ta, NumPy

#### 3. Storage Pipeline
- **Input**: Generated signals
- **Processing**: Database write operations
- **Output**: Persisted signal data
- **Technology**: SQLite, SQLAlchemy

#### 4. Presentation Pipeline
- **Input**: Stored signal data
- **Processing**: Query execution → Data formatting
- **Output**: Visual dashboard components
- **Technology**: Streamlit, Plotly

## Security Design

### API Key Management
- Store credentials in environment variables using python-dotenv
- Never commit credentials to version control
- Use encrypted storage for production deployments
- Implement credential rotation mechanisms

### Data Protection
- Encrypt sensitive data at rest in SQLite database
- Use secure WebSocket connections (wss://)
- Validate all incoming data from broker APIs
- Implement input sanitization at all layers

### Access Control
- Implement authentication for dashboard access (if required in production)
- Limit database access to application processes only
- Use parameterized queries to prevent SQL injection
- Implement rate limiting for API requests

### Network Security
- Use VPN for production deployments
- Implement firewall rules for database access
- Regular security audits of dependencies
- Secure communication protocols (TLS 1.2+)

## Deployment Architecture

### Local Development Setup
```
[User Machine]
├── Python Virtual Environment
├── Streamlit Application
├── SQLite Database File
├── Broker API Connection
└── Local Web Server (Streamlit)
```

### Production Deployment Options

#### Option 1: Streamlit Sharing
- Advantages: Simple deployment, managed infrastructure
- Disadvantages: Limited control, potential performance issues
- Best for: Prototyping, small-scale usage

#### Option 2: Container-based Deployment (Docker)
```
Container:
├── Python Runtime
├── Application Code
├── Dependencies
├── SQLite Database
└── Streamlit Server
```
- Advantages: Consistent environment, easy scaling
- Disadvantages: Resource overhead, complexity

#### Option 3: Cloud Platform (Heroku/AWS/GCP)
- Advantages: Auto-scaling, monitoring, backup services
- Disadvantages: Cost, complexity
- Best for: Production usage with SLA requirements

### Infrastructure Requirements
- Always-on server during market hours (9:15 AM – 3:30 PM IST)
- Reliable internet connection with low latency
- Sufficient memory (8GB+ recommended) for data processing
- Backup storage for historical data retention
- Monitoring and alerting systems

## Performance Considerations

### Real-time Processing
- Use asyncio for non-blocking operations
- Optimize indicator calculations with pandas/numpy vectorization
- Implement efficient data structures (circular buffers) for tick storage
- Cache frequently calculated indicators

### Database Performance
- Index timestamp and symbol columns in SQLite
- Optimize query patterns for dashboard refresh
- Consider partitioning for large historical datasets
- Implement connection pooling if needed

### Memory Management
- Implement circular buffer for tick storage (fixed size)
- Regular cleanup of old data beyond retention period
- Monitor memory usage during market hours
- Implement garbage collection strategies

### UI Performance
- Optimize dashboard refresh rates (2-5 seconds)
- Implement efficient data serialization for UI updates
- Use pagination for large signal history
- Cache chart data to reduce recalculation

## Monitoring and Maintenance

### System Monitoring
- CPU and memory usage tracking
- Database connection monitoring
- WebSocket connection status
- Error rate tracking
- Response time monitoring

### Data Quality Monitoring
- Tick data completeness checks
- Indicator calculation validation
- Signal generation frequency monitoring
- Data consistency verification

### Maintenance Tasks
- Regular database backup during non-market hours
- Log rotation and cleanup
- Dependency updates and security patches
- Performance optimization based on usage patterns

## Error Handling and Recovery

### Connection Failures
- Implement exponential backoff for reconnection
- Maintain connection status indicators
- Log connection events for debugging
- Fallback to alternative data sources if available

### Data Validation Errors
- Reject invalid tick data with logging
- Continue processing valid data
- Alert on repeated validation failures
- Implement data quality metrics

### System Failures
- Graceful degradation of functionality
- Preserve critical data during failures
- Automatic restart mechanisms
- Health check endpoints for monitoring

## Testing Strategy

### Unit Testing
- Test individual components in isolation
- Validate technical indicator calculations
- Test data validation logic
- Verify signal generation algorithms

### Integration Testing
- Test end-to-end data flow
- Validate API integrations
- Test database operations
- Verify UI component interactions

### Performance Testing
- Load testing for high-frequency data
- Memory usage monitoring
- Database query performance
- UI responsiveness under load

### Production Monitoring
- Real-time alerting for system issues
- Performance metrics collection
- Data quality monitoring
- User experience tracking

#### Tick Data Model
```python
class TickData:
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    open_interest: int
```

#### Signal Data Model
```python
class SignalData:
    timestamp: datetime
    symbol: str
    price: float
    action: str  # "BUY", "SELL", "HOLD"
    indicators: dict
```

## Security Design

### API Key Management
- Store credentials in environment variables
- Use python-dotenv for secure loading
- Never commit credentials to version control

### Data Protection
- Encrypt sensitive data at rest
- Use secure WebSocket connections (wss://)
- Validate all incoming data from broker APIs

### Access Control
- Implement authentication for dashboard access (if needed)
- Limit database access to application processes only

## Deployment Architecture

### Local Development Setup
```
[User Machine]
├── Python Environment
├── Streamlit App
├── SQLite Database
└── Broker API Connection
```

### Production Deployment Options
1. **Streamlit Sharing**: Simple cloud deployment
2. **Heroku**: Container-based deployment
3. **AWS/GCP/Azure**: Full cloud infrastructure

### Infrastructure Requirements
- Always-on server during market hours
- Reliable internet connection
- Sufficient memory for data processing
- Backup storage for historical data

## Performance Considerations

### Real-time Processing
- Use asyncio for non-blocking operations
- Optimize indicator calculations with pandas/numpy
- Implement efficient data structures for tick storage

### Database Performance
- Index timestamp and symbol columns
- Optimize query patterns for dashboard refresh
- Consider partitioning for large datasets

### Memory Management
- Implement circular buffer for tick storage
- Regular cleanup of old data
- Monitor memory usage during market hours
```