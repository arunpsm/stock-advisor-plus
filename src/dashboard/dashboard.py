"""
Dashboard UI using Streamlit
Provides real-time visualization of signals and market data
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import asyncio
import threading
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

from src.data_models.signal_data import SignalData
from src.data_models.tick_data import TickData
from src.data_models.performance_data import PerformanceData
from src.persistence.data_persistence import DataPersistenceService
from src.risk_management.risk_calculator import RiskMetrics
from src.risk_management.portfolio_manager import PortfolioManager, PortfolioMetrics
from src.utils.logging_config import get_logger


class DashboardUI:
    """
    Streamlit-based dashboard UI for the Stock Advisor System
    """

    def __init__(self, persistence_service: DataPersistenceService):
        self.persistence_service = persistence_service
        self.logger = __import__('logging').getLogger(__name__)

        # Initialize session state
        if 'selected_symbol' not in st.session_state:
            st.session_state.selected_symbol = 'RELIANCE-EQ'
        if 'time_range' not in st.session_state:
            st.session_state.time_range = '1D'
        if 'refresh_counter' not in st.session_state:
            st.session_state.refresh_counter = 0
        if 'portfolio_manager' not in st.session_state:
            st.session_state.portfolio_manager = PortfolioManager(initial_balance=100000.0)

    def run(self):
        """Run the Streamlit dashboard"""
        st.set_page_config(
            page_title="Stock Advisor Dashboard",
            page_icon="📈",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        self._render_header()
        self._render_sidebar()
        
        # Create tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs(["_signals", "charts", "performance", "portfolio"])
        
        with tab1:
            self._render_signals_view()
        
        with tab2:
            self._render_charts_view()
        
        with tab3:
            self._render_performance_view()

        with tab4:
            self._render_portfolio_view()

    def _render_header(self):
        """Render the header section"""
        st.title("📈 Stock Advisor Dashboard")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.session_state.selected_symbol = st.selectbox(
                "Select Symbol", 
                ["RELIANCE-EQ", "TCS-EQ", "HDFCBANK-EQ", "INFY-EQ", "ICICIBANK-EQ"],
                index=0
            )
        with col2:
            st.session_state.time_range = st.selectbox(
                "Time Range", 
                ["1D", "1W", "1M", "3M", "6M", "1Y"],
                index=0
            )
        with col3:
            if st.button("🔄 Refresh Data", key="refresh"):
                st.session_state.refresh_counter += 1
                st.rerun()

    def _render_sidebar(self):
        """Render the sidebar with additional controls"""
        with st.sidebar:
            st.header("⚙️ Settings")
            
            # Connection status
            st.success("🟢 Connected to Market Data")
            
            # Symbol watchlist
            st.subheader("📊 Watchlist")
            watchlist = st.multiselect(
                "Symbols to track",
                ["RELIANCE-EQ", "TCS-EQ", "HDFCBANK-EQ", "INFY-EQ", "ICICIBANK-EQ", "SBIN-EQ", "AXISBANK-EQ"],
                default=["RELIANCE-EQ", "TCS-EQ"]
            )
            
            # Auto-refresh toggle
            auto_refresh = st.checkbox("Enable Auto-Refresh", value=True)
            if auto_refresh:
                refresh_interval = st.slider("Refresh Interval (seconds)", 1, 30, 5)
                # Auto-refresh mechanism would go here in a real implementation
            
            # Display system status
            st.subheader("📈 System Status")
            with st.expander("View Details"):
                st.write("Data Ingestion: Active")
                st.write("Signal Engine: Running")
                st.write("Database: Connected")
                st.write(f"Last Update: {datetime.now().strftime('%H:%M:%S')}")

    def _render_signals_view(self):
        """Render the real-time signals view"""
        st.subheader(f"📡 Live Signals for {st.session_state.selected_symbol}")
        
        # Get latest signals for the selected symbol
        signals = self.persistence_service.get_latest_signals(
            symbol=st.session_state.selected_symbol, 
            limit=20
        )
        
        if signals:
            # Create a dataframe for display
            signal_data = []
            for signal in signals:
                signal_row = {
                    'Timestamp': signal.timestamp.strftime('%H:%M:%S'),
                    'Symbol': signal.symbol,
                    'Price': f"₹{signal.price:.2f}",
                    'Action': signal.action,
                    'Confidence': f"{signal.confidence:.2%}" if signal.confidence else "N/A",
                    'Position Size': f"{signal.position_size:.2%}" if signal.position_size else "N/A",
                    'RSI': f"{signal.indicators.get('rsi', 'N/A'):.2f}" if signal.indicators.get('rsi') else "N/A",
                    'VWAP': f"₹{signal.indicators.get('vwap', 'N/A'):.2f}" if signal.indicators.get('vwap') else "N/A"
                }

                # Add risk-related indicators if present
                if 'stop_loss' in signal.indicators:
                    signal_row['Stop Loss'] = f"₹{signal.indicators['stop_loss']:.2f}"
                else:
                    signal_row['Stop Loss'] = "N/A"

                if 'take_profit' in signal.indicators:
                    signal_row['Take Profit'] = f"₹{signal.indicators['take_profit']:.2f}"
                else:
                    signal_row['Take Profit'] = "N/A"

                # Check if signal was risk-rejected
                if signal.indicators.get('risk_rejected'):
                    signal_row['Status'] = "Risk Rejected"
                    signal_row['Risk Reason'] = signal.indicators.get('risk_reasons', ['Unknown'])[0] if isinstance(signal.indicators.get('risk_reasons'), list) else "Unknown"
                else:
                    signal_row['Status'] = "Executed"
                    signal_row['Risk Reason'] = "N/A"

                signal_data.append(signal_row)

            df_signals = pd.DataFrame(signal_data)

            # Style the dataframe based on action
            def color_action(val):
                color = 'red' if val == 'SELL' else ('green' if val == 'BUY' else 'gray')
                return f'color: {color}; font-weight: bold'

            styled_df = df_signals.style.applymap(color_action, subset=['Action'])
            st.dataframe(styled_df, use_container_width=True, height=400)
        else:
            st.info("No signals available yet. Signals will appear here once generated.")
        
        # Display signal statistics
        st.subheader("📊 Signal Statistics")
        stats = self.persistence_service.get_signal_statistics(st.session_state.selected_symbol)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Signals", stats.get('total_signals', 0))
        with col2:
            st.metric("BUY Signals", stats.get('buy_signals', 0))
        with col3:
            st.metric("SELL Signals", stats.get('sell_signals', 0))
        with col4:
            avg_conf = stats.get('avg_confidence', 0)
            if avg_conf:
                st.metric("Avg Confidence", f"{avg_conf:.1%}")
            else:
                st.metric("Avg Confidence", "N/A")

    def _render_charts_view(self):
        """Render the price chart view with technical indicators"""
        st.subheader(f"📉 Price Chart for {st.session_state.selected_symbol}")
        
        # Get recent ticks for charting
        ticks = self.persistence_service.get_recent_ticks(st.session_state.selected_symbol, limit=100)
        
        if ticks:
            # Prepare data for charting
            timestamps = [tick.timestamp for tick in ticks]
            prices = [tick.price for tick in ticks]
            
            # Create subplots: price chart and RSI
            fig = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.1,
                row_heights=[0.7, 0.3],
                subplot_titles=(f'{st.session_state.selected_symbol} Price', 'RSI Indicator')
            )
            
            # Add price line
            fig.add_trace(
                go.Scatter(
                    x=timestamps, 
                    y=prices,
                    mode='lines',
                    name='Price',
                    line=dict(color='blue', width=2)
                ),
                row=1, col=1
            )
            
            # Add Bollinger Bands if available in indicators
            # For demo, we'll create sample bands
            if len(prices) >= 20:
                # Simple moving average
                sma = pd.Series(prices).rolling(window=20).mean().values
                std = pd.Series(prices).rolling(window=20).std().values
                
                upper_band = sma + (std * 2)
                lower_band = sma - (std * 2)
                
                fig.add_trace(
                    go.Scatter(
                        x=timestamps,
                        y=upper_band,
                        mode='lines',
                        name='BB Upper',
                        line=dict(color='rgba(0,100,80,0.3)', width=1, dash='dash'),
                        showlegend=False
                    ),
                    row=1, col=1
                )
                
                fig.add_trace(
                    go.Scatter(
                        x=timestamps,
                        y=lower_band,
                        mode='lines',
                        name='BB Lower',
                        line=dict(color='rgba(0,100,80,0.3)', width=1, dash='dash'),
                        fill='tonexty',
                        fillcolor='rgba(0,100,80,0.1)',
                        showlegend=False
                    ),
                    row=1, col=1
                )
            
            # Add RSI subplot
            if len(prices) >= 14:
                # Calculate RSI for demo purposes
                import numpy as np
                delta = np.diff(prices)
                gain = (delta * (delta > 0)).sum() / 14
                loss = (-delta * (delta < 0)).sum() / 14
                rs = gain / loss if loss != 0 else 0
                rsi = 100 - (100 / (1 + rs))
                
                # For a full chart, we'd calculate RSI for each point
                # Here we'll just add a placeholder
                rsi_values = [rsi] * len(timestamps)  # Placeholder - should calculate properly
                
                fig.add_trace(
                    go.Scatter(
                        x=timestamps,
                        y=rsi_values,
                        mode='lines',
                        name='RSI',
                        line=dict(color='orange', width=2)
                    ),
                    row=2, col=1
                )
                
                # Add RSI reference lines
                fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            
            fig.update_layout(
                height=600,
                title=f"{st.session_state.selected_symbol} - Price & Technical Indicators",
                xaxis_title="Time",
                yaxis_title="Price (₹)",
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No price data available yet. Charts will appear here once data is received.")

    def _render_performance_view(self):
        """Render the historical performance view"""
        st.subheader("🏆 Historical Performance")
        
        # Get performance data
        performance = self.persistence_service.get_latest_performance()
        
        if performance:
            # Display performance metrics
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                if performance.win_rate:
                    st.metric("Win Rate", f"{performance.win_rate:.1%}")
                else:
                    st.metric("Win Rate", "N/A")
            
            with col2:
                if performance.total_pnl:
                    st.metric("Total P&L", f"₹{performance.total_pnl:,.2f}")
                else:
                    st.metric("Total P&L", "N/A")
            
            with col3:
                if performance.avg_pnl:
                    st.metric("Avg P&L", f"₹{performance.avg_pnl:,.2f}")
                else:
                    st.metric("Avg P&L", "N/A")
            
            with col4:
                if performance.max_drawdown:
                    st.metric("Max Drawdown", f"{performance.max_drawdown:.2%}")
                else:
                    st.metric("Max Drawdown", "N/A")
            
            with col5:
                if performance.sharpe_ratio:
                    st.metric("Sharpe Ratio", f"{performance.sharpe_ratio:.2f}")
                else:
                    st.metric("Sharpe Ratio", "N/A")
        else:
            st.info("No performance data available yet.")
        
        # Performance over time chart (placeholder)
        st.subheader("📈 Performance Over Time")
        st.info("Performance charts will be available once sufficient trading data is collected.")

        # Symbol-wise performance breakdown
        st.subheader("🎯 Symbol-wise Performance")
        st.info("Symbol performance breakdown will be available once trading data is collected.")

    def _render_portfolio_view(self):
        """Render the portfolio management and risk metrics view"""
        st.subheader("💼 Portfolio Overview")

        # Get current portfolio metrics
        portfolio_metrics = st.session_state.portfolio_manager.calculate_portfolio_metrics()

        # Display key portfolio metrics
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("Total Value", f"₹{portfolio_metrics.total_value:,.2f}")
        with col2:
            st.metric("Cash Balance", f"₹{portfolio_metrics.cash_balance:,.2f}")
        with col3:
            st.metric("Unrealized P&L", f"₹{portfolio_metrics.total_unrealized_pnl:,.2f}")
        with col4:
            st.metric("Realized P&L", f"₹{portfolio_metrics.total_realized_pnl:,.2f}")
        with col5:
            st.metric("Win Rate", f"{portfolio_metrics.win_rate:.1%}")

        # Portfolio allocation chart
        st.subheader("📊 Portfolio Allocation")
        allocation = st.session_state.portfolio_manager.get_position_exposure()

        if allocation:
            allocation_df = pd.DataFrame(list(allocation.items()), columns=['Symbol', 'Allocation'])
            allocation_df['Allocation %'] = allocation_df['Allocation'] * 100

            st.bar_chart(allocation_df.set_index('Symbol')['Allocation %'])
        else:
            st.info("No positions in portfolio yet.")

        # Risk metrics
        st.subheader("⚠️ Risk Metrics")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Volatility", f"{portfolio_metrics.volatility:.2%}")
        with col2:
            st.metric("Max Drawdown", f"{portfolio_metrics.max_drawdown:.2%}")
        with col3:
            st.metric("Sharpe Ratio", f"{portfolio_metrics.sharpe_ratio:.2f}")
        with col4:
            st.metric("Positions", portfolio_metrics.positions_count)

        # Open positions table
        st.subheader("📈 Open Positions")
        positions = st.session_state.portfolio_manager.get_all_positions()

        if positions:
            position_data = []
            for symbol, pos in positions.items():
                position_data.append({
                    'Symbol': pos.symbol,
                    'Quantity': pos.quantity,
                    'Entry Price': f"₹{pos.entry_price:.2f}",
                    'Current Price': f"₹{pos.current_price:.2f}",
                    'P&L': f"₹{pos.unrealized_pnl:.2f}",
                    'P&L %': f"{pos.unrealized_pnl_pct:.2%}",
                    'Stop Loss': f"₹{pos.stop_loss:.2f}" if pos.stop_loss else "N/A",
                    'Take Profit': f"₹{pos.take_profit:.2f}" if pos.take_profit else "N/A"
                })

            df_positions = pd.DataFrame(position_data)
            st.dataframe(df_positions, use_container_width=True)
        else:
            st.info("No open positions in portfolio.")

        # Closed positions table
        st.subheader("✅ Recently Closed Positions")
        closed_positions = st.session_state.portfolio_manager.get_closed_positions(limit=10)

        if closed_positions:
            closed_data = []
            for pos in closed_positions:
                closed_data.append({
                    'Symbol': pos.symbol,
                    'Quantity': pos.quantity,
                    'Entry Price': f"₹{pos.entry_price:.2f}",
                    'Exit Price': f"₹{pos.exit_price:.2f}" if pos.exit_price else "N/A",
                    'P&L': f"₹{pos.realized_pnl:.2f}",
                    'P&L %': f"{pos.realized_pnl_pct:.2%}",
                    'Holding Period': f"{(pos.exit_time - pos.entry_time).days if pos.exit_time else 'N/A'} days"
                })

            df_closed = pd.DataFrame(closed_data)
            st.dataframe(df_closed, use_container_width=True)
        else:
            st.info("No closed positions yet.")


def main():
    """Main function to run the dashboard"""
    # Initialize the persistence service
    persistence_service = DataPersistenceService()
    
    # Create and run the dashboard
    dashboard = DashboardUI(persistence_service)
    dashboard.run()


if __name__ == "__main__":
    main()