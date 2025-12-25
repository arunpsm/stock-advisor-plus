"""
Test script to verify the complete stock advisor system works with mock provider
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta

# Add the src directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.app import StockAdvisorApp
from src.data_ingestion.mock_market_provider import MockAngelOneProvider
from src.utils.config import Config
from src.utils.logging_config import get_logger


async def test_complete_system():
    """Test the complete stock advisor system with mock provider"""
    logger = get_logger(__name__)
    
    print("Testing complete stock advisor system with mock provider...")
    
    # Create an instance of the app
    app = StockAdvisorApp()
    
    # Test configuration with mock settings
    print(f"Broker type from config: {Config.get_broker_type()}")
    print(f"Symbols to track: {Config.get_symbols_list()}")
    
    # Test initialization of mock provider directly
    symbols = Config.get_symbols_list()[:3]  # Use first 3 symbols for testing
    mock_provider = MockAngelOneProvider(symbols=symbols)
    
    print("\nTesting mock provider connection...")
    connected = await mock_provider.connect()
    if connected:
        print("SUCCESS: Mock provider connected successfully")
    else:
        print("ERROR: Failed to connect to mock provider")
        return False
    
    # Test subscription
    print("\nTesting symbol subscription...")
    await mock_provider.subscribe_symbols(symbols)
    print(f"✓ Subscribed to symbols: {list(mock_provider.subscribed_symbols)}")
    
    # Test getting some ticks
    print("\nTesting tick data retrieval...")
    ticks_received = 0
    for i in range(5):  # Try to get 5 ticks
        try:
            tick = await asyncio.wait_for(mock_provider.get_tick_data(), timeout=2.0)
            print(f"  Tick {i+1}: {tick.symbol} at {tick.price:.2f} (vol: {tick.volume})")
            ticks_received += 1
        except asyncio.TimeoutError:
            print(f"  Timeout waiting for tick {i+1}")
            continue
    
    if ticks_received > 0:
        print(f"✓ Successfully received {ticks_received} ticks from mock provider")
    else:
        print("✗ No ticks received from mock provider")
        return False
    
    # Test disconnection
    await mock_provider.disconnect()
    print("✓ Mock provider disconnected successfully")
    
    # Now test the app initialization with mock config
    print("\nTesting app initialization with mock configuration...")
    try:
        await app.initialize()
        print("✓ App initialized successfully with mock provider")
        
        # Test that the data ingestion service was created with mock provider
        if app.data_ingestion:
            print("✓ Data ingestion service created successfully")
        else:
            print("✗ Data ingestion service not created")
            return False
            
        # Test that the signal engine was created
        if app.signal_engine:
            print("✓ Signal engine created successfully")
        else:
            print("✗ Signal engine not created")
            return False
            
        # Test that the persistence service was created
        if app.persistence_service:
            print("✓ Persistence service created successfully")
        else:
            print("✗ Persistence service not created")
            return False
            
    except Exception as e:
        print(f"✗ Error initializing app: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "="*60)
    print("SUCCESS: All components of the stock advisor system work with mock provider!")
    print("You can now run the full application using: python -m src.app")
    print("The system will generate mock market data and trading signals.")
    print("="*60)
    
    return True


if __name__ == "__main__":
    print("Starting comprehensive test of stock advisor system with mock provider...\n")
    success = asyncio.run(test_complete_system())
    
    if success:
        print("\nSUCCESS: Stock advisor system is ready to run with mock data!")
    else:
        print("\nERROR: Tests failed - please check the implementation!")
        sys.exit(1)