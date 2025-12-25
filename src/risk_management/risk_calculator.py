"""
Risk Management Calculator
Implements various risk management calculations and strategies
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging

from src.data_models.tick_data import TickData
from src.data_models.signal_data import SignalData
from src.utils.logging_config import get_logger


@dataclass
class RiskMetrics:
    """
    Data class to hold risk metrics for a position or portfolio
    """
    symbol: str
    volatility: float
    value_at_risk: float
    max_drawdown: float
    sharpe_ratio: float
    beta: Optional[float] = None
    alpha: Optional[float] = None
    stop_loss_price: Optional[float] = None
    take_profit_price: Optional[float] = None
    position_size: Optional[float] = None
    confidence_level: float = 0.95
    calculated_at: datetime = None

    def __post_init__(self):
        if self.calculated_at is None:
            self.calculated_at = datetime.now()


class RiskCalculator:
    """
    Calculates various risk metrics for trading positions and portfolios
    """
    
    def __init__(self):
        self.logger = get_logger(__name__)

    def calculate_volatility(self, prices: List[float], period: int = 20) -> float:
        """
        Calculate historical volatility based on price returns
        """
        if len(prices) < 2:
            return 0.0
        
        # Calculate log returns
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] > 0:  # Avoid division by zero
                log_return = np.log(prices[i] / prices[i-1])
                returns.append(log_return)
        
        if len(returns) < 2:
            return 0.0
        
        # Calculate volatility (annualized)
        volatility = np.std(returns) * np.sqrt(252)  # Annualized volatility (252 trading days)
        return float(volatility)

    def calculate_value_at_risk(self, prices: List[float], confidence_level: float = 0.95, period: int = 1) -> float:
        """
        Calculate Value at Risk using historical method
        """
        if len(prices) < 2:
            return 0.0
        
        # Calculate returns
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] > 0:
                returns.append((prices[i] - prices[i-1]) / prices[i-1])
        
        if not returns:
            return 0.0
        
        # Calculate VaR at specified confidence level
        var_percentile = (1 - confidence_level) * 100
        var = np.percentile(returns, var_percentile)
        
        # Convert to absolute value based on current price
        current_price = prices[-1]
        var_absolute = abs(var) * current_price
        
        return float(var_absolute)

    def calculate_max_drawdown(self, prices: List[float]) -> float:
        """
        Calculate maximum drawdown from peak to trough
        """
        if len(prices) < 2:
            return 0.0
        
        peak = prices[0]
        max_dd = 0.0
        
        for price in prices:
            if price > peak:
                peak = price
            
            drawdown = (peak - price) / peak if peak != 0 else 0.0
            max_dd = max(max_dd, drawdown)
        
        return float(max_dd)

    def calculate_sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe ratio for a series of returns
        """
        if len(returns) < 2:
            return 0.0
        
        returns_mean = np.mean(returns)
        returns_std = np.std(returns)
        
        if returns_std == 0:
            return 0.0
        
        # Annualize Sharpe ratio
        sharpe = (returns_mean - risk_free_rate/252) / returns_std  # Adjust risk_free_rate for daily
        return float(sharpe * np.sqrt(252))  # Annualize

    def calculate_beta(self, stock_returns: List[float], market_returns: List[float]) -> Optional[float]:
        """
        Calculate beta coefficient relative to market
        """
        if len(stock_returns) < 2 or len(market_returns) < 2 or len(stock_returns) != len(market_returns):
            return None
        
        try:
            # Calculate covariance and variance
            covariance = np.cov(stock_returns, market_returns)[0][1]
            market_variance = np.var(market_returns)
            
            if market_variance == 0:
                return None
            
            beta = covariance / market_variance
            return float(beta)
        except:
            return None

    def calculate_stop_loss(self, entry_price: float, risk_percentage: float, is_long: bool = True) -> float:
        """
        Calculate stop loss price based on risk percentage
        """
        if is_long:
            stop_loss = entry_price * (1 - risk_percentage)
        else:
            stop_loss = entry_price * (1 + risk_percentage)
        
        return float(stop_loss)

    def calculate_take_profit(self, entry_price: float, reward_risk_ratio: float, stop_loss_price: float, is_long: bool = True) -> float:
        """
        Calculate take profit price based on reward-to-risk ratio
        """
        risk_amount = abs(entry_price - stop_loss_price)
        reward_amount = risk_amount * reward_risk_ratio
        
        if is_long:
            take_profit = entry_price + reward_amount
        else:
            take_profit = entry_price - reward_amount
        
        return float(take_profit)

    def calculate_position_size(self, account_size: float, risk_percentage: float, entry_price: float, stop_loss_price: float) -> float:
        """
        Calculate position size based on risk management principles
        """
        if stop_loss_price == entry_price:
            return 0.0  # Avoid division by zero if stop loss equals entry
        
        risk_per_share = abs(entry_price - stop_loss_price)
        max_risk_amount = account_size * risk_percentage
        position_size = max_risk_amount / risk_per_share
        
        return float(position_size)

    def calculate_position_size_percentage(self, account_size: float, risk_percentage: float, entry_price: float, stop_loss_price: float) -> float:
        """
        Calculate position size as a percentage of account
        """
        if stop_loss_price == entry_price:
            return 0.0
        
        risk_per_share = abs(entry_price - stop_loss_price)
        max_risk_amount = account_size * risk_percentage
        position_size = max_risk_amount / risk_per_share
        
        position_value = position_size * entry_price
        position_percentage = position_value / account_size
        
        return min(float(position_percentage), 1.0)  # Cap at 100%

    def get_risk_metrics(self, symbol: str, prices: List[float], current_price: float, 
                        account_size: float = 100000, risk_percentage: float = 0.02) -> RiskMetrics:
        """
        Calculate comprehensive risk metrics for a symbol
        """
        # Calculate individual metrics
        volatility = self.calculate_volatility(prices)
        var = self.calculate_value_at_risk(prices)
        max_drawdown = self.calculate_max_drawdown(prices)
        
        # Calculate returns for Sharpe ratio
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] > 0:
                returns.append((prices[i] - prices[i-1]) / prices[i-1])
        
        sharpe_ratio = self.calculate_sharpe_ratio(returns) if returns else 0.0
        
        # Calculate stop loss based on risk percentage (2% as example)
        stop_loss_price = self.calculate_stop_loss(current_price, risk_percentage)
        take_profit_price = self.calculate_take_profit(current_price, 2.0, stop_loss_price)  # 2:1 reward:loss
        
        # Calculate position size
        position_size_pct = self.calculate_position_size_percentage(
            account_size, risk_percentage, current_price, stop_loss_price
        )
        
        return RiskMetrics(
            symbol=symbol,
            volatility=volatility,
            value_at_risk=var,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            stop_loss_price=stop_loss_price,
            take_profit_price=take_profit_price,
            position_size=position_size_pct
        )


class PositionRiskManager:
    """
    Manages risk for individual positions
    """
    
    def __init__(self, account_size: float = 100000):
        self.account_size = account_size
        self.risk_calculator = RiskCalculator()
        self.logger = get_logger(__name__)
        self.positions = {}  # symbol -> position data

    def evaluate_signal_risk(self, signal: SignalData, account_balance: float, 
                           max_position_size: float = 0.05, 
                           max_risk_per_trade: float = 0.02) -> Dict:
        """
        Evaluate the risk of executing a trading signal
        """
        # Calculate risk metrics for the symbol
        risk_metrics = self.risk_calculator.get_risk_metrics(
            signal.symbol, 
            [signal.price],  # In a real system, this would be historical prices
            signal.price,
            account_balance,
            max_risk_per_trade
        )
        
        # Determine if the signal should be executed based on risk criteria
        should_execute = True
        risk_reasons = []
        
        # Check position size limits
        if risk_metrics.position_size and risk_metrics.position_size > max_position_size:
            should_execute = False
            risk_reasons.append(f"Position size ({risk_metrics.position_size:.2%}) exceeds limit ({max_position_size:.2%})")
        
        # Check volatility threshold
        if risk_metrics.volatility > 0.5:  # 50% annualized volatility threshold
            should_execute = False
            risk_reasons.append(f"High volatility ({risk_metrics.volatility:.2%})")
        
        # Check Value at Risk
        if risk_metrics.value_at_risk > account_balance * 0.01:  # 1% of account
            should_execute = False
            risk_reasons.append(f"High VaR ({risk_metrics.value_at_risk:.2f})")
        
        return {
            'should_execute': should_execute,
            'risk_metrics': risk_metrics,
            'risk_reasons': risk_reasons,
            'adjusted_signal': self._adjust_signal(signal, risk_metrics) if should_execute else None
        }

    def _adjust_signal(self, signal: SignalData, risk_metrics: RiskMetrics) -> SignalData:
        """
        Adjust signal based on risk metrics (e.g., position size, stop loss)
        """
        # Create a copy of the signal with risk-adjusted parameters
        adjusted_signal = SignalData(
            timestamp=signal.timestamp,
            symbol=signal.symbol,
            price=signal.price,
            action=signal.action,
            indicators=signal.indicators.copy(),
            confidence=signal.confidence,
            position_size=risk_metrics.position_size,
            signal_id=signal.signal_id
        )
        
        # Add risk-related indicators
        adjusted_signal.indicators['stop_loss'] = risk_metrics.stop_loss_price
        adjusted_signal.indicators['take_profit'] = risk_metrics.take_profit_price
        adjusted_signal.indicators['risk_metrics'] = {
            'volatility': risk_metrics.volatility,
            'var': risk_metrics.value_at_risk,
            'max_drawdown': risk_metrics.max_drawdown
        }
        
        return adjusted_signal

    def update_position(self, symbol: str, entry_price: float, quantity: int, action: str):
        """
        Update position tracking
        """
        self.positions[symbol] = {
            'entry_price': entry_price,
            'quantity': quantity,
            'action': action,
            'entry_time': datetime.now(),
            'current_value': entry_price * quantity
        }

    def get_position_pnl(self, symbol: str, current_price: float) -> Dict:
        """
        Calculate P&L for a specific position
        """
        if symbol not in self.positions:
            return {'pnl': 0, 'pnl_pct': 0}
        
        position = self.positions[symbol]
        entry_value = position['entry_price'] * position['quantity']
        current_value = current_price * position['quantity']
        pnl = current_value - entry_value
        pnl_pct = (current_value - entry_value) / entry_value if entry_value != 0 else 0
        
        return {
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'current_value': current_value,
            'entry_value': entry_value
        }