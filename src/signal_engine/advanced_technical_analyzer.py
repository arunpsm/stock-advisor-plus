"""
Advanced Technical Indicators
Implements additional technical analysis indicators beyond the basic ones
"""
import pandas as pd
import pandas_ta as ta
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging

from src.data_models.tick_data import TickData
from src.utils.logging_config import get_logger


class AdvancedTechnicalAnalyzer:
    """
    Advanced technical analysis with additional indicators
    """
    
    def __init__(self):
        self.logger = get_logger(__name__)

    def calculate_atr(self, ticks: List[TickData], length: int = 14) -> Optional[float]:
        """
        Calculate Average True Range (ATR) - a measure of volatility
        """
        if len(ticks) < length + 1:
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price,
                'open': tick.open if tick.open is not None else tick.price
            } for tick in ticks])

            # Calculate True Range
            df['prev_close'] = df['close'].shift(1)
            df['tr1'] = df['high'] - df['low']
            df['tr2'] = abs(df['high'] - df['prev_close'])
            df['tr3'] = abs(df['low'] - df['prev_close'])
            df['true_range'] = df[['tr1', 'tr2', 'tr3']].max(axis=1)

            # Calculate ATR (Simple Moving Average of True Range)
            atr = df['true_range'].rolling(window=length).mean().iloc[-1]
            return float(atr) if not pd.isna(atr) else None
        except Exception as e:
            self.logger.error(f"Error calculating ATR: {e}")
            return None

    def calculate_stochastic_oscillator(self, ticks: List[TickData], k_period: int = 14, d_period: int = 3) -> Optional[Dict[str, float]]:
        """
        Calculate Stochastic Oscillator (K and D lines)
        """
        if len(ticks) < k_period:
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price
            } for tick in ticks])

            # Calculate highest high and lowest low for the period
            df['highest_high'] = df['high'].rolling(window=k_period).max()
            df['lowest_low'] = df['low'].rolling(window=k_period).min()

            # Calculate %K
            df['stoch_k'] = 100 * ((df['close'] - df['lowest_low']) / (df['highest_high'] - df['lowest_low']))
            df['stoch_d'] = df['stoch_k'].rolling(window=d_period).mean()

            # Handle case where division by zero might occur
            df = df.replace([np.inf, -np.inf], np.nan)

            k_value = df['stoch_k'].iloc[-1]
            d_value = df['stoch_d'].iloc[-1]

            if pd.isna(k_value) or pd.isna(d_value):
                return None

            return {
                'stoch_k': float(k_value),
                'stoch_d': float(d_value)
            }
        except Exception as e:
            self.logger.error(f"Error calculating Stochastic Oscillator: {e}")
            return None

    def calculate_cci(self, ticks: List[TickData], length: int = 20) -> Optional[float]:
        """
        Calculate Commodity Channel Index (CCI)
        """
        if len(ticks) < length:
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price
            } for tick in ticks])

            # Calculate typical price
            df['typical_price'] = (df['high'] + df['low'] + df['close']) / 3

            # Calculate CCI
            df['sma'] = df['typical_price'].rolling(window=length).mean()
            df['mean_deviation'] = df.apply(
                lambda row: abs(row['typical_price'] - df['sma'].iloc[row.name]) if pd.notna(row['sma']) else np.nan,
                axis=1
            )
            df['mean_deviation'] = df['mean_deviation'].rolling(window=length).mean()

            df['cci'] = (df['typical_price'] - df['sma']) / (0.015 * df['mean_deviation'])

            cci_value = df['cci'].iloc[-1]
            return float(cci_value) if not pd.isna(cci_value) and pd.isfinite(cci_value) else None
        except Exception as e:
            self.logger.error(f"Error calculating CCI: {e}")
            return None

    def calculate_adx(self, ticks: List[TickData], length: int = 14) -> Optional[Dict[str, float]]:
        """
        Calculate Average Directional Index (ADX)
        """
        if len(ticks) < length + 1:
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price
            } for tick in ticks])

            # Calculate True Range
            df['prev_high'] = df['high'].shift(1)
            df['prev_low'] = df['low'].shift(1)
            df['tr'] = df[['high', 'low', 'close']].apply(
                lambda row: max(
                    row['high'] - row['low'],
                    abs(row['high'] - df['close'].iloc[row.name-1]) if row.name > 0 else 0,
                    abs(row['low'] - df['close'].iloc[row.name-1]) if row.name > 0 else 0
                ) if row.name > 0 else 0,
                axis=1
            )

            # Calculate directional movements
            df['up_move'] = df['high'] - df['prev_high']
            df['down_move'] = df['prev_low'] - df['low']

            df['pdm'] = df['up_move'].apply(lambda x: x if x > 0 and x > df['down_move'].iloc[df[df['up_move'] == x].index[0]] else 0 if not pd.isna(x) else 0)
            df['ndm'] = df['down_move'].apply(lambda x: x if x > 0 and x > df['up_move'].iloc[df[df['down_move'] == x].index[0]] else 0 if not pd.isna(x) else 0)

            # Smooth the values
            df['atr'] = df['tr'].rolling(window=length).mean()
            df['pdm_smooth'] = df['pdm'].rolling(window=length).mean()
            df['ndm_smooth'] = df['ndm'].rolling(window=length).mean()

            # Calculate directional indicators
            df['pdi'] = (df['pdm_smooth'] / df['atr']) * 100
            df['ndi'] = (df['ndm_smooth'] / df['atr']) * 100

            # Calculate DX and ADX
            df['dx'] = (abs(df['pdi'] - df['ndi']) / (df['pdi'] + df['ndi'])) * 100
            df['adx'] = df['dx'].rolling(window=length).mean()

            adx_value = df['adx'].iloc[-1]
            pdi_value = df['pdi'].iloc[-1]
            ndi_value = df['ndi'].iloc[-1]

            if pd.isna(adx_value) or pd.isna(pdi_value) or pd.isna(ndi_value):
                return None

            return {
                'adx': float(adx_value),
                'pdi': float(pdi_value),
                'ndi': float(ndi_value)
            }
        except Exception as e:
            self.logger.error(f"Error calculating ADX: {e}")
            return None

    def calculate_ichimoku_cloud(self, ticks: List[TickData]) -> Optional[Dict[str, float]]:
        """
        Calculate Ichimoku Cloud components
        """
        if len(ticks) < 52:  # Need at least 52 periods for full calculation
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price
            } for tick in ticks])

            # Calculate Ichimoku components
            # Conversion line (Tenkan-sen): (9-period high + 9-period low) / 2
            high_9 = df['high'].rolling(window=9).max()
            low_9 = df['low'].rolling(window=9).min()
            tenkan_sen = (high_9 + low_9) / 2

            # Base line (Kijun-sen): (26-period high + 26-period low) / 2
            high_26 = df['high'].rolling(window=26).max()
            low_26 = df['low'].rolling(window=26).min()
            kijun_sen = (high_26 + low_26) / 2

            # Leading span A (Senkou Span A): (Conversion line + Base line) / 2 (shifted 26 periods ahead)
            senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(26)

            # Leading span B (Senkou Span B): (52-period high + 52-period low) / 2 (shifted 26 periods ahead)
            high_52 = df['high'].rolling(window=52).max()
            low_52 = df['low'].rolling(window=52).min()
            senkou_span_b = ((high_52 + low_52) / 2).shift(26)

            # Current close compared to cloud
            current_price = df['close'].iloc[-1]

            return {
                'tenkan_sen': float(tenkan_sen.iloc[-1]) if not pd.isna(tenkan_sen.iloc[-1]) else None,
                'kijun_sen': float(kijun_sen.iloc[-1]) if not pd.isna(kijun_sen.iloc[-1]) else None,
                'senkou_span_a': float(senkou_span_a.iloc[-1]) if not pd.isna(senkou_span_a.iloc[-1]) else None,
                'senkou_span_b': float(senkou_span_b.iloc[-1]) if not pd.isna(senkou_span_b.iloc[-1]) else None,
                'current_price': current_price
            }
        except Exception as e:
            self.logger.error(f"Error calculating Ichimoku Cloud: {e}")
            return None

    def calculate_money_flow_index(self, ticks: List[TickData], length: int = 14) -> Optional[float]:
        """
        Calculate Money Flow Index (MFI) - a volume-based RSI
        """
        if len(ticks) < length + 1:
            return None

        try:
            # Convert ticks to DataFrame
            df = pd.DataFrame([{
                'high': tick.high if tick.high is not None else tick.price,
                'low': tick.low if tick.low is not None else tick.price,
                'close': tick.close if tick.close is not None else tick.price,
                'volume': tick.volume
            } for tick in ticks])

            # Calculate typical price
            df['typical_price'] = (df['high'] + df['low'] + df['close']) / 3

            # Calculate raw money flow
            df['raw_money_flow'] = df['typical_price'] * df['volume']

            # Calculate positive and negative money flow
            df['money_flow_ratio'] = df['typical_price'].pct_change()
            df['positive_flow'] = df.apply(
                lambda row: row['raw_money_flow'] if row['money_flow_ratio'] > 0 else 0,
                axis=1
            )
            df['negative_flow'] = df.apply(
                lambda row: row['raw_money_flow'] if row['money_flow_ratio'] < 0 else 0,
                axis=1
            )

            # Calculate MFI
            positive_mf = df['positive_flow'].rolling(window=length).sum()
            negative_mf = df['negative_flow'].rolling(window=length).sum()

            df['money_flow_ratio'] = positive_mf / negative_mf
            df['mfi'] = 100 - (100 / (1 + df['money_flow_ratio']))

            mfi_value = df['mfi'].iloc[-1]
            return float(mfi_value) if not pd.isna(mfi_value) and pd.isfinite(mfi_value) else None
        except Exception as e:
            self.logger.error(f"Error calculating MFI: {e}")
            return None

    def calculate_bollinger_width(self, ticks: List[TickData], length: int = 20, std: int = 2) -> Optional[float]:
        """
        Calculate Bollinger Bands Width - a measure of volatility
        """
        if len(ticks) < length:
            return None

        try:
            prices = [tick.price for tick in ticks]
            series = pd.Series(prices)

            # Calculate Bollinger Bands
            bb = ta.bbands(series, length=length, std=std)

            if bb is not None and not bb.empty and hasattr(bb, 'columns'):
                # Find the Bollinger Bands columns
                columns = list(bb.columns)
                upper_col = next((col for col in columns if 'BBU' in col), None)
                lower_col = next((col for col in columns if 'BBL' in col), None)

                if upper_col and lower_col:
                    upper_band = bb[upper_col].iloc[-1]
                    lower_band = bb[lower_col].iloc[-1]
                    middle_band = bb[bb.columns[1]].iloc[-1]  # Middle band is typically the second column

                    if pd.isna(upper_band) or pd.isna(lower_band) or pd.isna(middle_band):
                        return None

                    # Calculate width as percentage of middle band
                    width = ((upper_band - lower_band) / middle_band) * 100 if middle_band != 0 else 0
                    return float(width)

            return None
        except Exception as e:
            self.logger.error(f"Error calculating Bollinger Bands Width: {e}")
            return None

    def calculate_all_advanced_indicators(self, ticks: List[TickData]) -> Dict[str, float]:
        """
        Calculate all advanced indicators for a list of ticks
        """
        if not ticks:
            return {}

        indicators = {}

        # Calculate each advanced indicator
        atr = self.calculate_atr(ticks)
        if atr is not None:
            indicators['atr'] = atr

        stoch = self.calculate_stochastic_oscillator(ticks)
        if stoch:
            indicators.update({
                'stoch_k': stoch['stoch_k'],
                'stoch_d': stoch['stoch_d']
            })

        cci = self.calculate_cci(ticks)
        if cci is not None:
            indicators['cci'] = cci

        adx = self.calculate_adx(ticks)
        if adx:
            indicators.update({
                'adx': adx['adx'],
                'pdi': adx['pdi'],
                'ndi': adx['ndi']
            })

        ichimoku = self.calculate_ichimoku_cloud(ticks)
        if ichimoku:
            indicators.update({
                'ichimoku_tenkan_sen': ichimoku['tenkan_sen'],
                'ichimoku_kijun_sen': ichimoku['kijun_sen'],
                'ichimoku_senkou_span_a': ichimoku['senkou_span_a'],
                'ichimoku_senkou_span_b': ichimoku['senkou_span_b']
            })

        mfi = self.calculate_money_flow_index(ticks)
        if mfi is not None:
            indicators['mfi'] = mfi

        bbw = self.calculate_bollinger_width(ticks)
        if bbw is not None:
            indicators['bollinger_width'] = bbw

        return indicators