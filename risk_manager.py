"""
Risk Manager Module for Ghost Trader Pro V3
Advanced position sizing and risk controls
"""
import logging
import numpy as np
from typing import Dict, Tuple

from config import RISK_CONFIG, LEVERAGE_CONFIG, TRADING_CONFIG

logger = logging.getLogger(__name__)


class RiskManager:
    """
    Manages position sizing, leverage, and risk controls
    """
    
    def __init__(self, starting_balance: float):
        self.starting_balance = starting_balance
        self.peak_balance = starting_balance
        self.current_drawdown = 0.0
    
    def calculate_position_size(self, 
                               balance: float,
                               confidence: float,
                               opportunity_score: float,
                               volatility: float,
                               sentiment: float,
                               whale_factor: float,
                               win_rate: float = 0.5,
                               learning_adjustment: float = 1.0) -> Tuple[float, float]:
        """
        Calculate optimal position size using multiple factors
        
        Args:
            balance: Current account balance
            confidence: Trade confidence (0-1)
            opportunity_score: Opportunity quality (0-1)
            volatility: Market volatility
            sentiment: News sentiment (0-1)
            whale_factor: Whale activity multiplier
            win_rate: Historical win rate
            learning_adjustment: Learning-based adjustment
            
        Returns:
            Tuple of (position_size, risk_percent)
        """
        # Base risk calculation
        base_risk = TRADING_CONFIG['base_risk_percent']
        
        # Apply learning adjustment
        base_risk *= learning_adjustment
        
        # Apply win rate adjustment
        win_rate_adjustment = 1 + (win_rate - 0.5)
        base_risk *= win_rate_adjustment
        
        # Volatility adjustment
        vol_multiplier = self._get_volatility_multiplier(volatility)
        base_risk *= vol_multiplier
        
        # Confidence and opportunity scoring
        confidence_factor = confidence ** 1.5  # Exponential confidence
        risk_percent = base_risk * confidence_factor * opportunity_score
        
        # Apply external data multipliers
        sentiment_whale_mult = sentiment * whale_factor
        risk_percent *= sentiment_whale_mult
        
        # Apply drawdown protection
        drawdown_mult = self._get_drawdown_multiplier()
        risk_percent *= drawdown_mult
        
        # Enforce limits
        risk_percent = max(TRADING_CONFIG['min_position_size'], risk_percent)
        risk_percent = min(TRADING_CONFIG['max_position_size'], risk_percent)
        
        # Calculate position size
        position_size = balance * risk_percent
        
        logger.info(f"Position sizing: {risk_percent:.2%} of balance = ${position_size:.2f}")
        logger.info(f"  Base: {base_risk:.3f}, Vol: {vol_multiplier:.2f}, "
                   f"Conf: {confidence:.2f}, Sent×Whale: {sentiment_whale_mult:.2f}")
        
        return position_size, risk_percent
    
    def calculate_leverage(self,
                          strategy: str,
                          confidence: float,
                          volatility: float) -> int:
        """
        Calculate appropriate leverage for trade
        
        Args:
            strategy: Trading strategy ('scalping', 'swing', 'maximizer')
            confidence: Trade confidence (0-1)
            volatility: Market volatility
            
        Returns:
            Leverage multiplier (1-10x)
        """
        # Base leverage by strategy
        if strategy == 'scalping':
            base_leverage = LEVERAGE_CONFIG['scalping_leverage']
        elif strategy == 'swing':
            base_leverage = LEVERAGE_CONFIG['swing_leverage']
        else:  # maximizer
            base_leverage = int(confidence * LEVERAGE_CONFIG['max_leverage'])
        
        # Reduce leverage in high volatility
        if volatility > RISK_CONFIG['high_volatility_threshold']:
            vol_reduction = int(volatility / 0.05) * LEVERAGE_CONFIG['high_vol_reduction']
            base_leverage = max(1, base_leverage - vol_reduction)
        
        # Enforce maximum
        leverage = min(base_leverage, LEVERAGE_CONFIG['max_leverage'])
        leverage = max(1, leverage)
        
        logger.info(f"Leverage for {strategy}: {leverage}x (vol: {volatility:.2%})")
        
        return leverage
    
    def calculate_kelly_criterion(self,
                                  win_rate: float,
                                  avg_win: float,
                                  avg_loss: float,
                                  sentiment: float = 0.5,
                                  whale_factor: float = 1.0) -> float:
        """
        Calculate Kelly Criterion for position sizing
        
        Args:
            win_rate: Historical win rate
            avg_win: Average winning trade size
            avg_loss: Average losing trade size
            sentiment: News sentiment multiplier
            whale_factor: Whale activity multiplier
            
        Returns:
            Kelly fraction (0-1)
        """
        if avg_win <= 0 or avg_loss <= 0:
            return TRADING_CONFIG['base_risk_percent']
        
        # Kelly formula: (p * b - q) / b
        # where p = win rate, q = loss rate, b = win/loss ratio
        p = win_rate
        q = 1 - win_rate
        b = avg_win / avg_loss
        
        kelly_f = (p * b - q) / b
        
        # Apply external factors
        kelly_f *= sentiment * whale_factor
        
        # Conservative Kelly (use half Kelly for safety)
        kelly_f *= 0.5
        
        # Enforce limits
        kelly_f = max(0, kelly_f)
        kelly_f = min(TRADING_CONFIG['max_position_size'], kelly_f)
        
        logger.info(f"Kelly Criterion: {kelly_f:.2%} (WR: {win_rate:.1%}, "
                   f"W/L: {b:.2f}, Sent×Whale: {sentiment*whale_factor:.2f})")
        
        return kelly_f
    
    def update_drawdown(self, current_balance: float):
        """
        Update drawdown tracking
        
        Args:
            current_balance: Current account balance
        """
        # Update peak
        if current_balance > self.peak_balance:
            self.peak_balance = current_balance
        
        # Calculate drawdown
        self.current_drawdown = (self.peak_balance - current_balance) / self.peak_balance
        
        if self.current_drawdown > 0.05:
            logger.warning(f"Drawdown: {self.current_drawdown:.1%}")
        
        # Check if halt required
        if self.current_drawdown >= RISK_CONFIG['max_drawdown']:
            logger.critical(f"MAXIMUM DRAWDOWN REACHED: {self.current_drawdown:.1%}")
            return True
        
        return False
    
    def should_halt_trading(self) -> bool:
        """
        Check if trading should be halted due to risk limits
        
        Returns:
            True if trading should halt
        """
        if self.current_drawdown >= RISK_CONFIG['drawdown_halt']:
            logger.critical("Trading halted due to excessive drawdown")
            return True
        
        return False
    
    def _get_volatility_multiplier(self, volatility: float) -> float:
        """
        Get position size multiplier based on volatility
        
        Args:
            volatility: Market volatility
            
        Returns:
            Multiplier (0.7-1.2)
        """
        if volatility > RISK_CONFIG['high_volatility_threshold']:
            # High volatility: reduce position
            return 1 - RISK_CONFIG['high_vol_reduction']
        elif volatility < RISK_CONFIG['medium_volatility_threshold']:
            # Low volatility: increase position
            return 1 + RISK_CONFIG['low_vol_increase']
        else:
            # Medium volatility: standard sizing
            return 1.0
    
    def _get_drawdown_multiplier(self) -> float:
        """
        Get position size multiplier based on current drawdown
        
        Returns:
            Multiplier (0.5-1.0)
        """
        if self.current_drawdown >= 0.10:
            # >10% drawdown: reduce by 50%
            return 1 - RISK_CONFIG['drawdown_reduce_10']
        elif self.current_drawdown >= 0.05:
            # >5% drawdown: reduce by 25%
            return 1 - RISK_CONFIG['drawdown_reduce_5']
        else:
            # No significant drawdown
            return 1.0
    
    def get_risk_metrics(self) -> Dict:
        """
        Get current risk metrics
        
        Returns:
            Dictionary of risk metrics
        """
        return {
            'current_drawdown': self.current_drawdown,
            'peak_balance': self.peak_balance,
            'drawdown_multiplier': self._get_drawdown_multiplier(),
            'should_halt': self.should_halt_trading()
        }
