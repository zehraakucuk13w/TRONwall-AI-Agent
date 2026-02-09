import os
import json

# --- SETTINGS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'rag_memory', 'data')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# File Paths
SIGNATURES_FILE = os.path.join(DATA_DIR, 'attack_signatures.json')
WHITELIST_FILE = os.path.join(DATA_DIR, 'whitelist.json')

# Default Data
DEFAULT_SIGNATURES = [
    {
        "id": "A001",
        "name": "SQL Injection (Basic)",
        "pattern": "(OR|AND)\\s+['\"]?1['\"]?\\s*=\\s*['\"]?1",
        "description": "Basic SQL Injection attempt.",
        "risk_level": "HIGH",
        "rule_template": {"action": "block_ip"}
    }
]

DEFAULT_WHITELIST = {
    "allowed_ips": ["127.0.0.1"],
    "allowed_paths": ["/dashboard", "/login"],
    "trusted_users": ["admin"]
}

def create_directory(path):
    """Creates folder if not exists."""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"Folder created: {path}")
    else:
        print(f"Folder already exists: {path}")

def create_json_file(path, default_data):
    """Creates JSON file with default data if not exists."""
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, indent=4, ensure_ascii=False)
        print(f"File created: {path}")
    else:
        print(f"File already exists: {path}")

def main():
    print("==========================================")
    print("TRONwall-Agent Setup Wizard")
    print("==========================================\n")

    # 1. Create Folders
    create_directory(DATA_DIR)
    create_directory(LOGS_DIR)

    # 2. Create JSON Files
    create_json_file(SIGNATURES_FILE, DEFAULT_SIGNATURES)
    create_json_file(WHITELIST_FILE, DEFAULT_WHITELIST)

    print("\n==========================================")
    print("Setup Complete! System is ready to use.")
    print("==========================================")

if __name__ == "__main__":
    main()