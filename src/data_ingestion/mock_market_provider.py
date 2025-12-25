"""
Mock Market Data Provider
Simulates real-time market data for testing purposes
"""
import asyncio
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

from src.data_models.tick_data import TickData
from src.data_ingestion.market_data_provider import MarketDataProvider
from src.utils.logging_config import get_logger


class MockMarketProvider(MarketDataProvider):
    """
    Mock implementation of market data provider for testing without real broker API
    """

    def __init__(self, symbols: List[str] = None, update_interval: float = 1.0):
        # Use the top 10 stocks from the provided list with NSE format
        self.default_symbols = [
            "RELIANCE-EQ", "HDFCBANK-EQ", "BHARTIARTL-EQ", "TCS-EQ", 
            "ICICIBANK-EQ", "SBIN-EQ", "INFY-EQ", "LICI-EQ", 
            "HINDUNILVR-EQ", "ITC-EQ"
        ]
        
        self.symbols = symbols if symbols else self.default_symbols
        self.update_interval = update_interval  # seconds between updates
        self.is_connected_flag = False
        self.subscribed_symbols = set()
        self.tick_queue = asyncio.Queue()
        self.logger = get_logger(__name__)
        
        # Initialize price data for each symbol
        self.symbol_prices = {}
        self._initialize_prices()
        
        # Price movement parameters
        self.price_volatility = {symbol: random.uniform(0.1, 2.0) for symbol in self.symbols}
        self.trend_factor = {symbol: random.uniform(-0.01, 0.01) for symbol in self.symbols}

    def _initialize_prices(self):
        """Initialize base prices for each symbol"""
        base_prices = {
            "RELIANCE-EQ": 2800.0,
            "HDFCBANK-EQ": 1600.0,
            "BHARTIARTL-EQ": 850.0,
            "TCS-EQ": 3500.0,
            "ICICIBANK-EQ": 1100.0,
            "SBIN-EQ": 700.0,
            "INFY-EQ": 1600.0,
            "LICI-EQ": 750.0,
            "HINDUNILVR-EQ": 2800.0,
            "ITC-EQ": 450.0,
            # Add more if needed
        }
        
        for symbol in self.symbols:
            if symbol in base_prices:
                self.symbol_prices[symbol] = base_prices[symbol]
            else:
                # Assign a random price if not in base prices
                self.symbol_prices[symbol] = random.uniform(100, 5000)

    async def connect(self) -> bool:
        """Simulate connection to mock market data provider"""
        self.is_connected_flag = True
        self.logger.info("Successfully connected to Mock Market Data Provider")
        
        # Start generating mock data in background
        asyncio.create_task(self._generate_mock_data())
        return True

    async def disconnect(self):
        """Disconnect from mock market data provider"""
        self.is_connected_flag = False
        self.logger.info("Disconnected from Mock Market Data Provider")

    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to specific stock symbols"""
        self.subscribed_symbols.update(symbols)
        self.logger.info(f"Subscribed to symbols: {symbols}")

    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from specific stock symbols"""
        for symbol in symbols:
            self.subscribed_symbols.discard(symbol)
        self.logger.info(f"Unsubscribed from symbols: {symbols}")

    def is_connected(self) -> bool:
        """Check if currently connected to the mock market data provider"""
        return self.is_connected_flag

    async def get_tick_data(self) -> TickData:
        """Get the next tick of data from the queue"""
        return await self.tick_queue.get()

    async def _generate_mock_data(self):
        """Generate mock tick data at regular intervals"""
        while self.is_connected_flag:
            try:
                # Generate data for each subscribed symbol
                for symbol in self.subscribed_symbols:
                    # Calculate price change based on volatility and trend
                    volatility = self.price_volatility.get(symbol, 0.5)
                    trend = self.trend_factor.get(symbol, 0.0)
                    
                    # Calculate price change (random walk with trend)
                    price_change = random.gauss(trend, volatility)
                    current_price = self.symbol_prices[symbol]
                    new_price = max(10.0, current_price + (current_price * price_change / 100))  # Ensure positive price
                    
                    # Update the price
                    self.symbol_prices[symbol] = new_price
                    
                    # Generate mock tick data
                    tick = TickData(
                        symbol=symbol,
                        timestamp=datetime.now(),
                        price=new_price,
                        volume=random.randint(1000, 100000),  # Random volume
                        open_interest=random.randint(1000000, 5000000),  # Random OI
                        high=new_price * random.uniform(1.001, 1.005),  # Random high
                        low=new_price * random.uniform(0.995, 0.999),   # Random low
                        open=new_price * random.uniform(0.999, 1.001),  # Random open
                        close=new_price  # Current price as close
                    )
                    
                    # Add to queue
                    await self.tick_queue.put(tick)
                    
                    # Small delay to simulate real-time data generation
                    await asyncio.sleep(0.01)
                
                # Wait for the next update cycle
                await asyncio.sleep(self.update_interval)
                
            except Exception as e:
                self.logger.error(f"Error in mock data generation: {e}")
                await asyncio.sleep(1)  # Wait before retrying

    def get_current_prices(self) -> Dict[str, float]:
        """Get current prices for all symbols"""
        return self.symbol_prices.copy()


class MockAngelOneProvider(MarketDataProvider):
    """
    Mock implementation specifically for Angel One API
    """

    def __init__(self, api_key: str = "mock_api_key", client_code: str = "mock_client_code",
                 password: str = "mock_password", totp_key: str = "mock_totp_key",
                 websocket_url: str = "mock_websocket_url", symbols: List[str] = None):
        # Use the provided symbols or default ones
        self.default_symbols = [
            "RELIANCE-EQ", "HDFCBANK-EQ", "BHARTIARTL-EQ", "TCS-EQ",
            "ICICIBANK-EQ", "SBIN-EQ", "INFY-EQ", "LICI-EQ",
            "HINDUNILVR-EQ", "ITC-EQ"
        ]

        self.symbols = symbols if symbols else self.default_symbols
        self.api_key = api_key
        self.client_code = client_code
        self.password = password
        self.totp_key = totp_key  # Using totp_key instead of feed_token
        self.feed_token = "mock_feed_token"  # Still maintaining feed_token for compatibility
        self.websocket_url = websocket_url
        self.is_connected_flag = False
        self.subscribed_symbols = set()
        self.tick_queue = asyncio.Queue()
        self.logger = get_logger(__name__)

        # Initialize price data for each symbol
        self.symbol_prices = {}
        self._initialize_prices()

        # Price movement parameters
        self.price_volatility = {symbol: random.uniform(0.05, 1.5) for symbol in self.symbols}
        self.trend_factor = {symbol: random.uniform(-0.005, 0.005) for symbol in self.symbols}

    def _initialize_prices(self):
        """Initialize base prices for each symbol"""
        base_prices = {
            "RELIANCE-EQ": 2800.0,
            "HDFCBANK-EQ": 1600.0,
            "BHARTIARTL-EQ": 850.0,
            "TCS-EQ": 3500.0,
            "ICICIBANK-EQ": 1100.0,
            "SBIN-EQ": 700.0,
            "INFY-EQ": 1600.0,
            "LICI-EQ": 750.0,
            "HINDUNILVR-EQ": 2800.0,
            "ITC-EQ": 450.0,
        }
        
        for symbol in self.symbols:
            if symbol in base_prices:
                self.symbol_prices[symbol] = base_prices[symbol]
            else:
                # Assign a random price if not in base prices
                self.symbol_prices[symbol] = random.uniform(100, 5000)

    async def connect(self) -> bool:
        """Simulate connection to mock Angel One API"""
        self.is_connected_flag = True
        self.logger.info("Successfully connected to Mock Angel One API")
        
        # Start generating mock data in background
        asyncio.create_task(self._generate_mock_data())
        return True

    async def disconnect(self):
        """Disconnect from mock Angel One API"""
        self.is_connected_flag = False
        self.logger.info("Disconnected from Mock Angel One API")

    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to specific stock symbols"""
        self.subscribed_symbols.update(symbols)
        self.logger.info(f"Subscribed to symbols: {symbols}")

    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from specific stock symbols"""
        for symbol in symbols:
            self.subscribed_symbols.discard(symbol)
        self.logger.info(f"Unsubscribed from symbols: {symbols}")

    def is_connected(self) -> bool:
        """Check if currently connected to the mock Angel One API"""
        return self.is_connected_flag

    async def get_tick_data(self) -> TickData:
        """Get the next tick of data from the queue"""
        return await self.tick_queue.get()

    async def _generate_mock_data(self):
        """Generate mock tick data simulating Angel One API"""
        while self.is_connected_flag:
            try:
                # Generate data for each subscribed symbol
                for symbol in self.subscribed_symbols:
                    # Calculate price change based on volatility and trend
                    volatility = self.price_volatility.get(symbol, 0.3)
                    trend = self.trend_factor.get(symbol, 0.0)
                    
                    # Calculate price change (random walk with trend)
                    price_change = random.gauss(trend, volatility)
                    current_price = self.symbol_prices[symbol]
                    new_price = max(10.0, current_price + (current_price * price_change / 100))  # Ensure positive price
                    
                    # Update the price
                    self.symbol_prices[symbol] = new_price
                    
                    # Generate mock tick data with realistic values
                    tick = TickData(
                        symbol=symbol,
                        timestamp=datetime.now(),
                        price=new_price,
                        volume=random.randint(500, 50000),  # Realistic volume range
                        open_interest=random.randint(500000, 5000000),  # Realistic OI
                        high=max(new_price, current_price * random.uniform(1.001, 1.003)),  # High is max of current or slightly higher
                        low=min(new_price, current_price * random.uniform(0.997, 0.999)),   # Low is min of current or slightly lower
                        open=current_price,  # Previous price as open
                        close=new_price    # Current price as close
                    )
                    
                    # Add to queue
                    await self.tick_queue.put(tick)
                    
                    # Small delay to simulate real-time data generation
                    await asyncio.sleep(0.01)
                
                # Wait for the next update cycle (more frequent updates like real market)
                await asyncio.sleep(0.5)  # Half second intervals for more realistic data flow
                
            except Exception as e:
                self.logger.error(f"Error in mock Angel One data generation: {e}")
                await asyncio.sleep(1)  # Wait before retrying

    def get_current_prices(self) -> Dict[str, float]:
        """Get current prices for all symbols"""
        return self.symbol_prices.copy()