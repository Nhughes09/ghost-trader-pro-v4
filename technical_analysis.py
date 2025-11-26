"""
Technical Analysis Module for Ghost Trader Pro V3
Implements RSI, Moving Averages, and other indicators
"""
import numpy as np
import pandas as pd
from typing import Tuple, List, Dict


class TechnicalAnalysis:
    """Technical analysis indicators and signal generation"""
    
    def __init__(self, rsi_window: int = 14, ma_short: int = 20, 
                 ma_medium: int = 50, ma_long: int = 200):
        self.rsi_window = rsi_window
        self.ma_short = ma_short
        self.ma_medium = ma_medium
        self.ma_long = ma_long
    
    def compute_rsi(self, prices: np.ndarray, window: int = None) -> float:
        """
        Compute Relative Strength Index
        
        Args:
            prices: Array of price data
            window: RSI window (default: self.rsi_window)
            
        Returns:
            RSI value (0-100)
        """
        if window is None:
            window = self.rsi_window
            
        if len(prices) < window + 1:
            return 50.0  # Neutral if insufficient data
        
        deltas = np.diff(prices)
        
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-window:]) if len(gains) >= window else 0
        avg_loss = np.mean(losses[-window:]) if len(losses) >= window else 0.0001
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def compute_sma(self, prices: np.ndarray, window: int) -> float:
        """
        Compute Simple Moving Average
        
        Args:
            prices: Array of price data
            window: MA window
            
        Returns:
            SMA value
        """
        if len(prices) < window:
            return prices[-1] if len(prices) > 0 else 0
        
        return np.mean(prices[-window:])
    
    def compute_ema(self, prices: np.ndarray, window: int) -> float:
        """
        Compute Exponential Moving Average
        
        Args:
            prices: Array of price data
            window: EMA window
            
        Returns:
            EMA value
        """
        if len(prices) < window:
            return self.compute_sma(prices, len(prices))
        
        multiplier = 2 / (window + 1)
        ema = prices[0]
        
        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return ema
    
    def detect_ma_crossover(self, prices: np.ndarray) -> Dict[str, bool]:
        """
        Detect moving average crossovers
        
        Args:
            prices: Array of price data
            
        Returns:
            Dictionary with crossover signals
        """
        if len(prices) < self.ma_long:
            return {"golden_cross": False, "death_cross": False}
        
        ma_short_current = self.compute_sma(prices, self.ma_short)
        ma_short_prev = self.compute_sma(prices[:-1], self.ma_short)
        
        ma_long_current = self.compute_sma(prices, self.ma_long)
        ma_long_prev = self.compute_sma(prices[:-1], self.ma_long)
        
        golden_cross = (ma_short_prev <= ma_long_prev and 
                       ma_short_current > ma_long_current)
        death_cross = (ma_short_prev >= ma_long_prev and 
                      ma_short_current < ma_long_current)
        
        return {
            "golden_cross": golden_cross,
            "death_cross": death_cross,
            "ma_short": ma_short_current,
            "ma_long": ma_long_current
        }
    
    def compute_volatility(self, prices: np.ndarray, window: int = 7) -> float:
        """
        Compute price volatility (coefficient of variation)
        
        Args:
            prices: Array of price data
            window: Window for volatility calculation
            
        Returns:
            Volatility as percentage
        """
        if len(prices) < window:
            window = len(prices)
        
        if window < 2:
            return 0.05  # Default 5% if insufficient data
        
        recent_prices = prices[-window:]
        std_dev = np.std(recent_prices)
        mean_price = np.mean(recent_prices)
        
        if mean_price == 0:
            return 0.05
        
        return std_dev / mean_price
    
    def compute_atr(self, high: np.ndarray, low: np.ndarray, 
                    close: np.ndarray, window: int = 14) -> float:
        """
        Compute Average True Range
        
        Args:
            high: Array of high prices
            low: Array of low prices
            close: Array of close prices
            window: ATR window
            
        Returns:
            ATR value
        """
        if len(high) < 2:
            return 0
        
        tr_list = []
        for i in range(1, len(high)):
            tr = max(
                high[i] - low[i],
                abs(high[i] - close[i-1]),
                abs(low[i] - close[i-1])
            )
            tr_list.append(tr)
        
        if len(tr_list) < window:
            window = len(tr_list)
        
        return np.mean(tr_list[-window:]) if tr_list else 0
    
    def detect_trend(self, prices: np.ndarray, window: int = 20) -> str:
        """
        Detect price trend
        
        Args:
            prices: Array of price data
            window: Window for trend detection
            
        Returns:
            'uptrend', 'downtrend', or 'sideways'
        """
        if len(prices) < window:
            return 'sideways'
        
        recent_prices = prices[-window:]
        
        # Count higher highs and higher lows
        highs = []
        lows = []
        
        for i in range(5, len(recent_prices), 5):
            segment = recent_prices[i-5:i]
            highs.append(np.max(segment))
            lows.append(np.min(segment))
        
        if len(highs) < 2:
            return 'sideways'
        
        higher_highs = sum(1 for i in range(1, len(highs)) if highs[i] > highs[i-1])
        higher_lows = sum(1 for i in range(1, len(lows)) if lows[i] > lows[i-1])
        
        lower_highs = sum(1 for i in range(1, len(highs)) if highs[i] < highs[i-1])
        lower_lows = sum(1 for i in range(1, len(lows)) if lows[i] < lows[i-1])
        
        if higher_highs >= 2 and higher_lows >= 2:
            return 'uptrend'
        elif lower_highs >= 2 and lower_lows >= 2:
            return 'downtrend'
        else:
            return 'sideways'
    
    def generate_signal(self, prices: np.ndarray, 
                       rsi_oversold: float = 40,
                       rsi_overbought: float = 60) -> Tuple[str, Dict]:
        """
        Generate trading signal based on multiple indicators
        
        Args:
            prices: Array of price data
            rsi_oversold: RSI oversold threshold
            rsi_overbought: RSI overbought threshold
            
        Returns:
            Tuple of (signal, indicators_dict)
            signal: 'buy', 'sell', or 'hold'
        """
        if len(prices) < self.rsi_window:
            return 'hold', {'reason': 'insufficient_data'}
        
        rsi = self.compute_rsi(prices)
        ma_short = self.compute_sma(prices, self.ma_short)
        current_price = prices[-1]
        volatility = self.compute_volatility(prices)
        trend = self.detect_trend(prices)
        
        indicators = {
            'rsi': rsi,
            'ma_short': ma_short,
            'current_price': current_price,
            'volatility': volatility,
            'trend': trend
        }
        
        # Signal logic
        buy_signals = 0
        sell_signals = 0
        
        # RSI signals
        if rsi < rsi_oversold:
            buy_signals += 1
        elif rsi > rsi_overbought:
            sell_signals += 1
        
        # MA signals
        if current_price > ma_short:
            buy_signals += 1
        else:
            sell_signals += 1
        
        # Trend signals
        if trend == 'uptrend':
            buy_signals += 1
        elif trend == 'downtrend':
            sell_signals += 1
        
        # Determine final signal
        if buy_signals > sell_signals and buy_signals >= 2:
            signal = 'buy'
        elif sell_signals > buy_signals and sell_signals >= 2:
            signal = 'sell'
        else:
            signal = 'hold'
        
        indicators['buy_signals'] = buy_signals
        indicators['sell_signals'] = sell_signals
        
        return signal, indicators


class SimpleRSI:
    """Simplified RSI calculator for backward compatibility"""
    
    @staticmethod
    def compute(prices: np.ndarray, window: int = 14) -> float:
        """Compute RSI"""
        ta = TechnicalAnalysis(rsi_window=window)
        return ta.compute_rsi(prices, window)
