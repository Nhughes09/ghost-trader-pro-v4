import logging
import json
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, List, Optional
from config import LEARNING_CONFIG, DATA_DIR, MODELS_DIR

logger = logging.getLogger(__name__)

class LearningEmbedder(nn.Module):
    """Neural network for embedding trade features and predicting PnL"""
    def __init__(self, input_dim=6):
        super().__init__()
        self.fc = nn.Linear(input_dim, 16)
        self.relu = nn.ReLU()
        self.fc_out = nn.Linear(16, 1)

    def forward(self, x):
        x = self.relu(self.fc(x))
        return self.fc_out(x)

class LearningEngine:
    """
    Manages the exponential learning loop using PyTorch
    """
    
    def __init__(self):
        self.model_path = MODELS_DIR / "learning_embedder.pt"
        self.embedder = LearningEmbedder()
        self.optimizer = torch.optim.Adam(self.embedder.parameters(), lr=LEARNING_CONFIG['learning_rate'])
        self.criterion = nn.MSELoss()
        
        # Load existing model if available
        self._load_model()
        
    def _load_model(self):
        """Load trained model from disk"""
        if self.model_path.exists():
            try:
                self.embedder.load_state_dict(torch.load(self.model_path))
                self.embedder.eval()
                logger.info("Loaded existing learning model")
            except Exception as e:
                logger.error(f"Error loading model: {e}")
    
    def _save_model(self):
        """Save model to disk"""
        try:
            torch.save(self.embedder.state_dict(), self.model_path)
            logger.info("Saved learning model")
        except Exception as e:
            logger.error(f"Error saving model: {e}")

    def analyze_learning(self, trade_history: List[Dict]) -> Dict:
        """
        Analyze trade history to generate learning insights
        """
        if len(trade_history) < LEARNING_CONFIG['min_trades_for_learning']:
            return {
                "dual_win_rate": 0.5,
                "pred_pnl": 0.0,
                "adjustment": 1.0,
                "insights": "Insufficient data for learning (need 10+ trades)"
            }
            
        df = pd.DataFrame(trade_history)
        
        # Calculate dual win rate (where Phi prediction matched outcome)
        if 'phi_prob' in df.columns:
            phi_accurate = ((df['pnl'] > 0) & (df['phi_prob'] > 0.5)) | \
                          ((df['pnl'] < 0) & (df['phi_prob'] < 0.5))
            dual_win_rate = phi_accurate.mean()
        else:
            dual_win_rate = (df['pnl'] > 0).mean()
            
        # Predict PnL using Embedder
        try:
            # Extract features: rsi, vol, sentiment, whales, confidence, phi_prob
            # Handle missing columns safely
            features_list = []
            for _, row in df.tail(20).iterrows():
                ext = row.get('external_data', {})
                if isinstance(ext, str): ext = json.loads(ext) # Handle stringified json
                
                feat = [
                    float(ext.get('rsi', 50)),
                    0.05, # Default vol if missing
                    float(ext.get('sentiment', 0.5)),
                    float(ext.get('whales', 0)), # whale_factor might be in external_data
                    float(row.get('confidence', 0.5)),
                    float(row.get('phi_prob', 0.5))
                ]
                features_list.append(feat)
                
            if features_list:
                features = torch.tensor(features_list, dtype=torch.float32)
                with torch.no_grad():
                    pred_pnl = self.embedder(features).mean().item()
            else:
                pred_pnl = 0.0
                
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            pred_pnl = 0.0

        # Calculate adjustment factor
        recent_pnl = df['pnl'].tail(10).mean() if not df.empty else 0
        
        if pred_pnl > recent_pnl and dual_win_rate > 0.6:
            adjustment = LEARNING_CONFIG['adjustment_up']
        elif dual_win_rate < 0.4:
            adjustment = LEARNING_CONFIG['adjustment_down']
        else:
            adjustment = 1.0
            
        return {
            "dual_win_rate": float(dual_win_rate),
            "pred_pnl": float(pred_pnl),
            "adjustment": float(adjustment),
            "insights": f"Dual Win Rate: {dual_win_rate:.2f}, Pred PnL: {pred_pnl:.2f}%"
        }

    def update_model(self, trade_history: List[Dict]):
        """
        Train the model on new trade data
        """
        if len(trade_history) < LEARNING_CONFIG['min_trades_for_learning']:
            return
            
        try:
            df = pd.DataFrame(trade_history)
            features_list = []
            targets_list = []
            
            for _, row in df.iterrows():
                ext = row.get('external_data', {})
                if isinstance(ext, str): ext = json.loads(ext)
                
                feat = [
                    float(ext.get('rsi', 50)),
                    0.05,
                    float(ext.get('sentiment', 0.5)),
                    float(ext.get('whales', 0)),
                    float(row.get('confidence', 0.5)),
                    float(row.get('phi_prob', 0.5))
                ]
                features_list.append(feat)
                targets_list.append([float(row.get('pnl', 0))])
            
            X = torch.tensor(features_list, dtype=torch.float32)
            y = torch.tensor(targets_list, dtype=torch.float32)
            
            # Training step
            self.embedder.train()
            self.optimizer.zero_grad()
            outputs = self.embedder(X)
            loss = self.criterion(outputs, y)
            loss.backward()
            self.optimizer.step()
            
            self._save_model()
            logger.info(f"Updated learning model. Loss: {loss.item():.4f}")
            
        except Exception as e:
            logger.error(f"Training error: {e}")
