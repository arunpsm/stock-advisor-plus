"""
Technical Analysis Module
Calculates technical indicators and applies trading logic
"""
import pandas as pd
import pandas_ta as ta
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from src.data_models.tick_data import TickData
from src.data_models.signal_data import SignalData
from src.utils.logging_config import get_logger


class TechnicalAnalyzer:
    """
    Performs technical analysis on market data to calculate indicators
    """
    
    def __init__(self):
        self.logger = get_logger(__name__)

    def calculate_rsi(self, prices: List[float], length: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index"""
        try:
            if len(prices) < length + 1:
                return None
            
            series = pd.Series(prices)
            rsi = ta.rsi(series, length=length)
            return float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else None
        except Exception as e:
            self.logger.error(f"Error calculating RSI: {e}")
            return None

    def calculate_bollinger_bands(self, prices: List[float], length: int = 20, std: int = 2) -> Optional[Dict[str, float]]:
        """Calculate Bollinger Bands (upper, middle, lower)"""
        try:
            if len(prices) < length:
                return None

            series = pd.Series(prices)
            bb = ta.bbands(series, length=length, std=std)

            if bb is not None and not bb.empty and hasattr(bb, 'columns'):
                # Get the actual column names from the result
                columns = list(bb.columns)

                # Look for the expected Bollinger Bands columns (they may have different naming)
                upper_col = next((col for col in columns if 'BBU' in col), None)
                middle_col = next((col for col in columns if 'BBM' in col), None)
                lower_col = next((col for col in columns if 'BBL' in col), None)

                if upper_col and middle_col and lower_col:
                    return {
                        'upper': float(bb[upper_col].iloc[-1]),
                        'middle': float(bb[middle_col].iloc[-1]),
                        'lower': float(bb[lower_col].iloc[-1])
                    }
        except Exception as e:
            self.logger.error(f"Error calculating Bollinger Bands: {e}")
            return None

        return None

    def calculate_vwap(self, ticks: List[TickData]) -> Optional[float]:
        """Calculate Volume Weighted Average Price"""
        try:
            if not ticks:
                return None
            
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'timestamp': tick.timestamp,
                'price': tick.price,
                'volume': tick.volume
            } for tick in ticks])
            
            # Calculate VWAP: (Cumulative Price * Volume) / Cumulative Volume
            df['pv'] = df['price'] * df['volume']
            df['cum_pv'] = df['pv'].cumsum()
            df['cum_vol'] = df['volume'].cumsum()
            
            vwap_values = df['cum_pv'] / df['cum_vol']
            return float(vwap_values.iloc[-1])
        except Exception as e:
            self.logger.error(f"Error calculating VWAP: {e}")
            return None

    def calculate_macd(self, prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Optional[Dict[str, float]]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        try:
            if len(prices) < slow + signal:
                return None

            series = pd.Series(prices)
            macd = ta.macd(series, fast=fast, slow=slow, signal=signal)

            if macd is not None and not macd.empty and hasattr(macd, 'columns'):
                # Get the actual column names from the result
                columns = list(macd.columns)

                # Look for the expected MACD columns (they may have different naming)
                macd_col = next((col for col in columns if 'MACD_' in col and 'S_' not in col and 'H_' not in col), None)  # Main MACD line
                signal_col = next((col for col in columns if 'S_' in col and 'MACD' in col), None)  # Signal line
                hist_col = next((col for col in columns if 'H_' in col and 'MACD' in col), None)  # Histogram

                if macd_col and signal_col and hist_col:
                    return {
                        'macd': float(macd[macd_col].iloc[-1]),
                        'signal': float(macd[signal_col].iloc[-1]),
                        'histogram': float(macd[hist_col].iloc[-1])
                    }
        except Exception as e:
            self.logger.error(f"Error calculating MACD: {e}")
            return None

        return None

    def calculate_sma(self, prices: List[float], length: int = 20) -> Optional[float]:
        """Calculate Simple Moving Average"""
        try:
            if len(prices) < length:
                return None
            
            series = pd.Series(prices)
            sma = series.rolling(window=length).mean()
            return float(sma.iloc[-1]) if not pd.isna(sma.iloc[-1]) else None
        except Exception as e:
            self.logger.error(f"Error calculating SMA: {e}")
            return None

    def calculate_ema(self, prices: List[float], length: int = 20) -> Optional[float]:
        """Calculate Exponential Moving Average"""
        try:
            if len(prices) < length:
                return None
            
            series = pd.Series(prices)
            ema = series.ewm(span=length).mean()
            return float(ema.iloc[-1]) if not pd.isna(ema.iloc[-1]) else None
        except Exception as e:
            self.logger.error(f"Error calculating EMA: {e}")
            return None

    def get_all_indicators(self, ticks: List[TickData]) -> Dict[str, Any]:
        """Calculate all relevant indicators for a list of ticks"""
        if not ticks:
            return {}
        
        # Extract prices for calculations
        prices = [tick.price for tick in ticks]
        
        indicators = {}
        
        # Calculate RSI
        rsi = self.calculate_rsi(prices)
        if rsi is not None:
            indicators['rsi'] = rsi
        
        # Calculate Bollinger Bands
        bb = self.calculate_bollinger_bands(prices)
        if bb:
            indicators.update({
                'bb_upper': bb['upper'],
                'bb_middle': bb['middle'],
                'bb_lower': bb['lower']
            })
        
        # Calculate VWAP
        vwap = self.calculate_vwap(ticks)
        if vwap is not None:
            indicators['vwap'] = vwap
        
        # Calculate MACD
        macd = self.calculate_macd(prices)
        if macd:
            indicators.update({
                'macd': macd['macd'],
                'macd_signal': macd['signal'],
                'macd_histogram': macd['histogram']
            })
        
        # Calculate SMAs
        sma_20 = self.calculate_sma(prices, 20)
        if sma_20 is not None:
            indicators['sma_20'] = sma_20
        
        sma_50 = self.calculate_sma(prices, 50)
        if sma_50 is not None:
            indicators['sma_50'] = sma_50
        
        # Calculate EMAs
        ema_12 = self.calculate_ema(prices, 12)
        if ema_12 is not None:
            indicators['ema_12'] = ema_12
        
        ema_26 = self.calculate_ema(prices, 26)
        if ema_26 is not None:
            indicators['ema_26'] = ema_26
        
        return indicators


class SignalGenerator:
    """
    Generates trading signals based on technical indicators
    """
    
    def __init__(self):
        self.logger = get_logger(__name__)

    def generate_signal(self, symbol: str, current_price: float, indicators: Dict[str, Any]) -> Optional[SignalData]:
        """Generate a trading signal based on technical indicators"""
        try:
            # Define signal conditions
            signal_action = "HOLD"
            confidence = 0.0
            position_size = 0.0
            
            # RSI-based signals (oversold/overbought)
            rsi = indicators.get('rsi')
            if rsi is not None:
                if rsi < 30:  # Oversold - BUY signal
                    signal_action = "BUY"
                    confidence = max(confidence, 0.7)
                    position_size = 0.05  # 5% position
                elif rsi > 70:  # Overbought - SELL signal
                    if signal_action == "HOLD":  # Only SELL if not already BUY
                        signal_action = "SELL"
                        confidence = max(confidence, 0.7)
                        position_size = 0.05  # 5% position
            
            # Bollinger Bands signals
            bb_lower = indicators.get('bb_lower')
            bb_upper = indicators.get('bb_upper')
            if bb_lower is not None and bb_upper is not None:
                if current_price <= bb_lower:  # Price touching lower band - BUY signal
                    if signal_action != "SELL":  # Don't override SELL with BUY
                        signal_action = "BUY"
                        confidence = max(confidence, 0.6)
                        position_size = 0.05
                elif current_price >= bb_upper:  # Price touching upper band - SELL signal
                    if signal_action != "BUY":  # Don't override BUY with SELL
                        signal_action = "SELL"
                        confidence = max(confidence, 0.6)
                        position_size = 0.05
            
            # Moving Average crossovers
            sma_20 = indicators.get('sma_20')
            sma_50 = indicators.get('sma_50')
            if sma_20 is not None and sma_50 is not None:
                # Golden cross (SMA20 > SMA50) - BUY signal
                if sma_20 > sma_50 and signal_action == "HOLD":
                    signal_action = "BUY"
                    confidence = max(confidence, 0.5)
                    position_size = 0.03
                # Death cross (SMA20 < SMA50) - SELL signal
                elif sma_20 < sma_50 and signal_action == "HOLD":
                    signal_action = "SELL"
                    confidence = max(confidence, 0.5)
                    position_size = 0.03
            
            # MACD signals
            macd = indicators.get('macd')
            macd_signal = indicators.get('macd_signal')
            if macd is not None and macd_signal is not None:
                # MACD line crossing above signal line - BUY signal
                if macd > macd_signal and signal_action == "HOLD":
                    signal_action = "BUY"
                    confidence = max(confidence, 0.55)
                    position_size = 0.04
                # MACD line crossing below signal line - SELL signal
                elif macd < macd_signal and signal_action == "HOLD":
                    signal_action = "SELL"
                    confidence = max(confidence, 0.55)
                    position_size = 0.04
            
            # VWAP-based signals
            vwap = indicators.get('vwap')
            if vwap is not None:
                # Price above VWAP - potential BUY signal
                if current_price > vwap * 1.01 and signal_action == "HOLD":
                    signal_action = "BUY"
                    confidence = max(confidence, 0.4)
                    position_size = 0.02
                # Price below VWAP - potential SELL signal
                elif current_price < vwap * 0.99 and signal_action == "HOLD":
                    signal_action = "SELL"
                    confidence = max(confidence, 0.4)
                    position_size = 0.02
            
            # If no strong signal was generated, return None
            if signal_action == "HOLD" or confidence < 0.4:
                return None
            
            # Create signal data
            signal = SignalData(
                timestamp=datetime.now(),
                symbol=symbol,
                price=current_price,
                action=signal_action,
                indicators=indicators,
                confidence=confidence,
                position_size=position_size
            )
            
            self.logger.info(f"Generated {signal_action} signal for {symbol} at {current_price} with confidence {confidence}")
            return signal
            
        except Exception as e:
            self.logger.error(f"Error generating signal: {e}")
            return None


class SignalEngine:
    """
    Main signal engine that coordinates technical analysis and signal generation
    """
    
    def __init__(self):
        self.technical_analyzer = TechnicalAnalyzer()
        self.signal_generator = SignalGenerator()
        self.logger = __import__('logging').getLogger(__name__)

    def process_ticks(self, symbol: str, ticks: List[TickData]) -> Optional[SignalData]:
        """
        Process a list of ticks for a symbol and generate a signal if conditions are met
        """
        if not ticks:
            return None
        
        try:
            # Calculate all indicators
            indicators = self.technical_analyzer.get_all_indicators(ticks)
            
            if not indicators:
                self.logger.warning(f"No indicators calculated for {symbol}")
                return None
            
            # Get the latest price
            current_price = ticks[-1].price
            
            # Generate signal based on indicators
            signal = self.signal_generator.generate_signal(symbol, current_price, indicators)
            
            return signal
            
        except Exception as e:
            self.logger.error(f"Error processing ticks for {symbol}: {e}")
            return None

    def calculate_indicators_only(self, ticks: List[TickData]) -> Dict[str, Any]:
        """Calculate indicators without generating signals"""
        return self.technical_analyzer.get_all_indicators(ticks)