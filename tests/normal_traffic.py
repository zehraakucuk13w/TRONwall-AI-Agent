import requests
import time
import random

URL = "http://127.0.0.1:5000"

# Normal, attack-free innocent pages
SAFE_PAGES = [
    "/",
    "/login",
    "/search?q=python",
    "/search?q=hello",
    "/images",
    "/cmd"
]

def simulate_users():
    print("Innocent User Traffic Starting...")
    print("-" * 50)
    
    while True:
        page = random.choice(SAFE_PAGES)
        full_url = URL + page
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        try:
            response = requests.get(full_url, headers=headers)
            print(f"Request: {page} | Status: {response.status_code}")
        except:
            print("Server unreachable!")
            
        time.sleep(random.uniform(0.5, 2.0))

if __name__ == "__main__":
    simulate_users()