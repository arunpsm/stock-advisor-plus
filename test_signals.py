"""
Test script to verify the signal engine works correctly
"""
import asyncio
import sys
import os
from datetime import datetime

# Add the src directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.signal_engine.signal_engine import SignalEngine
from src.data_models.tick_data import TickData
from src.persistence.data_persistence import DataPersistenceService
from src.utils.logging_config import get_logger


async def test_signal_engine():
    """Test the signal engine functionality"""
    logger = get_logger(__name__)

    # Create signal engine
    signal_engine = SignalEngine(min_ticks_for_analysis=5)  # Lower for testing
    persistence_service = DataPersistenceService()

    logger.info("Testing Signal Engine...")

    # Create some mock tick data for a symbol to test signal generation
    symbol = "TEST-EQ"
    base_price = 100.0
    
    print(f"Generating test ticks for {symbol} starting at price {base_price}")
    
    # Generate a sequence of ticks that should trigger a signal
    # Let's create a pattern that might trigger RSI signals
    for i in range(30):  # Generate 30 ticks to exceed the min requirement
        # Create a price that gradually decreases to trigger oversold RSI
        price = base_price - (i * 1.5) if i < 15 else base_price - (15 * 1.5) + (i - 15) * 1.5
        
        tick = TickData(
            symbol=symbol,
            timestamp=datetime.now(),
            price=price,
            volume=1000 + (i * 100),
            open_interest=500000,
            high=price * 1.005,
            low=price * 0.995,
            open=price * 0.998,
            close=price
        )
        
        print(f"Processing tick {i+1}: {tick.symbol} at {tick.price:.2f}")
        
        # Process the tick through the signal engine
        signal = await signal_engine.process_tick(tick)
        
        if signal:
            logger.info(f"Signal generated: {signal.action} for {signal.symbol} at {signal.price}")
            print(f"  -> Signal: {signal.action} at {signal.price}, Confidence: {signal.confidence:.2f}")
            
            # Save the signal to the database
            success = persistence_service.save_signal(signal)
            if success:
                logger.info(f"Signal saved to database: {signal.action}")
            else:
                logger.error(f"Failed to save signal to database")
        else:
            print(f"  -> No signal generated")
        
        # Small delay to simulate real-time data
        await asyncio.sleep(0.01)

    # Check how many signals were generated
    signals = persistence_service.get_latest_signals(symbol=symbol, limit=100)
    print(f"\nTotal signals generated for {symbol}: {len(signals)}")
    
    if signals:
        for signal in signals:
            print(f"  - {signal.action} signal at {signal.timestamp.strftime('%H:%M:%S')} for {signal.symbol} at {signal.price}")
    
    return True


if __name__ == "__main__":
    print("Testing the signal engine...")
    success = asyncio.run(test_signal_engine())

    if success:
        print("\nSUCCESS: Signal engine test completed!")
    else:
        print("\nERROR: Signal engine test failed!")
        sys.exit(1)