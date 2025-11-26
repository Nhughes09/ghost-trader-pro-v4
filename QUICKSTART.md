# 🚀 Ghost Trader Pro V3 - Quick Start Guide

## ✅ Copy & Paste Commands for Terminal

### Option 1: Simple Start (Recommended)
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && ./start.sh
```

### Option 2: Direct Python Start
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 start_trader.py
```

### Option 3: One-Line Start (Copy This!)
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 start_trader.py
```

---

## 🔒 Wallet Safety - GUARANTEED

Your wallet is **automatically saved** in multiple places:

### 1. **On Creation** ✅
- Wallet created and encrypted immediately
- Saved to: `data/wallet.json.enc`
- Encryption key: `data/.encryption_key`

### 2. **After Every Trade** ✅
- Trade history saved automatically
- Wallet state preserved
- Balance updated

### 3. **On Shutdown** ✅
- Graceful shutdown handler (Ctrl+C)
- Saves all state before exit
- Shows final balance

### 4. **On Restart** ✅
- Loads existing wallet automatically
- Restores trade history
- Continues from last balance

**You CANNOT lose your wallet** - it's saved immediately and after every action!

---

## 📋 Interactive Setup

When you run the bot, you'll be asked:

1. **Trading Mode**:
   - `1` = PAPER (simulated - safe for testing)
   - `2` = REAL (live trading - requires confirmation)

2. **Starting Balance**:
   - Default: $10,000
   - Enter any amount

3. **Trading Interval**:
   - `1` = Every 1 minute (fast testing)
   - `2` = Every 5 minutes (recommended)
   - `3` = Every 15 minutes (conservative)
   - `4` = Every 1 hour (long-term)

4. **Trading Symbol**:
   - Default: solana
   - Or enter: bitcoin, ethereum, etc.

5. **Mock Mode**:
   - `n` = Use real APIs (recommended)
   - `y` = Use mock data (testing only)

---

## 🛑 How to Stop Safely

**Press `Ctrl+C`** - The bot will:
1. Save all trade history
2. Save wallet state
3. Show final balance
4. Exit gracefully

**NEVER force quit** (don't close terminal window directly)

---

## 📊 What You'll See

```
🤖 GHOST TRADER PRO V3 🤖
============================================================

CYCLE #1 - 2025-11-25 18:30:00
============================================================
Fetching live market data...
Analyzing learning insights...
Querying AI for trading decision...

AI Decision: BUY (confidence: 0.75)
Reasoning: RSI oversold + bullish sentiment + whale accumulation

✅ OPENED POSITION
   Entry: $137.38
   Size: $400.00
   Leverage: 5x
   Strategy: scalping

📊 Current Status:
   Balance: $10,000.00
   Total PnL: $+0.00 (+0.00%)
   Open Positions: 1
   Total Trades: 0

💾 State saved successfully

⏳ Waiting 300s until next cycle...
```

---

## 📁 Important Files

### Your Data (NEVER DELETE THESE!)
- `data/wallet.json.enc` - Your encrypted wallet
- `data/.encryption_key` - Encryption key (BACKUP THIS!)
- `data/trade_history.json` - All your trades

### Logs
- `logs/ghost_trader.log` - Full trading log

### Models
- `models/learning_model.pt` - Trained AI model

---

## 🔐 Backup Your Wallet

**IMPORTANT**: Backup these files to a safe location:

```bash
# Create backup
cp -r /Users/nicholashughes/NEWGROKCRYPTOBOT/data ~/Desktop/ghost_trader_backup_$(date +%Y%m%d)
```

Store the backup on:
- External drive
- Cloud storage (encrypted)
- USB stick

---

## 🚨 Safety Features

### Automatic Protections:
- ✅ Wallet encrypted with AES-128
- ✅ Auto-save after every trade
- ✅ Graceful shutdown handling
- ✅ Drawdown protection (halts at 15%)
- ✅ Position size limits (max 8%)
- ✅ Leverage limits (max 10x)

### Manual Safety:
- ✅ PAPER mode default
- ✅ REAL mode requires confirmation
- ✅ All trades logged
- ✅ Balance tracking

---

## 📈 Example Session

```bash
# Start the bot
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 start_trader.py

# Select options:
# Mode: 1 (PAPER)
# Balance: 10000
# Interval: 2 (5 minutes)
# Symbol: solana
# Mock: n (real data)

# Bot runs...
# Press Ctrl+C when done

# Output shows:
# ✅ Trade history saved
# ✅ Final Balance: $10,250.00
# ✅ Total PnL: $+250.00 (+2.50%)
# 👋 Ghost Trader stopped safely
```

---

## 🔄 Restart After Stopping

Just run the same command again:

```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 start_trader.py
```

The bot will:
- ✅ Load your existing wallet
- ✅ Load trade history
- ✅ Continue from last balance
- ✅ Use learning from previous trades

---

## 💡 Pro Tips

### For Testing:
1. Use PAPER mode first
2. Use 1-minute intervals
3. Watch for 1-2 hours
4. Check logs for errors

### For Real Trading:
1. Test in PAPER for 24+ hours
2. Run backtests first
3. Start with small balance
4. Use 5-15 minute intervals
5. Monitor actively

### For Learning:
1. Let it run for 50+ trades
2. Train model: `python3 -c "from ghost_trader import GhostTrader; t = GhostTrader(); t.train_learning_model()"`
3. Export data: `python3 -c "from ghost_trader import GhostTrader; t = GhostTrader(); t.export_for_finetuning()"`

---

## ❓ Troubleshooting

### "Command not found: python3"
```bash
# Use python instead
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python start_trader.py
```

### "Module not found"
```bash
# Install dependencies
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && pip3 install -r requirements.txt
```

### "Permission denied"
```bash
# Make script executable
chmod +x /Users/nicholashughes/NEWGROKCRYPTOBOT/start.sh
```

### Bot not making trades
- Check logs: `tail -f logs/ghost_trader.log`
- Verify market conditions (RSI, sentiment)
- Try different interval or symbol

---

## 📞 Support

Check these files for help:
- [README.md](file:///Users/nicholashughes/NEWGROKCRYPTOBOT/README.md) - Full documentation
- [example_usage.py](file:///Users/nicholashughes/NEWGROKCRYPTOBOT/example_usage.py) - Code examples
- `logs/ghost_trader.log` - Error logs

---

## ⚠️ Final Reminder

**PAPER MODE FIRST!**
- Test thoroughly before using real money
- Understand the risks
- Never invest more than you can afford to lose
- Monitor your positions
- Backup your wallet files

**Your wallet is safe** - it's encrypted and auto-saved! 🔒

---

**Ready to start? Copy and paste this:**

```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 start_trader.py
```

🚀 **Happy Trading!**
