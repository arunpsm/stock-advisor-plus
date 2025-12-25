from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class PerformanceData:
    """
    Data model for trading performance metrics
    """
    period: str  # "1D", "1W", "1M", "YTD", "ALL"
    timestamp: datetime
    win_rate: Optional[float] = None
    total_pnl: Optional[float] = None
    avg_pnl: Optional[float] = None
    max_drawdown: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    trade_count: Optional[int] = None

    def __post_init__(self):
        """Validate performance data after initialization"""
        valid_periods = ["1D", "1W", "1M", "3M", "6M", "1Y", "YTD", "ALL"]
        if self.period not in valid_periods:
            raise ValueError(f"Period must be one of {valid_periods}, got {self.period}")
        
        if self.win_rate is not None and not 0 <= self.win_rate <= 1:
            raise ValueError(f"Win rate must be between 0 and 1, got {self.win_rate}")
        
        if self.sharpe_ratio is not None and self.sharpe_ratio < 0:
            raise ValueError(f"Sharpe ratio cannot be negative, got {self.sharpe_ratio}")
        
        if self.trade_count is not None and self.trade_count < 0:
            raise ValueError(f"Trade count cannot be negative, got {self.trade_count}")

    def to_dict(self):
        """Convert performance data to dictionary format"""
        return {
            'period': self.period,
            'timestamp': self.timestamp.isoformat(),
            'win_rate': self.win_rate,
            'total_pnl': self.total_pnl,
            'avg_pnl': self.avg_pnl,
            'max_drawdown': self.max_drawdown,
            'sharpe_ratio': self.sharpe_ratio,
            'trade_count': self.trade_count
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Create PerformanceData instance from dictionary"""
        # Convert timestamp string back to datetime if needed
        timestamp = data['timestamp']
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        
        return cls(
            period=data['period'],
            timestamp=timestamp,
            win_rate=data.get('win_rate'),
            total_pnl=data.get('total_pnl'),
            avg_pnl=data.get('avg_pnl'),
            max_drawdown=data.get('max_drawdown'),
            sharpe_ratio=data.get('sharpe_ratio'),
            trade_count=data.get('trade_count')
        )