#!/usr/bin/env python3
"""
Direct test to check if mock provider generates ticks for configured symbols
"""
import asyncio
import sys
import os
from datetime import datetime

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_ingestion.mock_market_provider import MockAngelOneProvider
from src.utils.config import Config

async def test_mock_provider():
    print(f"[{datetime.now()}] Testing Mock Provider with configured symbols...")
    
    # Get symbols from config
    symbols = Config.get_symbols_list()
    print(f"[{datetime.now()}] Configured symbols: {symbols}")
    
    # Create mock provider with configured symbols
    provider = MockAngelOneProvider(symbols=symbols)
    
    # Connect to provider
    connected = await provider.connect()
    print(f"[{datetime.now()}] Connected: {connected}")
    
    # Subscribe to symbols
    await provider.subscribe_symbols(symbols)
    print(f"[{datetime.now()}] Subscribed to: {provider.subscribed_symbols}")
    
    # Get ticks for 10 seconds
    print(f"[{datetime.now()}] Getting ticks for 10 seconds...")
    start_time = datetime.now()
    tick_count = 0
    
    while (datetime.now() - start_time).seconds < 10:
        try:
            tick = await provider.get_tick_data()
            tick_count += 1
            print(f"[{datetime.now()}] Tick #{tick_count}: {tick.symbol} at {tick.price}")
            
            if tick_count >= 20:  # Stop after 20 ticks
                break
        except Exception as e:
            print(f"[{datetime.now()}] Error getting tick: {e}")
            break
    
    print(f"[{datetime.now()}] Total ticks received: {tick_count}")
    
    # Disconnect
    await provider.disconnect()
    print(f"[{datetime.now()}] Disconnected")

if __name__ == '__main__':
    asyncio.run(test_mock_provider())