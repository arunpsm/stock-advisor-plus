"""
Angel One REST API Client
Handles order placement, position management, and account information
"""
import requests
import json
from typing import Dict, Any, Optional, List
import logging

from src.utils.logging_config import get_logger


class AngelOneRestClient:
    """
    REST API client for Angel One SmartAPI
    Handles order placement, position management, and account information
    """
    
    def __init__(self, jwt_token: str, api_key: str):
        self.jwt_token = jwt_token
        self.api_key = api_key
        self.base_url = "https://apiconnect.angelone.in"
        self.session = requests.Session()
        self.logger = get_logger(__name__)
        
        # Set up authentication headers
        self.session.headers.update({
            "Authorization": f"Bearer {self.jwt_token}",
            "Content-Type": "application/json",
            "X-ClientLocalIP": "192.168.1.1",  # Should be actual IP
            "X-ClientPublicIP": "106.193.147.98",  # Should be actual IP
            "X-MACAddress": "192.168.1.1",  # Should be actual MAC
            "Accept": "application/json"
        })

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
        Place a new order
        
        Args:
            symbol: Trading symbol (e.g., "RELIANCE-EQ")
            symbol_token: Symbol token (e.g., "22")
            transaction_type: "BUY" or "SELL"
            quantity: Order quantity
            price: Order price
            order_type: "LIMIT", "MARKET", "STOPLOSS_LIMIT", "STOPLOSS_MARKET"
            product_type: "DELIVERY", "MARGIN", "MS", "BRACKET", "COVER"
            validity: "DAY", "IOC", "EOS"
            variety: "NORMAL", "STOPLOSS", "AMO"
        
        Returns:
            Order response from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/placeOrder"
        
        payload = {
            "variety": variety,
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "transactiontype": transaction_type,
            "exchange": self._get_exchange_from_symbol(symbol),
            "ordertype": order_type,
            "producttype": product_type,
            "duration": validity,
            "price": str(price),
            "quantity": str(quantity),
            "disclosedquantity": "0",
            "triggerprice": "0.00",
            "squareoff": "0.00",
            "stoploss": "0.00",
            "trailingstoploss": "0.00",
            "bookprofit": "0.00"
        }
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            self.logger.info(f"Order placed successfully: {result}")
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error placing order: {e}")
            if hasattr(e, 'response') and e.response is not None:
                self.logger.error(f"Response: {e.response.text}")
            return {"status": False, "message": str(e)}

    def modify_order(
        self,
        order_id: str,
        symbol: str,
        symbol_token: str,
        quantity: int,
        price: float,
        order_type: str = "LIMIT",
        validity: str = "DAY"
    ) -> Dict[str, Any]:
        """
        Modify an existing order
        
        Args:
            order_id: Order ID to modify
            symbol: Trading symbol
            symbol_token: Symbol token
            quantity: New quantity
            price: New price
            order_type: Order type
            validity: Order validity
        
        Returns:
            Modification response from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/modifyOrder"
        
        payload = {
            "orderid": order_id,
            "variety": "NORMAL",
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "transactiontype": "BUY",  # This will be ignored for modification
            "exchange": self._get_exchange_from_symbol(symbol),
            "ordertype": order_type,
            "producttype": "DELIVERY",  # This will be ignored for modification
            "duration": validity,
            "price": str(price),
            "quantity": str(quantity),
            "disclosedquantity": "0",
            "triggerprice": "0.00"
        }
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            self.logger.info(f"Order modified successfully: {result}")
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error modifying order: {e}")
            return {"status": False, "message": str(e)}

    def cancel_order(self, order_id: str, variety: str = "NORMAL") -> Dict[str, Any]:
        """
        Cancel an existing order
        
        Args:
            order_id: Order ID to cancel
            variety: Order variety (default: "NORMAL")
        
        Returns:
            Cancellation response from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/cancelOrder"
        
        payload = {
            "variety": variety,
            "orderid": order_id
        }
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            self.logger.info(f"Order cancelled successfully: {result}")
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error cancelling order: {e}")
            return {"status": False, "message": str(e)}

    def get_order_book(self) -> Dict[str, Any]:
        """
        Get all orders for the user
        
        Returns:
            Order book data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/getOrderBook"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting order book: {e}")
            return {"status": False, "message": str(e)}

    def get_trade_book(self) -> Dict[str, Any]:
        """
        Get all trades for the user
        
        Returns:
            Trade book data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/getTradeBook"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting trade book: {e}")
            return {"status": False, "message": str(e)}

    def get_holdings(self) -> Dict[str, Any]:
        """
        Get user's holdings
        
        Returns:
            Holdings data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/portfolio/v1/getHolding"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting holdings: {e}")
            return {"status": False, "message": str(e)}

    def get_positions(self) -> Dict[str, Any]:
        """
        Get user's positions
        
        Returns:
            Positions data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/portfolio/v1/getPosition"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting positions: {e}")
            return {"status": False, "message": str(e)}

    def get_quote(self, symbol: str, symbol_token: str) -> Dict[str, Any]:
        """
        Get detailed quote for a symbol
        
        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
        
        Returns:
            Quote data from API
        """
        exchange = self._get_exchange_from_symbol(symbol)
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/getQuote"
        
        params = {
            "exchange": exchange,
            "tradingsymbol": symbol,
            "symboltoken": symbol_token
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting quote: {e}")
            return {"status": False, "message": str(e)}

    def get_ltp(self, symbol: str, symbol_token: str) -> Dict[str, Any]:
        """
        Get Last Traded Price for a symbol
        
        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
        
        Returns:
            LTP data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/order/v1/getLtp"
        
        payload = {
            "exchange": self._get_exchange_from_symbol(symbol),
            "tradingsymbol": symbol,
            "symboltoken": symbol_token
        }
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting LTP: {e}")
            return {"status": False, "message": str(e)}

    def get_historical_data(
        self,
        symbol_token: str,
        interval: str,
        from_date: str,
        to_date: str,
        exchange: str = "NSE"
    ) -> Dict[str, Any]:
        """
        Get historical candle data
        
        Args:
            symbol_token: Symbol token
            interval: Data interval (ONE_MINUTE, TWO_MINUTE, etc.)
            from_date: Start date (YYYY-MM-DD HH:MM:SS)
            to_date: End date (YYYY-MM-DD HH:MM:SS)
            exchange: Exchange (default: "NSE")
        
        Returns:
            Historical data from API
        """
        url = f"{self.base_url}/rest/secure/angelbroking/historical/v1/getCandleData"
        
        params = {
            "exchange": exchange,
            "symboltoken": symbol_token,
            "interval": interval,
            "fromdate": from_date,
            "todate": to_date
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error getting historical data: {e}")
            return {"status": False, "message": str(e)}

    def _get_exchange_from_symbol(self, symbol: str) -> str:
        """
        Determine exchange from symbol
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Exchange code (NSE, BSE, NFO, CDS, MCX)
        """
        # Common exchange detection based on symbol format
        if symbol.endswith('-EQ'):
            return 'NSE'
        elif symbol.endswith('-BE'):
            return 'BSE'
        elif any(fut in symbol.upper() for fut in ['FUT', 'OPT']):
            return 'NFO'  # For F&O
        else:
            # Default to NSE if not clearly specified
            return 'NSE'