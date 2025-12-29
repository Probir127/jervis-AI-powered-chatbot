"""
JARVIS FastAPI Backend - 2025 Implementation
RESTful API with streaming support for real-time responses
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import asyncio
import json
import uuid
from langchain_core.messages import HumanMessage
from agent.graph import get_async_jarvis_graph

# Initialize FastAPI
app = FastAPI(
    title="JARVIS API",
    description="LangGraph-powered AI Assistant with streaming support",
    version="2.0.0"
)

# Global graph instance
jarvis_graph = None

@app.on_event("startup")
async def startup_event():
    """Initialize resources on startup"""
    global jarvis_graph
    print("🚀 Initializing async graph...")
    jarvis_graph = await get_async_jarvis_graph()
    if jarvis_graph:
        print("✅ Async graph initialized")
    else:
        print("❌ Failed to initialize async graph")

# CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = None
    stream: bool = True


class ChatResponse(BaseModel):
    response: str
    thread_id: str
    next_action: str


class ThreadCreate(BaseModel):
    user_id: Optional[str] = None


class ThreadResponse(BaseModel):
    thread_id: str


# In-memory thread storage (use database in production)
active_threads = {}


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "JARVIS API",
        "version": "2.0.0",
        "langgraph": "enabled",
        "streaming": "enabled"
    }


@app.post("/threads/create", response_model=ThreadResponse)
async def create_thread(request: ThreadCreate):
    """Create a new conversation thread"""
    thread_id = f"thread_{uuid.uuid4().hex[:8]}"
    active_threads[thread_id] = {
        "created_at": "now",
        "user_id": request.user_id,
        "message_count": 0
    }
    return {"thread_id": thread_id}


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat endpoint with optional streaming.
    
    If stream=True: Returns SSE stream of tokens
    If stream=False: Returns complete response
    """
    # Create thread if not exists
    thread_id = request.thread_id or f"thread_{uuid.uuid4().hex[:8]}"
    
    if thread_id not in active_threads:
        active_threads[thread_id] = {
            "created_at": "now",
            "message_count": 0
        }
    
    # Configure graph
    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 10
    }
    
    if request.stream:
        # Streaming response (POST-based streaming)
        async def generate():
            try:
                buffer = ""
                async for event in jarvis_graph.astream(
                    {
                        "messages": [HumanMessage(content=request.message)],
                        "next_action": "",
                        "browser_contexts": {},
                        "call_history": [],
                        "error_count": 0
                    },
                    config=config,
                    stream_mode="values"
                ):
                    # Extract message from event
                    if "messages" in event and event["messages"]:
                        last_msg = event["messages"][-1]
                        if hasattr(last_msg, 'content'):
                            content = last_msg.content
                            # Only send new content
                            if content != buffer:
                                buffer = content
                                yield f"data: {json.dumps({'content': content, 'thread_id': thread_id})}\\n\\n"
                
                # Send completion marker
                yield f"data: {json.dumps({'done': True, 'thread_id': thread_id})}\\n\\n"
                
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\\n\\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
    
    else:
        # Non-streaming response
        try:
            result = await jarvis_graph.ainvoke(
                {
                    "messages": [HumanMessage(content=request.message)],
                    "next_action": "",
                    "browser_contexts": {},
                    "call_history": [],
                    "error_count": 0
                },
                config=config
            )
            
            # Extract response
            if result and "messages" in result and result["messages"]:
                response_text = result["messages"][-1].content
                next_action = result.get("next_action", "end")
            else:
                response_text = "No response generated"
                next_action = "error"
            
            active_threads[thread_id]["message_count"] += 1
            
            return ChatResponse(
                response=response_text,
                thread_id=thread_id,
                next_action=next_action
            )
            
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            print(f"Error in chat endpoint: {error_detail}")
            raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


# New: GET-based SSE endpoint for frontend-friendly EventSource usage
@app.get('/chat/stream')
async def chat_stream(message: str, thread_id: Optional[str] = None):
    """SSE endpoint that accepts `message` and optional `thread_id` as query params.

    Frontend can use `EventSource('/chat/stream?message=hello&thread_id=...')` to receive
    server-sent events incrementally as the LLM generates content.
    """
    # Create thread if not exists
    thread_id = thread_id or f"thread_{uuid.uuid4().hex[:8]}"
    if thread_id not in active_threads:
        active_threads[thread_id] = {"created_at": "now", "message_count": 0}

    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 10}

    async def generate():
        try:
            buffer = ""
            async for event in jarvis_graph.astream(
                {
                    "messages": [HumanMessage(content=message)],
                    "next_action": "",
                    "browser_contexts": {},
                    "call_history": [],
                    "error_count": 0
                },
                config=config,
                stream_mode="values"
            ):
                if "messages" in event and event["messages"]:
                    last_msg = event["messages"][-1]
                    if hasattr(last_msg, 'content'):
                        content = last_msg.content
                        if content != buffer:
                            buffer = content
                            yield f"data: {json.dumps({'content': content, 'thread_id': thread_id})}\\n\\n"

            yield f"data: {json.dumps({'done': True, 'thread_id': thread_id})}\\n\\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\\n\\n"

    return StreamingResponse(generate(), media_type='text/event-stream')


@app.get("/threads/{thread_id}/history")
async def get_thread_history(thread_id: str):
    """Get conversation history for a thread"""
    try:
        state = jarvis_graph.get_state(
            config={"configurable": {"thread_id": thread_id}}
        )
        
        if state and hasattr(state, 'values') and "messages" in state.values:
            messages = [
                {
                    "role": "user" if hasattr(msg, '__class__') and 'Human' in msg.__class__.__name__ else "assistant",
                    "content": msg.content
                }
                for msg in state.values["messages"]
            ]
            return {"thread_id": thread_id, "messages": messages}
        else:
            return {"thread_id": thread_id, "messages": []}
            
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Thread not found: {str(e)}")


@app.delete("/threads/{thread_id}")
async def delete_thread(thread_id: str):
    """Delete a conversation thread"""
    if thread_id in active_threads:
        del active_threads[thread_id]
    return {"message": "Thread deleted", "thread_id": thread_id}


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",  # jarvis_memory.db
        "active_threads": len(active_threads),
        "graph": "compiled"
    }


# Optional: serve frontend build from `frontend/dist` when it exists
# If you build the frontend (`cd frontend && npm run build`), the produced files
# will be served automatically from `/`.
from pathlib import Path

_dist_dir = Path(__file__).parent / "frontend" / "dist"
if _dist_dir.exists():
    app.mount("/", StaticFiles(directory=str(_dist_dir), html=True), name="frontend")
    print(f"✅ Serving frontend from: {_dist_dir}")
else:
    print("⚠️ Frontend build not found at 'frontend/dist'. Run 'npm run build' inside 'frontend/' to enable static serving.")

# Run with: uvicorn api_app:app --reload --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
