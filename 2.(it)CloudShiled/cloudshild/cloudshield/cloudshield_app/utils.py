from cryptography.fernet import Fernet

# Generate key (store safely)
KEY = Fernet.generate_key()
cipher = Fernet(KEY)

def encrypt_file(data):
    return cipher.encrypt(data)

def decrypt_file(data):
    return cipher.decrypt(data)

def is_malicious(filename):
    suspicious_exts = ['.exe', '.bat', '.sh']
    filename = filename.lower()   # ✅ fix case issue
    return any(filename.endswith(ext) for ext in suspicious_exts)