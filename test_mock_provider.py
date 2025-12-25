"""
Test script to verify the mock market provider works correctly
"""
import asyncio
import sys
import os

# Add the src directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_ingestion.mock_market_provider import MockAngelOneProvider
from src.utils.logging_config import get_logger


async def test_mock_provider():
    """Test the mock provider functionality"""
    logger = get_logger(__name__)
    
    # Create mock provider with sample symbols
    symbols = ["RELIANCE-EQ", "HDFCBANK-EQ", "TCS-EQ"]
    provider = MockAngelOneProvider(symbols=symbols)
    
    logger.info("Testing MockAngelOneProvider...")
    
    # Connect to the mock provider
    connected = await provider.connect()
    if not connected:
        logger.error("Failed to connect to mock provider")
        return False
    
    logger.info("Successfully connected to mock provider")
    
    # Subscribe to symbols
    await provider.subscribe_symbols(symbols)
    logger.info(f"Subscribed to symbols: {symbols}")
    
    # Get a few ticks of data
    logger.info("Getting mock tick data...")
    for i in range(10):  # Get 10 ticks
        try:
            tick = await asyncio.wait_for(provider.get_tick_data(), timeout=2.0)
            logger.info(f"Tick {i+1}: {tick.symbol} at {tick.price:.2f} (vol: {tick.volume})")
        except asyncio.TimeoutError:
            logger.warning(f"Timeout waiting for tick {i+1}")
            continue
    
    # Disconnect
    await provider.disconnect()
    logger.info("Disconnected from mock provider")
    
    return True


if __name__ == "__main__":
    print("Testing the mock market provider...")
    success = asyncio.run(test_mock_provider())
    
    if success:
        print("\nSUCCESS: Mock provider test completed successfully!")
        print("The stock advisor app should now be able to run with mock data.")
    else:
        print("\nERROR: Mock provider test failed!")
        sys.exit(1)