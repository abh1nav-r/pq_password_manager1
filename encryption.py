from Crypto.Cipher import AES
from Crypto.Protocol.KDF import scrypt
from Crypto.Random import get_random_bytes
import base64
from argon2 import PasswordHasher
import pyotp
import secrets

ph = PasswordHasher()

def generate_encryption_key(master_password: str, salt: bytes) -> bytes:
    """Derive encryption key from master password using scrypt"""
    return scrypt(
        password=master_password.encode(),
        salt=salt,
        key_len=32,  # AES-256 key
        N=2**14,     # CPU/memory cost
        r=8,         # Block size
        p=1          # Parallelization
    )

def aes_encrypt(data: str, key: bytes) -> str:
    """Encrypt data using AES-256 in EAX mode"""
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data.encode('utf-8'))
    encrypted_data = cipher.nonce + tag + ciphertext
    return base64.b64encode(encrypted_data).decode('utf-8')

def aes_decrypt(encrypted_data: str, key: bytes) -> str:
    """Decrypt data using AES-256 in EAX mode"""
    data = base64.b64decode(encrypted_data)
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag).decode('utf-8')

def generate_totp_secret():
    return pyotp.random_base32()

def verify_totp_code(secret, code):
    totp = pyotp.TOTP(secret)
    return totp.verify(code)

def generate_recovery_codes(count=5):
    return [secrets.token_hex(4) for _ in range(count)]
