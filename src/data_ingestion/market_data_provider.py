"""
Market Data Provider Integration Module
Handles connection to broker APIs for real-time market data
"""
import asyncio
import websockets
import json
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import time

from src.data_models.tick_data import TickData
from src.utils.logging_config import get_logger


class MarketDataProvider(ABC):
    """
    Abstract base class for market data providers
    """
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the market data provider"""
        pass

    @abstractmethod
    async def disconnect(self):
        """Close connection to the market data provider"""
        pass

    @abstractmethod
    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to specific stock symbols"""
        pass

    @abstractmethod
    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from specific stock symbols"""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Check if currently connected to the market data provider"""
        pass

    @abstractmethod
    async def get_tick_data(self) -> TickData:
        """Get the next tick of data"""
        pass


class AngelOneProvider(MarketDataProvider):
    """
    Implementation for Angel One SmartAPI
    """

    def __init__(self, api_key: str, client_code: str, password: str,
                 totp_key: str, websocket_url: str = "wss://smartapisocket.angelone.in/smart-stream"):
        self.api_key = api_key
        self.client_code = client_code
        self.password = password
        self.totp_key = totp_key  # TOTP key for generating TOTP
        self.feed_token = None  # Will be generated after login
        self.websocket_url = websocket_url
        self.auth_token = None  # JWT token for REST API calls

        self.websocket = None
        self.is_connected_flag = False
        self.subscribed_symbols = set()
        self.tick_queue = asyncio.Queue()
        self.logger = get_logger(__name__)
        self.last_heartbeat = time.time()

        # Symbol to token mapping (this would be populated from API or maintained externally)
        self.symbol_token_map = {
            "RELIANCE-EQ": "22",  # Example mapping
            "TCS-EQ": "11536",
            "HDFCBANK-EQ": "1333",
            "INFY-EQ": "1507",
            "ICICIBANK-EQ": "1594",
            "SBIN-EQ": "3464",
            "AXISBANK-EQ": "1215",
            "LT-EQ": "2967",
            "WIPRO-EQ": "11915",
            "HINDUNILVR-EQ": "1373"
        }

    async def connect(self) -> bool:
        """Establish connection to Angel One WebSocket"""
        try:
            # Import SmartAPI and pyotp here to avoid dependency issues
            from SmartApi import SmartConnect
            import pyotp

            # Create SmartAPI object
            obj = SmartConnect(api_key=self.api_key)

            # Generate TOTP
            curr_totp = pyotp.TOTP(self.totp_key).now()

            # Generate session
            login_data = obj.generateSession(self.client_code, self.password, curr_totp)

            if login_data.get('status'):
                # Extract auth token
                self.auth_token = login_data['data']['jwtToken']

                # Get feed token for WebSocket
                self.feed_token = obj.getfeedToken()

                self.logger.info("Successfully generated tokens for Angel One API")

                # Now connect to WebSocket using the generated feed token
                self.websocket = await websockets.connect(self.websocket_url)

                # Authenticate to WebSocket
                auth_payload = {
                    "action": 1,  # SUBSCRIBE_ACTION
                    "params": {
                        "api_key": self.api_key,
                        "client_code": self.client_code,
                        "feed_token": self.feed_token
                    }
                }

                await self.websocket.send(json.dumps(auth_payload))

                # Wait for authentication response
                response = await self.websocket.recv()
                response_data = json.loads(response)

                if response_data.get("stat") == "Ok":
                    self.is_connected_flag = True
                    self.logger.info("Successfully connected to Angel One WebSocket")

                    # Start listening for data in background
                    asyncio.create_task(self._listen_for_data())
                    return True
                else:
                    self.logger.error(f"WebSocket authentication failed: {response_data}")
                    return False
            else:
                self.logger.error(f"Session generation failed: {login_data}")
                return False

        except ImportError as e:
            self.logger.error(f"Missing required packages (SmartApi, pyotp). Install with: pip install smartapi-python pyotp")
            return False
        except Exception as e:
            self.logger.error(f"Error connecting to Angel One: {e}")
            return False

    async def disconnect(self):
        """Close connection to Angel One WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.is_connected_flag = False
            self.logger.info("Disconnected from Angel One WebSocket")

    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to specific stock symbols"""
        if not self.is_connected_flag:
            raise ConnectionError("Not connected to Angel One WebSocket")

        # Convert symbols to token format according to API specification
        tokens = []
        for symbol in symbols:
            # Try to get token from mapping, if not found, use symbol as token
            token = self.symbol_token_map.get(symbol, symbol)
            tokens.append(token)

        subscribe_payload = {
            "action": 1,  # SUBSCRIBE_ACTION
            "params": {
                "mode": 2,  # Quote mode (13 bytes) - according to API spec
                "token": ",".join(tokens)
            }
        }

        await self.websocket.send(json.dumps(subscribe_payload))
        self.subscribed_symbols.update(symbols)
        self.logger.info(f"Subscribed to symbols: {symbols} (tokens: {tokens})")

    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from specific stock symbols"""
        if not self.is_connected_flag:
            raise ConnectionError("Not connected to Angel One WebSocket")

        # Convert symbols to token format according to API specification
        tokens = []
        for symbol in symbols:
            # Try to get token from mapping, if not found, use symbol as token
            token = self.symbol_token_map.get(symbol, symbol)
            tokens.append(token)

        unsubscribe_payload = {
            "action": 0,  # UNSUBSCRIBE_ACTION
            "params": {
                "mode": 2,  # Quote mode
                "token": ",".join(tokens)
            }
        }

        await self.websocket.send(json.dumps(unsubscribe_payload))
        for symbol in symbols:
            self.subscribed_symbols.discard(symbol)
        self.logger.info(f"Unsubscribed from symbols: {symbols} (tokens: {tokens})")

    def is_connected(self) -> bool:
        """Check if currently connected to Angel One"""
        return self.is_connected_flag

    async def get_tick_data(self) -> TickData:
        """Get the next tick of data from the queue"""
        return await self.tick_queue.get()

    async def _listen_for_data(self):
        """Listen for incoming data from WebSocket and put in queue"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    # Process the tick data and convert to TickData model
                    tick_data = self._process_tick_data(data)
                    if tick_data:
                        await self.tick_queue.put(tick_data)
                except json.JSONDecodeError:
                    self.logger.warning(f"Invalid JSON received: {message}")
                except Exception as e:
                    self.logger.error(f"Error processing tick data: {e}")
        except websockets.exceptions.ConnectionClosed:
            self.logger.warning("WebSocket connection closed")
            self.is_connected_flag = False
        except Exception as e:
            self.logger.error(f"Error in data listener: {e}")
            self.is_connected_flag = False

    def _process_tick_data(self, raw_data: Dict[str, Any]) -> Optional[TickData]:
        """
        Process raw data from WebSocket and convert to TickData model
        Based on Angel One SmartAPI WebSocket response format specification
        """
        try:
            # According to API spec, the response format includes:
            # subscription_mode, exchange_type, token, trading_symbol, exchange, ltp, etc.
            if 'subscription_mode' in raw_data and 'trading_symbol' in raw_data and 'ltp' in raw_data:
                # Map the API response fields to TickData
                tick = TickData(
                    symbol=raw_data.get('trading_symbol', ''),
                    timestamp=datetime.now(),  # Using current time as the API may not provide exact timestamp
                    price=float(raw_data['ltp']),
                    volume=int(raw_data.get('volume', 0)),
                    open_interest=int(raw_data.get('open_interest')) if raw_data.get('open_interest') else None,
                    high=float(raw_data.get('high')) if raw_data.get('high') else None,
                    low=float(raw_data.get('low')) if raw_data.get('low') else None,
                    open=float(raw_data.get('open')) if raw_data.get('open') else None,
                    close=float(raw_data.get('close')) if raw_data.get('close') else None
                )
                return tick
            # Alternative format might have 'symbol' and 'ltp' directly
            elif 'symbol' in raw_data and 'ltp' in raw_data:
                tick = TickData(
                    symbol=raw_data['symbol'],
                    timestamp=datetime.now(),
                    price=float(raw_data['ltp']),
                    volume=int(raw_data.get('volume', 0)),
                    open_interest=int(raw_data.get('oi', 0)) if raw_data.get('oi') else None,
                    high=float(raw_data.get('high', 0)) if raw_data.get('high') else None,
                    low=float(raw_data.get('low', 0)) if raw_data.get('low') else None,
                    open=float(raw_data.get('open', 0)) if raw_data.get('open') else None,
                    close=float(raw_data.get('close', 0)) if raw_data.get('close') else None
                )
                return tick
        except (ValueError, KeyError) as e:
            self.logger.error(f"Error converting raw data to TickData: {e}")
            return None

        return None


class FyersProvider(MarketDataProvider):
    """
    Implementation for Fyers API
    """
    
    def __init__(self, access_token: str, websocket_url: str = "wss://wsapi.fyers.in/socket/stream"):
        self.access_token = access_token
        self.websocket_url = websocket_url
        
        self.websocket = None
        self.is_connected_flag = False
        self.subscribed_symbols = set()
        self.tick_queue = asyncio.Queue()
        self.logger = get_logger(__name__)
        self.last_heartbeat = time.time()

    async def connect(self) -> bool:
        """Establish connection to Fyers WebSocket"""
        try:
            # Connect to WebSocket with access token
            self.websocket = await websockets.connect(
                f"{self.websocket_url}?access_token={self.access_token}"
            )
            
            self.is_connected_flag = True
            self.logger.info("Successfully connected to Fyers WebSocket")
            
            # Start listening for data in background
            asyncio.create_task(self._listen_for_data())
            return True
            
        except Exception as e:
            self.logger.error(f"Error connecting to Fyers: {e}")
            return False

    async def disconnect(self):
        """Close connection to Fyers WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.is_connected_flag = False
            self.logger.info("Disconnected from Fyers WebSocket")

    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to specific stock symbols"""
        if not self.is_connected_flag:
            raise ConnectionError("Not connected to Fyers WebSocket")
        
        # Fyers subscription format
        subscribe_payload = {
            "method": "SUBSCRIBE",
            "params": {
                "symbolList": symbols,
                "type": "symbolData"
            }
        }
        
        await self.websocket.send(json.dumps(subscribe_payload))
        self.subscribed_symbols.update(symbols)
        self.logger.info(f"Subscribed to symbols: {symbols}")

    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from specific stock symbols"""
        if not self.is_connected_flag:
            raise ConnectionError("Not connected to Fyers WebSocket")
        
        unsubscribe_payload = {
            "method": "UNSUBSCRIBE",
            "params": {
                "symbolList": symbols,
                "type": "symbolData"
            }
        }
        
        await self.websocket.send(json.dumps(unsubscribe_payload))
        for symbol in symbols:
            self.subscribed_symbols.discard(symbol)
        self.logger.info(f"Unsubscribed from symbols: {symbols}")

    def is_connected(self) -> bool:
        """Check if currently connected to Fyers"""
        return self.is_connected_flag

    async def get_tick_data(self) -> TickData:
        """Get the next tick of data from the queue"""
        return await self.tick_queue.get()

    async def _listen_for_data(self):
        """Listen for incoming data from WebSocket and put in queue"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    # Process the tick data and convert to TickData model
                    tick_data = self._process_tick_data(data)
                    if tick_data:
                        await self.tick_queue.put(tick_data)
                except json.JSONDecodeError:
                    self.logger.warning(f"Invalid JSON received: {message}")
                except Exception as e:
                    self.logger.error(f"Error processing tick data: {e}")
        except websockets.exceptions.ConnectionClosed:
            self.logger.warning("WebSocket connection closed")
            self.is_connected_flag = False
        except Exception as e:
            self.logger.error(f"Error in data listener: {e}")
            self.is_connected_flag = False

    def _process_tick_data(self, raw_data: Dict[str, Any]) -> Optional[TickData]:
        """
        Process raw data from WebSocket and convert to TickData model
        This is a simplified version - real implementation would depend on the broker's data format
        """
        try:
            # Example data format - adjust based on actual broker API
            if 'symbol' in raw_data and 'ltp' in raw_data:
                tick = TickData(
                    symbol=raw_data['symbol'],
                    timestamp=datetime.now(),
                    price=float(raw_data['ltp']),
                    volume=int(raw_data.get('volume', 0)),
                    open_interest=int(raw_data.get('oi', 0)) if raw_data.get('oi') else None,
                    high=float(raw_data.get('high', 0)) if raw_data.get('high') else None,
                    low=float(raw_data.get('low', 0)) if raw_data.get('low') else None,
                    open=float(raw_data.get('open', 0)) if raw_data.get('open') else None,
                    close=float(raw_data.get('close', 0)) if raw_data.get('close') else None
                )
                return tick
        except (ValueError, KeyError) as e:
            self.logger.error(f"Error converting raw data to TickData: {e}")
            return None
        
        return None