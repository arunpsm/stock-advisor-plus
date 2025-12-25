"""
Backtesting Engine
Implements historical backtesting capabilities for trading strategies
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass

from src.data_models.tick_data import TickData
from src.data_models.signal_data import SignalData
from src.signal_engine.technical_analyzer import SignalEngine as TechnicalSignalEngine
from src.risk_management.risk_calculator import PositionRiskManager
from src.risk_management.portfolio_manager import PortfolioManager
from src.utils.logging_config import get_logger


@dataclass
class BacktestResult:
    """
    Data class to hold backtesting results
    """
    total_return: float
    annualized_return: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    profit_factor: float
    max_win: float
    max_loss: float
    avg_win: float
    avg_loss: float
    final_portfolio_value: float
    initial_portfolio_value: float
    start_date: datetime
    end_date: datetime
    trade_log: List[Dict]


class BacktestingEngine:
    """
    Engine for backtesting trading strategies on historical data
    """
    
    def __init__(self, initial_balance: float = 100000.0):
        self.initial_balance = initial_balance
        self.technical_engine = TechnicalSignalEngine()
        self.risk_manager = PositionRiskManager(account_size=initial_balance)
        self.logger = get_logger(__name__)

    def run_backtest(self, 
                    historical_ticks: List[TickData], 
                    start_date: datetime, 
                    end_date: datetime,
                    max_position_size: float = 0.05,
                    max_risk_per_trade: float = 0.02) -> BacktestResult:
        """
        Run a backtest on historical data
        """
        # Filter ticks to the specified date range
        filtered_ticks = [
            tick for tick in historical_ticks 
            if start_date <= tick.timestamp <= end_date
        ]
        
        if not filtered_ticks:
            raise ValueError("No data available for the specified date range")
        
        # Sort ticks by timestamp
        filtered_ticks.sort(key=lambda x: x.timestamp)
        
        # Initialize portfolio for backtesting
        portfolio = PortfolioManager(initial_balance=self.initial_balance)
        
        # Track trades and performance
        trade_log = []
        position_history = []
        
        # Process each tick in chronological order
        for tick in filtered_ticks:
            # Update portfolio with current prices
            portfolio.update_position_prices([tick])
            
            # Check for stop losses
            stopped_out = portfolio.check_stop_losses()
            
            # Process tick through signal engine (this would need to be adapted for backtesting)
            # In a real implementation, we would maintain tick history per symbol
            # For now, we'll simulate the process
            
            # Generate signals based on historical data
            signal = self._generate_signal_for_tick(tick, historical_ticks)
            
            if signal:
                # Evaluate risk for the signal
                risk_evaluation = self.risk_manager.evaluate_signal_risk(
                    signal, 
                    portfolio.current_balance,
                    max_position_size=max_position_size,
                    max_risk_per_trade=max_risk_per_trade
                )
                
                if risk_evaluation['should_execute']:
                    # Execute trade in simulation
                    adjusted_signal = risk_evaluation['adjusted_signal']
                    success = portfolio.execute_trade(adjusted_signal, position_size_pct=adjusted_signal.position_size or max_position_size)
                    
                    if success:
                        trade_log.append({
                            'timestamp': signal.timestamp,
                            'symbol': signal.symbol,
                            'action': signal.action,
                            'price': signal.price,
                            'quantity': int((portfolio.initial_balance * (adjusted_signal.position_size or max_position_size)) / signal.price),
                            'reason': 'backtest_execution'
                        })
        
        # Calculate final performance metrics
        return self._calculate_backtest_metrics(portfolio, trade_log, start_date, end_date)

    def _generate_signal_for_tick(self, tick: TickData, all_ticks: List[TickData]) -> Optional[SignalData]:
        """
        Generate a signal for a specific tick based on historical data
        This is a simplified implementation - in practice, you'd need more sophisticated logic
        """
        # This would be a more complex implementation in a real system
        # For now, we'll return None to avoid complex historical data handling
        return None

    def run_backtest_with_signals(self, 
                                historical_ticks: List[TickData],
                                signals: List[SignalData],
                                start_date: datetime,
                                end_date: datetime,
                                max_position_size: float = 0.05,
                                max_risk_per_trade: float = 0.02) -> BacktestResult:
        """
        Run a backtest using pre-generated signals
        """
        # Filter data to date range
        filtered_ticks = [
            tick for tick in historical_ticks 
            if start_date <= tick.timestamp <= end_date
        ]
        
        filtered_signals = [
            signal for signal in signals
            if start_date <= signal.timestamp <= end_date
        ]
        
        if not filtered_ticks:
            raise ValueError("No tick data available for the specified date range")
        
        # Sort data by timestamp
        filtered_ticks.sort(key=lambda x: x.timestamp)
        filtered_signals.sort(key=lambda x: x.timestamp)
        
        # Initialize portfolio for backtesting
        portfolio = PortfolioManager(initial_balance=self.initial_balance)
        
        # Track trades and performance
        trade_log = []
        tick_idx = 0
        signal_idx = 0
        
        # Process ticks and signals chronologically
        while tick_idx < len(filtered_ticks) and signal_idx < len(filtered_signals):
            current_tick = filtered_ticks[tick_idx]
            current_signal = filtered_signals[signal_idx]
            
            # Process ticks up to the signal timestamp
            while (tick_idx < len(filtered_ticks) and 
                   filtered_ticks[tick_idx].timestamp <= current_signal.timestamp):
                tick = filtered_ticks[tick_idx]
                portfolio.update_position_prices([tick])
                tick_idx += 1
            
            # Process the signal
            if current_signal.timestamp <= filtered_ticks[-1].timestamp:
                # Evaluate risk for the signal
                risk_evaluation = self.risk_manager.evaluate_signal_risk(
                    current_signal,
                    portfolio.current_balance,
                    max_position_size=max_position_size,
                    max_risk_per_trade=max_risk_per_trade
                )
                
                if risk_evaluation['should_execute']:
                    # Execute trade in simulation
                    adjusted_signal = risk_evaluation['adjusted_signal']
                    success = portfolio.execute_trade(adjusted_signal, position_size_pct=adjusted_signal.position_size or max_position_size)
                    
                    if success:
                        # Find the closest tick price for this symbol at the time of signal
                        closest_tick_price = self._find_closest_tick_price(
                            filtered_ticks, 
                            current_signal.symbol, 
                            current_signal.timestamp
                        )
                        
                        trade_log.append({
                            'timestamp': current_signal.timestamp,
                            'symbol': current_signal.symbol,
                            'action': current_signal.action,
                            'price': closest_tick_price or current_signal.price,
                            'quantity': int((portfolio.initial_balance * (adjusted_signal.position_size or max_position_size)) / (closest_tick_price or current_signal.price)),
                            'reason': 'backtest_execution'
                        })
            
            signal_idx += 1
        
        # Process remaining ticks
        while tick_idx < len(filtered_ticks):
            tick = filtered_ticks[tick_idx]
            portfolio.update_position_prices([tick])
            tick_idx += 1
        
        # Check any remaining stop losses
        portfolio.check_stop_losses()
        
        # Calculate final performance metrics
        return self._calculate_backtest_metrics(portfolio, trade_log, start_date, end_date)

    def _find_closest_tick_price(self, ticks: List[TickData], symbol: str, target_time: datetime) -> Optional[float]:
        """
        Find the closest tick price for a symbol at or before the target time
        """
        relevant_ticks = [t for t in ticks if t.symbol == symbol and t.timestamp <= target_time]
        if not relevant_ticks:
            return None
        
        # Return the price of the most recent tick before or at target time
        closest_tick = max(relevant_ticks, key=lambda x: x.timestamp)
        return closest_tick.price

    def _calculate_backtest_metrics(self, portfolio: PortfolioManager, trade_log: List[Dict], 
                                   start_date: datetime, end_date: datetime) -> BacktestResult:
        """
        Calculate comprehensive backtest metrics
        """
        # Calculate portfolio metrics
        final_metrics = portfolio.calculate_portfolio_metrics()
        
        # Analyze trade log
        total_trades = len(trade_log)
        winning_trades = 0
        losing_trades = 0
        total_pnl = 0.0
        winning_pnls = []
        losing_pnls = []
        max_win = 0.0
        max_loss = 0.0
        
        # Calculate trade P&L (this is simplified - in reality you'd need to track each trade's P&L)
        # For this implementation, we'll estimate based on closed positions
        for pos in portfolio.closed_positions:
            pnl = pos.realized_pnl
            total_pnl += pnl
            
            if pnl > 0:
                winning_trades += 1
                winning_pnls.append(pnl)
                if pnl > max_win:
                    max_win = pnl
            else:
                losing_trades += 1
                losing_pnls.append(pnl)
                if pnl < max_loss:
                    max_loss = pnl
        
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        avg_win = sum(winning_pnls) / len(winning_pnls) if winning_pnls else 0
        avg_loss = sum(losing_pnls) / len(losing_pnls) if losing_pnls else 0
        
        # Calculate returns
        total_return = (final_metrics.total_value - portfolio.initial_balance) / portfolio.initial_balance
        days = (end_date - start_date).days
        annualized_return = (total_return + 1) ** (365 / days) - 1 if days > 0 else 0
        
        # Calculate Sharpe ratio (simplified)
        # This would require more detailed return calculations in practice
        if len(portfolio.closed_positions) >= 2:
            returns = [(pos.realized_pnl / pos.invested_amount) for pos in portfolio.closed_positions if pos.invested_amount != 0]
            if returns:
                avg_return = np.mean(returns)
                risk_free_rate = 0.02  # 2% risk-free rate
                excess_return = avg_return - (risk_free_rate / 252)  # Daily risk-free rate
                std_return = np.std(returns) if returns else 0.01  # Avoid division by zero
                sharpe_ratio = (excess_return / std_return) * np.sqrt(252) if std_return != 0 else 0
            else:
                sharpe_ratio = 0.0
        else:
            sharpe_ratio = 0.0
        
        # Calculate Sortino ratio (simplified)
        # This considers only downside deviation
        if len(portfolio.closed_positions) >= 2:
            returns = [(pos.realized_pnl / pos.invested_amount) for pos in portfolio.closed_positions if pos.invested_amount != 0]
            negative_returns = [r for r in returns if r < 0]
            if negative_returns:
                downside_deviation = np.std(negative_returns) if negative_returns else 0.01
                sortino_ratio = (avg_return - (risk_free_rate / 252)) / downside_deviation * np.sqrt(252) if downside_deviation != 0 else 0
            else:
                sortino_ratio = sharpe_ratio  # If no negative returns, similar to Sharpe
        else:
            sortino_ratio = 0.0
        
        # Calculate profit factor
        total_won = sum(winning_pnls) if winning_pnls else 0
        total_lost = abs(sum(losing_pnls)) if losing_pnls else 1  # Avoid division by zero
        profit_factor = total_won / total_lost if total_lost != 0 else float('inf')
        
        # Calculate max drawdown (simplified)
        # In a real implementation, this would track portfolio value over time
        max_drawdown = final_metrics.max_drawdown
        
        return BacktestResult(
            total_return=total_return,
            annualized_return=annualized_return,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            profit_factor=profit_factor,
            max_win=max_win,
            max_loss=max_loss,
            avg_win=avg_win,
            avg_loss=avg_loss,
            final_portfolio_value=final_metrics.total_value,
            initial_portfolio_value=portfolio.initial_balance,
            start_date=start_date,
            end_date=end_date,
            trade_log=trade_log
        )

    def run_walk_forward_analysis(self,
                                 historical_ticks: List[TickData],
                                 signals: List[SignalData],
                                 in_sample_period: int = 252,  # 1 year in days
                                 out_of_sample_period: int = 63,  # 3 months in days
                                 max_position_size: float = 0.05,
                                 max_risk_per_trade: float = 0.02) -> List[BacktestResult]:
        """
        Run walk-forward analysis to validate strategy robustness
        """
        # Determine the date range
        all_dates = [tick.timestamp.date() for tick in historical_ticks]
        unique_dates = sorted(set(all_dates))
        
        if len(unique_dates) < in_sample_period + out_of_sample_period:
            raise ValueError("Not enough data for walk-forward analysis")
        
        results = []
        start_idx = 0
        
        while start_idx + in_sample_period + out_of_sample_period <= len(unique_dates):
            # Define in-sample and out-of-sample periods
            in_sample_end_idx = start_idx + in_sample_period
            out_sample_end_idx = in_sample_end_idx + out_of_sample_period
            
            in_sample_dates = unique_dates[start_idx:in_sample_end_idx]
            out_sample_dates = unique_dates[in_sample_end_idx:out_sample_end_idx]
            
            # Create date ranges
            in_sample_start = datetime.combine(in_sample_dates[0], datetime.min.time())
            in_sample_end = datetime.combine(in_sample_dates[-1], datetime.max.time())
            out_sample_start = datetime.combine(out_sample_dates[0], datetime.min.time())
            out_sample_end = datetime.combine(out_sample_dates[-1], datetime.max.time())
            
            # Optimize parameters on in-sample data (simplified - would be more complex in practice)
            # For now, we'll just run backtest on out-of-sample data
            
            try:
                result = self.run_backtest_with_signals(
                    historical_ticks,
                    signals,
                    out_sample_start,
                    out_sample_end,
                    max_position_size,
                    max_risk_per_trade
                )
                results.append(result)
            except Exception as e:
                self.logger.warning(f"Walk-forward period failed: {e}")
            
            # Move to next period
            start_idx += out_of_sample_period
        
        return results