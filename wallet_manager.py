"""
Wallet Manager Module for Ghost Trader Pro V3
Secure wallet operations with encryption
"""
import logging
import json
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet

try:
    from solana.keypair import Keypair
    from solders.pubkey import Pubkey
    SOLANA_AVAILABLE = True
except ImportError:
    SOLANA_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Solana libraries not available, using mock mode")

from config import WALLET_CONFIG

logger = logging.getLogger(__name__)


class WalletManager:
    """
    Manages encrypted Solana wallet operations
    """
    
    def __init__(self, wallet_file: str = None, encryption_key: bytes = None):
        self.wallet_file = wallet_file or WALLET_CONFIG['wallet_file']
        self.encryption_key = encryption_key or self._load_or_create_key()
        self.fernet = Fernet(self.encryption_key)
        self.keypair = None
        self.mock_mode = not SOLANA_AVAILABLE
        
        # Load or create wallet
        self.load_or_create_wallet()
    
    def _load_or_create_key(self) -> bytes:
        """
        Load encryption key from file or create new one
        
        Returns:
            Encryption key bytes
        """
        key_file = WALLET_CONFIG['encryption_key_file']
        
        try:
            if Path(key_file).exists():
                with open(key_file, 'rb') as f:
                    key = f.read()
                logger.info("Loaded encryption key from file")
                return key
            else:
                # Generate new key
                key = Fernet.generate_key()
                
                # Save key securely
                Path(key_file).parent.mkdir(parents=True, exist_ok=True)
                with open(key_file, 'wb') as f:
                    f.write(key)
                
                # Set restrictive permissions (Unix-like systems)
                try:
                    Path(key_file).chmod(0o600)
                except:
                    pass
                
                logger.info("Generated new encryption key")
                return key
                
        except Exception as e:
            logger.error(f"Error with encryption key: {e}")
            # Generate temporary key
            return Fernet.generate_key()
    
    def load_or_create_wallet(self):
        """
        Load existing wallet or create new one
        """
        try:
            if Path(self.wallet_file).exists():
                self.load_wallet()
            else:
                self.create_wallet()
        except Exception as e:
            logger.error(f"Error loading/creating wallet: {e}")
            self.create_wallet()
    
    def create_wallet(self):
        """
        Create new encrypted wallet
        """
        try:
            if self.mock_mode or not SOLANA_AVAILABLE:
                # Mock keypair
                self.keypair = {
                    'public_key': 'MOCK_PUBLIC_KEY_' + '1' * 32,
                    'secret_key': b'mock_secret_key'
                }
                logger.info("Created mock wallet")
            else:
                # Create real Solana keypair
                self.keypair = Keypair()
            
            # Save encrypted wallet
            self.save_wallet()
            
            pubkey = self.get_public_key()
            logger.info(f"Created new wallet: {pubkey}")
            
        except Exception as e:
            logger.error(f"Error creating wallet: {e}")
            # Create mock wallet as fallback
            self.keypair = {
                'public_key': 'MOCK_PUBLIC_KEY_' + '1' * 32,
                'secret_key': b'mock_secret_key'
            }
            self.mock_mode = True
    
    def save_wallet(self):
        """
        Save wallet with encryption
        """
        try:
            if self.mock_mode:
                wallet_data = {
                    'public_key': self.keypair['public_key'],
                    'secret_key': list(self.keypair['secret_key']),
                    'mock': True
                }
            else:
                wallet_data = {
                    'public_key': str(self.keypair.pubkey()),
                    'secret_key': list(bytes(self.keypair)),
                    'mock': False
                }
            
            # Encrypt and save
            encrypted_data = self.fernet.encrypt(json.dumps(wallet_data).encode())
            
            Path(self.wallet_file).parent.mkdir(parents=True, exist_ok=True)
            with open(self.wallet_file, 'wb') as f:
                f.write(encrypted_data)
            
            # Set restrictive permissions
            try:
                Path(self.wallet_file).chmod(0o600)
            except:
                pass
            
            logger.info("Wallet saved and encrypted")
            
        except Exception as e:
            logger.error(f"Error saving wallet: {e}")
    
    def load_wallet(self):
        """
        Load and decrypt wallet
        """
        try:
            with open(self.wallet_file, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt
            decrypted_data = self.fernet.decrypt(encrypted_data)
            wallet_data = json.loads(decrypted_data.decode())
            
            if wallet_data.get('mock', False) or not SOLANA_AVAILABLE:
                # Load mock wallet
                self.keypair = {
                    'public_key': wallet_data['public_key'],
                    'secret_key': bytes(wallet_data['secret_key'])
                }
                self.mock_mode = True
                logger.info("Loaded mock wallet")
            else:
                # Load real Solana keypair
                secret_key_bytes = bytes(wallet_data['secret_key'])
                self.keypair = Keypair.from_bytes(secret_key_bytes)
                logger.info(f"Loaded wallet: {self.get_public_key()}")
            
        except Exception as e:
            logger.error(f"Error loading wallet: {e}")
            raise
    
    def get_public_key(self) -> str:
        """
        Get wallet public key
        
        Returns:
            Public key as string
        """
        if self.mock_mode:
            return self.keypair['public_key']
        else:
            return str(self.keypair.pubkey())
    
    def sign_transaction(self, transaction_data: dict) -> dict:
        """
        Sign a transaction (mock implementation)
        
        Args:
            transaction_data: Transaction details
            
        Returns:
            Signed transaction
        """
        if self.mock_mode:
            logger.info(f"Mock signing transaction: {transaction_data}")
            return {
                'signature': 'MOCK_SIGNATURE_' + '0' * 64,
                'transaction': transaction_data,
                'signed': True
            }
        else:
            # Real signing would happen here
            logger.warning("Real transaction signing not fully implemented")
            return {
                'signature': 'PENDING_IMPLEMENTATION',
                'transaction': transaction_data,
                'signed': False
            }
    
    def get_balance(self) -> float:
        """
        Get wallet balance (mock implementation)
        
        Returns:
            Balance in SOL
        """
        if self.mock_mode:
            logger.info("Mock balance check")
            return 0.0
        else:
            # Real balance check would happen here
            logger.warning("Real balance check not fully implemented")
            return 0.0
    
    def withdraw(self, amount: float, destination: str) -> dict:
        """
        Withdraw funds from wallet
        
        Args:
            amount: Amount to withdraw
            destination: Destination address
            
        Returns:
            Transaction result
        """
        logger.info(f"Withdraw request: {amount} to {destination}")
        
        if self.mock_mode:
            return {
                'success': True,
                'amount': amount,
                'destination': destination,
                'signature': 'MOCK_WITHDRAW_' + '0' * 64,
                'mock': True
            }
        else:
            # Real withdrawal would happen here
            logger.warning("Real withdrawal not fully implemented")
            return {
                'success': False,
                'error': 'Real withdrawal not implemented',
                'mock': False
            }
