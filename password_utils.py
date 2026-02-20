import secrets
import string
import zxcvbn

def generate_password(length=16, include_symbols=True):
    characters = string.ascii_letters + string.digits
    if include_symbols:
        characters += string.punctuation
    
    while True:
        password = ''.join(secrets.choice(characters) for _ in range(length))
        if (any(c.islower() for c in password) and
            any(c.isupper() for c in password) and
            any(c.isdigit() for c in password) and
            (not include_symbols or any(c in string.punctuation for c in password))):
            return password

def analyze_password_strength(password):
    result = zxcvbn.zxcvbn(password)
    return {
        'score': result['score'],
        'feedback': result['feedback'],
        'crack_time': result['crack_times_display']['offline_slow_hashing_1e4_per_second']
    }
