"""
Portfolio Management System
Manages portfolio allocation, tracking, and performance metrics
"""
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from dataclasses import dataclass
import logging

from src.data_models.signal_data import SignalData
from src.data_models.tick_data import TickData
from src.risk_management.risk_calculator import RiskMetrics, RiskCalculator
from src.data_ingestion.angel_one_rest_client import AngelOneRestClient
from src.utils.config import Config
from src.utils.logging_config import get_logger


@dataclass
class PortfolioPosition:
    """
    Represents a single position in the portfolio
    """
    symbol: str
    quantity: int
    entry_price: float
    current_price: float
    entry_time: datetime
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    action: str = "BUY"  # BUY or SELL
    invested_amount: float = 0.0
    current_value: float = 0.0
    unrealized_pnl: float = 0.0
    unrealized_pnl_pct: float = 0.0
    realized_pnl: float = 0.0
    realized_pnl_pct: float = 0.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None


@dataclass
class PortfolioMetrics:
    """
    Portfolio-level metrics and performance indicators
    """
    total_value: float
    cash_balance: float
    invested_amount: float
    total_unrealized_pnl: float
    total_realized_pnl: float
    portfolio_return_pct: float
    sharpe_ratio: float
    max_drawdown: float
    volatility: float
    positions_count: int
    winning_positions: int
    losing_positions: int
    win_rate: float
    avg_win: float
    avg_loss: float
    calculated_at: datetime = None

    def __post_init__(self):
        if self.calculated_at is None:
            self.calculated_at = datetime.now()


class PortfolioManager:
    """
    Manages the trading portfolio, positions, and performance tracking
    """

    def __init__(self, initial_balance: float = 100000.0, trading_service: Any = None):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.positions: Dict[str, PortfolioPosition] = {}
        self.closed_positions: List[PortfolioPosition] = []
        self.trade_history: List[SignalData] = []
        self.logger = get_logger(__name__)
        self.risk_calculator = RiskCalculator()
        self.trading_service = trading_service  # Could be AngelOneTradingService, etc.
        
    def add_cash(self, amount: float):
        """Add cash to the portfolio"""
        self.current_balance += amount
        self.logger.info(f"Added ${amount:.2f} to portfolio. New balance: ${self.current_balance:.2f}")

    def withdraw_cash(self, amount: float) -> bool:
        """Withdraw cash from the portfolio"""
        if amount > self.current_balance:
            self.logger.warning(f"Insufficient funds: requested ${amount:.2f}, available ${self.current_balance:.2f}")
            return False
        
        self.current_balance -= amount
        self.logger.info(f"Withdrew ${amount:.2f} from portfolio. New balance: ${self.current_balance:.2f}")
        return True

    def execute_trade(self, signal: SignalData, position_size_pct: float = 0.05) -> bool:
        """
        Execute a trade based on a signal
        """
        try:
            # If we have a trading service, try to execute the actual trade
            if self.trading_service:
                return self._execute_real_trade(signal, position_size_pct)
            else:
                # Execute in simulation mode
                return self._execute_simulated_trade(signal, position_size_pct)

        except Exception as e:
            self.logger.error(f"Error executing trade for {signal.symbol}: {e}")
            return False

    def _execute_real_trade(self, signal: SignalData, position_size_pct: float = 0.05) -> bool:
        """
        Execute a real trade using the trading service
        """
        try:
            # Calculate position size based on signal and position sizing
            position_value = self.current_balance * position_size_pct
            quantity = int(position_value / signal.price)

            if quantity <= 0:
                self.logger.warning(f"Insufficient funds to buy {signal.symbol} at ${signal.price:.2f}")
                return False

            # Determine symbol token (in a real system, this would come from a mapping service)
            # For now, we'll use a simple mapping or the symbol itself
            symbol_token = self._get_symbol_token(signal.symbol)

            # Place the order using the trading service
            order_result = self.trading_service.place_order(
                symbol=signal.symbol,
                symbol_token=symbol_token,
                transaction_type=signal.action,
                quantity=quantity,
                price=signal.price,
                order_type="MARKET",  # Could be LIMIT if specified in signal
                product_type="DELIVERY"  # Could be configurable
            )

            if order_result.get('status'):
                order_id = order_result.get('data', {}).get('orderid')
                self.logger.info(f"Order placed successfully: {order_id}")

                # Update portfolio simulation (since we're placing real orders but still tracking internally)
                # This is a simplified approach - in a real system, you'd sync with actual positions
                return self._update_portfolio_for_real_trade(signal, quantity, order_id)
            else:
                self.logger.error(f"Failed to place order: {order_result}")
                return False

        except Exception as e:
            self.logger.error(f"Error executing real trade for {signal.symbol}: {e}")
            return False

    def _execute_simulated_trade(self, signal: SignalData, position_size_pct: float = 0.05) -> bool:
        """
        Execute a simulated trade for backtesting or demo purposes
        """
        try:
            # Calculate position size based on signal and position sizing
            position_value = self.current_balance * position_size_pct
            quantity = int(position_value / signal.price)

            if quantity <= 0:
                self.logger.warning(f"Insufficient funds to buy {signal.symbol} at ${signal.price:.2f}")
                return False

            # Check if we already have a position in this symbol
            if signal.symbol in self.positions:
                existing_pos = self.positions[signal.symbol]
                if existing_pos.action == signal.action:
                    # Adding to existing position
                    total_quantity = existing_pos.quantity + quantity
                    total_invested = (existing_pos.quantity * existing_pos.entry_price) + (quantity * signal.price)
                    avg_price = total_invested / total_quantity

                    existing_pos.quantity = total_quantity
                    existing_pos.entry_price = avg_price
                    existing_pos.invested_amount = total_invested
                    existing_pos.current_value = total_quantity * signal.price
                else:
                    # Closing existing position
                    existing_pos.exit_price = signal.price
                    existing_pos.exit_time = datetime.now()

                    # Calculate realized P&L
                    entry_value = existing_pos.quantity * existing_pos.entry_price
                    exit_value = existing_pos.quantity * signal.price
                    existing_pos.realized_pnl = exit_value - entry_value
                    existing_pos.realized_pnl_pct = (exit_value - entry_value) / entry_value if entry_value != 0 else 0

                    # Move to closed positions
                    self.closed_positions.append(existing_pos)
                    del self.positions[signal.symbol]

                    # Update balance
                    self.current_balance += exit_value
            else:
                # New position
                if signal.action == "BUY":
                    # Deduct from cash balance
                    cost = quantity * signal.price
                    if cost > self.current_balance:
                        self.logger.warning(f"Insufficient funds for {signal.symbol}")
                        return False

                    self.current_balance -= cost

                    position = PortfolioPosition(
                        symbol=signal.symbol,
                        quantity=quantity,
                        entry_price=signal.price,
                        current_price=signal.price,
                        entry_time=datetime.now(),
                        action=signal.action,
                        invested_amount=cost,
                        current_value=cost
                    )

                    # Add risk management parameters if available in signal
                    if 'stop_loss' in signal.indicators:
                        position.stop_loss = signal.indicators['stop_loss']
                    if 'take_profit' in signal.indicators:
                        position.take_profit = signal.indicators['take_profit']

                    self.positions[signal.symbol] = position
                elif signal.action == "SELL":
                    # For SELL signals without existing position, we might be shorting
                    # For simplicity, we'll ignore short positions in this implementation
                    self.logger.info(f"SELL signal for {signal.symbol} but no position exists")
                    return False

            # Add to trade history
            self.trade_history.append(signal)
            self.logger.info(f"Executed {signal.action} for {signal.symbol} - {quantity} shares at ${signal.price:.2f}")
            return True

        except Exception as e:
            self.logger.error(f"Error executing simulated trade for {signal.symbol}: {e}")
            return False

    def _update_portfolio_for_real_trade(self, signal: SignalData, quantity: int, order_id: str) -> bool:
        """
        Update portfolio tracking after a real trade is placed
        This is a simplified approach - in a real system you'd sync with actual positions
        """
        # For now, we'll just simulate the trade in our portfolio tracking
        # In a real system, you'd sync with the actual broker positions
        simulated_signal = SignalData(
            timestamp=signal.timestamp,
            symbol=signal.symbol,
            price=signal.price,
            action=signal.action,
            indicators=signal.indicators,
            confidence=signal.confidence,
            position_size=signal.position_size,
            signal_id=order_id  # Use order ID as signal ID for tracking
        )

        # Execute the simulated version to update our internal portfolio
        return self._execute_simulated_trade(simulated_signal, 0.05)  # Use default position size

    def _get_symbol_token(self, symbol: str) -> str:
        """
        Get the symbol token for a given symbol
        In a real implementation, this would come from a mapping service
        """
        # Default mapping - in a real system, this would be retrieved from API or maintained in a database
        symbol_token_map = {
            "RELIANCE-EQ": "22",
            "TCS-EQ": "11536",
            "HDFCBANK-EQ": "1333",
            "INFY-EQ": "1507",
            "ICICIBANK-EQ": "1594",
            "SBIN-EQ": "3464",
            "AXISBANK-EQ": "1215",
            "LT-EQ": "2967",
            "WIPRO-EQ": "11915",
            "HINDUNILVR-EQ": "1373"
        }

        return symbol_token_map.get(symbol, symbol)  # Fallback to symbol if not found

    def update_position_prices(self, ticks: List[TickData]):
        """
        Update current prices for all positions based on latest ticks
        """
        for tick in ticks:
            if tick.symbol in self.positions:
                position = self.positions[tick.symbol]
                position.current_price = tick.price
                position.current_value = position.quantity * tick.price
                position.unrealized_pnl = position.current_value - position.invested_amount
                position.unrealized_pnl_pct = (position.current_value - position.invested_amount) / position.invested_amount if position.invested_amount != 0 else 0

    def check_stop_losses(self) -> List[str]:
        """
        Check if any positions have hit their stop loss and close them
        """
        positions_to_close = []
        
        for symbol, position in self.positions.items():
            if position.stop_loss:
                if position.action == "BUY" and position.current_price <= position.stop_loss:
                    positions_to_close.append(symbol)
                elif position.action == "SELL" and position.current_price >= position.stop_loss:
                    positions_to_close.append(symbol)
        
        # Close positions that hit stop loss
        for symbol in positions_to_close:
            self._close_position_for_stop_loss(symbol)
        
        return positions_to_close

    def _close_position_for_stop_loss(self, symbol: str):
        """
        Close a position due to stop loss hit
        """
        position = self.positions[symbol]
        position.exit_price = position.current_price
        position.exit_time = datetime.now()
        
        # Calculate realized P&L
        entry_value = position.quantity * position.entry_price
        exit_value = position.quantity * position.exit_price
        position.realized_pnl = exit_value - entry_value
        position.realized_pnl_pct = (exit_value - entry_value) / entry_value if entry_value != 0 else 0
        
        # Move to closed positions
        self.closed_positions.append(position)
        del self.positions[symbol]
        
        # Update balance
        self.current_balance += exit_value
        
        self.logger.info(f"Stop loss triggered for {symbol}. Closed position at ${position.exit_price:.2f}")

    def get_position(self, symbol: str) -> Optional[PortfolioPosition]:
        """Get a specific position by symbol"""
        return self.positions.get(symbol)

    def get_all_positions(self) -> Dict[str, PortfolioPosition]:
        """Get all open positions"""
        return self.positions.copy()

    def get_closed_positions(self, limit: int = 50) -> List[PortfolioPosition]:
        """Get recently closed positions"""
        return self.closed_positions[-limit:]

    def calculate_portfolio_metrics(self) -> PortfolioMetrics:
        """
        Calculate comprehensive portfolio metrics
        """
        # Calculate total value
        total_invested = sum(pos.invested_amount for pos in self.positions.values())
        total_current_value = sum(pos.current_value for pos in self.positions.values())
        total_unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
        
        total_value = self.current_balance + total_current_value
        total_realized_pnl = sum(pos.realized_pnl for pos in self.closed_positions)
        
        portfolio_return_pct = (total_value - self.initial_balance) / self.initial_balance if self.initial_balance != 0 else 0
        
        # Calculate win rate and other stats from closed positions
        winning_positions = [pos for pos in self.closed_positions if pos.realized_pnl > 0]
        losing_positions = [pos for pos in self.closed_positions if pos.realized_pnl < 0]
        
        win_rate = len(winning_positions) / len(self.closed_positions) if self.closed_positions else 0
        avg_win = np.mean([pos.realized_pnl for pos in winning_positions]) if winning_positions else 0
        avg_loss = np.mean([pos.realized_pnl for pos in losing_positions]) if losing_positions else 0
        
        # Calculate portfolio volatility (simplified)
        if len(self.closed_positions) >= 2:
            returns = [(pos.realized_pnl / pos.invested_amount) for pos in self.closed_positions if pos.invested_amount != 0]
            volatility = np.std(returns) * np.sqrt(252) if returns else 0.0
        else:
            volatility = 0.0
        
        # Calculate Sharpe ratio (simplified)
        if len(self.closed_positions) >= 2:
            returns = [(pos.realized_pnl / pos.invested_amount) for pos in self.closed_positions if pos.invested_amount != 0]
            avg_return = np.mean(returns) if returns else 0.0
            std_return = np.std(returns) if returns else 0.0
            sharpe_ratio = (avg_return - 0.02/252) / std_return * np.sqrt(252) if std_return != 0 else 0.0
        else:
            sharpe_ratio = 0.0
        
        # Calculate max drawdown (simplified)
        if len(self.closed_positions) >= 2:
            cumulative_pnl = [0]
            for pos in self.closed_positions:
                cumulative_pnl.append(cumulative_pnl[-1] + pos.realized_pnl)
            
            peak = 0
            max_dd = 0
            for pnl in cumulative_pnl:
                if pnl > peak:
                    peak = pnl
                dd = (peak - pnl) / peak if peak != 0 else 0
                max_dd = max(max_dd, dd)
        else:
            max_dd = 0.0
        
        return PortfolioMetrics(
            total_value=total_value,
            cash_balance=self.current_balance,
            invested_amount=total_invested,
            total_unrealized_pnl=total_unrealized_pnl,
            total_realized_pnl=total_realized_pnl,
            portfolio_return_pct=portfolio_return_pct,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_dd,
            volatility=volatility,
            positions_count=len(self.positions),
            winning_positions=len(winning_positions),
            losing_positions=len(losing_positions),
            win_rate=win_rate,
            avg_win=avg_win,
            avg_loss=avg_loss
        )

    def get_position_exposure(self) -> Dict[str, float]:
        """
        Calculate percentage exposure per symbol
        """
        total_value = self.current_balance + sum(pos.current_value for pos in self.positions.values())
        exposure = {}
        
        for symbol, position in self.positions.items():
            exposure[symbol] = (position.current_value / total_value) if total_value != 0 else 0
        
        return exposure

    def get_sector_exposure(self) -> Dict[str, float]:
        """
        Calculate exposure by sector (simplified based on symbol patterns)
        In a real system, this would use sector classifications
        """
        # This is a simplified implementation
        # In a real system, you would have sector mappings
        sector_exposure = {}
        
        for symbol, position in self.positions.items():
            # Simplified sector classification based on symbol name
            if any(sector in symbol.upper() for sector in ['BANK', 'HDFC', 'ICICI', 'SBIN']):
                sector = 'Banking'
            elif any(sector in symbol.upper() for sector in ['INFY', 'TCS', 'TECH', 'WIPRO']):
                sector = 'Technology'
            elif any(sector in symbol.upper() for sector in ['RELIANCE', 'OIL', 'GAS', 'ONGC']):
                sector = 'Energy'
            else:
                sector = 'Others'
            
            if sector not in sector_exposure:
                sector_exposure[sector] = 0
            sector_exposure[sector] += position.current_value
        
        # Convert to percentages
        total_value = self.current_balance + sum(pos.current_value for pos in self.positions.values())
        for sector in sector_exposure:
            sector_exposure[sector] = sector_exposure[sector] / total_value if total_value != 0 else 0
        
        return sector_exposure

    def rebalance_portfolio(self, target_allocations: Dict[str, float], tolerance: float = 0.05):
        """
        Rebalance portfolio based on target allocations
        """
        # Calculate current allocations
        current_allocations = self.get_position_exposure()
        
        # Identify positions that need rebalancing
        for symbol, target_pct in target_allocations.items():
            current_pct = current_allocations.get(symbol, 0)
            
            # If the allocation deviates by more than tolerance, consider rebalancing
            if abs(current_pct - target_pct) > tolerance:
                position = self.positions.get(symbol)
                if position:
                    # Calculate how much to buy/sell to reach target allocation
                    target_value = self.calculate_portfolio_metrics().total_value * target_pct
                    current_value = position.current_value
                    value_diff = target_value - current_value
                    
                    if abs(value_diff) > position.current_price:  # At least one share
                        # Execute rebalancing trade
                        # This is a simplified implementation - in practice you'd need to consider
                        # transaction costs, taxes, etc.
                        pass