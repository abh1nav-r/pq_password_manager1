from Crypto.Cipher import AES
from Crypto.Protocol.KDF import scrypt
from Crypto.Random import get_random_bytes
import base64
import hashlib
from argon2 import PasswordHasher
import pyotp
import secrets

try:
    from kyber import Kyber512
    KYBER_AVAILABLE = True
except ImportError:
    KYBER_AVAILABLE = False
    print("Kyber not available, using fallback")

ph = PasswordHasher()

# Kyber Post-Quantum Cryptography
def generate_kyber_keypair():
    """Generate Kyber key pair"""
    if not KYBER_AVAILABLE:
        return generate_fallback_keypair()
    
    pk, sk = Kyber512.keygen()
    return pk, sk

def kyber_encrypt(public_key, data: str) -> tuple:
    """Encrypt using Kyber KEM + AES"""
    if not KYBER_AVAILABLE:
        return fallback_encrypt(public_key, data)
    
    # Kyber encapsulation
    ciphertext, shared_secret = Kyber512.enc(public_key)
    
    # Use shared secret for AES encryption
    aes_key = derive_kyber_aes_key(shared_secret)
    encrypted_data = aes_encrypt_data(data, aes_key)
    
    return base64.b64encode(ciphertext).decode(), encrypted_data

def kyber_decrypt(secret_key, ciphertext: str, encrypted_data: str) -> str:
    """Decrypt using Kyber KEM + AES"""
    if not KYBER_AVAILABLE:
        return fallback_decrypt(secret_key, ciphertext, encrypted_data)
    
    # Kyber decapsulation
    ciphertext_bytes = base64.b64decode(ciphertext)
    shared_secret = Kyber512.dec(ciphertext_bytes, secret_key)
    
    # Derive AES key and decrypt
    aes_key = derive_kyber_aes_key(shared_secret)
    return aes_decrypt_data(encrypted_data, aes_key)

def derive_kyber_aes_key(shared_secret: bytes) -> bytes:
    """Derive AES key from Kyber shared secret"""
    return hashlib.sha3_256(shared_secret).digest()

def aes_encrypt_data(data: str, key: bytes) -> str:
    """Encrypt data with AES"""
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data.encode('utf-8'))
    encrypted_data = cipher.nonce + tag + ciphertext
    return base64.b64encode(encrypted_data).decode('utf-8')

def aes_decrypt_data(encrypted_data: str, key: bytes) -> str:
    """Decrypt data with AES"""
    data = base64.b64decode(encrypted_data)
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag).decode('utf-8')

# Fallback if Kyber is not available
def generate_fallback_keypair():
    """Fallback key generation"""
    seed = get_random_bytes(32)
    public_key = hashlib.sha3_512(seed).digest()
    secret_key = seed
    return public_key, secret_key

def fallback_encrypt(public_key, data: str) -> tuple:
    """Fallback encryption"""
    shared_secret = hashlib.sha3_512(public_key).digest()
    aes_key = derive_kyber_aes_key(shared_secret)
    encrypted_data = aes_encrypt_data(data, aes_key)
    return base64.b64encode(b'fallback').decode(), encrypted_data

def fallback_decrypt(secret_key, ciphertext: str, encrypted_data: str) -> str:
    """Fallback decryption"""
    public_key = hashlib.sha3_512(secret_key).digest()
    shared_secret = hashlib.sha3_512(public_key).digest()
    aes_key = derive_kyber_aes_key(shared_secret)
    return aes_decrypt_data(encrypted_data, aes_key)

# TOTP functions
def generate_totp_secret():
    return pyotp.random_base32()

def verify_totp_code(secret, code):
    totp = pyotp.TOTP(secret)
    return totp.verify(code)

def generate_recovery_codes(count=5):
    return [secrets.token_hex(4) for _ in range(count)]