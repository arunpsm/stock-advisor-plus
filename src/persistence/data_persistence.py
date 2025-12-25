"""
Data Persistence Layer
Handles storage and retrieval of signals and historical data using SQLite
"""
import sqlite3
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from contextlib import contextmanager
import os

from src.data_models.signal_data import SignalData
from src.data_models.tick_data import TickData
from src.data_models.performance_data import PerformanceData
from src.utils.logging_config import get_logger


class DatabaseConnection:
    """
    Manages SQLite database connections
    """
    
    def __init__(self, db_path: str = "stock_advisor.db"):
        self.db_path = db_path
        self.logger = get_logger(__name__)
        self.init_database()

    def init_database(self):
        """Initialize the database with required tables"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Create signals table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS signals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        symbol TEXT NOT NULL,
                        price REAL NOT NULL,
                        action TEXT NOT NULL,
                        indicators TEXT,
                        confidence REAL,
                        position_size REAL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create ticks table for historical data
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS ticks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symbol TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        price REAL NOT NULL,
                        volume INTEGER NOT NULL,
                        open_interest INTEGER,
                        high REAL,
                        low REAL,
                        open REAL,
                        close REAL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create performance table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS performance (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        period TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        win_rate REAL,
                        total_pnl REAL,
                        avg_pnl REAL,
                        max_drawdown REAL,
                        sharpe_ratio REAL,
                        trade_count INTEGER,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create indexes for better query performance
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_symbol_timestamp ON signals(symbol, timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_timestamp ON signals(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_ticks_symbol_timestamp ON ticks(symbol, timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_ticks_timestamp ON ticks(timestamp)')
                
                conn.commit()
                self.logger.info("Database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Error initializing database: {e}")
            raise

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()


class SignalRepository:
    """
    Repository for signal data operations
    """
    
    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection
        self.logger = get_logger(__name__)

    def save_signal(self, signal: SignalData) -> bool:
        """Save a signal to the database"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute('''
                    INSERT INTO signals
                    (timestamp, symbol, price, action, indicators, confidence, position_size)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    signal.timestamp.isoformat(),
                    signal.symbol,
                    signal.price,
                    signal.action,
                    json.dumps(signal.indicators),
                    signal.confidence,
                    signal.position_size
                ))

                conn.commit()
                self.logger.info(f"Signal DB insert successful: {signal.action} for {signal.symbol} at {signal.price}")
                return True

        except Exception as e:
            self.logger.error(f"Error saving signal to DB: {e}")
            return False

    def get_latest_signals(self, symbol: Optional[str] = None, limit: int = 50) -> List[SignalData]:
        """Get latest signals, optionally filtered by symbol"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                if symbol:
                    cursor.execute('''
                        SELECT * FROM signals 
                        WHERE symbol = ? 
                        ORDER BY timestamp DESC 
                        LIMIT ?
                    ''', (symbol, limit))
                else:
                    cursor.execute('''
                        SELECT * FROM signals 
                        ORDER BY timestamp DESC 
                        LIMIT ?
                    ''', (limit,))
                
                rows = cursor.fetchall()
                signals = []
                
                for row in rows:
                    signal = SignalData(
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        symbol=row['symbol'],
                        price=row['price'],
                        action=row['action'],
                        indicators=json.loads(row['indicators']) if row['indicators'] else {},
                        confidence=row['confidence'],
                        position_size=row['position_size']
                    )
                    signals.append(signal)
                
                return signals
                
        except Exception as e:
            self.logger.error(f"Error getting latest signals: {e}")
            return []

    def get_signals_by_time_range(self, start_time: datetime, end_time: datetime, 
                                  symbol: Optional[str] = None) -> List[SignalData]:
        """Get signals within a specific time range"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                if symbol:
                    cursor.execute('''
                        SELECT * FROM signals 
                        WHERE timestamp BETWEEN ? AND ? AND symbol = ?
                        ORDER BY timestamp DESC
                    ''', (start_time.isoformat(), end_time.isoformat(), symbol))
                else:
                    cursor.execute('''
                        SELECT * FROM signals 
                        WHERE timestamp BETWEEN ? AND ?
                        ORDER BY timestamp DESC
                    ''', (start_time.isoformat(), end_time.isoformat()))
                
                rows = cursor.fetchall()
                signals = []
                
                for row in rows:
                    signal = SignalData(
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        symbol=row['symbol'],
                        price=row['price'],
                        action=row['action'],
                        indicators=json.loads(row['indicators']) if row['indicators'] else {},
                        confidence=row['confidence'],
                        position_size=row['position_size']
                    )
                    signals.append(signal)
                
                return signals
                
        except Exception as e:
            self.logger.error(f"Error getting signals by time range: {e}")
            return []

    def get_signal_statistics(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """Get statistics about generated signals"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                if symbol:
                    cursor.execute('''
                        SELECT 
                            COUNT(*) as total_signals,
                            COUNT(CASE WHEN action = 'BUY' THEN 1 END) as buy_signals,
                            COUNT(CASE WHEN action = 'SELL' THEN 1 END) as sell_signals,
                            AVG(confidence) as avg_confidence
                        FROM signals 
                        WHERE symbol = ?
                    ''', (symbol,))
                else:
                    cursor.execute('''
                        SELECT 
                            COUNT(*) as total_signals,
                            COUNT(CASE WHEN action = 'BUY' THEN 1 END) as buy_signals,
                            COUNT(CASE WHEN action = 'SELL' THEN 1 END) as sell_signals,
                            AVG(confidence) as avg_confidence
                        FROM signals
                    ''')
                
                row = cursor.fetchone()
                return {
                    'total_signals': row['total_signals'],
                    'buy_signals': row['buy_signals'],
                    'sell_signals': row['sell_signals'],
                    'avg_confidence': row['avg_confidence']
                }
                
        except Exception as e:
            self.logger.error(f"Error getting signal statistics: {e}")
            return {}


class TickRepository:
    """
    Repository for tick data operations
    """
    
    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection
        self.logger = get_logger(__name__)

    def save_tick(self, tick: TickData) -> bool:
        """Save a tick to the database"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO ticks 
                    (symbol, timestamp, price, volume, open_interest, high, low, open, close)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    tick.symbol,
                    tick.timestamp.isoformat(),
                    tick.price,
                    tick.volume,
                    tick.open_interest,
                    tick.high,
                    tick.low,
                    tick.open,
                    tick.close
                ))
                
                conn.commit()
                self.logger.debug(f"Tick saved: {tick.symbol} at {tick.price}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error saving tick: {e}")
            return False

    def get_recent_ticks(self, symbol: str, limit: int = 100) -> List[TickData]:
        """Get recent ticks for a symbol"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM ticks 
                    WHERE symbol = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (symbol, limit))
                
                rows = cursor.fetchall()
                ticks = []
                
                for row in rows:
                    tick = TickData(
                        symbol=row['symbol'],
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        price=row['price'],
                        volume=row['volume'],
                        open_interest=row['open_interest'],
                        high=row['high'],
                        low=row['low'],
                        open=row['open'],
                        close=row['close']
                    )
                    ticks.append(tick)
                
                return ticks[::-1]  # Reverse to get chronological order
                
        except Exception as e:
            self.logger.error(f"Error getting recent ticks: {e}")
            return []

    def get_ticks_by_time_range(self, symbol: str, start_time: datetime, 
                                end_time: datetime) -> List[TickData]:
        """Get ticks within a specific time range"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM ticks 
                    WHERE symbol = ? AND timestamp BETWEEN ? AND ?
                    ORDER BY timestamp
                ''', (symbol, start_time.isoformat(), end_time.isoformat()))
                
                rows = cursor.fetchall()
                ticks = []
                
                for row in rows:
                    tick = TickData(
                        symbol=row['symbol'],
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        price=row['price'],
                        volume=row['volume'],
                        open_interest=row['open_interest'],
                        high=row['high'],
                        low=row['low'],
                        open=row['open'],
                        close=row['close']
                    )
                    ticks.append(tick)
                
                return ticks
                
        except Exception as e:
            self.logger.error(f"Error getting ticks by time range: {e}")
            return []


class PerformanceRepository:
    """
    Repository for performance data operations
    """
    
    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection
        self.logger = get_logger(__name__)

    def save_performance(self, performance: PerformanceData) -> bool:
        """Save performance data to the database"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO performance 
                    (period, timestamp, win_rate, total_pnl, avg_pnl, max_drawdown, sharpe_ratio, trade_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    performance.period,
                    performance.timestamp.isoformat(),
                    performance.win_rate,
                    performance.total_pnl,
                    performance.avg_pnl,
                    performance.max_drawdown,
                    performance.sharpe_ratio,
                    performance.trade_count
                ))
                
                conn.commit()
                self.logger.debug(f"Performance data saved for period: {performance.period}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error saving performance data: {e}")
            return False

    def get_latest_performance(self, period: Optional[str] = None) -> Optional[PerformanceData]:
        """Get the latest performance data, optionally filtered by period"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                if period:
                    cursor.execute('''
                        SELECT * FROM performance 
                        WHERE period = ?
                        ORDER BY timestamp DESC 
                        LIMIT 1
                    ''', (period,))
                else:
                    cursor.execute('''
                        SELECT * FROM performance 
                        ORDER BY timestamp DESC 
                        LIMIT 1
                    ''')
                
                row = cursor.fetchone()
                if row:
                    return PerformanceData(
                        period=row['period'],
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        win_rate=row['win_rate'],
                        total_pnl=row['total_pnl'],
                        avg_pnl=row['avg_pnl'],
                        max_drawdown=row['max_drawdown'],
                        sharpe_ratio=row['sharpe_ratio'],
                        trade_count=row['trade_count']
                    )
                
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting latest performance: {e}")
            return None

    def get_performance_history(self, period: str, days: int = 30) -> List[PerformanceData]:
        """Get performance history for a specific period"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM performance 
                    WHERE period = ? AND timestamp >= ?
                    ORDER BY timestamp DESC
                ''', (period, cutoff_date.isoformat()))
                
                rows = cursor.fetchall()
                performance_data = []
                
                for row in rows:
                    perf = PerformanceData(
                        period=row['period'],
                        timestamp=datetime.fromisoformat(row['timestamp']),
                        win_rate=row['win_rate'],
                        total_pnl=row['total_pnl'],
                        avg_pnl=row['avg_pnl'],
                        max_drawdown=row['max_drawdown'],
                        sharpe_ratio=row['sharpe_ratio'],
                        trade_count=row['trade_count']
                    )
                    performance_data.append(perf)
                
                return performance_data
                
        except Exception as e:
            self.logger.error(f"Error getting performance history: {e}")
            return []


class DataPersistenceService:
    """
    Main service for data persistence operations
    """
    
    def __init__(self, db_path: str = "stock_advisor.db"):
        self.db_connection = DatabaseConnection(db_path)
        self.signal_repo = SignalRepository(self.db_connection)
        self.tick_repo = TickRepository(self.db_connection)
        self.performance_repo = PerformanceRepository(self.db_connection)
        self.logger = get_logger(__name__)

    def save_signal(self, signal: SignalData) -> bool:
        """Save a signal to the database"""
        result = self.signal_repo.save_signal(signal)
        if result:
            self.logger.info(f"Signal saved to DB: {signal.action} for {signal.symbol} at {signal.price}")
        else:
            self.logger.error(f"Failed to save signal to DB: {signal.action} for {signal.symbol}")
        return result

    def save_tick(self, tick: TickData) -> bool:
        """Save a tick to the database"""
        # Only save ticks periodically to avoid database bloat
        # In a real system, you might want to save only aggregated data
        return self.tick_repo.save_tick(tick)

    def save_performance(self, performance: PerformanceData) -> bool:
        """Save performance data to the database"""
        return self.performance_repo.save_performance(performance)

    def get_latest_signals(self, symbol: Optional[str] = None, limit: int = 50) -> List[SignalData]:
        """Get latest signals"""
        return self.signal_repo.get_latest_signals(symbol, limit)

    def get_signals_by_time_range(self, start_time: datetime, end_time: datetime, 
                                  symbol: Optional[str] = None) -> List[SignalData]:
        """Get signals within a time range"""
        return self.signal_repo.get_signals_by_time_range(start_time, end_time, symbol)

    def get_recent_ticks(self, symbol: str, limit: int = 100) -> List[TickData]:
        """Get recent ticks for a symbol"""
        return self.tick_repo.get_recent_ticks(symbol, limit)

    def get_performance_history(self, period: str, days: int = 30) -> List[PerformanceData]:
        """Get performance history"""
        return self.performance_repo.get_performance_history(period, days)

    def get_latest_performance(self, period: Optional[str] = None) -> Optional[PerformanceData]:
        """Get the latest performance data"""
        return self.performance_repo.get_latest_performance(period)

    def get_signal_statistics(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """Get signal statistics"""
        return self.signal_repo.get_signal_statistics(symbol)