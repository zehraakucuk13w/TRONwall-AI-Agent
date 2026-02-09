
import subprocess
import os
import sys

def launch():
    print("TRONwall System Starting...")
    subprocess.Popen([sys.executable, "waf_core/server.py"])
    subprocess.Popen([sys.executable, "ai_agent/decision_engine.py"])
    print("Systems Active. Analysis can be monitored from terminal.")

if __name__ == "__main__":
    launch()
