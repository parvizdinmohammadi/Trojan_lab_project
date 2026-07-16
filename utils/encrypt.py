import json
from cryptography.fernet import Fernet
import base64
import os

def load_config():
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'settings.json')
    with open(config_path, 'r') as f:
        return json.load(f)

def get_cipher():
    config = load_config()
    key = config['ENCRYPTION_KEY'].ljust(32)[:32]
    key_bytes = base64.urlsafe_b64encode(key.encode())
    return Fernet(key_bytes)

def encrypt_message(msg):
    cipher = get_cipher()
    return cipher.encrypt(msg.encode())

def decrypt_message(encrypted_msg):
    cipher = get_cipher()
    return cipher.decrypt(encrypted_msg).decode()