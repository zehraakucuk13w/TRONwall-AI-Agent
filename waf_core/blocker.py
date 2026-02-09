import json
import os

# --- PART 1: GUARANTEED FILE PATH ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLACKLIST_FILE = os.path.join(BASE_DIR, "ai_agent", "blocked_ips.json")

def is_blocked(ip):
    """
    Checks if incoming IP is banned.
    Re-reads file on each call (no cache issues).
    Supports both List [] and Dict {} formats.
    """
    if not os.path.exists(BLACKLIST_FILE):
        return False

    try:
        with open(BLACKLIST_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            # --- PART 2: SMART CHECK ---
            
            # CASE 1: If file is a LIST (e.g.: ["1.1.1.1"])
            if isinstance(data, list):
                return ip in data
                
            # CASE 2: If file is a DICT (e.g.: {"blocked_ips": [...]})
            elif isinstance(data, dict):
                blocked_list = data.get("blocked_ips", [])
                return ip in blocked_list
            
            # Undefined format
            else:
                return False

    except Exception as e:
        print(f"Blocklist read error: {e}")
        return False