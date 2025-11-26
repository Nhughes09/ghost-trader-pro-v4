#!/usr/bin/env python3
"""
Ghost Trader Pro V3 - Production Startup Script
Run this to start the trading bot with automatic wallet persistence
"""
import os
import sys
import time
import signal
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ghost_trader import GhostTrader
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/ghost_trader.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global trader instance for graceful shutdown
trader = None
running = True

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    global running
    logger.info("\n\n🛑 Shutdown signal received. Saving state...")
    running = False
    
    if trader:
        # Save final state
        trader._save_history()
        logger.info("✅ Trade history saved")
        
        # Show final status
        status = trader.get_status()
        logger.info(f"\n{'='*60}")
        logger.info("FINAL STATUS")
        logger.info(f"{'='*60}")
        logger.info(f"Balance: ${status['balance']:,.2f}")
        logger.info(f"Total PnL: ${status['total_pnl']:+,.2f} ({status['total_pnl_percent']:+.2f}%)")
        logger.info(f"Total Trades: {status['total_trades']}")
        logger.info(f"Win Rate: {status['learning']['win_rate']:.1%}")
        logger.info(f"Open Positions: {status['open_positions']}")
        logger.info(f"{'='*60}\n")
    
    logger.info("👋 Ghost Trader stopped safely. Wallet and history preserved.\n")
    sys.exit(0)

def main():
    """Main trading loop"""
    global trader, running
    
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("\n" + "="*70)
    print(" " * 15 + "🤖 GHOST TRADER PRO V3 🤖")
    print("="*70 + "\n")
    
    # Configuration
    print("📋 CONFIGURATION:")
    print("-" * 70)
    
    # Ask for mode
    print("\nSelect trading mode:")
    print("  1. PAPER (Simulated trading - RECOMMENDED)")
    print("  2. REAL (Live trading with real funds - USE WITH CAUTION)")
    
    mode_choice = input("\nEnter choice (1 or 2) [default: 1]: ").strip() or "1"
    mode = "REAL" if mode_choice == "2" else "PAPER"
    
    # Confirm if REAL mode
    if mode == "REAL":
        print("\n⚠️  WARNING: You selected REAL trading mode!")
        print("   This will use REAL cryptocurrency and REAL money.")
        print("   Make sure you have:")
        print("   - Tested thoroughly in PAPER mode")
        print("   - Run successful backtests")
        print("   - Understand the risks")
        
        confirm = input("\nType 'I UNDERSTAND THE RISKS' to continue: ").strip()
        if confirm != "I UNDERSTAND THE RISKS":
            print("\n❌ Real trading cancelled. Switching to PAPER mode for safety.")
            mode = "PAPER"
    
    # Ask for starting balance
    default_balance = 10000
    balance_input = input(f"\nStarting balance in USD [default: {default_balance}]: ").strip()
    starting_balance = float(balance_input) if balance_input else default_balance
    
    # Ask for trading interval
    print("\nTrading cycle interval:")
    print("  1. Fast (every 1 minute) - For testing")
    print("  2. Normal (every 5 minutes) - Recommended")
    print("  3. Slow (every 15 minutes) - Conservative")
    print("  4. Very Slow (every 1 hour) - Long-term")
    
    interval_choice = input("\nEnter choice (1-4) [default: 2]: ").strip() or "2"
    intervals = {"1": 60, "2": 300, "3": 900, "4": 3600}
    interval_seconds = intervals.get(interval_choice, 300)
    
    # Ask for symbol
    symbol = input("\nTrading symbol [default: solana]: ").strip() or "solana"
    
    # Ask for mock mode (for testing without real APIs)
    mock_input = input("\nUse mock data for testing? (y/n) [default: n]: ").strip().lower()
    mock_mode = mock_input == 'y'
    
    print("\n" + "="*70)
    print("STARTING CONFIGURATION:")
    print("-" * 70)
    print(f"Mode: {mode}")
    print(f"Starting Balance: ${starting_balance:,.2f}")
    print(f"Trading Interval: {interval_seconds}s ({interval_seconds//60} minutes)")
    print(f"Symbol: {symbol}")
    print(f"Mock Mode: {mock_mode}")
    print("="*70 + "\n")
    
    # Initialize trader
    logger.info("Initializing Ghost Trader...")
    
    try:
        trader = GhostTrader(
            starting_balance=starting_balance,
            mode=mode,
            mock_mode=mock_mode
        )
        
        # Show initial status
        status = trader.get_status()
        logger.info(f"\n{'='*60}")
        logger.info("INITIAL STATUS")
        logger.info(f"{'='*60}")
        logger.info(f"Mode: {status['mode']}")
        logger.info(f"Balance: ${status['balance']:,.2f}")
        logger.info(f"Wallet: {status['wallet']}")
        logger.info(f"Previous Trades: {status['total_trades']}")
        if status['total_trades'] > 0:
            logger.info(f"Historical Win Rate: {status['learning']['win_rate']:.1%}")
        logger.info(f"{'='*60}\n")
        
        logger.info("✅ Ghost Trader initialized successfully!")
        logger.info(f"💾 Wallet saved to: data/wallet.json.enc")
        logger.info(f"📊 Trade history: data/trade_history.json")
        logger.info(f"📝 Logs: logs/ghost_trader.log")
        logger.info("\n🚀 Starting trading loop...")
        logger.info("   Press Ctrl+C to stop safely\n")
        
        # Trading loop
        cycle_count = 0
        
        while running:
            cycle_count += 1
            
            logger.info(f"\n{'='*60}")
            logger.info(f"CYCLE #{cycle_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"{'='*60}")
            
            try:
                # Run trading cycle
                result = trader.run_trading_cycle(symbol)
                
                # Show result
                if result.get('action') == 'buy':
                    logger.info("✅ OPENED POSITION")
                    if 'position' in result:
                        pos = result['position']
                        logger.info(f"   Entry: ${pos['entry_price']:.2f}")
                        logger.info(f"   Size: ${pos['position_size']:.2f}")
                        logger.info(f"   Leverage: {pos['leverage']}x")
                        logger.info(f"   Strategy: {pos['strategy']}")
                
                elif result.get('action') == 'sell':
                    logger.info("✅ CLOSED POSITION")
                    if 'pnl' in result:
                        logger.info(f"   PnL: ${result['pnl']:+,.2f} ({result['pnl_percent']:+.2f}%)")
                
                else:
                    logger.info("⏸️  HOLD - No action taken")
                
                # Show current status
                status = trader.get_status()
                logger.info(f"\n📊 Current Status:")
                logger.info(f"   Balance: ${status['balance']:,.2f}")
                logger.info(f"   Total PnL: ${status['total_pnl']:+,.2f} ({status['total_pnl_percent']:+.2f}%)")
                logger.info(f"   Open Positions: {status['open_positions']}")
                logger.info(f"   Total Trades: {status['total_trades']}")
                if status['total_trades'] > 0:
                    logger.info(f"   Win Rate: {status['learning']['win_rate']:.1%}")
                
                # Auto-save after each cycle
                trader._save_history()
                logger.info("\n💾 State saved successfully")
                
            except Exception as e:
                logger.error(f"❌ Error in trading cycle: {e}", exc_info=True)
                logger.info("Continuing to next cycle...")
            
            # Wait for next cycle
            if running:
                logger.info(f"\n⏳ Waiting {interval_seconds}s until next cycle...")
                logger.info(f"   Next cycle at: {datetime.fromtimestamp(time.time() + interval_seconds).strftime('%H:%M:%S')}")
                
                # Sleep in small intervals to allow quick shutdown
                for _ in range(interval_seconds):
                    if not running:
                        break
                    time.sleep(1)
        
    except KeyboardInterrupt:
        # This should be caught by signal handler, but just in case
        signal_handler(None, None)
    
    except Exception as e:
        logger.error(f"\n❌ Fatal error: {e}", exc_info=True)
        logger.info("\n💾 Attempting to save state before exit...")
        if trader:
            try:
                trader._save_history()
                logger.info("✅ State saved successfully")
            except:
                logger.error("❌ Could not save state")
        sys.exit(1)

if __name__ == "__main__":
    main()
