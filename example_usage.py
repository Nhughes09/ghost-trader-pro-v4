"""
Example Usage of Ghost Trader Pro V3
Demonstrates how to use the trading bot
"""
import logging
from ghost_trader import GhostTrader
from backtester import Backtester, run_all_strategies

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def example_paper_trading():
    """
    Example: Run bot in paper trading mode
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Paper Trading")
    print("="*60 + "\n")
    
    # Initialize trader in paper mode with mock data
    trader = GhostTrader(
        starting_balance=10000,
        mode='PAPER',
        mock_mode=True
    )
    
    # Get initial status
    status = trader.get_status()
    print(f"Initial Balance: ${status['balance']:,.2f}")
    print(f"Mode: {status['mode']}")
    print(f"Wallet: {status['wallet']}")
    
    # Run a few trading cycles
    print("\nRunning 3 trading cycles...\n")
    
    for i in range(3):
        print(f"\n--- Cycle {i+1} ---")
        result = trader.run_trading_cycle('solana')
        
        if result.get('action') in ['buy', 'sell']:
            print(f"Action: {result['action'].upper()}")
            if 'pnl' in result:
                print(f"PnL: ${result['pnl']:+,.2f}")
    
    # Final status
    final_status = trader.get_status()
    print(f"\n{'='*60}")
    print("FINAL STATUS")
    print(f"{'='*60}")
    print(f"Final Balance: ${final_status['balance']:,.2f}")
    print(f"Total PnL: ${final_status['total_pnl']:+,.2f} ({final_status['total_pnl_percent']:+.2f}%)")
    print(f"Total Trades: {final_status['total_trades']}")
    print(f"Win Rate: {final_status['learning']['win_rate']:.1%}")
    print(f"Open Positions: {final_status['open_positions']}")


def example_backtesting():
    """
    Example: Run backtests on historical data
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Backtesting")
    print("="*60 + "\n")
    
    # Run single strategy backtest
    backtester = Backtester(starting_balance=10000)
    
    print("Running RSI strategy backtest...")
    result = backtester.run_backtest(
        symbol='solana',
        days=30,
        strategy='rsi'
    )
    
    if 'metrics' in result:
        m = result['metrics']
        print(f"\nResults:")
        print(f"  Total Return: {m['total_return']:+.2f}%")
        print(f"  Win Rate: {m['win_rate']:.1%}")
        print(f"  Total Trades: {m['total_trades']}")
        print(f"  Sharpe Ratio: {m['sharpe_ratio']:.2f}")
        print(f"  Meets Threshold: {result['meets_threshold']}")


def example_strategy_comparison():
    """
    Example: Compare all strategies
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: Strategy Comparison")
    print("="*60 + "\n")
    
    # Run all strategies
    results = run_all_strategies('solana', 30)
    
    # Find best strategy
    best_strategy = None
    best_return = -float('inf')
    
    for strategy, result in results.items():
        if 'metrics' in result:
            ret = result['metrics']['total_return']
            if ret > best_return:
                best_return = ret
                best_strategy = strategy
    
    print(f"\n{'='*60}")
    print(f"Best Strategy: {best_strategy.upper()}")
    print(f"Return: {best_return:+.2f}%")
    print(f"{'='*60}")


def example_learning_and_training():
    """
    Example: Train learning model
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Learning & Training")
    print("="*60 + "\n")
    
    # Initialize trader
    trader = GhostTrader(mock_mode=True)
    
    # Run some trades to build history
    print("Building trade history...")
    for i in range(20):
        trader.run_trading_cycle('solana')
    
    # Train learning model
    print("\nTraining learning model...")
    training_result = trader.train_learning_model(epochs=10)
    print(f"Training Loss: {training_result['loss']:.4f}")
    
    # Export for fine-tuning
    print("\nExporting for Llama3 fine-tuning...")
    export_path = trader.export_for_finetuning()
    print(f"Exported to: {export_path}")
    
    # Get learning insights
    status = trader.get_status()
    learning = status['learning']
    print(f"\nLearning Insights:")
    print(f"  Win Rate: {learning['win_rate']:.1%}")
    print(f"  Predicted PnL: {learning.get('pred_pnl', 0):.2f}%")
    print(f"  Risk Adjustment: {learning['adjustment']:.2f}x")
    print(f"  {learning['insights']}")


def example_risk_management():
    """
    Example: Demonstrate risk management
    """
    print("\n" + "="*60)
    print("EXAMPLE 5: Risk Management")
    print("="*60 + "\n")
    
    trader = GhostTrader(starting_balance=10000, mock_mode=True)
    
    status = trader.get_status()
    risk = status['risk']
    
    print(f"Risk Metrics:")
    print(f"  Current Drawdown: {risk['current_drawdown']:.1%}")
    print(f"  Peak Balance: ${risk['peak_balance']:,.2f}")
    print(f"  Drawdown Multiplier: {risk['drawdown_multiplier']:.2f}x")
    print(f"  Should Halt: {risk['should_halt']}")


def example_mode_switching():
    """
    Example: Switch between paper and real mode
    """
    print("\n" + "="*60)
    print("EXAMPLE 6: Mode Switching")
    print("="*60 + "\n")
    
    trader = GhostTrader(mode='PAPER', mock_mode=True)
    
    print(f"Current Mode: {trader.mode}")
    
    # Run backtest to validate
    print("\nRunning validation backtest...")
    backtester = Backtester()
    result = backtester.run_backtest('solana', 30, 'hybrid')
    
    if result.get('meets_threshold'):
        print("✓ Backtest passed thresholds!")
        print("\nSwitching to REAL mode...")
        trader.switch_mode('REAL')
        print(f"New Mode: {trader.mode}")
    else:
        print("✗ Backtest did not meet thresholds")
        print("Staying in PAPER mode for more testing")


def example_withdrawal():
    """
    Example: Withdraw funds
    """
    print("\n" + "="*60)
    print("EXAMPLE 7: Withdrawal")
    print("="*60 + "\n")
    
    trader = GhostTrader(mode='REAL', mock_mode=True)
    
    # Simulate some profits
    trader.current_balance = 12500
    
    print(f"Current Balance: ${trader.current_balance:,.2f}")
    
    # Withdraw profits
    withdrawal_amount = 2000
    destination = "YourSolanaAddressHere"
    
    print(f"\nWithdrawing ${withdrawal_amount} to {destination}...")
    
    result = trader.withdraw(withdrawal_amount, destination)
    
    if result.get('success'):
        print("✓ Withdrawal successful!")
        print(f"New Balance: ${trader.current_balance:,.2f}")
    else:
        print(f"✗ Withdrawal failed: {result.get('error')}")


def main():
    """
    Run all examples
    """
    print("\n" + "="*70)
    print(" " * 15 + "GHOST TRADER PRO V3 - EXAMPLES")
    print("="*70)
    
    examples = [
        ("Paper Trading", example_paper_trading),
        ("Backtesting", example_backtesting),
        ("Strategy Comparison", example_strategy_comparison),
        ("Learning & Training", example_learning_and_training),
        ("Risk Management", example_risk_management),
        ("Mode Switching", example_mode_switching),
        ("Withdrawal", example_withdrawal)
    ]
    
    for name, func in examples:
        try:
            func()
        except Exception as e:
            logger.error(f"Error in {name}: {e}", exc_info=True)
        
        input("\nPress Enter to continue to next example...")
    
    print("\n" + "="*70)
    print(" " * 20 + "ALL EXAMPLES COMPLETE")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
