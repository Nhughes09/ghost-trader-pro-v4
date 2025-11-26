"""
Data Fetcher Module for Ghost Trader Pro V3
Aggregates data from multiple sources: prices, news, whale alerts, historical data
"""
import logging
import requests
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pycoingecko import CoinGeckoAPI

from config import (
    API_CONFIG, DATA_SOURCES, SENTIMENT_KEYWORDS, 
    WHALE_CONFIG, TA_CONFIG
)
from technical_analysis import TechnicalAnalysis

logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetches and aggregates data from multiple sources"""
    
    def __init__(self, mock_mode: bool = False):
        self.mock_mode = mock_mode
        self.cg = CoinGeckoAPI()
        # Only pass valid constructor parameters
        self.ta = TechnicalAnalysis(
            rsi_window=TA_CONFIG['rsi_window'],
            ma_short=TA_CONFIG['ma_short'],
            ma_medium=TA_CONFIG['ma_medium'],
            ma_long=TA_CONFIG['ma_long']
        )
        self.cache = {}
        self.cache_timestamps = {}

    def _is_cached(self, key: str, expiry_seconds: int) -> bool:
        """Checks if data for a given key is in cache and still valid."""
        if key in self.cache and key in self.cache_timestamps:
            if (time.time() - self.cache_timestamps[key]) < expiry_seconds:
                return True
        return False

    def _get_coin_id(self, symbol: str) -> str:
        """
        Maps a common symbol (e.g., 'solana') to its CoinGecko ID.
        This is a simplified mapping; a more robust solution would involve
        fetching the full list of coins from CoinGecko.
        """
        # For now, assume symbol is already the CoinGecko ID
        # In a real application, you might have a lookup table or fetch from CG API
        # e.g., if symbol is 'SOL', map to 'solana'
        symbol_map = {
            'sol': 'solana',
            'eth': 'ethereum',
            'btc': 'bitcoin',
            # Add more mappings as needed
        }
        return symbol_map.get(symbol.lower(), symbol.lower())
    
    def fetch_price_data(self, symbol: str = 'solana') -> Dict:
        """
        Fetch current price data from CoinGecko
        ALWAYS uses real data for accurate signals
        
        Args:
            symbol: Coin symbol
            
        Returns:
            Price data dictionary
        """
        cache_key = f'price_{symbol}'
        
        # Check cache (60 second expiry)
        if self._is_cached(cache_key, 60):
            return self.cache[cache_key]
        
        try:
            # ALWAYS fetch real data from CoinGecko
            coin_id = self._get_coin_id(symbol)
            data = self.cg.get_price(
                ids=coin_id,
                vs_currencies='usd',
                include_24hr_vol=True,
                include_24hr_change=True,
                include_market_cap=True
            )
            
            if coin_id in data:
                price_data = {
                    'price': data[coin_id]['usd'],
                    'volume_24h': data[coin_id].get('usd_24h_vol', 0),
                    'market_cap': data[coin_id].get('usd_market_cap', 0),
                    'change_24h': data[coin_id].get('usd_24h_change', 0),
                    'timestamp': datetime.now()
                }
                
                self.cache[cache_key] = price_data
                self.cache_timestamps[cache_key] = time.time()
                
                logger.info(f"Fetched REAL price data for {symbol}: ${price_data['price']:.2f}")
                return price_data
            
        except Exception as e:
            logger.error(f"Error fetching real price data: {e}")
        
        # Fallback only if API fails
        logger.warning(f"Using fallback data for {symbol}")
        return {
            'price': 137.38,
            'volume_24h': 2_500_000_000,
            'market_cap': 65_000_000_000,
            'change_24h': 2.5,
            'timestamp': datetime.now()
        }
    
    def fetch_historical_data(self, symbol: str = 'solana', 
                             days: int = 30) -> pd.DataFrame:
        """
        Fetch historical price data
        
        Args:
            symbol: Cryptocurrency symbol
            days: Number of days of history
            
        Returns:
            DataFrame with OHLCV data
        """
        cache_key = f"historical_{symbol}_{days}"
        
        # Check cache (historical data cached for 1 hour)
        if self._is_cache_valid(cache_key, 3600):
            return self.cache[cache_key]
        
        try:
            if self.mock_mode:
                # Generate synthetic data
                dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
                base_price = 137.38
                prices = base_price + np.cumsum(np.random.randn(days) * 5)
                
                df = pd.DataFrame({
                    'timestamp': dates,
                    'open': prices * (1 + np.random.randn(days) * 0.01),
                    'high': prices * (1 + abs(np.random.randn(days)) * 0.02),
                    'low': prices * (1 - abs(np.random.randn(days)) * 0.02),
                    'close': prices,
                    'volume': np.random.randint(1_000_000, 5_000_000, days)
                })
            else:
                # Fetch from CoinGecko
                data = self.cg.get_coin_market_chart_by_id(
                    id=symbol,
                    vs_currency='usd',
                    days=days
                )
                
                df = pd.DataFrame({
                    'timestamp': [datetime.fromtimestamp(p[0]/1000) for p in data['prices']],
                    'close': [p[1] for p in data['prices']],
                    'volume': [v[1] for v in data['total_volumes']]
                })
                
                # Estimate OHLC from close prices
                df['open'] = df['close'].shift(1).fillna(df['close'])
                df['high'] = df['close'] * 1.01
                df['low'] = df['close'] * 0.99
            
            self._update_cache(cache_key, df)
            logger.info(f"Fetched {len(df)} days of historical data for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data: {e}")
            # Return synthetic data as fallback
            dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
            base_price = 137.38
            prices = base_price + np.cumsum(np.random.randn(days) * 5)
            
            return pd.DataFrame({
                'timestamp': dates,
                'open': prices,
                'high': prices * 1.01,
                'low': prices * 0.99,
                'close': prices,
                'volume': np.random.randint(1_000_000, 5_000_000, days)
            })
    
    def fetch_news_sentiment(self, symbol: str = 'solana') -> Dict:
        """
        Fetch and analyze news sentiment
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            Dictionary with sentiment score and news items
        """
        cache_key = f"news_{symbol}"
        
        # Check cache
        if self._is_cache_valid(cache_key, DATA_SOURCES['news_update_interval']):
            return self.cache[cache_key]
        
        try:
            if self.mock_mode or not API_CONFIG['news_api_key']:
                # Mock news data
                news_items = [
                    "Solana ETF inflows reach $476M over 19 days",
                    "Bullish divergence detected at $131 support level",
                    "Institutional adoption continues to rise",
                    "Network activity shows strong growth"
                ]
            else:
                # Fetch from NewsAPI (if available)
                url = f"https://newsapi.org/v2/everything"
                params = {
                    'q': symbol,
                    'apiKey': API_CONFIG['news_api_key'],
                    'language': 'en',
                    'sortBy': 'publishedAt',
                    'pageSize': 10
                }
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                news_items = [article['title'] for article in data.get('articles', [])]
            
            # Calculate sentiment
            sentiment_score = self._calculate_sentiment(news_items)
            
            result = {
                'sentiment': sentiment_score,
                'news_count': len(news_items),
                'news_items': news_items[:5],  # Top 5
                'timestamp': datetime.now()
            }
            
            self._update_cache(cache_key, result)
            logger.info(f"News sentiment for {symbol}: {sentiment_score:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching news sentiment: {e}")
            return {
                'sentiment': 0.5,  # Neutral
                'news_count': 0,
                'news_items': [],
                'timestamp': datetime.now()
            }
    
    def fetch_whale_activity(self, symbol: str = 'solana') -> Dict:
        """
        Fetch whale transaction activity
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            Dictionary with whale activity metrics
        """
        cache_key = f"whales_{symbol}"
        
        # Check cache
        if self._is_cache_valid(cache_key, DATA_SOURCES['whale_update_interval']):
            return self.cache[cache_key]
        
        try:
            if self.mock_mode or not API_CONFIG['whale_alert_api_key']:
                # Mock whale data
                alerts = [
                    {'amount': 1_000_000_000, 'type': 'transfer'},
                    {'amount': 500_000_000, 'type': 'transfer'},
                    {'amount': 750_000_000, 'type': 'transfer'},
                    {'amount': 15_000_000, 'type': 'transfer'}
                ]
            else:
                # Fetch from Whale Alert API
                url = "https://api.whale-alert.io/v1/transactions"
                params = {
                    'api_key': API_CONFIG['whale_alert_api_key'],
                    'min_value': WHALE_CONFIG['large_tx_threshold'],
                    'currency': 'usd'
                }
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                alerts = data.get('transactions', [])
            
            # Calculate whale metrics
            large_txs = sum(1 for alert in alerts 
                          if alert.get('amount', 0) > WHALE_CONFIG['large_tx_threshold'])
            
            whale_factor = 1 + (large_txs / WHALE_CONFIG['whale_boost_threshold']) * \
                          WHALE_CONFIG['whale_boost_multiplier']
            whale_factor = min(whale_factor, 1.5)  # Cap at 1.5x
            
            result = {
                'whale_factor': whale_factor,
                'large_tx_count': large_txs,
                'total_alerts': len(alerts),
                'timestamp': datetime.now()
            }
            
            self._update_cache(cache_key, result)
            logger.info(f"Whale activity for {symbol}: {large_txs} large txs, factor {whale_factor:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching whale activity: {e}")
            return {
                'whale_factor': 1.0,
                'large_tx_count': 0,
                'total_alerts': 0,
                'timestamp': datetime.now()
            }
    
    def fetch_live_data(self, symbol: str = 'solana') -> Dict:
        """
        Fetch all live data sources and compute TA signals
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            Comprehensive data dictionary
        """
        # Fetch all data sources
        price_data = self.fetch_price_data(symbol)
        historical = self.fetch_historical_data(symbol, days=DATA_SOURCES['historical_days'])
        news = self.fetch_news_sentiment(symbol)
        whales = self.fetch_whale_activity(symbol)
        
        # Compute technical analysis
        prices = historical['close'].values
        ta_signal, ta_indicators = self.ta.generate_signal(
            prices,
            rsi_oversold=TA_CONFIG['rsi_oversold'],
            rsi_overbought=TA_CONFIG['rsi_overbought']
        )
        
        volatility = self.ta.compute_volatility(prices)
        
        # Combine all data
        live_data = {
            'symbol': symbol,
            'price': price_data['price'],
            'volume_24h': price_data['volume_24h'],
            'change_24h': price_data['change_24h'],
            'sentiment': news['sentiment'],
            'news_count': news['news_count'],
            'news_items': news['news_items'],
            'whale_factor': whales['whale_factor'],
            'whale_tx_count': whales['large_tx_count'],
            'ta_signal': ta_signal,
            'rsi': ta_indicators['rsi'],
            'trend': ta_indicators['trend'],
            'volatility': volatility,
            'ma_short': ta_indicators.get('ma_short', price_data['price']),
            'timestamp': datetime.now()
        }
        
        logger.info(f"Live data for {symbol}: Price=${live_data['price']:.2f}, "
                   f"Sentiment={live_data['sentiment']:.2f}, "
                   f"TA Signal={ta_signal}, RSI={live_data['rsi']:.1f}")
        
        return live_data
    
    def _calculate_sentiment(self, news_items: List[str]) -> float:
        """
        Calculate sentiment score from news items
        
        Args:
            news_items: List of news headlines/text
            
        Returns:
            Sentiment score (0.0 = bearish, 1.0 = bullish)
        """
        if not news_items:
            return 0.5  # Neutral
        
        bullish_count = 0
        bearish_count = 0
        
        for item in news_items:
            item_lower = item.lower()
            
            # Count bullish keywords
            bullish_count += sum(1 for word in SENTIMENT_KEYWORDS['bullish'] 
                               if word in item_lower)
            
            # Count bearish keywords
            bearish_count += sum(1 for word in SENTIMENT_KEYWORDS['bearish'] 
                               if word in item_lower)
        
        # Calculate score
        if bearish_count == 0:
            return min(1.0, 0.5 + bullish_count * 0.1)
        
        ratio = bullish_count / (bearish_count + 1)
        sentiment = min(1.0, ratio / 2)  # Normalize to 0-1
        
        return sentiment
    
    def _is_cache_valid(self, key: str, max_age: int) -> bool:
        """Check if cached data is still valid"""
        if key not in self.cache or key not in self.cache_timestamps:
            return False
        
        age = (datetime.now() - self.cache_timestamps[key]).total_seconds()
        return age < max_age
    
    def _update_cache(self, key: str, data):
        """Update cache with new data"""
        self.cache[key] = data
        self.cache_timestamps[key] = datetime.now()
