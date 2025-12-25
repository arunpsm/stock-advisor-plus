"""
Main Application Module
Orchestrates all components of the Stock Advisor System
"""
import asyncio
import logging
import os
import signal
import sys
from typing import List
from datetime import datetime

from src.data_ingestion.data_ingestion import DataIngestionService
from src.data_ingestion.market_data_provider import AngelOneProvider, FyersProvider
from src.data_ingestion.mock_market_provider import MockAngelOneProvider
from src.data_ingestion.angel_one_trading_service import AngelOneTradingService
from src.signal_engine.signal_engine import SignalEngine
from src.persistence.data_persistence import DataPersistenceService
from src.risk_management.risk_calculator import PositionRiskManager
from src.risk_management.portfolio_manager import PortfolioManager
from src.alerts.notification_service import AlertEngine
from src.utils.config import app_config, Config
from src.utils.logging_config import get_logger


class StockAdvisorApp:
    """
    Main application class that orchestrates all components
    """

    def __init__(self):
        self.logger = get_logger(__name__)
        self.data_ingestion = None
        self.signal_engine = None
        self.persistence_service = None
        self.risk_manager = None
        self.portfolio_manager = None
        self.alert_engine = None
        self.running = False

        # Set up signal handling for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        self.running = False

    def _get_market_provider(self):
        """Initialize the appropriate market data provider based on config"""
        broker_type = Config.get_broker_type()

        if broker_type == 'angelone':
            # Check if using mock credentials (for development/testing)
            api_key = Config.get_angelone_api_key()
            if api_key and 'mock' in api_key.lower():
                return MockAngelOneProvider(
                    api_key=api_key,
                    client_code=Config.get_angelone_client_code(),
                    password=Config.get_angelone_password(),
                    totp_key=Config.get_angelone_totp_key(),
                    symbols=Config.get_symbols_list()
                )
            else:
                return AngelOneProvider(
                    api_key=api_key,
                    client_code=Config.get_angelone_client_code(),
                    password=Config.get_angelone_password(),
                    totp_key=Config.get_angelone_totp_key(),
                    websocket_url=Config.get_websocket_url() or "wss://smartapisocket.angelone.in/smart-stream"
                )
        elif broker_type == 'fyers':
            return FyersProvider(
                access_token=Config.get_fyers_access_token(),
                websocket_url=Config.get_websocket_url() or "wss://wsapi.fyers.in/socket/stream"
            )
        elif broker_type == 'mock':
            return MockAngelOneProvider(
                symbols=Config.get_symbols_list()
            )
        else:
            raise ValueError(f"Unsupported broker type: {broker_type}")

    async def initialize(self):
        """Initialize all application components"""
        self.logger.info("Initializing Stock Advisor System...")

        # Validate configuration
        if not Config.validate_config():
            raise ValueError("Configuration validation failed. Please check your .env file.")

        # Initialize persistence service
        self.persistence_service = DataPersistenceService(Config.get_database_path())
        self.logger.info("Persistence service initialized")

        # Initialize risk management components
        initial_balance = float(os.getenv('INITIAL_BALANCE', '100000.0'))
        self.risk_manager = PositionRiskManager(account_size=initial_balance)

        # Initialize trading service for Angel One if needed
        self.trading_service = None
        broker_type = Config.get_broker_type()
        api_key = Config.get_angelone_api_key()
        if broker_type == 'angelone' and api_key and 'mock' not in api_key.lower():
            self.trading_service = AngelOneTradingService(
                api_key=api_key,
                client_code=Config.get_angelone_client_code(),
                password=Config.get_angelone_password(),
                totp_key=Config.get_angelone_totp_key()
            )

        # Initialize portfolio manager with trading service
        self.portfolio_manager = PortfolioManager(initial_balance=initial_balance, trading_service=self.trading_service)
        self.alert_engine = AlertEngine()
        self.logger.info("Risk management and alert components initialized")

        # Initialize market data provider
        market_provider = self._get_market_provider()
        self.logger.info(f"Market provider ({Config.get_broker_type()}) initialized")

        # Initialize data ingestion service
        self.data_ingestion = DataIngestionService(
            market_provider=market_provider,
            buffer_size=Config.get_buffer_size()
        )
        self.logger.info("Data ingestion service initialized")

        # Initialize signal engine
        self.signal_engine = SignalEngine(
            min_ticks_for_analysis=Config.get_min_ticks_for_analysis()
        )
        self.logger.info("Signal engine initialized")

        self.logger.info("All components initialized successfully")

    async def run(self):
        """Run the main application loop"""
        try:
            await self.initialize()

            # If using Angel One, connect the trading service
            if self.trading_service:
                await self.trading_service.connect()
                self.logger.info("Angel One Trading Service connected")

            # Get symbols to track from config
            symbols = Config.get_symbols_list()
            self.logger.info(f"Starting to track symbols: {symbols}")

            # Start data ingestion
            self.logger.info("About to start data ingestion...")
            await self.data_ingestion.start(symbols)
            self.logger.info("Data ingestion started successfully")
            self.running = True

            self.logger.info("Stock Advisor System is now running. Press Ctrl+C to stop.")

            # Main processing loop
            self.logger.info("Starting main processing loop...")
            heartbeat_counter = 0
            heartbeat_interval = 20  # Log heartbeat every 20 * 0.1 = 2 seconds (approx)

            while self.running:
                try:
                    # Check if still running before getting next tick
                    if not self.running:
                        break

                    # Get next tick from data ingestion
                    tick = await self.data_ingestion.get_next_tick_for_signal_engine()

                    # Double check running status after potentially blocking operation
                    if not self.running:
                        break

                    if tick:
                        self.logger.info(f"Main Loop - Received tick: {tick.symbol} at {tick.price}")

                        # Update portfolio with current prices
                        self.portfolio_manager.update_position_prices([tick])

                        # Generate alerts for price movements
                        price_alerts = self.alert_engine.monitor_price_tick(tick)
                        if price_alerts:
                            await self.alert_engine.process_alerts(price_alerts)
                            for alert in price_alerts:
                                self.logger.info(f"Price alert: {alert.message}")

                        # Process tick through signal engine
                        signal_result = await self.signal_engine.process_tick(tick)

                        if signal_result:
                            # Generate signal alert
                            signal_alerts = self.alert_engine.monitor_signal(signal_result)
                            await self.alert_engine.process_alerts(signal_alerts)

                            # Evaluate signal risk before execution
                            risk_evaluation = self.risk_manager.evaluate_signal_risk(
                                signal_result,
                                self.portfolio_manager.current_balance
                            )

                            if risk_evaluation['should_execute']:
                                # Execute the trade
                                adjusted_signal = risk_evaluation['adjusted_signal']
                                success = self.portfolio_manager.execute_trade(adjusted_signal)

                                if success:
                                    self.logger.info(f"Trade executed: {adjusted_signal.action} for {adjusted_signal.symbol} at {adjusted_signal.price}")

                                    # Monitor the new position for alerts
                                    position = self.portfolio_manager.get_position(adjusted_signal.symbol)
                                    if position:
                                        position_alerts = self.alert_engine.monitor_portfolio_position(position)
                                        await self.alert_engine.process_alerts(position_alerts)

                                    # Save signal to persistence
                                    persistence_success = self.persistence_service.save_signal(adjusted_signal)
                                    if persistence_success:
                                        self.logger.info(f"Signal saved: {adjusted_signal.action} for {adjusted_signal.symbol} at {adjusted_signal.price}")
                                    else:
                                        self.logger.error(f"Failed to save signal: {adjusted_signal}")
                                else:
                                    self.logger.error(f"Failed to execute trade: {adjusted_signal}")
                            else:
                                self.logger.info(f"Risk evaluation rejected signal for {signal_result.symbol}: {risk_evaluation['risk_reasons']}")

                                # Still save the signal but mark it as not executed
                                signal_result.indicators['risk_rejected'] = True
                                signal_result.indicators['risk_reasons'] = risk_evaluation['risk_reasons']
                                persistence_success = self.persistence_service.save_signal(signal_result)
                                if persistence_success:
                                    self.logger.info(f"Risk-rejected signal saved: {signal_result.action} for {signal_result.symbol}")
                        else:
                            # Log when no signal is generated (for debugging)
                            symbol_tick_count = self.signal_engine.get_symbol_tick_count(tick.symbol)
                            if symbol_tick_count >= self.signal_engine.min_ticks_for_analysis:
                                self.logger.info(f"No signal generated for {tick.symbol}, tick count: {symbol_tick_count}")
                            else:
                                self.logger.info(f"Insufficient ticks for {tick.symbol}, current: {symbol_tick_count}, required: {self.signal_engine.min_ticks_for_analysis}")

                        # Check for stop losses
                        stopped_out = self.portfolio_manager.check_stop_losses()
                        if stopped_out:
                            self.logger.info(f"Positions stopped out: {stopped_out}")

                            # Generate alerts for stopped out positions
                            for symbol in stopped_out:
                                position = self.portfolio_manager.get_position(symbol)
                                if position:
                                    position_alerts = self.alert_engine.monitor_portfolio_position(position)
                                    await self.alert_engine.process_alerts(position_alerts)
                    else:
                        # Log when no tick is received (to debug the flow)
                        self.logger.debug("Main Loop - No tick received from data ingestion service")

                    # Heartbeat logging - show the app is running
                    heartbeat_counter += 1
                    if heartbeat_counter >= heartbeat_interval:
                        # Get summary stats for heartbeat
                        buffer_status = self.data_ingestion.get_buffer_status() if self.data_ingestion else {}
                        tracked_symbols = buffer_status.get('symbols_in_buffer', []) if buffer_status else []
                        buffer_size = buffer_status.get('buffer_size', 0) if buffer_status else 0

                        self.logger.info(f"Heartbeat: Running - Buffer: {buffer_size} ticks, Symbols: {len(tracked_symbols)}, Active: {tracked_symbols[:3]}...")  # Show first 3 symbols
                        heartbeat_counter = 0

                    # Small delay to prevent busy waiting, but check running status frequently
                    for _ in range(20):  # Check 20 times within 0.1 seconds for faster response
                        if not self.running:
                            break
                        await asyncio.sleep(0.005)
                    
                except Exception as e:
                    self.logger.error(f"Error in main processing loop: {e}")
                    # Add a small delay before continuing to prevent rapid error loops
                    await asyncio.sleep(0.1)
        
        except Exception as e:
            self.logger.error(f"Critical error in application: {e}")
            raise
        finally:
            await self.shutdown()

    async def shutdown(self):
        """Shut down all application components"""
        self.logger.info("Initiating shutdown sequence...")

        if self.data_ingestion:
            await self.data_ingestion.stop()
            self.logger.info("Data ingestion service stopped")

        # Disconnect trading service if it exists
        if self.trading_service:
            await self.trading_service.disconnect()
            self.logger.info("Trading service disconnected")

        # Save final portfolio state
        if self.portfolio_manager:
            final_metrics = self.portfolio_manager.calculate_portfolio_metrics()
            self.logger.info(f"Final portfolio value: ${final_metrics.total_value:.2f}")
            self.logger.info(f"Total P&L: ${final_metrics.total_realized_pnl + final_metrics.total_unrealized_pnl:.2f}")

        self.logger.info("Stock Advisor System has been shut down gracefully")

    async def run_dashboard(self):
        """Run the Streamlit dashboard"""
        try:
            # Import here to avoid dependency issues if streamlit is not installed
            from src.dashboard.dashboard import main as dashboard_main
            
            # Initialize persistence service for dashboard
            self.persistence_service = DataPersistenceService(Config.get_database_path())
            
            # Run the dashboard
            dashboard_main()
            
        except ImportError:
            self.logger.error("Streamlit not found. Install it using: pip install streamlit")
            raise
        except Exception as e:
            self.logger.error(f"Error running dashboard: {e}")
            raise


def main():
    """Main entry point for the application"""
    app = StockAdvisorApp()

    def signal_handler(signum, frame):
        print(f"\nReceived signal {signum}, shutting down...")
        import os
        os._exit(0)  # Immediate exit, no cleanup

    import signal
    signal.signal(signal.SIGINT, signal_handler)  # Handle Ctrl+C
    signal.signal(signal.SIGTERM, signal_handler)  # Handle termination

    try:
        # Run the main application
        asyncio.run(app.run())
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()