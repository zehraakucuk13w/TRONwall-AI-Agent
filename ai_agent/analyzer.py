import os
import json
import google.generativeai as genai
import time
import sys
from dotenv import load_dotenv

# --- 1. SETTINGS & IMPORTS ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# Load .env file safely
dotenv_path = os.path.join(parent_dir, '.env')
load_dotenv(dotenv_path)
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API Key not found! Check your .env file.")

genai.configure(api_key=api_key, transport="rest")




# Whitelist Module
try:
    from rag_memory.whitelist_manager import WhitelistManager
    whitelist = WhitelistManager()
    print("Whitelist Module Active.")
except ImportError:
    whitelist = None
    print("Whitelist could not be loaded.")


# RAG (Memory) Module
try:
    from rag_memory.retriever import KnowledgeBase
    kb = KnowledgeBase()
except ImportError:
    kb = None

# LEARNER Module
try:
    from rag_memory.learner import AutoLearner
    learner = AutoLearner()
    print("Learning Module (Learner) Active.")
except ImportError:
    print("Learning module could not be loaded.")
    learner = None

TRONWALL_SYSTEM_PROMPT = """
You are an autonomous security analyzer called TRONwall. 
Your task: Analyze log entries and detect threats.

Rules:
1. ONLY output JSON.
2. Output format:
{
  "attack_detected": boolean, 
  "attack_type": "string (e.g.: SQL Injection, XSS, DDoS, None)",
  "confidence_score": number (0.0 - 1.0),
  "suggested_action": "string",
  "explanation": "string"
}
"""

def analyze_log(log_entry, retry_count=0):
    """
    Analyzes the log. Handles errors if they occur.
    """
    print(f"\n[TRONwall] Analyzing: {log_entry[:50]}...")


    # --- STEP 0: WHITELIST CHECK ---
    # If safe, don't ask AI or Memory. Pass directly.
    if whitelist:
        is_safe, reason = whitelist.is_whitelisted(log_entry)
        if is_safe:
            print(f"WHITELIST: Marked as safe. ({reason})")
            return {
                "attack_detected": False,
                "attack_type": "None",
                "confidence_score": 1.0,
                "suggested_action": "allow",
                "explanation": f"Whitelisted by admin: {reason}"
            }

    # --- STEP 1: MEMORY CHECK (RAG) ---
    if kb:
        matches = kb.search_knowledge(log_entry)
        if matches:
            print("FOUND IN MEMORY! (Gemini Skipped)")
            best = matches[0]
            
            # --- SAFE DATA READ (KeyError Fix) ---
            rule_template = best.get('rule_template', {})
            action = rule_template.get('action', 'block_ip')
            
            attack_name = best.get('attack_name', best.get('name', 'Known Attack'))
            
            return {
                "attack_detected": True,
                "attack_type": attack_name,
                "confidence_score": 1.0,
                "suggested_action": action,
                "explanation": f"Threat recorded in RAG database. Pattern: {best.get('matched_pattern', 'N/A')}"
            }

    # --- STEP 2: AI ANALYSIS ---
    print("Unknown. Asking Gemini...")
    
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash', 
        system_instruction=TRONWALL_SYSTEM_PROMPT,
        generation_config={"response_mime_type": "application/json", "temperature": 0.1}
    )

    try:
        response = model.generate_content(log_entry)
        result = json.loads(response.text)
        
        # --- STEP 3: AUTO LEARNING (SELF-LEARNING) ---
        if result.get("attack_detected") and learner:
            print("NEW ATTACK DETECTED! Saving to memory...")
            
            learner.learn_new_attack(
                attack_type=result.get("attack_type"),
                log_pattern=log_entry,
                risk_level="HIGH"
            )
            
        return result

    except Exception as e:
        # QUOTA ERROR HANDLING (Rate Limit Fix)
        if "429" in str(e) or "Quota" in str(e):
            if retry_count < 3:
                wait_time = 20
                print(f"API Quota (429)! Waiting {wait_time} seconds... (Attempt {retry_count+1})")
                time.sleep(wait_time)
                return analyze_log(log_entry, retry_count + 1)
        
        print(f"ERROR: {e}")
        return {"attack_detected": False, "error": str(e)}

if __name__ == "__main__":
    # For testing
    test_log = "SELECT * FROM users WHERE admin = '1' OR '1'='1'"
    analyze_log(test_log)