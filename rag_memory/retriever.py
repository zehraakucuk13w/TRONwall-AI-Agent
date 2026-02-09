import json
import os
import re

class KnowledgeBase:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.file_path = os.path.join(current_dir, 'data', 'attack_signatures.json')
        self.data = self._load_data()

    def _load_data(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                print("Memory database loaded.")
                return json.load(f)
        except FileNotFoundError:
            print("ERROR: attack_signatures.json not found!")
            return []
        except json.JSONDecodeError:
            print("ERROR: JSON format is corrupted!")
            return []

    def search_knowledge(self, log_line):
        """
        Scans log line with Regex patterns.
        Advanced Mode: Matches patterns, not just keywords.
        """
        found_matches = []
        
        for attack in self.data:
            for pattern in attack.get('regex_patterns', []):
                try:
                    if re.search(pattern, log_line, re.IGNORECASE):
                        
                        found_matches.append({
                            "attack_name": attack['name'],
                            "risk_level": attack['risk_level'],
                            "matched_pattern": pattern,
                            "suggested_rule": attack['rule_template']
                        })
                        break 
                except re.error:
                    print(f"Invalid Regex Pattern: {pattern}")
                    continue
        
        return found_matches

# --- ADVANCED TEST AREA ---
if __name__ == "__main__":
    kb = KnowledgeBase()
    
    print("\n--- TEST 1: Obfuscated SQL Injection ---")
    log1 = 'GET /users.php?id=1 UNION   SeLeCt * FROM users'
    res1 = kb.search_knowledge(log1)
    if res1: print(f"Caught: {res1[0]['attack_name']}")
    else: print("Missed!")

    print("\n--- TEST 2: Path Traversal ---")
    log2 = 'GET /download.php?file=../../../../etc/passwd'
    res2 = kb.search_knowledge(log2)
    if res2: print(f"Caught: {res2[0]['attack_name']}")
    else: print("Missed!")

    print("\n--- TEST 3: Innocent Traffic ---")
    log3 = 'GET /images/logo.png HTTP/1.1'
    res3 = kb.search_knowledge(log3)
    if res3: print(f"False Alarm: {res3[0]['attack_name']}")
    else: print("Clean Traffic (Correct Response)")