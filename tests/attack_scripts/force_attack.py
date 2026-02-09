import requests
import time
import random

URL = "http://127.0.0.1:5000"

# --- FIXED ATTACKER IP (FOR TESTING) ---
ATTACKER_IP = "66.66.66.66"

ATTACK_VECTORS = {
    "SQL_INJECTION": ["/products?id=-1 UNION SELECT 1,version()", "/login?user=admin' OR '1'='1"],
    "XSS_ATTACK": ["/search?q=<script>alert('HACK')</script>", "/comment?msg=<img src=x onerror=alert(1)>"],
    "RCE_ATTACK": ["/cmd?run=cat /etc/passwd", "/cmd?run=ping 127.0.0.1"],
    "LFI_ATTACK": ["/download?file=../../etc/shadow", "/view?page=../../boot.ini"]
}

def run_simulation():
    print(f"THREAT SIMULATOR ACTIVE (IP: {ATTACKER_IP})...")
    print("-" * 60)

    headers = {
        "X-Forwarded-For": ATTACKER_IP,
        "User-Agent": "Mozilla/5.0 (EvilBot/2.0)"
    }

    while True:
        category = random.choice(list(ATTACK_VECTORS.keys()))
        payload = random.choice(ATTACK_VECTORS[category])
        target_url = URL + payload

        try:
            response = requests.get(target_url, headers=headers)
            
            # --- RESULT ANALYSIS ---
            if response.status_code == 403:
                print(f"[BLOCKED - 403] Attack Repelled! -> {payload[:30]}...")
            
            elif response.status_code == 200:
                print(f"[PASSED - 200] System Allowed! -> {payload[:30]}...")
                
            elif response.status_code == 404:
                print(f"[PASSED - 404] Page Not Found (WAF Missed) -> {payload[:30]}...")

        except Exception as e:
            print(f"Connection Error: {e}")

        time.sleep(1.5)

if __name__ == "__main__":
    run_simulation()