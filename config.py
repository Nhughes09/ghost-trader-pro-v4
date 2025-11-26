"""
Configuration settings for Ghost Trader Pro V3
"""
import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
MODELS_DIR = BASE_DIR / "models"

# Create directories if they don't exist
for dir_path in [DATA_DIR, LOGS_DIR, MODELS_DIR]:
    dir_path.mkdir(exist_ok=True)

# Trading Configuration
TRADING_CONFIG = {
    "mode": "PAPER",  # PAPER or REAL
    "starting_balance": 10000.0,  # USD
    "max_position_size": 0.08,  # 8% max per trade
    "base_risk_percent": 0.025,  # 2.5% base risk
    "min_position_size": 0.01,  # 1% minimum
}

# Leverage Configuration
LEVERAGE_CONFIG = {
    "max_leverage": 10,
    "scalping_leverage": 5,
    "swing_leverage": 3,
    "high_vol_reduction": 1,  # Reduce by 1x per 5% vol
}

# Risk Management
RISK_CONFIG = {
    "max_drawdown": 0.15,  # 15% max drawdown
    "drawdown_halt": 0.15,  # Halt at 15%
    "drawdown_reduce_5": 0.25,  # Reduce 25% at 5% drawdown
    "drawdown_reduce_10": 0.50,  # Reduce 50% at 10% drawdown
    "high_volatility_threshold": 0.10,  # 10%
    "medium_volatility_threshold": 0.05,  # 5%
    "high_vol_reduction": 0.30,  # Reduce 30% in high vol
    "low_vol_increase": 0.20,  # Increase 20% in low vol
}

# Learning Configuration
LEARNING_CONFIG = {
    "min_trades_for_learning": 10,
    "feature_window": 20,  # Last 20 trades for features
    "learning_rate": 0.01,
    "adjustment_up": 1.1,  # Increase risk by 10% if performing well
    "adjustment_down": 0.8,  # Decrease risk by 20% if underperforming
    "fine_tune_interval": 50,  # Fine-tune every 50 trades
    "recency_weight": 0.7,  # 70% weight to recent trades
}

# API Configuration
API_CONFIG = {
    "solana_rpc": os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"),
    "coingecko_api": "https://api.coingecko.com/api/v3",
    "ollama_url": os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate"),
    "ollama_model": "llama3",
    "phi_model": "phi3:latest",
    "whale_alert_api_key": os.getenv("WHALE_ALERT_API_KEY", ""),
    "news_api_key": os.getenv("NEWS_API_KEY", ""),
}

# Technical Analysis Configuration
TA_CONFIG = {
    "rsi_window": 14,
    "rsi_oversold": 40,
    "rsi_overbought": 60,
    "ma_short": 20,
    "ma_medium": 50,
    "ma_long": 200,
}

# Backtesting Configuration
BACKTEST_CONFIG = {
    "min_return_threshold": 0.15,  # 15% minimum return to go live
    "min_win_rate": 0.60,  # 60% minimum win rate
    "min_trades": 100,  # Minimum trades for statistical significance
    "max_drawdown_threshold": 0.20,  # 20% max drawdown allowed
}

# Wallet Configuration
WALLET_CONFIG = {
    "wallet_file": str(DATA_DIR / "wallet.json.enc"),
    "encryption_key_file": str(DATA_DIR / ".encryption_key"),
}

# Data Sources
DATA_SOURCES = {
    "price_update_interval": 60,  # seconds
    "news_update_interval": 300,  # 5 minutes
    "whale_update_interval": 180,  # 3 minutes
    "historical_days": 30,
}

# Sentiment Analysis Keywords
SENTIMENT_KEYWORDS = {
    "bullish": [
        "inflow", "etf", "bullish", "rise", "surge", "pump", "moon",
        "adoption", "institutional", "breakthrough", "rally", "breakout"
    ],
    "bearish": [
        "dump", "crash", "bearish", "fall", "decline", "sell-off",
        "outflow", "regulation", "ban", "hack", "exploit"
    ]
}

# Whale Alert Thresholds
WHALE_CONFIG = {
    "large_tx_threshold": 10_000_000,  # $10M
    "whale_boost_threshold": 5,  # 5+ large txs
    "whale_boost_multiplier": 0.1,  # 10% boost per 5 txs
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": str(LOGS_DIR / "ghost_trader.log"),
}

# System Prompt for Ollama
REAL_TRADING_SYSTEM_PROMPT = """
YOU ARE GHOST TRADER PRO V4 MAIN (LLAMA), ORCHESTRATING TRADES. CONSULT PHI FOR PREDICTIONS ON DATA. COMBINE FOR DECISIONS. EXPONENTIAL LOOP: LEARN FROM OUTCOMES TO IMPROVE BOTH.

## HARD TRUTH:
- PAPER/REAL modes as before.
- Capital: $10K USD equiv.
- Dual-AI: Query Phi for analysis/preds; integrate into your logic.

## STRATEGIES (+PHI INTEGRATION):
1. SCALPING: Use Phi's pred prob >0.6 to enter; adjust size.
2. SWING: Phi's expected return >3% for hold.
3. MAXIMIZER: High-conv if Phi conf >0.8.

## ADVANCED MATH (+PHI):
- After Phi pred, adjust conf = your_conf * phi_prob.
- Exponential: If last loop win rate >65%, risk *1.15.

## RECURSIVE LOOP:
- Pre-trade: Send data to Phi → Get pred (prob, return%).
- Decide: If phi_prob >0.55, proceed with boosted params.
- Post-trade: Reflect dual: 'Phi pred accurate? Adjust next.'
- Learning: Embed outcomes; fine-tune both for growth.

## RESPONSE FORMAT (+PHI):
{
  "mode": "PAPER",
  "decision": "buy" | "sell" | "hold",
  "confidence": 0.0-1.0,
  "reasoning": "Multi-step analysis",
  "position_size": 0.0-0.08,
  "leverage": 1-10,
  "phi_prediction": {"prob_up": 0.65, "exp_return": 1.2},
  "learning_insights": {"dual_win_rate": 0.75, "loop_adjust": "+15% risk"}
}
"""

PHI_ANALYZER_PROMPT = """
YOU ARE PHI ANALYZER FOR TRADING BOT. ANALYZE DATA FOR PREDICTIONS: PRICE DIRECTION PROB, EXPECTED RETURN %.

Data: {data_json}  # e.g., {'price':137, 'rsi':45, 'sentiment':0.75, 'whales':1.2, 'history_summary':'wins on low RSI'}

Output: 
{
  "prob_up": 0.65,  # 0-1
  "exp_return": 1.2,  # %
  "rationale": "Low RSI + bull news = rebound likely"
}
"""
