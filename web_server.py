"""
Web UI Server for Ghost Trader Pro V3
Flask-based dashboard with real-time updates
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import time
import json
from datetime import datetime
from pathlib import Path

from ghost_trader import GhostTrader
from config import DATA_DIR

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ghost-trader-secret-key-change-in-production'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global trader instance
trader = None
trader_thread = None
trading_active = False

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get current bot status"""
    if trader is None:
        return jsonify({
            'initialized': False,
            'message': 'Bot not initialized'
        })
    
    status = trader.get_status()
    status['initialized'] = True
    status['trading_active'] = trading_active
    
    return jsonify(status)

@app.route('/api/wallet/address')
def get_wallet_address():
    """Get wallet deposit address"""
    if trader is None:
        return jsonify({'error': 'Bot not initialized'}), 400
    
    return jsonify({
        'address': trader.wallet.get_public_key(),
        'network': 'Solana Mainnet',
        'token': 'USDC (SPL)'
    })

@app.route('/api/wallet/balance')
def get_wallet_balance():
    """Get wallet USDC balance"""
    if trader is None:
        return jsonify({'error': 'Bot not initialized'}), 400
    
    # In real implementation, query Solana blockchain
    balance = trader.wallet.get_balance()
    
    return jsonify({
        'balance': balance,
        'trading_balance': trader.current_balance,
        'available_to_transfer': balance
    })

@app.route('/api/transfer', methods=['POST'])
def transfer_to_trading():
    """Transfer USDC from wallet to trading balance"""
    if trader is None:
        return jsonify({'error': 'Bot not initialized'}), 400
    
    data = request.json
    amount = float(data.get('amount', 0))
    
    if amount <= 0:
        return jsonify({'error': 'Invalid amount'}), 400
    
    # In real implementation, this would:
    # 1. Check wallet balance
    # 2. Transfer USDC to trading account
    # 3. Update trading balance
    
    trader.current_balance += amount
    
    return jsonify({
        'success': True,
        'new_trading_balance': trader.current_balance,
        'message': f'Transferred ${amount:.2f} to trading balance'
    })

@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    """Withdraw USDC to external address"""
    if trader is None:
        return jsonify({'error': 'Bot not initialized'}), 400
    
    data = request.json
    amount = float(data.get('amount', 0))
    destination = data.get('destination', '')
    
    if amount <= 0:
        return jsonify({'error': 'Invalid amount'}), 400
    
    if not destination:
        return jsonify({'error': 'Destination address required'}), 400
    
    if amount > trader.current_balance:
        return jsonify({'error': 'Insufficient balance'}), 400
    
    # Withdraw from trading balance
    result = trader.withdraw(amount, destination)
    
    return jsonify(result)

@app.route('/api/mode', methods=['POST'])
def set_mode():
    """Switch between PAPER and REAL mode"""
    if trader is None:
        return jsonify({'error': 'Bot not initialized'}), 400
    
    data = request.json
    new_mode = data.get('mode', 'PAPER')
    
    if new_mode not in ['PAPER', 'REAL']:
        return jsonify({'error': 'Invalid mode'}), 400
    
    trader.switch_mode(new_mode)
    
    return jsonify({
        'success': True,
        'mode': trader.mode,
        'message': f'Switched to {new_mode} mode'
    })

@app.route('/api/start', methods=['POST'])
def start_trading():
    """Start the trading bot"""
    global trader, trader_thread, trading_active
    
    data = request.json
    config = {
        'starting_balance': float(data.get('balance', 10000)),
        'mode': data.get('mode', 'PAPER'),
        'symbol': data.get('symbol', 'solana'),
        'interval': int(data.get('interval', 300)),
        'mock_mode': data.get('mock_mode', False)
    }
    
    # Initialize trader if not exists
    if trader is None:
        trader = GhostTrader(
            starting_balance=config['starting_balance'],
            mode=config['mode'],
            mock_mode=config['mock_mode']
        )
    
    # Start trading thread
    if not trading_active:
        trading_active = True
        trader_thread = threading.Thread(
            target=trading_loop,
            args=(config['symbol'], config['interval'])
        )
        trader_thread.daemon = True
        trader_thread.start()
    
    return jsonify({
        'success': True,
        'message': 'Trading started',
        'config': config
    })

@app.route('/api/stop', methods=['POST'])
def stop_trading():
    """Stop the trading bot"""
    global trading_active
    
    trading_active = False
    
    if trader:
        trader._save_history()
    
    return jsonify({
        'success': True,
        'message': 'Trading stopped'
    })

@app.route('/api/trades')
def get_trades():
    """Get trade history"""
    if trader is None:
        return jsonify([])
    
    # Return last 50 trades
    trades = trader.trade_history[-50:]
    return jsonify(trades)

@app.route('/api/positions')
def get_positions():
    """Get open positions"""
    if trader is None:
        return jsonify([])
    
    positions = []
    for symbol, pos in trader.positions.items():
        positions.append({
            'symbol': symbol,
            'entry_price': pos['entry_price'],
            'position_size': pos['position_size'],
            'leverage': pos['leverage'],
            'strategy': pos['strategy'],
            'confidence': pos['confidence'],
            'entry_time': pos['entry_time'].isoformat() if hasattr(pos['entry_time'], 'isoformat') else str(pos['entry_time'])
        })
    
    return jsonify(positions)

def trading_loop(symbol, interval):
    """Background trading loop"""
    global trading_active
    
    while trading_active:
        try:
            # Run trading cycle
            result = trader.run_trading_cycle(symbol)
            
            # Emit update to connected clients
            socketio.emit('trade_update', {
                'timestamp': datetime.now().isoformat(),
                'action': result.get('action'),
                'status': trader.get_status(),
                # AI thinking details
                'phi_prob': result.get('phi_prob'),
                'reasoning': result.get('reasoning'),
                'confidence': result.get('confidence')
            })
            
            # Wait for next cycle
            time.sleep(interval)
            
        except Exception as e:
            print(f"Error in trading loop: {e}")
            socketio.emit('error', {'message': str(e)})
            time.sleep(interval)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    if trader:
        emit('status_update', trader.get_status())

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

if __name__ == '__main__':
    print("\n" + "="*70)
    print(" " * 15 + "🤖 GHOST TRADER PRO V4 (DUAL-AI)")
    print("="*70)
    print("\n🚀 Starting web server...")
    print("📊 Dashboard will open at: http://localhost:8081")
    print("🔒 Press Ctrl+C to stop\n")
    
    socketio.run(app, host='0.0.0.0', port=8081, debug=False)
