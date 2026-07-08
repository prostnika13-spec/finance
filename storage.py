# storage.py
import json
import os

DATA_FILE = 'data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                return data.get('transactions', [])
            except json.JSONDecodeError:
                return []
    return []

def save_data(transactions):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump({'transactions': transactions}, f, ensure_ascii=False, indent=2)