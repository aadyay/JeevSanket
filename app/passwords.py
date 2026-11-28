"""Password hashing wrapper. bcrypt is the required production backend.
The PBKDF2 fallback exists only so offline development environments can run tests
before dependencies are installed; requirements.txt installs bcrypt for normal use.
"""
import hashlib, os
try:
    import bcrypt
except ImportError:  # offline test fallback; production installs bcrypt
    bcrypt = None

def hash_password(password: str) -> str:
    if bcrypt:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    salt=os.urandom(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,310000)
    import base64
    return 'pbkdf2$'+base64.b64encode(salt).decode()+'$'+base64.b64encode(digest).decode()

def verify_password(password: str, stored: str) -> bool:
    if stored.startswith('pbkdf2$'):
        import base64
        _,salt,digest=stored.split('$',2)
        actual=hashlib.pbkdf2_hmac('sha256',password.encode(),base64.b64decode(salt),310000)
        return actual==base64.b64decode(digest)
    if not bcrypt: return False
    try: return bcrypt.checkpw(password.encode(),stored.encode())
    except ValueError: return False
