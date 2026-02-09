import time
import os
import json
from analyzer import analyze_log

# Settings
LOG_FILE = "traffic.log"
BLACKLIST_FILE = "blocked_ips.json"

def block_ip(ip_address):
    """
    Adds the attacker IP address to blocked_ips.json file.
    """
    blocked_list = []

    if os.path.exists(BLACKLIST_FILE):
        try:
            with open(BLACKLIST_FILE, "r") as f:
                blocked_list = json.load(f)
        except (json.JSONDecodeError, ValueError):
            blocked_list = []

    if ip_address not in blocked_list:
        blocked_list.append(ip_address)
        
        with open(BLACKLIST_FILE, "w") as f:
            json.dump(blocked_list, f, indent=4)
        print(f"[EXECUTION] {ip_address} added to blacklist.")
    else:
        print(f"{ip_address} is already in blacklist.")

def pre_filter(log_entry):
    """
    SMART FILTERING
    Filters obviously clean requests with simple string checks.
    Returns True -> AI should analyze (Suspicious or Error code)
    Returns False -> No AI analysis needed (Clean)
    """
    # 1. Suspicious Character Check (SQLi, XSS indicators)
    suspicious_chars = ["<", ">", "'", "--", "script", "union", "select"]
    
    for char in suspicious_chars:
        if char in log_entry.lower():
            return True

    # 2. HTTP Status Check
    if " 200 " in log_entry:
        return False

    # 3. Other Cases (404, 500, 403 etc.)
    return True

def start_watching():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            f.write("")

    print(f"--- TRONwall Decision Engine & Executor Started ---")
    print(f"Smart Filtering Active.")
    
    with open(LOG_FILE, "r") as f:
        f.seek(0, os.SEEK_END)

        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue

            log_entry = line.strip()
            if log_entry:
                attacker_ip = log_entry.split(" ")[0].split("-")[0].strip()
                
                # --- SMART FILTERING ACTIVE ---
                if not pre_filter(log_entry):
                    print(f"[SKIPPED] Clean Request: {attacker_ip}")
                    continue
                # ---------------------------------

                print(f"[AI Analyzing...] {attacker_ip}")
                result = analyze_log(log_entry)

                if result:
                    action = result.get("suggested_action", "")
                    is_attack = result.get("attack_detected", False)

                    if is_attack and "block_ip" in action:
                        print(f"CRITICAL: {result.get('attack_type')} detected!")
                        block_ip(attacker_ip)
                    else:
                        print(f"Analysis complete: {result.get('attack_type', 'Clean')}")

if __name__ == "__main__":
    try:
        start_watching()
    except KeyboardInterrupt:
        print("\nSystem shutting down...")