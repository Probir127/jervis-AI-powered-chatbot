# JARVIS - AI Assistant with LangGraph (2025 Edition)

**Intelligent voice assistant powered by LangGraph, HuggingFace, and comprehensive platform automation**

---

## ✨ Features

- **🧠 LangGraph Architecture**: Supervisor-based routing with multi-step reasoning
- **🚀 Intelligent Routing**: Custom HFChatWrapper optimizes free-tier models (Mistral-7B)
- **💾 Persistent Memory**: Async SQLite checkpointing - conversations survive restarts & API calls
- **⚡ Real-Time Streaming**: Token-by-token responses for ChatGPT-like UX
- **🌐 Platform Automation**: Control Facebook, YouTube, Gmail, Twitter, Instagram, LinkedIn, WhatsApp, Reddit
- **📞 Voice Calling**: Twilio integration for actual phone calls
- **🎤 Voice Input**: Speech-to-text with voice commands
- **🔊 Voice Output**: Text-to-speech responses
- **🔗 REST API**: FastAPI backend for custom frontend integration
- **📱 Multi-Platform**: Works on Windows, Linux, macOS

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Environment

Create `.env` file:

```env
# Required
HF_TOKEN=hf_xxxxx

# Optional (for phone calls)
TWILIO_SID=ACxxxxxx
TWILIO_TOKEN=xxxxxx
TWILIO_NUMBER=+1234567890
```

### 3. Run JARVIS

**CLI Mode (Voice + Text)**
```bash
python main.py
```

**API Server (Production)**
```bash
# Start server only (no frontend build)
python api_app.py
# Or build frontend and serve it from the same process with one command:
# Windows: run_frontend.bat
# macOS/Linux: ./run_frontend.sh
# Visit http://localhost:8000/docs for API documentation
```

---

## 📖 Usage Examples

### Voice Commands

```
"Hello JARVIS"
"What time is it?"
"Open YouTube"
"Search YouTube for Python tutorials"
"Post to Facebook: Hello World"
"Call Mom"
"Send email to friend@example.com subject Hi body Hello there"
```

### API Usage

```python
import requests

# Create conversation thread
response = requests.post('http://localhost:8000/threads/create')
thread_id = response.json()['thread_id']

# Chat
response = requests.post('http://localhost:8000/chat', json={
    'message': 'Hello JARVIS',
    'thread_id': thread_id,
    'stream': False
})
print(response.json()['response'])
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│         User Input (Voice/Text)     │
└──────────────┬──────────────────────┘
               │
               ▼
┌──────────────────────────────────────┐
│     Supervisor Node (LLM Routing)    │
│  ┌─────┬────────┬─────────┬────────┐ │
│  │Chat │ Tools  │ Browser │  Call  │ │
│  └─────┴────────┴─────────┴────────┘ │
└──────────────┬───────────────────────┘
               │
               ▼
┌──────────────────────────────────────┐
│  SqliteSaver (Persistent Memory)     │
└──────────────────────────────────────┘
```

**Nodes:**
- **Supervisor**: Routes requests to specialized agents
- **Chat**: Conversational responses
- **Tools**: Time, weather, location, calculations
- **Browser**: Platform automation (Facebook, YouTube, etc.)
- **Call**: Twilio voice calls

---

## 🌐 Supported Platforms

| Platform | Actions |
|----------|---------|
| **Facebook** | Post, Message, Browse Feed |
| **YouTube** | Search, Play Video, Subscribe |
| **Gmail** | Send Email, Read Inbox, Search |
| **Twitter/X** | Tweet, Browse Timeline, Search |
| **Instagram** | Browse Feed, Send DM |
| **LinkedIn** | Post, Search Jobs |
| **WhatsApp** | Send Message (Web) |
| **Reddit** | Post, Browse Subreddits |

---

## 📁 Project Structure

```
d:/AI/MoodMate/
├── agent/
│   ├── state.py          # Typed state schema
│   ├── nodes.py          # Specialized agent nodes
│   ├── graph.py          # LangGraph compilation
│   └── tools.py          # Tool definitions
├── commands/
│   ├── platform_actions.py  # Platform automation
│   └── contact_manager.py   # Contact management
├── voice/
│   ├── listener.py       # Speech-to-text
│   └── speaker.py        # Text-to-speech
├── data/
│   ├── contacts.json     # Contact database
│   └── contact_manager.py
├── main.py                # CLI application
├── api_app.py            # FastAPI server
├── jarvis_memory.db      # Persistent state (auto-created)
└── requirements.txt
```

---

## 🔧 Configuration

### Platform Automation

First-time login required for each platform:

```bash
python -c "
from playwright.sync_api import sync_playwright
p = sync_playwright().start()
browser = p.chromium.launch_persistent_context('./browser_profiles/facebook', headless=False)
# Log in manually to Facebook
input('Press Enter when done...')
browser.close()
"
```

Repeat for: `youtube`, `gmail`, `twitter`, `instagram`, `linkedin`, `whatsapp`, `reddit`

### Twilio Setup (Optional)

1. Sign up at [twilio.com](https://www.twilio.com/try-twilio)
2. Get phone number ($1/month)
3. Add credentials to `.env`

---

## 🧪 Testing

```bash
# Test LangGraph
python -c "from agent.graph import jarvis_graph; print('✅ Graph compiled')"

# Test streaming
python main.py
# Type: "hello"

# Test API
python api_app.py
# Visit: http://localhost:8000/docs
```

---

## 📝 API Documentation

Visit `http://localhost:8000/docs` when API server is running.

**Endpoints:**
- `POST /chat` - Chat with streaming support
- `POST /threads/create` - Create conversation thread
- `GET /threads/{id}/history` - Get conversation history
- `GET /health` - Health check

See `FRONTEND_README.md` for frontend integration examples.

---

## 🎯 Roadmap

- [x] LangGraph integration with persistent memory
- [x] Comprehensive platform automation
- [x] FastAPI backend with streaming
- [x] Voice input/output
- [ ] Advanced Playwright actions (upload photos, etc.)
- [ ] React/Next.js frontend template
- [ ] Docker deployment
- [ ] Multi-user support
- [ ] More platforms (TikTok, Spotify, Netflix)

---

## 🐛 Troubleshooting

**"HF_TOKEN not found"**
```bash
# Add to .env
HF_TOKEN=hf_xxxxx
```

**"Playwright browser not installed"**
```bash
playwright install chromium
```

**"WhatsApp QR code timeout"**
```
WhatsApp Web requires manual QR scan on first use. Session persists after.
```

**"Contact not found"**
```
Add contacts to data/contacts.json
```

**"Model not supported for task"**
```
This is fixed by our internal HFChatWrapper. 
If you see this, ensure agent/nodes.py imports HFChatWrapper, not HuggingFaceEndpoint.
```

---

## 📜 License

MIT License - feel free to use for personal or commercial projects

---

## 🙏 Acknowledgments

- **LangGraph** by LangChain
- **HuggingFace** for LLM infrastructure
- **Playwright** for browser automation
- **Twilio** for voice API

---

## 💡 Tips

1. **Keep messages concise** - JARVIS works best with clear, direct commands
2. **Use platform names** - "Open YouTube" instead of just "open"
3. **Check thread history** - Conversations are preserved via `thread_id`
4. **Manual login once** - Platform sessions persist after first login
5. **Test with CLI first** - Easier debugging than API

---

Built with ❤️ using LangGraph 2025 best practices
