"""
Simple encryption utilities for OAuth tokens
MVP: Uses Fernet (symmetric encryption) with a local key
Production: Should use KMS (AWS KMS, Google Cloud KMS, etc.)
"""

from cryptography.fernet import Fernet
from app.core.config import settings
import base64


def get_fernet_key() -> bytes:
    """
    Get or generate encryption key
    In production, this should come from KMS
    """
    key = settings.ENCRYPTION_KEY
    if not key:
        # Generate a key if not set (NOT recommended for production!)
        key = Fernet.generate_key().decode()
        print(f"⚠️  WARNING: Generated encryption key. Set ENCRYPTION_KEY in .env: {key}")
    
    # Ensure key is properly formatted
    if isinstance(key, str):
        key = key.encode()
    
    return key


def encrypt_token(token: str) -> str:
    """Encrypt a token string"""
    if not token:
        return ""
    
    fernet = Fernet(get_fernet_key())
    encrypted = fernet.encrypt(token.encode())
    return base64.urlsafe_b64encode(encrypted).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt a token string"""
    if not encrypted_token:
        return ""
    
    try:
        fernet = Fernet(get_fernet_key())
        decoded = base64.urlsafe_b64decode(encrypted_token.encode())
        decrypted = fernet.decrypt(decoded)
        return decrypted.decode()
    except Exception as e:
        print(f"Error decrypting token: {e}")
        raise ValueError("Failed to decrypt token")

