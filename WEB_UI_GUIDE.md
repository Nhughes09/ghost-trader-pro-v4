# 🌐 Ghost Trader Web UI - Quick Start

## 🚀 Start the Web Dashboard

### Copy & Paste This Command:
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 web_server.py
```

Or use the shortcut:
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && ./start_web.sh
```

## 📊 Access the Dashboard

Once started, open your browser to:
**http://localhost:5000**

The dashboard will automatically open!

---

## 💰 How to Use the Web UI

### 1. **Get Your Wallet Address**
- Click on the "Wallet" card
- Your USDC deposit address is displayed
- Click "📋 Copy Address" to copy it

### 2. **Deposit USDC**
- Send USDC (SPL token) to your wallet address
- Click "💰 Deposit" button
- Enter amount to transfer to trading balance
- Click "Transfer"

### 3. **Start Trading**
- Click "Start Trading" button
- Choose:
  - Starting balance
  - Trading symbol (SOL, BTC, ETH)
  - Trading interval
  - Mock mode (for testing)
- Click "Start"

### 4. **Switch Modes**
- Click "Switch to REAL" to enable real trading
- ⚠️ Requires confirmation
- PAPER mode is safe for testing

### 5. **Withdraw Funds**
- Click "💸 Withdraw" button
- Enter amount
- Enter destination Solana address
- Click "Withdraw"

---

## 🎮 Dashboard Features

### Real-Time Updates
- ✅ Live balance tracking
- ✅ PnL updates
- ✅ Trade notifications
- ✅ Performance metrics

### Trading Control
- ✅ Start/Stop trading
- ✅ Switch PAPER/REAL mode
- ✅ Multi-coin support (SOL, BTC, ETH)
- ✅ Adjustable intervals

### Wallet Management
- ✅ View deposit address
- ✅ Transfer to trading balance
- ✅ Withdraw to external wallet
- ✅ USDC support

### Analytics
- ✅ Balance history chart
- ✅ Recent trades list
- ✅ Win rate tracking
- ✅ Open positions

---

## 🔐 Security Features

- ✅ Encrypted wallet storage
- ✅ PAPER mode default
- ✅ Confirmation for REAL mode
- ✅ Withdrawal confirmations
- ✅ Local-only access (localhost)

---

## 📱 Screenshots

The dashboard includes:
- **Mode Toggle**: Switch between PAPER and REAL
- **Balance Card**: See current balance and PnL
- **Wallet Card**: Deposit address and transfer buttons
- **Performance Card**: Win rate and trade stats
- **Trades List**: Recent trading activity
- **Chart**: Balance history visualization

---

## 🛠️ Advanced Features

### Multi-Coin Trading
The bot can trade:
- **Solana (SOL)** - Default
- **Bitcoin (BTC)**
- **Ethereum (ETH)**
- More coins coming soon!

### USDC Integration
- Deposit USDC to your wallet
- Transfer to trading balance
- Bot trades using USDC
- Withdraw profits in USDC

### Real-Time WebSocket
- Instant trade notifications
- Live balance updates
- No page refresh needed

---

## 🔄 Workflow Example

1. **Start Web UI**: `python3 web_server.py`
2. **Open Browser**: Go to http://localhost:5000
3. **Copy Wallet Address**: Click "Copy Address"
4. **Send USDC**: Transfer USDC to your address
5. **Deposit to Trading**: Click "Deposit", enter amount
6. **Start Trading**: Click "Start Trading", configure settings
7. **Monitor**: Watch live updates on dashboard
8. **Withdraw**: Click "Withdraw" when ready to cash out

---

## ⚠️ Important Notes

### PAPER vs REAL Mode

**PAPER Mode** (Default):
- Simulated trading
- No real money
- Safe for testing
- Full functionality

**REAL Mode**:
- Uses real USDC
- Real trades on blockchain
- Requires confirmation
- Monitor actively!

### Wallet Safety

Your wallet is:
- ✅ Encrypted with AES-128
- ✅ Saved automatically
- ✅ Backed up in `data/` folder
- ✅ Never leaves your computer

### Network

- **Blockchain**: Solana Mainnet
- **Token**: USDC (SPL)
- **DEXes**: Raydium, Jupiter, Orca (coming soon)

---

## 🐛 Troubleshooting

### "Cannot connect to server"
```bash
# Make sure server is running
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 web_server.py
```

### "Port 5000 already in use"
```bash
# Kill existing process
lsof -ti:5000 | xargs kill -9
# Then restart
python3 web_server.py
```

### "Module not found"
```bash
# Install dependencies
pip3 install flask flask-cors flask-socketio python-socketio
```

---

## 📞 Support

- Check browser console (F12) for errors
- Check server logs in terminal
- Review `logs/ghost_trader.log`

---

## 🎉 You're Ready!

**Start the dashboard now:**
```bash
cd /Users/nicholashughes/NEWGROKCRYPTOBOT && python3 web_server.py
```

Then open: **http://localhost:5000**

Happy Trading! 🚀💰
