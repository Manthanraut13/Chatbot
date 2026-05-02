import os

def ensure_dirs():
    os.makedirs('data/uploads', exist_ok=True)
    os.makedirs('data/vectorstore', exist_ok=True)

def clean_text(text: str) -> str:
    # basic text cleanup
    return ' '.join(text.split())
