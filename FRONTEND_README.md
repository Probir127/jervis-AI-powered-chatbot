"""
README Template for Frontend Integration
Replace this with your custom frontend
"""

# JARVIS API - Frontend Integration Guide

## Quick Start

### 1. Run the API Server

```bash
cd d:\AI\MoodMate
python api_app.py
```

API will be available at: `http://localhost:8000`

### 2. API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger documentation.

---

## API Endpoints

### Health Check
```
GET /
GET /health
```

### Create Conversation Thread
```
POST /threads/create
Body: {"user_id": "optional"}
Response: {"thread_id": "thread_abc123"}
```

### Chat (Streaming)
```
POST /chat
Body: {
  "message": "Hello JARVIS",
  "thread_id": "thread_abc123",
  "stream": true
}
Response: Server-Sent Events stream
```

### Chat (Non-Streaming)
```
POST /chat
Body: {
  "message": "Hello JARVIS",
  "thread_id": "thread_abc123",
  "stream": false
}
Response: {
  "response": "Hello, sir...",
  "thread_id": "thread_abc123",
  "next_action": "end"
}
```

### Get Conversation History
```
GET /threads/{thread_id}/history
Response: {
  "thread_id": "thread_abc123",
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi"}
  ]
}
```

---

## Frontend Examples

### React Example

```javascript
// Streaming chat
async function sendMessage(message, threadId) {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      message: message,
      thread_id: threadId,
      stream: true
    })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const {value, done} = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    const lines = chunk.split('\\n');
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6));
        if (data.content) {
          console.log(data.content); // Display to user
        }
      }
    }
  }
}
```

### Vue.js Example

```vue
<template>
  <div>
    <input v-model="message" @keyup.enter="send" />
    <div>{{ response }}</div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      message: '',
      response: '',
      threadId: null
    }
  },
  async mounted() {
    const res = await fetch('http://localhost:8000/threads/create', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({})
    });
    const data = await res.json();
    this.threadId = data.thread_id;
  },
  methods: {
    async send() {
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          message: this.message,
          thread_id: this.threadId,
          stream: false
        })
      });
      const data = await res.json();
      this.response = data.response;
      this.message = '';
    }
  }
}
</script>
```

### Python Client Example

```python
import requests

# Create thread
response = requests.post('http://localhost:8000/threads/create')
thread_id = response.json()['thread_id']

# Send message
response = requests.post('http://localhost:8000/chat', json={
    'message': 'Hello JARVIS',
    'thread_id': thread_id,
    'stream': False
})
print(response.json()['response'])
```

---

## Platform Actions

JARVIS can now control platforms via API:

```python
# Example: Post to Facebook
POST /chat
{
  "message": "Post to Facebook: Hello World!",
  "thread_id": "thread_123"
}

# Example: Search YouTube
POST /chat
{
  "message": "Search YouTube for Python tutorials",
  "thread_id": "thread_123"
}

# Example: Send Gmail
POST /chat
{
  "message": "Send email to friend@example.com subject Test body Hello",
  "thread_id": "thread_123"
}
```

### Supported Platforms:
- ✅ Facebook (post, message, browse)
- ✅ YouTube (search, play, subscribe)
- ✅ Gmail (send, read, search)
- ✅ Twitter/X (tweet, browse, search)
- ✅ Instagram (browse, DM)
- ✅ LinkedIn (post, job search)
- ✅ WhatsApp Web (send message)
- ✅ Reddit (post, browse)

---

## Environment Setup

### Required `.env` File

```env
# HuggingFace API
HF_TOKEN=hf_xxxxx

# Twilio (Optional - for phone calls)
TWILIO_SID=ACxxxxxx
TWILIO_TOKEN=xxxxxx
TWILIO_NUMBER=+1234567890
```

---

## Features

- ✅ **Persistent Memory**: Conversations saved in SQLite
- ✅ **Streaming Responses**: Real-time token-by-token output
- ✅ **Multi-Platform Control**: Automate social media
- ✅ **Voice Calling**: Twilio integration (optional)
- ✅ **Thread Management**: Multiple conversations
- ✅ **CORS Enabled**: Ready for frontend integration
- ✅ **Voice Support**: Designed for Web Speech API integration

---

## 🎤 Voice Integration (Browser)

The provided `frontend_template.html` uses the native **Web Speech API** for zero-latency voice interaction.

### Speech-to-Text (Input)
```javascript
const recognition = new webkitSpeechRecognition();
recognition.continuous = false;
recognition.lang = 'en-US';

recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    sendMessage(text); // Send to API
};
recognition.start();
```

### Text-to-Speech (Output)
```javascript
function speak(text) {
    const utterance = new SpeechSynthesisUtterance(text);
    window.speechSynthesis.speak(utterance);
}

// Call this when you receive a message from /chat
```

---

## Build Your Frontend

Replace this file with your custom React/Vue/Angular/Next.js frontend!

**Recommended Stack:**
- React + Vite
- Next.js
- Vue 3
- Svelte

**UI Libraries:**
- TailwindCSS
- shadcn/ui
- Material-UI
- Chakra UI

---

## React + Vite example (Glowing Ring) 🔧

A minimal React app is included in `frontend/` demonstrating an animated _glowing ring_ component.

Quick start:

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

Files:
- `frontend/src/components/GlowingRing.jsx` — reusable component (props: `size`, `thickness`, `color`, `glowColor`)
- `frontend/src/components/Chat.jsx` — streaming chat UI (SSE)
- `frontend/src/App.jsx` — demo page and controls
- `frontend/src/styles.css` — animation, chat styles and theme styles

Build for production:

```bash
cd frontend
npm run build
# The API server can serve the build automatically when present at `frontend/dist`
# Use the helper scripts in the project root to build+run the server:
# Windows: `run_frontend.bat`
# macOS/Linux: `./run_frontend.sh`
```

You can also mount `frontend/dist` manually in `api_app.py` using FastAPI's `StaticFiles` as shown in `frontend/README.md`. See the helper scripts (`run_frontend.bat`, `run_frontend.sh`) for a one-command start. 

---

## CLI Mode

For terminal users:

```bash
python main.py
```

Provides voice + text input with streaming responses.
