import os
import hashlib
import pickle

def ensure_dirs():
    os.makedirs('data/uploads', exist_ok=True)
    os.makedirs('data/cache', exist_ok=True)
    os.makedirs('data/sessions', exist_ok=True)

def clean_text(text: str) -> str:
    # basic text cleanup
    return ' '.join(text.split())

def get_file_hash(file_path: str) -> str:
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()
