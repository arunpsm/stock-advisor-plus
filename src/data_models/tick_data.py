from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TickData:
    """
    Data model for tick data received from broker API
    """
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    open_interest: Optional[int] = None
    high: Optional[float] = None
    low: Optional[float] = None
    open: Optional[float] = None
    close: Optional[float] = None

    def __post_init__(self):
        """Validate tick data after initialization"""
        if not self.symbol:
            raise ValueError("Symbol cannot be empty")
        
        if self.price <= 0:
            raise ValueError(f"Price must be positive, got {self.price}")
        
        if self.volume < 0:
            raise ValueError(f"Volume cannot be negative, got {self.volume}")

    def to_dict(self):
        """Convert tick data to dictionary format"""
        return {
            'symbol': self.symbol,
            'timestamp': self.timestamp.isoformat(),
            'price': self.price,
            'volume': self.volume,
            'open_interest': self.open_interest,
            'high': self.high,
            'low': self.low,
            'open': self.open,
            'close': self.close
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Create TickData instance from dictionary"""
        # Convert timestamp string back to datetime if needed
        timestamp = data['timestamp']
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        
        return cls(
            symbol=data['symbol'],
            timestamp=timestamp,
            price=data['price'],
            volume=data['volume'],
            open_interest=data.get('open_interest'),
            high=data.get('high'),
            low=data.get('low'),
            open=data.get('open'),
            close=data.get('close')
        )