"""
Angel One Trading Service
Integrates both WebSocket data and REST API functionality for Angel One
"""
import asyncio
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
import time

from src.data_models.tick_data import TickData
from src.data_ingestion.market_data_provider import AngelOneProvider
from src.data_ingestion.angel_one_rest_client import AngelOneRestClient
from src.utils.logging_config import get_logger


class AngelOneTradingService:
    """
    Comprehensive service that integrates both WebSocket data and REST API functionality
    for Angel One SmartAPI, enabling both market data consumption and order execution
    """
    
    def __init__(self, api_key: str, client_code: str, password: str, totp_key: str):
        self.logger = get_logger(__name__)
        
        # Initialize the WebSocket data provider
        self.websocket_provider = AngelOneProvider(
            api_key=api_key,
            client_code=client_code,
            password=password,
            totp_key=totp_key
        )
        
        # Initialize the REST client (will be available after successful connection)
        self.rest_client = None
        self.api_key = api_key
        self.client_code = client_code
        self.password = password
        self.totp_key = totp_key
        
    async def connect(self) -> bool:
        """Connect to both WebSocket and initialize REST client"""
        # Connect to WebSocket (this will generate tokens)
        websocket_connected = await self.websocket_provider.connect()
        
        if websocket_connected:
            # Now that we have tokens, we can create the REST client
            self.rest_client = AngelOneRestClient(
                jwt_token=self.websocket_provider.auth_token,
                api_key=self.api_key
            )
            self.logger.info("Angel One Trading Service connected successfully")
            return True
        else:
            self.logger.error("Failed to connect to Angel One Trading Service")
            return False
    
    async def disconnect(self):
        """Disconnect from services"""
        if self.websocket_provider:
            await self.websocket_provider.disconnect()
        self.logger.info("Angel One Trading Service disconnected")
    
    def is_connected(self) -> bool:
        """Check if connected to the service"""
        return self.websocket_provider.is_connected()
    
    async def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to symbols for WebSocket data"""
        await self.websocket_provider.subscribe_symbols(symbols)
    
    async def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from symbols"""
        await self.websocket_provider.unsubscribe_symbols(symbols)
    
    async def get_tick_data(self) -> TickData:
        """Get the next tick of data from WebSocket"""
        return await self.websocket_provider.get_tick_data()
    
    def get_rest_client(self) -> Optional[AngelOneRestClient]:
        """Get the REST client for order placement and account management"""
        return self.rest_client
    
    def place_order(
        self,
        symbol: str,
        symbol_token: str,
        transaction_type: str,
        quantity: int,
        price: float,
        order_type: str = "LIMIT",
        product_type: str = "DELIVERY",
        validity: str = "DAY",
        variety: str = "NORMAL"
    ) -> Dict[str, Any]:
        """
        Place an order using the REST API
        """
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.place_order(
            symbol=symbol,
            symbol_token=symbol_token,
            transaction_type=transaction_type,
            quantity=quantity,
            price=price,
            order_type=order_type,
            product_type=product_type,
            validity=validity,
            variety=variety
        )
    
    def get_order_book(self) -> Dict[str, Any]:
        """Get order book"""
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.get_order_book()
    
    def get_positions(self) -> Dict[str, Any]:
        """Get positions"""
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.get_positions()
    
    def get_holdings(self) -> Dict[str, Any]:
        """Get holdings"""
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.get_holdings()
    
    def get_quote(self, symbol: str, symbol_token: str) -> Dict[str, Any]:
        """Get quote for a symbol"""
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.get_quote(symbol, symbol_token)
    
    def get_ltp(self, symbol: str, symbol_token: str) -> Dict[str, Any]:
        """Get LTP for a symbol"""
        if not self.rest_client:
            self.logger.error("REST client not initialized. Connect first.")
            return {"status": False, "message": "REST client not initialized"}
        
        return self.rest_client.get_ltp(symbol, symbol_token)