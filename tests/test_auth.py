"""
Unit tests for authentication and security functions.
"""

import pytest
from app.core.security import (
    hash_password, verify_password, create_access_token,
    verify_token
)
from jose import JWTError


class TestPasswordHashing:
    """Test password hashing and verification."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "test_password_123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_correct_password(self):
        """Test verification of correct password."""
        password = "test_password_123"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_wrong_password(self):
        """Test verification with wrong password."""
        password = "test_password_123"
        wrong_password = "wrong_password"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_different_hashes_same_password(self):
        """Test that same password produces different hashes."""
        password = "test_password_123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 != hash2  # Bcrypt should produce different salts


class TestJWTTokens:
    """Test JWT token creation and verification."""
    
    def test_create_access_token(self):
        """Test access token creation."""
        data = {"sub": "123"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_verify_valid_token(self):
        """Test verification of valid token."""
        user_id = "123"
        data = {"sub": user_id}
        token = create_access_token(data)
        
        payload = verify_token(token)
        assert payload.get("sub") == user_id
    
    def test_verify_invalid_token(self):
        """Test verification of invalid token."""
        invalid_token = "invalid.token.here"
        
        with pytest.raises(JWTError):
            verify_token(invalid_token)
    
    def test_verify_expired_token(self):
        """Test that expired tokens are rejected."""
        from datetime import timedelta
        user_id = "123"
        data = {"sub": user_id}
        # Create token that expires immediately
        token = create_access_token(data, expires_delta=timedelta(seconds=0))
        
        import time
        time.sleep(1)
        
        with pytest.raises(JWTError):
            verify_token(token)
