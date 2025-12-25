"""
Data Ingestion Layer
Handles real-time market data processing, validation, and forwarding to signal engine
"""
import asyncio
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from collections import deque
import time

from src.data_models.tick_data import TickData
from src.data_ingestion.market_data_provider import MarketDataProvider
from src.utils.logging_config import get_logger


class DataValidator:
    """
    Validates incoming tick data from market providers
    """
    
    @staticmethod
    def validate_tick_data(tick: TickData) -> bool:
        """
        Validate tick data according to business rules
        """
        try:
            # Check required fields
            if not tick.symbol or not tick.timestamp or tick.price <= 0:
                return False
            
            # Check for reasonable price range (adjust as needed)
            if tick.price > 100000 or tick.price < 0.01:
                logging.warning(f"Unreasonable price detected: {tick.price} for {tick.symbol}")
                return False
            
            # Check volume is not negative
            if tick.volume < 0:
                return False
            
            return True
        except Exception as e:
            logging.error(f"Error validating tick data: {e}")
            return False


class TickBuffer:
    """
    In-memory buffer for storing recent ticks
    """
    
    def __init__(self, max_size: int = 10000):
        self.buffer = deque(maxlen=max_size)
        self.max_size = max_size
        self.logger = get_logger(__name__)

    def add_tick(self, tick: TickData):
        """Add a tick to the buffer"""
        try:
            self.buffer.append(tick)
            self.logger.debug(f"Added tick for {tick.symbol} at {tick.price}")
        except Exception as e:
            self.logger.error(f"Error adding tick to buffer: {e}")

    def get_recent_ticks(self, symbol: str, count: int) -> List[TickData]:
        """Get recent ticks for a specific symbol"""
        try:
            ticks = [tick for tick in self.buffer if tick.symbol == symbol]
            return ticks[-count:] if len(ticks) >= count else ticks
        except Exception as e:
            self.logger.error(f"Error getting recent ticks for {symbol}: {e}")
            return []

    def get_all_ticks(self, symbol: str) -> List[TickData]:
        """Get all ticks for a specific symbol"""
        try:
            return [tick for tick in self.buffer if tick.symbol == symbol]
        except Exception as e:
            self.logger.error(f"Error getting all ticks for {symbol}: {e}")
            return []

    def get_latest_tick(self, symbol: str) -> Optional[TickData]:
        """Get the latest tick for a specific symbol"""
        try:
            ticks = [tick for tick in self.buffer if tick.symbol == symbol]
            return ticks[-1] if ticks else None
        except Exception as e:
            self.logger.error(f"Error getting latest tick for {symbol}: {e}")
            return None

    def clear(self):
        """Clear the buffer"""
        self.buffer.clear()


class DataIngestionService:
    """
    Main service for data ingestion - receives data from market providers,
    validates it, stores in buffer, and forwards to signal engine
    """
    
    def __init__(self, market_provider: MarketDataProvider, buffer_size: int = 10000):
        self.market_provider = market_provider
        self.validator = DataValidator()
        self.tick_buffer = TickBuffer(buffer_size)
        self.running = False
        self.logger = get_logger(__name__)
        
        # Queue to forward validated ticks to signal engine
        self.signal_queue = asyncio.Queue()

    async def start(self, symbols: List[str]):
        """Start the data ingestion service"""
        if self.running:
            self.logger.warning("Data ingestion service already running")
            return

        # Connect to market provider
        if not await self.market_provider.connect():
            raise ConnectionError("Failed to connect to market data provider")

        # Subscribe to symbols
        await self.market_provider.subscribe_symbols(symbols)

        self.running = True
        self.logger.info(f"Data ingestion service started for symbols: {symbols}")

        # Start processing loop as a background task
        import asyncio
        self._processing_task = asyncio.create_task(self._processing_loop())

    async def stop(self):
        """Stop the data ingestion service"""
        self.running = False

        # Cancel the processing task if it exists
        if hasattr(self, '_processing_task') and not self._processing_task.done():
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass  # Expected when cancelling the task

        await self.market_provider.disconnect()
        self.logger.info("Data ingestion service stopped")

    async def _processing_loop(self):
        """Main processing loop for ingesting and validating data"""
        tick_count = 0
        while self.running:
            try:
                # Get tick from market provider
                tick = await self.market_provider.get_tick_data()

                # Validate tick data
                if self.validator.validate_tick_data(tick):
                    # Add to buffer
                    self.tick_buffer.add_tick(tick)

                    # Forward to signal engine
                    await self.signal_queue.put(tick)

                    tick_count += 1
                    if tick_count % 10 == 0:  # Log every 10 ticks
                        self.logger.info(f"Tick processed #{tick_count}: {tick.symbol} at {tick.price}")

                    self.logger.debug(f"Validated and forwarded tick: {tick.symbol} at {tick.price}")
                else:
                    self.logger.warning(f"Invalid tick data received: {tick}")

            except asyncio.CancelledError:
                self.logger.info("Data ingestion processing loop cancelled")
                break
            except Exception as e:
                self.logger.error(f"Error in processing loop: {e}")
                # Add a small delay to prevent busy loop in case of persistent errors
                await asyncio.sleep(0.01)

    async def get_next_tick_for_signal_engine(self) -> Optional[TickData]:
        """Get the next validated tick for the signal engine"""
        try:
            # Use shorter timeout to respond faster to shutdown requests
            tick = await asyncio.wait_for(self.signal_queue.get(), timeout=0.1)
            return tick
        except asyncio.TimeoutError:
            return None

    def get_buffer_status(self) -> Dict[str, Any]:
        """Get status information about the tick buffer"""
        return {
            'buffer_size': len(self.tick_buffer.buffer),
            'max_buffer_size': self.tick_buffer.max_size,
            'symbols_in_buffer': list(set(tick.symbol for tick in self.tick_buffer.buffer))
        }

    def get_recent_ticks(self, symbol: str, count: int) -> List[TickData]:
        """Get recent ticks for a specific symbol"""
        return self.tick_buffer.get_recent_ticks(symbol, count)

    def get_latest_tick(self, symbol: str) -> Optional[TickData]:
        """Get the latest tick for a specific symbol"""
        return self.tick_buffer.get_latest_tick(symbol)