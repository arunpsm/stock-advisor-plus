"""
Unit Tests for Data Models
"""
import unittest
from datetime import datetime
from src.data_models.tick_data import TickData
from src.data_models.signal_data import SignalData
from src.data_models.performance_data import PerformanceData


class TestDataModels(unittest.TestCase):
    """Unit tests for data models"""
    
    def test_tick_data_creation(self):
        """Test TickData creation and validation"""
        # Valid tick data
        tick = TickData(
            symbol="RELIANCE-EQ",
            timestamp=datetime.now(),
            price=2500.0,
            volume=1000
        )
        
        self.assertEqual(tick.symbol, "RELIANCE-EQ")
        self.assertEqual(tick.price, 2500.0)
        self.assertEqual(tick.volume, 1000)
        
        # Test validation - negative price should raise error
        with self.assertRaises(ValueError):
            TickData(
                symbol="TEST-EQ",
                timestamp=datetime.now(),
                price=-100.0,  # Negative price
                volume=1000
            )
        
        # Test validation - negative volume should raise error
        with self.assertRaises(ValueError):
            TickData(
                symbol="TEST-EQ",
                timestamp=datetime.now(),
                price=100.0,
                volume=-1000  # Negative volume
            )
    
    def test_signal_data_creation(self):
        """Test SignalData creation and validation"""
        # Valid signal data
        signal = SignalData(
            timestamp=datetime.now(),
            symbol="RELIANCE-EQ",
            price=2500.0,
            action="BUY",
            indicators={"rsi": 30.0, "vwap": 2490.0},
            confidence=0.7,
            position_size=0.05
        )
        
        self.assertEqual(signal.action, "BUY")
        self.assertEqual(signal.confidence, 0.7)
        self.assertEqual(signal.position_size, 0.05)
        self.assertEqual(signal.indicators["rsi"], 30.0)
        
        # Test validation - invalid action should raise error
        with self.assertRaises(ValueError):
            SignalData(
                timestamp=datetime.now(),
                symbol="TEST-EQ",
                price=100.0,
                action="INVALID",  # Invalid action
                indicators={},
                confidence=0.7
            )
        
        # Test validation - confidence out of range should raise error
        with self.assertRaises(ValueError):
            SignalData(
                timestamp=datetime.now(),
                symbol="TEST-EQ",
                price=100.0,
                action="BUY",
                indicators={},
                confidence=1.5  # Out of range
            )
        
        # Test validation - negative position size should raise error
        with self.assertRaises(ValueError):
            SignalData(
                timestamp=datetime.now(),
                symbol="TEST-EQ",
                price=100.0,
                action="BUY",
                indicators={},
                confidence=0.7,
                position_size=-0.05  # Negative
            )
    
    def test_performance_data_creation(self):
        """Test PerformanceData creation and validation"""
        # Valid performance data
        perf = PerformanceData(
            period="1D",
            timestamp=datetime.now(),
            win_rate=0.65,
            total_pnl=15000.0,
            avg_pnl=500.0,
            max_drawdown=0.05,
            sharpe_ratio=1.5,
            trade_count=30
        )
        
        self.assertEqual(perf.period, "1D")
        self.assertEqual(perf.win_rate, 0.65)
        self.assertEqual(perf.total_pnl, 15000.0)
        
        # Test validation - invalid period should raise error
        with self.assertRaises(ValueError):
            PerformanceData(
                period="INVALID",  # Invalid period
                timestamp=datetime.now(),
                win_rate=0.65
            )
        
        # Test validation - win_rate out of range should raise error
        with self.assertRaises(ValueError):
            PerformanceData(
                period="1D",
                timestamp=datetime.now(),
                win_rate=1.5  # Out of range
            )
    
    def test_tick_data_dict_conversion(self):
        """Test TickData to/from dictionary conversion"""
        original_tick = TickData(
            symbol="RELIANCE-EQ",
            timestamp=datetime(2023, 6, 15, 10, 30, 0),
            price=2500.0,
            volume=1000,
            open_interest=50000
        )
        
        # Convert to dict
        tick_dict = original_tick.to_dict()
        
        # Convert back from dict
        reconstructed_tick = TickData.from_dict(tick_dict)
        
        # Verify values are preserved
        self.assertEqual(original_tick.symbol, reconstructed_tick.symbol)
        self.assertEqual(original_tick.price, reconstructed_tick.price)
        self.assertEqual(original_tick.volume, reconstructed_tick.volume)
        self.assertEqual(original_tick.open_interest, reconstructed_tick.open_interest)
    
    def test_signal_data_dict_conversion(self):
        """Test SignalData to/from dictionary conversion"""
        original_signal = SignalData(
            timestamp=datetime(2023, 6, 15, 10, 30, 0),
            symbol="RELIANCE-EQ",
            price=2500.0,
            action="BUY",
            indicators={"rsi": 30.0, "vwap": 2490.0},
            confidence=0.7,
            position_size=0.05
        )
        
        # Convert to dict
        signal_dict = original_signal.to_dict()
        
        # Convert back from dict
        reconstructed_signal = SignalData.from_dict(signal_dict)
        
        # Verify values are preserved
        self.assertEqual(original_signal.action, reconstructed_signal.action)
        self.assertEqual(original_signal.confidence, reconstructed_signal.confidence)
        self.assertEqual(original_signal.indicators, reconstructed_signal.indicators)


if __name__ == '__main__':
    unittest.main()