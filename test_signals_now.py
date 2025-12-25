#!/usr/bin/env python3
"""
Test script to run the stock advisor for a short period and verify signal generation
"""
import asyncio
import time
from datetime import datetime
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.app import StockAdvisorApp
from src.persistence.data_persistence import DataPersistenceService

async def test_signals():
    print(f"[{datetime.now()}] Starting signal generation test...")
    
    # Initialize the app
    app = StockAdvisorApp()
    
    try:
        # Initialize the app components
        await app.initialize()
        print(f"[{datetime.now()}] App initialized successfully")
        
        # Get symbols from config
        from src.utils.config import Config
        symbols = Config.get_symbols_list()
        print(f"[{datetime.now()}] Tracking symbols: {symbols}")
        
        # Start data ingestion
        await app.data_ingestion.start(symbols)
        print(f"[{datetime.now()}] Data ingestion started for {len(symbols)} symbols")
        
        # Set running to True to start the processing loop
        app.running = True
        print(f"[{datetime.now()}] App set to running state")
        
        # Run for 30 seconds to generate signals
        start_time = time.time()
        signal_count_before = 0
        
        # Get initial signal count
        persistence = DataPersistenceService()
        initial_stats = persistence.get_signal_statistics()
        signal_count_before = initial_stats.get('total_signals', 0)
        print(f"[{datetime.now()}] Initial signal count: {signal_count_before}")
        
        # Main processing loop for 30 seconds
        while app.running and (time.time() - start_time) < 30:
            try:
                # Get next tick from data ingestion
                tick = await app.data_ingestion.get_next_tick_for_signal_engine()
                
                if tick:
                    # Process tick through signal engine
                    signal_result = await app.signal_engine.process_tick(tick)
                    
                    if signal_result:
                        # Save signal to persistence
                        success = app.persistence_service.save_signal(signal_result)
                        if success:
                            print(f"[{datetime.now()}] Signal saved: {signal_result.action} for {signal_result.symbol} at {signal_result.price}")
                        else:
                            print(f"[{datetime.now()}] Failed to save signal: {signal_result}")
                
                # Small delay to prevent busy waiting
                await asyncio.sleep(0.01)
                
            except Exception as e:
                print(f"[{datetime.now()}] Error in processing loop: {e}")
                break
        
        # Get final signal count
        final_stats = persistence.get_signal_statistics()
        signal_count_after = final_stats.get('total_signals', 0)
        print(f"[{datetime.now()}] Final signal count: {signal_count_after}")
        print(f"[{datetime.now()}] Signals generated in test: {signal_count_after - signal_count_before}")
        
        # Show statistics by symbol
        for symbol in symbols:
            stats = persistence.get_signal_statistics(symbol)
            if stats.get('total_signals', 0) > 0:
                print(f"[{datetime.now()}] {symbol}: {stats}")
        
    except Exception as e:
        print(f"[{datetime.now()}] Error in test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await app.shutdown()

if __name__ == '__main__':
    asyncio.run(test_signals())