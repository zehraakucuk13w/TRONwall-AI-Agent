import json
import datetime

LOG_FILE = "traffic.log"

def request_parser(request):
    """
    Analyzes incoming request and prepares data for logging.
    Resolves IP masking for Test Script and captures URL parameters.
    """
    
    # STEP 1: Correct IP Detection (Critical for Test Script)
    if request.headers.get('X-Forwarded-For'):
        client_ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
    else:
        client_ip = request.remote_addr

    # STEP 2: Payload Capture (For both GET and POST)
    payload_data = None
    
    if request.args:
        payload_data = str(request.args.to_dict())
    
    elif request.method == 'POST':
        if request.form:
            payload_data = str(request.form.to_dict())
        else:
            payload_data = request.get_data(as_text=True)

    # STEP 3: Package Data
    parsed_data = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ip": client_ip,
        "url": request.url,
        "method": request.method,
        "user_agent": request.headers.get('User-Agent', 'Unknown'),
        "payload": payload_data
    }
    
    return parsed_data

def log_transaction(data, action):
    """
    Writes data to log file.
    Try-except block added to prevent system crash on error.
    """
    final_log = data.copy()
    final_log["action"] = action
    
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            json.dump(final_log, f)
            f.write("\n")
    except Exception as e:
        print(f"Log Write Error: {e}")