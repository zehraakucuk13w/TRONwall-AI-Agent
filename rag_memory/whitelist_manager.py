import json
import os

# Set file paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
WHITELIST_PATH = os.path.join(CURRENT_DIR, 'data', 'whitelist.json')

class WhitelistManager:
    def __init__(self):
        self.file_path = WHITELIST_PATH
        self._load_whitelist()

    def _load_whitelist(self):
        """Loads JSON file, creates if not exists."""
        if not os.path.exists(self.file_path):
            self.data = {"allowed_ips": [], "allowed_paths": []}
            self._save_whitelist()
        else:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)

    def _save_whitelist(self):
        """Saves data to file."""
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4)
        print("Whitelist updated.")

    def add_ip(self, ip_address):
        """Adds a safe IP."""
        if ip_address not in self.data["allowed_ips"]:
            self.data["allowed_ips"].append(ip_address)
            self._save_whitelist()
            print(f"IP Added: {ip_address}")
        else:
            print(f"This IP is already in list: {ip_address}")

    def add_path(self, path):
        """Adds a safe URL path."""
        if path not in self.data["allowed_paths"]:
            self.data["allowed_paths"].append(path)
            self._save_whitelist()
            print(f"Path Added: {path}")

    def is_whitelisted(self, log_entry):
        """
        Checks if a safe IP or path exists in log.
        Performs a simple string search.
        """
        # IP Check
        for ip in self.data["allowed_ips"]:
            if ip in log_entry:
                return True, f"Safe IP detected: {ip}"
        
        # Path Check
        for path in self.data["allowed_paths"]:
            if path in log_entry:
                return True, f"Safe Path detected: {path}"
                
        return False, None

# For testing (if run directly)
if __name__ == "__main__":
    wm = WhitelistManager()
    print("--- Whitelist Manager Panel ---")
    choice = input("1- Add IP\n2- Add Path\nYour choice: ")
    
    if choice == "1":
        ip = input("Enter IP Address: ")
        wm.add_ip(ip)
    elif choice == "2":
        path = input("Enter Path: ")
        wm.add_path(path)