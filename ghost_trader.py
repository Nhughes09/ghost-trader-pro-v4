"""
Ghost Trader Pro V3 - Main Trading Engine
Exponential learning AI trading bot with multi-source data integration
"""
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from config import (
    TRADING_CONFIG, DATA_DIR, LOGS_DIR, LOGGING_CONFIG
)
from data_fetcher import DataFetcher
from learning_engine import LearningEngine
from risk_manager import RiskManager
from wallet_manager import WalletManager
from ollama_client import OllamaClient

# Setup logging
logging.basicConfig(
    level=LOGGING_CONFIG['level'],
    format=LOGGING_CONFIG['format'],
    handlers=[
        logging.FileHandler(LOGGING_CONFIG['file']),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class GhostTrader:
    """
    Main trading bot with exponential learning capabilities
    """
    
    def __init__(self, 
                 starting_balance: float = None,
                 mode: str = None,
                 mock_mode: bool = False):
        """
        Initialize Ghost Trader
        
        Args:
            starting_balance: Starting capital in USD
            mode: Trading mode ('PAPER' or 'REAL')
            mock_mode: Use mock data and services
        """
        self.starting_balance = starting_balance or TRADING_CONFIG['starting_balance']
        self.current_balance = self.starting_balance
        self.mode = mode or TRADING_CONFIG['mode']
        self.mock_mode = mock_mode
        
        # Initialize components
        self.data_fetcher = DataFetcher(mock_mode=mock_mode)
        self.learning_engine = LearningEngine()
        self.risk_manager = RiskManager(self.starting_balance)
        self.wallet = WalletManager()
        self.ollama = OllamaClient(mock_mode=mock_mode)
        
        # Trading state
        self.positions = {}  # symbol -> position_data
        self.trade_history = self._load_history()
        self.daily_pnl = 0.0
        
        logger.info(f"Ghost Trader initialized in {self.mode} mode")
        logger.info(f"Starting balance: ${self.starting_balance:,.2f}")
        logger.info(f"Wallet: {self.wallet.get_public_key()}")
    
    def run_trading_cycle(self, symbol: str = 'solana') -> Dict:
        """
        Run one complete trading cycle
        
        Args:
        Execute one complete trading cycle with Dual-AI Loop
        """
        logger.info("\n" + "="*60)
        logger.info(f"Starting Dual-AI trading cycle for {symbol}")
        logger.info("="*60)
        
        # 1. Fetch Live Data
        logger.info("Fetching live market data...")
        live_data = self.data_fetcher.fetch_live_data(symbol)
        
        # 2. Get Learning Insights (PyTorch Embedder)
        logger.info("Analyzing learning insights...")
        learning_insights = self.learning_engine.analyze_learning(self.trade_history)
        
        # 3. Dual-AI Analysis (Phi -> Llama)
        logger.info("Querying Dual-AI for trading decision...")
        ai_decision = self.ollama.analyze_trade(symbol, live_data, learning_insights)
        
        decision = ai_decision.get('decision', 'hold')
        confidence = float(ai_decision.get('confidence', 0.5))
        reasoning = ai_decision.get('reasoning', 'No reasoning provided')
        phi_pred = ai_decision.get('phi_prediction', {})
        
        logger.info(f"AI Decision: {decision.upper()} (confidence: {confidence:.2f})")
        logger.info(f"Phi Prediction: Prob Up {phi_pred.get('prob_up', 0):.2f}, Exp Return {phi_pred.get('exp_return', 0):.2f}%")
        logger.info(f"Reasoning: {reasoning}")
        
        # 4. Execute Decision
        result = {'action': 'hold', 'status': 'no_action'}
        
        if decision in ['buy', 'sell']:
            # Calculate position size with Dual-AI inputs
            position_size, leverage = self.risk_manager.calculate_position_size(
                balance=self.current_balance,
                confidence=confidence,
                volatility=live_data.get('volatility', 0.05),
                sentiment=live_data.get('sentiment', 0.5),
                whale_factor=live_data.get('whale_factor', 1.0)
            )
            
            # Apply Phi Boost (Exponential Loop)
            phi_prob = float(phi_pred.get('prob_up', 0.5))
            if decision == 'buy' and phi_prob > 0.6:
                position_size *= 1.15  # 15% boost
                logger.info(f"🚀 Phi Boost applied: Position size increased by 15%")
            
            # Execute Trade
            trade_result = self._execute_trade(
                symbol=symbol,
                action=decision,
                amount=position_size,
                leverage=leverage,
                price=live_data['price'],
                reasoning=reasoning,
                confidence=confidence,
                external_data=live_data,
                phi_prob=phi_prob
            )
            
            if trade_result:
                result = trade_result
                self.positions[symbol] = trade_result
                
                # Log trade for learning
                self.trade_history.append({
                    **trade_result,
                    'phi_prob': phi_prob,
                    'learning_adjustment': learning_insights.get('adjustment', 1.0)
                })
                self._save_history()
                
                # Update Learning Model immediately
                self.learning_engine.update_model(self.trade_history)
        
        logger.info(f"Cycle complete. Balance: ${self.current_balance:.2f}")
        return result

    def _execute_trade(self, symbol: str, action: str, amount: float, 
                      leverage: int, price: float, reasoning: str,
                      confidence: float, external_data: Dict, phi_prob: float = 0.5) -> Optional[Dict]:
        """Execute trade with Phi probability tracking"""
        try:
            # Check if we already have a position
            if symbol in self.positions:
                logger.warning(f"Position already exists for {symbol}")
                return None
            
            # Check balance
            if amount > self.current_balance:
                logger.warning(f"Insufficient balance: {amount} > {self.current_balance}")
                return None
            
            # Deduct balance (margin)
            self.current_balance -= amount
            
            trade_record = {
                'timestamp': datetime.now().isoformat(),
                'symbol': symbol,
                'action': action,
                'entry_price': price,
                'position_size': amount,
                'leverage': leverage,
                'confidence': confidence,
                'reasoning': reasoning,
                'external_data': external_data,
                'phi_prob': phi_prob,
                'pnl': 0.0,
                'status': 'open'
            }
            
            logger.info(f"✅ OPENED POSITION: {action.upper()} {symbol} @ ${price:.2f}")
            logger.info(f"   Size: ${amount:.2f} (Lev: {leverage}x)")
            return trade_record
            
        except Exception as e:
            logger.error(f"Trade execution failed: {e}")
            return None

    
    def _close_position(self,
                       symbol: str,
                       live_data: Dict,
                       reasoning: str) -> Dict:
        """
        Close an existing position
        
        Args:
            symbol: Trading symbol
            live_data: Current market data
            reasoning: Close reasoning
            
        Returns:
            Close result
        """
        if symbol not in self.positions:
            logger.warning(f"No position to close for {symbol}")
            return {'action': 'none', 'reason': 'no_position'}
        
        position = self.positions[symbol]
        exit_price = live_data['price']
        entry_price = position['entry_price']
        position_size = position['position_size']
        leverage = position['leverage']
        
        # Calculate PnL
        price_change_pct = (exit_price - entry_price) / entry_price
        pnl = position_size * price_change_pct * leverage
        pnl_percent = price_change_pct * leverage * 100
        
        # Update balance
        self.current_balance += pnl
        self.daily_pnl += pnl
        
        logger.info(f"\n{'='*60}")
        logger.info(f"CLOSING POSITION: {symbol}")
        logger.info(f"  Entry Price: ${entry_price:.2f}")
        logger.info(f"  Exit Price: ${exit_price:.2f}")
        logger.info(f"  Price Change: {price_change_pct:+.2%}")
        logger.info(f"  PnL: ${pnl:+,.2f} ({pnl_percent:+.2f}%)")
        logger.info(f"  New Balance: ${self.current_balance:,.2f}")
        logger.info(f"{'='*60}\n")
        
        # Record trade
        trade_record = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'action': 'sell',
            'entry_price': entry_price,
            'exit_price': exit_price,
            'position_size': position_size,
            'leverage': leverage,
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'strategy': position['strategy'],
            'confidence': position['confidence'],
            'rsi': live_data['rsi'],
            'volatility': live_data['volatility'],
            'sentiment': live_data['sentiment'],
            'whale_factor': live_data['whale_factor'],
            'reasoning': reasoning,
            'status': 'closed'
        }
        
        self.trade_history.append(trade_record)
        
        # Remove position
        del self.positions[symbol]
        
        return {
            'action': 'sell',
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'trade_record': trade_record
        }
    
    def _calculate_opportunity_score(self, live_data: Dict) -> float:
        """
        Calculate opportunity quality score
        
        Args:
            live_data: Market data
            
        Returns:
            Opportunity score (0-1)
        """
        score = 0.0
        
        # TA signal alignment
        if live_data['ta_signal'] == 'buy':
            score += 0.3
        elif live_data['ta_signal'] == 'sell':
            score += 0.2  # Shorting opportunity
        
        # RSI extremes
        rsi = live_data['rsi']
        if rsi < 30:
            score += 0.3  # Oversold
        elif rsi > 70:
            score += 0.2  # Overbought
        elif 40 < rsi < 60:
            score += 0.1  # Neutral
        
        # Sentiment alignment
        sentiment = live_data['sentiment']
        score += sentiment * 0.2
        
        # Whale activity
        if live_data['whale_factor'] > 1.1:
            score += 0.2
        
        return min(1.0, score)
    
    def _determine_strategy(self, live_data: Dict, confidence: float) -> str:
        """
        Determine trading strategy
        
        Args:
            live_data: Market data
            confidence: Trade confidence
            
        Returns:
            Strategy name
        """
        volatility = live_data['volatility']
        sentiment = live_data['sentiment']
        
        if confidence > 0.7 and sentiment > 0.7 and volatility < 0.10:
            return 'maximizer'
        elif volatility > 0.10 or live_data['rsi'] < 40:
            return 'scalping'
        else:
            return 'swing'
    
    def train_learning_model(self, epochs: int = 10) -> Dict:
        """
        Train the learning model on trade history
        
        Args:
            epochs: Training epochs
            
        Returns:
            Training results
        """
        logger.info(f"Training learning model on {len(self.trade_history)} trades...")
        result = self.learning_engine.train_on_history(self.trade_history, epochs)
        logger.info(f"Training complete: {result}")
        return result
    
    def export_for_finetuning(self) -> str:
        """
        Export trade history for Llama3 fine-tuning
        
        Returns:
            Path to exported file
        """
        filepath = self.learning_engine.export_for_finetuning(self.trade_history)
        logger.info(f"Exported training data to {filepath}")
        return filepath
    
    def get_status(self) -> Dict:
        """
        Get current bot status
        
        Returns:
            Status dictionary
        """
        learning_insights = self.learning_engine.analyze_learning(self.trade_history)
        risk_metrics = self.risk_manager.get_risk_metrics()
        
        return {
            'mode': self.mode,
            'balance': self.current_balance,
            'starting_balance': self.starting_balance,
            'total_pnl': self.current_balance - self.starting_balance,
            'total_pnl_percent': ((self.current_balance / self.starting_balance) - 1) * 100,
            'daily_pnl': self.daily_pnl,
            'open_positions': len(self.positions),
            'total_trades': len(self.trade_history),
            'wallet': self.wallet.get_public_key(),
            'learning': learning_insights,
            'risk': risk_metrics
        }
    
    def _load_history(self) -> List[Dict]:
        """Load trade history from file"""
        history_file = Path(DATA_DIR) / "trade_history.json"
        
        try:
            if history_file.exists():
                with open(history_file, 'r') as f:
                    history = json.load(f)
                logger.info(f"Loaded {len(history)} trades from history")
                return history
        except Exception as e:
            logger.error(f"Error loading history: {e}")
        
        return []
    
    def _save_history(self):
        """Save trade history to file"""
        history_file = Path(DATA_DIR) / "trade_history.json"
        
        try:
            with open(history_file, 'w') as f:
                json.dump(self.trade_history, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving history: {e}")
    
    def switch_mode(self, new_mode: str):
        """
        Switch between PAPER and REAL mode
        
        Args:
            new_mode: 'PAPER' or 'REAL'
        """
        if new_mode not in ['PAPER', 'REAL']:
            raise ValueError("Mode must be 'PAPER' or 'REAL'")
        
        logger.warning(f"Switching mode from {self.mode} to {new_mode}")
        self.mode = new_mode
    
    def withdraw(self, amount: float, destination: str) -> Dict:
        """
        Withdraw funds from wallet
        
        Args:
            amount: Amount to withdraw
            destination: Destination address
            
        Returns:
            Withdrawal result
        """
        if self.mode != 'REAL':
            logger.warning("Withdrawal only available in REAL mode")
            return {'success': False, 'error': 'not_in_real_mode'}
        
        if amount > self.current_balance:
            logger.error(f"Insufficient balance for withdrawal: ${amount} > ${self.current_balance}")
            return {'success': False, 'error': 'insufficient_balance'}
        
        result = self.wallet.withdraw(amount, destination)
        
        if result.get('success'):
            self.current_balance -= amount
            logger.info(f"Withdrawal successful: ${amount} to {destination}")
        
        return result
