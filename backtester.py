"""
Backtesting Module for Ghost Trader Pro V3
Test trading strategies on historical data
"""
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from pathlib import Path

from config import BACKTEST_CONFIG, DATA_DIR
from technical_analysis import TechnicalAnalysis
from data_fetcher import DataFetcher

logger = logging.getLogger(__name__)


class Backtester:
    """
    Backtest trading strategies on historical data
    """
    
    def __init__(self, starting_balance: float = 10000):
        self.starting_balance = starting_balance
        self.ta = TechnicalAnalysis()
        self.data_fetcher = DataFetcher(mock_mode=True)
    
    def run_backtest(self,
                     symbol: str = 'solana',
                     days: int = 30,
                     strategy: str = 'rsi') -> Dict:
        """
        Run backtest on historical data
        
        Args:
            symbol: Trading symbol
            days: Number of days to backtest
            strategy: Strategy to test ('rsi', 'ma_cross', 'news_whale', 'hybrid')
            
        Returns:
            Backtest results
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Running backtest: {strategy} on {symbol} ({days} days)")
        logger.info(f"{'='*60}\n")
        
        # Fetch historical data
        hist_data = self.data_fetcher.fetch_historical_data(symbol, days)
        
        if len(hist_data) < 20:
            logger.error("Insufficient historical data")
            return {'error': 'insufficient_data'}
        
        # Run strategy
        if strategy == 'rsi':
            results = self._backtest_rsi(hist_data)
        elif strategy == 'ma_cross':
            results = self._backtest_ma_crossover(hist_data)
        elif strategy == 'news_whale':
            results = self._backtest_news_whale(hist_data, symbol)
        elif strategy == 'hybrid':
            results = self._backtest_hybrid(hist_data, symbol)
        else:
            logger.error(f"Unknown strategy: {strategy}")
            return {'error': 'unknown_strategy'}
        
        # Calculate metrics
        metrics = self._calculate_metrics(results)
        
        # Log results
        self._log_results(strategy, metrics)
        
        # Check if meets thresholds
        meets_threshold = self._check_thresholds(metrics)
        
        return {
            'strategy': strategy,
            'symbol': symbol,
            'days': days,
            'trades': results,
            'metrics': metrics,
            'meets_threshold': meets_threshold
        }
    
    def _backtest_rsi(self, hist_data: pd.DataFrame) -> List[Dict]:
        """
        Backtest RSI-based strategy
        
        Args:
            hist_data: Historical price data
            
        Returns:
            List of trades
        """
        trades = []
        balance = self.starting_balance
        position = None
        
        prices = hist_data['close'].values
        
        for i in range(20, len(hist_data)):
            current_price = prices[i]
            rsi = self.ta.compute_rsi(prices[:i+1])
            
            # Entry signal: RSI < 40
            if position is None and rsi < 40:
                position_size = balance * 0.04  # 4% position
                leverage = 5
                
                position = {
                    'entry_idx': i,
                    'entry_price': current_price,
                    'position_size': position_size,
                    'leverage': leverage,
                    'entry_rsi': rsi
                }
                
                logger.debug(f"Day {i}: BUY at ${current_price:.2f}, RSI={rsi:.1f}")
            
            # Exit signal: RSI > 60 or stop loss
            elif position is not None:
                if rsi > 60 or i - position['entry_idx'] > 10:  # Exit after 10 days max
                    entry_price = position['entry_price']
                    price_change = (current_price - entry_price) / entry_price
                    pnl = position['position_size'] * price_change * position['leverage']
                    
                    balance += pnl
                    
                    trade = {
                        'entry_idx': position['entry_idx'],
                        'exit_idx': i,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': price_change * position['leverage'] * 100,
                        'entry_rsi': position['entry_rsi'],
                        'exit_rsi': rsi,
                        'duration': i - position['entry_idx']
                    }
                    
                    trades.append(trade)
                    logger.debug(f"Day {i}: SELL at ${current_price:.2f}, PnL=${pnl:+.2f}")
                    
                    position = None
        
        return trades
    
    def _backtest_ma_crossover(self, hist_data: pd.DataFrame) -> List[Dict]:
        """
        Backtest MA crossover strategy
        
        Args:
            hist_data: Historical price data
            
        Returns:
            List of trades
        """
        trades = []
        balance = self.starting_balance
        position = None
        
        prices = hist_data['close'].values
        
        for i in range(50, len(hist_data)):
            current_price = prices[i]
            
            ma_20 = self.ta.compute_sma(prices[:i+1], 20)
            ma_50 = self.ta.compute_sma(prices[:i+1], 50)
            
            ma_20_prev = self.ta.compute_sma(prices[:i], 20)
            ma_50_prev = self.ta.compute_sma(prices[:i], 50)
            
            # Golden cross: MA20 crosses above MA50
            if position is None and ma_20_prev <= ma_50_prev and ma_20 > ma_50:
                position_size = balance * 0.05
                leverage = 3
                
                position = {
                    'entry_idx': i,
                    'entry_price': current_price,
                    'position_size': position_size,
                    'leverage': leverage
                }
                
                logger.debug(f"Day {i}: GOLDEN CROSS at ${current_price:.2f}")
            
            # Death cross: MA20 crosses below MA50
            elif position is not None and ma_20_prev >= ma_50_prev and ma_20 < ma_50:
                entry_price = position['entry_price']
                price_change = (current_price - entry_price) / entry_price
                pnl = position['position_size'] * price_change * position['leverage']
                
                balance += pnl
                
                trade = {
                    'entry_idx': position['entry_idx'],
                    'exit_idx': i,
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'pnl_percent': price_change * position['leverage'] * 100,
                    'duration': i - position['entry_idx']
                }
                
                trades.append(trade)
                logger.debug(f"Day {i}: DEATH CROSS at ${current_price:.2f}, PnL=${pnl:+.2f}")
                
                position = None
        
        return trades
    
    def _backtest_news_whale(self, hist_data: pd.DataFrame, symbol: str) -> List[Dict]:
        """
        Backtest news + whale activity strategy
        
        Args:
            hist_data: Historical price data
            symbol: Trading symbol
            
        Returns:
            List of trades
        """
        # Simulate news and whale data
        trades = []
        balance = self.starting_balance
        position = None
        
        prices = hist_data['close'].values
        
        for i in range(20, len(hist_data)):
            current_price = prices[i]
            
            # Simulate sentiment and whale activity
            sentiment = 0.5 + np.random.randn() * 0.2
            sentiment = np.clip(sentiment, 0, 1)
            
            whale_factor = 1.0 + abs(np.random.randn()) * 0.1
            
            # Entry: High sentiment + whale activity
            if position is None and sentiment > 0.7 and whale_factor > 1.1:
                position_size = balance * 0.05
                leverage = 4
                
                position = {
                    'entry_idx': i,
                    'entry_price': current_price,
                    'position_size': position_size,
                    'leverage': leverage,
                    'sentiment': sentiment
                }
                
                logger.debug(f"Day {i}: BUY (sentiment={sentiment:.2f}, whale={whale_factor:.2f})")
            
            # Exit: Low sentiment or time-based
            elif position is not None:
                if sentiment < 0.4 or i - position['entry_idx'] > 7:
                    entry_price = position['entry_price']
                    price_change = (current_price - entry_price) / entry_price
                    pnl = position['position_size'] * price_change * position['leverage']
                    
                    balance += pnl
                    
                    trade = {
                        'entry_idx': position['entry_idx'],
                        'exit_idx': i,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': price_change * position['leverage'] * 100,
                        'duration': i - position['entry_idx']
                    }
                    
                    trades.append(trade)
                    position = None
        
        return trades
    
    def _backtest_hybrid(self, hist_data: pd.DataFrame, symbol: str) -> List[Dict]:
        """
        Backtest hybrid strategy combining all signals
        
        Args:
            hist_data: Historical price data
            symbol: Trading symbol
            
        Returns:
            List of trades
        """
        trades = []
        balance = self.starting_balance
        position = None
        
        prices = hist_data['close'].values
        
        for i in range(20, len(hist_data)):
            current_price = prices[i]
            
            # Calculate all indicators
            rsi = self.ta.compute_rsi(prices[:i+1])
            volatility = self.ta.compute_volatility(prices[:i+1])
            
            # Simulate sentiment
            sentiment = 0.5 + np.random.randn() * 0.2
            sentiment = np.clip(sentiment, 0, 1)
            
            # Calculate composite score
            score = 0
            if rsi < 40:
                score += 2
            if volatility < 0.08:
                score += 1
            if sentiment > 0.6:
                score += 1
            
            # Entry: High composite score
            if position is None and score >= 3:
                position_size = balance * 0.06
                leverage = 4
                
                position = {
                    'entry_idx': i,
                    'entry_price': current_price,
                    'position_size': position_size,
                    'leverage': leverage,
                    'score': score
                }
                
                logger.debug(f"Day {i}: BUY (score={score}, RSI={rsi:.1f})")
            
            # Exit: RSI overbought or time-based
            elif position is not None:
                if rsi > 65 or i - position['entry_idx'] > 10:
                    entry_price = position['entry_price']
                    price_change = (current_price - entry_price) / entry_price
                    pnl = position['position_size'] * price_change * position['leverage']
                    
                    balance += pnl
                    
                    trade = {
                        'entry_idx': position['entry_idx'],
                        'exit_idx': i,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_percent': price_change * position['leverage'] * 100,
                        'duration': i - position['entry_idx']
                    }
                    
                    trades.append(trade)
                    position = None
        
        return trades
    
    def _calculate_metrics(self, trades: List[Dict]) -> Dict:
        """
        Calculate performance metrics
        
        Args:
            trades: List of completed trades
            
        Returns:
            Metrics dictionary
        """
        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'total_return': 0,
                'final_balance': self.starting_balance,
                'avg_trade': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'max_drawdown': 0,
                'sharpe_ratio': 0,
                'avg_duration': 0
            }
        
        df = pd.DataFrame(trades)
        
        total_pnl = df['pnl'].sum()
        final_balance = self.starting_balance + total_pnl
        total_return = ((final_balance / self.starting_balance) - 1) * 100
        
        winning_trades = df[df['pnl'] > 0]
        losing_trades = df[df['pnl'] < 0]
        
        win_rate = len(winning_trades) / len(trades)
        
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = losing_trades['pnl'].mean() if len(losing_trades) > 0 else 0
        
        max_drawdown = self._calculate_max_drawdown(df)
        
        # Sharpe ratio (simplified)
        returns = df['pnl_percent'].values
        sharpe = (np.mean(returns) / np.std(returns)) if np.std(returns) > 0 else 0
        
        return {
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'total_return': total_return,
            'final_balance': final_balance,
            'avg_trade': df['pnl'].mean(),
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe,
            'avg_duration': df['duration'].mean()
        }
    
    def _calculate_max_drawdown(self, trades_df: pd.DataFrame) -> float:
        """Calculate maximum drawdown"""
        cumulative_pnl = trades_df['pnl'].cumsum()
        running_max = cumulative_pnl.cummax()
        drawdown = (cumulative_pnl - running_max) / self.starting_balance
        return abs(drawdown.min()) if len(drawdown) > 0 else 0
    
    def _check_thresholds(self, metrics: Dict) -> bool:
        """
        Check if backtest meets go-live thresholds
        
        Args:
            metrics: Performance metrics
            
        Returns:
            True if meets all thresholds
        """
        checks = {
            'return': metrics['total_return'] >= BACKTEST_CONFIG['min_return_threshold'] * 100,
            'win_rate': metrics['win_rate'] >= BACKTEST_CONFIG['min_win_rate'],
            'trades': metrics['total_trades'] >= BACKTEST_CONFIG['min_trades'],
            'drawdown': metrics['max_drawdown'] <= BACKTEST_CONFIG['max_drawdown_threshold']
        }
        
        logger.info("\nThreshold Checks:")
        for check, passed in checks.items():
            status = "✓" if passed else "✗"
            logger.info(f"  {status} {check}: {passed}")
        
        return all(checks.values())
    
    def _log_results(self, strategy: str, metrics: Dict):
        """Log backtest results"""
        logger.info(f"\n{'='*60}")
        logger.info(f"BACKTEST RESULTS: {strategy}")
        logger.info(f"{'='*60}")
        logger.info(f"Total Trades: {metrics.get('total_trades', 0)}")
        logger.info(f"Win Rate: {metrics.get('win_rate', 0):.1%}")
        logger.info(f"Total Return: {metrics.get('total_return', 0):+.2f}%")
        logger.info(f"Final Balance: ${metrics.get('final_balance', self.starting_balance):,.2f}")
        logger.info(f"Average Trade: ${metrics.get('avg_trade', 0):+.2f}")
        logger.info(f"Max Drawdown: {metrics.get('max_drawdown', 0):.1%}")
        logger.info(f"Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}")
        logger.info(f"{'='*60}\n")


def run_all_strategies(symbol: str = 'solana', days: int = 30):
    """
    Run all backtest strategies and compare
    
    Args:
        symbol: Trading symbol
        days: Number of days
    """
    backtester = Backtester()
    strategies = ['rsi', 'ma_cross', 'news_whale', 'hybrid']
    
    results = {}
    
    for strategy in strategies:
        result = backtester.run_backtest(symbol, days, strategy)
        results[strategy] = result
    
    # Compare results
    logger.info(f"\n{'='*60}")
    logger.info("STRATEGY COMPARISON")
    logger.info(f"{'='*60}")
    
    for strategy, result in results.items():
        if 'metrics' in result:
            m = result['metrics']
            logger.info(f"\n{strategy.upper()}:")
            logger.info(f"  Return: {m['total_return']:+.2f}%")
            logger.info(f"  Win Rate: {m['win_rate']:.1%}")
            logger.info(f"  Trades: {m['total_trades']}")
            logger.info(f"  Meets Threshold: {result['meets_threshold']}")
    
    return results


if __name__ == "__main__":
    # Run all strategies
    run_all_strategies('solana', 30)
