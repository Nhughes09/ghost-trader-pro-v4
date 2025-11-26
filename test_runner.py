"""
Simple Test Runner for Ghost Trader Pro V3
Quick validation of core functionality
"""
import sys
import logging

# Suppress verbose logging for tests
logging.basicConfig(level=logging.WARNING)

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        import config
        import technical_analysis
        import data_fetcher
        import learning_engine
        import risk_manager
        import wallet_manager
        import ollama_client
        import ghost_trader
        import backtester
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_technical_analysis():
    """Test technical analysis calculations"""
    print("\nTesting technical analysis...")
    try:
        from technical_analysis import TechnicalAnalysis
        import numpy as np
        
        ta = TechnicalAnalysis()
        
        # Test RSI
        prices = np.array([100, 102, 101, 103, 105, 104, 106, 108, 107, 109, 
                          111, 110, 112, 114, 113, 115])
        rsi = ta.compute_rsi(prices)
        assert 0 <= rsi <= 100, "RSI out of range"
        
        # Test SMA
        sma = ta.compute_sma(prices, 5)
        assert sma > 0, "SMA calculation failed"
        
        # Test signal generation
        signal, indicators = ta.generate_signal(prices)
        assert signal in ['buy', 'sell', 'hold'], "Invalid signal"
        
        print(f"✓ TA tests passed (RSI: {rsi:.1f}, Signal: {signal})")
        return True
    except Exception as e:
        print(f"✗ TA test failed: {e}")
        return False


def test_data_fetcher():
    """Test data fetching in mock mode"""
    print("\nTesting data fetcher...")
    try:
        from data_fetcher import DataFetcher
        
        fetcher = DataFetcher(mock_mode=True)
        
        # Test price data
        price_data = fetcher.fetch_price_data('solana')
        assert 'price' in price_data, "Missing price data"
        assert price_data['price'] > 0, "Invalid price"
        
        # Test historical data
        hist = fetcher.fetch_historical_data('solana', 30)
        assert len(hist) > 0, "No historical data"
        
        # Test live data
        live = fetcher.fetch_live_data('solana')
        assert 'sentiment' in live, "Missing sentiment"
        assert 'ta_signal' in live, "Missing TA signal"
        
        print(f"✓ Data fetcher tests passed (Price: ${live['price']:.2f}, Signal: {live['ta_signal']})")
        return True
    except Exception as e:
        print(f"✗ Data fetcher test failed: {e}")
        return False


def test_learning_engine():
    """Test learning engine"""
    print("\nTesting learning engine...")
    try:
        from learning_engine import LearningEngine
        
        engine = LearningEngine()
        
        # Test with mock trade history
        mock_trades = [
            {'rsi': 35, 'volatility': 0.05, 'sentiment': 0.7, 
             'whale_factor': 1.1, 'confidence': 0.8, 'pnl': 50, 'pnl_percent': 2.5},
            {'rsi': 65, 'volatility': 0.08, 'sentiment': 0.4, 
             'whale_factor': 1.0, 'confidence': 0.6, 'pnl': -20, 'pnl_percent': -1.0},
        ] * 10  # 20 trades
        
        # Test analysis
        insights = engine.analyze_learning(mock_trades)
        assert 'win_rate' in insights, "Missing win rate"
        assert 0 <= insights['win_rate'] <= 1, "Invalid win rate"
        
        print(f"✓ Learning engine tests passed (Win Rate: {insights['win_rate']:.1%})")
        return True
    except Exception as e:
        print(f"✗ Learning engine test failed: {e}")
        return False


def test_risk_manager():
    """Test risk management"""
    print("\nTesting risk manager...")
    try:
        from risk_manager import RiskManager
        
        rm = RiskManager(starting_balance=10000)
        
        # Test position sizing
        pos_size, risk_pct = rm.calculate_position_size(
            balance=10000,
            confidence=0.7,
            opportunity_score=0.8,
            volatility=0.05,
            sentiment=0.6,
            whale_factor=1.1,
            win_rate=0.65
        )
        
        assert pos_size > 0, "Invalid position size"
        assert 0 < risk_pct <= 0.08, "Risk percent out of range"
        
        # Test leverage
        leverage = rm.calculate_leverage('scalping', 0.7, 0.05)
        assert 1 <= leverage <= 10, "Leverage out of range"
        
        print(f"✓ Risk manager tests passed (Position: ${pos_size:.2f}, Leverage: {leverage}x)")
        return True
    except Exception as e:
        print(f"✗ Risk manager test failed: {e}")
        return False


def test_wallet_manager():
    """Test wallet management"""
    print("\nTesting wallet manager...")
    try:
        from wallet_manager import WalletManager
        import tempfile
        import os
        
        # Use temp files for testing
        with tempfile.TemporaryDirectory() as tmpdir:
            wallet_file = os.path.join(tmpdir, "test_wallet.enc")
            key_file = os.path.join(tmpdir, "test_key")
            
            # Mock the config
            import config
            original_wallet_file = config.WALLET_CONFIG['wallet_file']
            original_key_file = config.WALLET_CONFIG['encryption_key_file']
            
            config.WALLET_CONFIG['wallet_file'] = wallet_file
            config.WALLET_CONFIG['encryption_key_file'] = key_file
            
            # Create wallet
            wm = WalletManager()
            pubkey = wm.get_public_key()
            assert len(pubkey) > 0, "Invalid public key"
            
            # Test signing (mock)
            tx = wm.sign_transaction({'amount': 100})
            assert 'signature' in tx, "Missing signature"
            
            # Restore config
            config.WALLET_CONFIG['wallet_file'] = original_wallet_file
            config.WALLET_CONFIG['encryption_key_file'] = original_key_file
        
        print(f"✓ Wallet manager tests passed")
        return True
    except Exception as e:
        print(f"✗ Wallet manager test failed: {e}")
        return False


def test_ghost_trader():
    """Test main trading engine"""
    print("\nTesting Ghost Trader...")
    try:
        from ghost_trader import GhostTrader
        
        # Initialize in mock mode
        trader = GhostTrader(
            starting_balance=10000,
            mode='PAPER',
            mock_mode=True
        )
        
        # Test status
        status = trader.get_status()
        assert status['balance'] == 10000, "Invalid starting balance"
        assert status['mode'] == 'PAPER', "Invalid mode"
        
        # Test trading cycle
        result = trader.run_trading_cycle('solana')
        assert 'action' in result, "Missing action in result"
        
        print(f"✓ Ghost Trader tests passed (Action: {result['action']})")
        return True
    except Exception as e:
        print(f"✗ Ghost Trader test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_backtester():
    """Test backtesting system"""
    print("\nTesting Backtester...")
    try:
        from backtester import Backtester
        
        bt = Backtester(starting_balance=10000)
        
        # Run quick backtest
        result = bt.run_backtest('solana', days=30, strategy='rsi')
        
        assert 'metrics' in result, "Missing metrics"
        assert 'total_return' in result['metrics'], "Missing return"
        
        metrics = result['metrics']
        print(f"✓ Backtester tests passed (Return: {metrics['total_return']:+.2f}%, "
              f"Win Rate: {metrics['win_rate']:.1%})")
        return True
    except Exception as e:
        print(f"✗ Backtester test failed: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("="*60)
    print(" " * 15 + "GHOST TRADER PRO V3 - TESTS")
    print("="*60 + "\n")
    
    tests = [
        ("Imports", test_imports),
        ("Technical Analysis", test_technical_analysis),
        ("Data Fetcher", test_data_fetcher),
        ("Learning Engine", test_learning_engine),
        ("Risk Manager", test_risk_manager),
        ("Wallet Manager", test_wallet_manager),
        ("Ghost Trader", test_ghost_trader),
        ("Backtester", test_backtester),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"✗ {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\n{passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! Bot is ready to use.")
        return 0
    else:
        print(f"\n⚠️  {total_count - passed_count} test(s) failed. Please review.")
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())
