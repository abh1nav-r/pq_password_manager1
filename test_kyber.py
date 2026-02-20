#!/usr/bin/env python3

from kyber_encryption import generate_kyber_keypair, kyber_encrypt, kyber_decrypt
import base64

def test_kyber_encryption():
    print("🧪 Testing Kyber Post-Quantum Encryption")
    print("=" * 60)
    
    # Generate Kyber keys
    print("Generating Kyber-512 key pair...")
    pk, sk = generate_kyber_keypair()
    print(f"✅ Public key: {len(pk)} bytes")
    print(f"✅ Secret key: {len(sk)} bytes")
    
    # Test message
    secret_message = "This is protected by Kyber post-quantum cryptography! 🚀"
    print(f"📝 Original: {secret_message}")
    print()
    
    # Encrypt
    print("Encrypting with Kyber...")
    ciphertext, encrypted_data = kyber_encrypt(pk, secret_message)
    print(f"✅ Ciphertext: {len(ciphertext)} chars")
    print(f"✅ Encrypted data: {len(encrypted_data)} chars")
    print()
    
    # Decrypt
    print("Decrypting with Kyber...")
    decrypted = kyber_decrypt(sk, ciphertext, encrypted_data)
    print(f"✅ Decrypted: {decrypted}")
    print()
    
    # Verify
    if decrypted == secret_message:
        print("🎉 SUCCESS: Kyber post-quantum encryption working!")
        print("   Your passwords are now quantum-safe! 🔒")
        return True
    else:
        print("❌ FAILED: Decryption error!")
        return False

if __name__ == "__main__":
    success = test_kyber_encryption()
    exit(0 if success else 1)