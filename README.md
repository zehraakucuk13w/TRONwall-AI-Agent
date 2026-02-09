# TRONwall-Agent

An AI-powered autonomous Web Application Firewall (WAF) system with real-time threat detection, automatic learning, and self-improvement capabilities.

## Overview

TRONwall-Agent protects web applications against cyber attacks using a three-tier analysis approach:

1. **Whitelist Check** - Instant pass for trusted IPs and paths
2. **RAG Memory** - Pattern matching against known attack signatures
3. **AI Analysis** - Google Gemini AI for unknown threat detection

The system learns from new attacks and improves its detection capabilities over time.

## Features

- Real-time HTTP request analysis
- Automatic threat detection (SQL Injection, XSS, Path Traversal, Command Injection)
- IP blocking and blacklist management
- Self-learning attack signature database
- Live monitoring dashboard (Streamlit)
- Smart pre-filtering to reduce API calls

## Requirements

- Python 3.8+
- Google Gemini API key

## Installation

```bash
# Clone repository
git clone https://github.com/username/tronwall-agent.git
cd tronwall-agent

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py
```

## Configuration

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_api_key_here
```

Get your API key from: https://makersuite.google.com/app/apikey

## Usage

### Start the System

```bash
python start_system.py
```

This starts:
- WAF Server (Port 5000)
- AI Decision Engine

### Start Dashboard

```bash
streamlit run dashboard.py
```

Dashboard opens at: http://localhost:8501

### Access Points

| Service | URL |
|---------|-----|
| WAF Server | http://localhost:5000 |
| Dashboard | http://localhost:8501 |

## Testing

### Normal Traffic
```bash
python tests/normal_traffic.py
```

### Attack Simulation
```bash
python tests/attack_scripts/force_attack.py
```

### Load Testing
```bash
cd tests/stress_tests
locust -f locustfile.py --host=http://localhost:5000
```

## Project Structure

```
TRONwall-Agent/
├── ai_agent/
│   ├── analyzer.py         # Main analysis engine
│   ├── decision_engine.py  # Decision and execution
│   ├── llm_client.py       # Gemini AI client
│   └── daily_report.py     # Report generator
├── waf_core/
│   ├── server.py           # Flask server
│   ├── middleware.py       # Request parser
│   └── blocker.py          # IP blocker
├── rag_memory/
│   ├── retriever.py        # Knowledge base
│   ├── learner.py          # Auto-learning
│   └── whitelist_manager.py
├── tests/
│   ├── normal_traffic.py
│   ├── attack_scripts/
│   └── stress_tests/
├── dashboard.py            # Streamlit UI
├── start_system.py         # System launcher
├── init_db.py              # Database setup
└── requirements.txt
```

## How It Works

1. HTTP request arrives at Flask server
2. Middleware parses request data
3. Blocker checks if IP is blacklisted
4. Analyzer performs three-tier analysis:
   - Whitelist check (trusted = allow)
   - RAG memory check (known attack = block)
   - AI analysis (unknown = analyze and learn)
5. Decision engine blocks or allows request
6. New attacks are learned and stored

## API Response Codes

| Code | Meaning |
|------|---------|
| 200 | Request allowed |
| 403 | Request blocked |

## Troubleshooting

| Error | Solution |
|-------|----------|
| API Key not found | Check `.env` file |
| Module not found | Run `pip install -r requirements.txt` |
| Port 5000 in use | Close other applications or change port |
| JSON file missing | Run `python init_db.py` |

## License

MIT License

## Author

TRONwall-Agent Development Team
