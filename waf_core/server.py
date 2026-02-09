from flask import Flask, request, render_template, abort, jsonify
import json
import os

# --- YOUR MODULES (Keeping existing structure) ---
try:
    from middleware import request_parser, log_transaction 
    from blocker import is_blocked
except ImportError:
    def request_parser(req): return {"ip": req.remote_addr, "url": req.url, "method": req.method, "payload": str(req.args)}
    def log_transaction(data, action): print(f"LOG: {action} - {data}")
    def is_blocked(ip): return False

app = Flask(__name__)

# --- CONFIGURATION ---
LOG_FILE = "traffic.log"

# File Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIGNATURES_FILE = os.path.join(BASE_DIR, "ai_agent", "attack_signatures.json")
WHITELIST_FILE = os.path.join(BASE_DIR, "ai_agent", "whitelist.json")
BLACKLIST_FILE = os.path.join(BASE_DIR, "ai_agent", "blocked_ips.json")


# --- MISSING FUNCTIONS (ADDED THESE) ---

def load_attack_signatures():
    """
    Loads attack signatures from RAG memory (JSON).
    Called on each request so database updates are seen instantly.
    """
    signatures = []
    defaults = ["UNION SELECT", "<script>", "alert(", "etc/passwd", "jndi:ldap"]
    signatures.extend(defaults)

    if os.path.exists(SIGNATURES_FILE):
        try:
            with open(SIGNATURES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    patterns = item.get("regex_patterns", [])
                    
                    if item.get("pattern"):
                        patterns.append(item.get("pattern"))
                    
                    signatures.extend(patterns)
        except Exception as e:
            print(f"Error - Signatures could not be loaded: {e}")
            
    return signatures

def load_whitelist():
    """Loads whitelist file"""
    if os.path.exists(WHITELIST_FILE):
        try:
            with open(WHITELIST_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return {"allowed_ips": [], "allowed_paths": []}

# --- CONTENT SCANNING FUNCTION ---

def check_payload_for_attack(parsed_data):
    """
    Re-reads JSON file on each request.
    So rules added from Dashboard take effect IMMEDIATELY.
    """
    current_signatures = load_attack_signatures() 
    
    data_str = str(parsed_data).lower()
    
    for sig in current_signatures:
        clean_sig = sig.replace("\\", "").replace("(?i)", "").lower()
        
        if len(clean_sig) > 3 and clean_sig in data_str:
            print(f"THREAT CAUGHT: {sig}")
            return True, sig
            
    return False, None


# --- HELPER FUNCTIONS ---
def get_recent_logs():
    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
                for line in reversed(lines[-10:]):
                    try:
                        logs.append(json.loads(line))
                    except: continue
        except Exception as e:
            print(f"Log read error: {e}")
    return logs

def get_blocked_list():
    blocked = []
    if os.path.exists(BLACKLIST_FILE):
        try:
            with open(BLACKLIST_FILE, "r") as f:
                data = json.load(f)
                if isinstance(data, dict): blocked = data.get("blocked_ips", [])
                elif isinstance(data, list): blocked = data
        except: pass
    return blocked


# --- SECURITY WALL (MIDDLEWARE) ---
@app.before_request
def security_check():
    """
    Runs BEFORE each request.
    Order: Whitelist -> IP Ban -> Content Scan (Payload)
    """
    if request.path.startswith('/static'): return None

    # STEP 1: Whitelist Check
    whitelist = load_whitelist()
    client_ip = request.remote_addr
    
    if client_ip in whitelist.get("allowed_ips", []) or request.path in whitelist.get("allowed_paths", []):
        return None 

    data = request_parser(request)
    
    # STEP 2: Is IP Banned?
    if is_blocked(data['ip']):
        log_transaction(data, "BLOCKED")
        return "ACCESS DENIED (IP BAN) - TRONwall AI Security", 403

    # STEP 3: Is Packet Content Clean?
    is_attack, signature = check_payload_for_attack(data)
    
    if is_attack:
        print(f"PROACTIVE DEFENSE: Packet containing {signature} blocked!")
        log_transaction(data, "BLOCKED")
        return f"ACCESS DENIED (MALICIOUS CONTENT: {signature}) - TRONwall WAF", 403

    # STEP 4: Clean
    log_transaction(data, "ALLOWED")

# ---------------------------------------------------

@app.route('/', methods=['GET', 'POST'])
def home():
    return "TRONwall Active - System Secure"

@app.route('/dashboard')
def dashboard():
    logs = get_recent_logs()
    blocked_ips = get_blocked_list()
    return render_template('dashboard.html', logs=logs, blocked_ips=blocked_ips)

# Test Routes
@app.route('/login', methods=['GET', 'POST'])
def login(): return "Login Page"

@app.route('/search', methods=['GET'])
def search(): return "Search Results..."

@app.route('/images', methods=['GET'])
def images(): return "Image Viewer"

@app.route('/cmd', methods=['GET'])
def cmd(): return "Command Panel"

@app.route('/download', methods=['GET'])
def download(): return "Download Panel"
    
@app.route('/view', methods=['GET'])
def view(): return "View Panel"
    
@app.route('/comment', methods=['GET', 'POST'])
def comment(): return "Comment Panel"

if __name__ == '__main__':
    if not os.path.exists(LOG_FILE): open(LOG_FILE, 'w').close()
    print("TRONwall Server (Proactive Mode) Started...")
    app.run(host='0.0.0.0', port=5000, debug=False)