import json
import os
import re

class AutoLearner:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(current_dir, 'data', 'attack_signatures.json')

    def load_db(self):
        """Loads the existing database."""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_db(self, data):
        """Updates and saves the database."""
        try:
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print("Memory updated: New attack written to database.")
            return True
        except Exception as e:
            print(f"Save Error: {e}")
            return False

    def learn_new_attack(self, attack_type, log_pattern, risk_level="HIGH"):
        """
        Adds new attack detected by AI to JSON.
        """
        data = self.load_db()

        # 1. Convert to Regex (For Security)
        safe_pattern = re.escape(log_pattern)

        # 2. Duplicate Check (Does this pattern already exist?)
        for entry in data:
            if safe_pattern in entry.get('regex_patterns', []):
                print(f"Info: This attack pattern is already recorded under {entry['id']}.")
                return entry

        # 3. Generate New ID (A006, A007...)
        existing_ids = [int(item['id'][1:]) for item in data if item['id'].startswith('A')]
        new_id_num = max(existing_ids) + 1 if existing_ids else 1
        new_id = f"A{new_id_num:03d}"

        # 4. Create New Entry
        new_entry = {
            "id": new_id,
            "name": attack_type,
            "description": f"Auto-learned {attack_type} attack by AI.",
            "risk_level": risk_level,
            "regex_patterns": [safe_pattern],
            "rule_template": {
                "action": "block_ip",
                "reason": f"Auto-learned threat: {attack_type}"
            }
        }

        # 5. Add to List and Save
        data.append(new_entry)
        self.save_db(data)
        
        print(f"LEARNED: {attack_type} (ID: {new_id}) saved to memory!")
        return new_entry