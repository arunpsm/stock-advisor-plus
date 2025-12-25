"""
Signal Engine Module
Coordinates the entire signal processing flow
"""
import asyncio
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from src.data_models.tick_data import TickData
from src.data_models.signal_data import SignalData
from src.signal_engine.technical_analyzer import SignalEngine as TechnicalSignalEngine
from src.signal_engine.advanced_technical_analyzer import AdvancedTechnicalAnalyzer


class SignalEngine:
    """
    Main signal engine that processes incoming ticks and generates trading signals
    """
    
    def __init__(self, min_ticks_for_analysis: int = 20):
        self.technical_signal_engine = TechnicalSignalEngine()
        self.advanced_analyzer = AdvancedTechnicalAnalyzer()
        self.min_ticks_for_analysis = min_ticks_for_analysis
        self.logger = logging.getLogger(__name__)

        # Store recent ticks for each symbol to have sufficient data for analysis
        self.symbol_ticks = {}
        self.signal_queue = asyncio.Queue()

    async def process_tick(self, tick: TickData) -> Optional[SignalData]:
        """
        Process a single tick and generate signal if conditions are met
        """
        try:
            # Add tick to symbol's tick list
            if tick.symbol not in self.symbol_ticks:
                self.logger.info(f"Starting to track new symbol: {tick.symbol}")
                self.symbol_ticks[tick.symbol] = []

            self.symbol_ticks[tick.symbol].append(tick)

            # Keep only the most recent ticks (to manage memory)
            if len(self.symbol_ticks[tick.symbol]) > 1000:
                self.symbol_ticks[tick.symbol] = self.symbol_ticks[tick.symbol][-500:]

            # Only process if we have enough ticks for analysis
            current_tick_count = len(self.symbol_ticks[tick.symbol])
            if current_tick_count < self.min_ticks_for_analysis:
                self.logger.debug(f"Insufficient ticks for {tick.symbol}: {current_tick_count}/{self.min_ticks_for_analysis}")
                return None

            self.logger.debug(f"Processing {tick.symbol} with {current_tick_count} ticks available")

            # Calculate advanced indicators
            advanced_indicators = self.advanced_analyzer.calculate_all_advanced_indicators(
                self.symbol_ticks[tick.symbol]
            )

            # Process ticks and generate signal
            signal = self.technical_signal_engine.process_ticks(
                tick.symbol,
                self.symbol_ticks[tick.symbol]
            )

            # Add advanced indicators to signal if it exists
            if signal:
                signal.indicators.update(advanced_indicators)
                # Add signal to queue for persistence layer
                await self.signal_queue.put(signal)
                self.logger.info(f"Signal generated and queued: {signal.action} for {signal.symbol} at {signal.price}")
            else:
                self.logger.debug(f"No signal generated for {tick.symbol}, tick count: {current_tick_count}")

            return signal

        except Exception as e:
            self.logger.error(f"Error processing tick for {tick.symbol}: {e}")
            return None

    async def get_next_signal(self) -> Optional[SignalData]:
        """Get the next generated signal from the queue"""
        try:
            signal = await asyncio.wait_for(self.signal_queue.get(), timeout=1.0)
            return signal
        except asyncio.TimeoutError:
            return None

    def get_current_indicators(self, symbol: str) -> Dict[str, Any]:
        """Get the current indicators for a symbol without generating a signal"""
        if symbol not in self.symbol_ticks:
            return {}
        
        return self.technical_signal_engine.calculate_indicators_only(
            self.symbol_ticks[symbol]
        )

    def get_symbol_tick_count(self, symbol: str) -> int:
        """Get the number of ticks stored for a symbol"""
        return len(self.symbol_ticks.get(symbol, []))

    def clear_symbol_data(self, symbol: str):
        """Clear stored tick data for a symbol"""
        if symbol in self.symbol_ticks:
            del self.symbol_ticks[symbol]

    def get_all_tracked_symbols(self) -> List[str]:
        """Get all symbols currently being tracked"""
        return list(self.symbol_ticks.keys())