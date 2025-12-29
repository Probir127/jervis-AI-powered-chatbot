"""
JARVIS LangGraph - 2025 Implementation
Main graph with supervisor pattern and persistent memory
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from agent.state import JarvisState
from agent.nodes import (
    supervisor_node,
    chat_node,
    tools_node,
    browser_node,
    call_node
)
import sqlite3


def route_next(state: JarvisState) -> str:
    """Route based on supervisor's decision"""
    return state.get("next_action", "chat")


def build_jarvis_graph():
    """
    Build JARVIS LangGraph with 2025 best practices.
    
    Features:
    - Supervisor pattern for routing
    - SqliteSaver for persistent memory
    - Error handling in all nodes
    - Bounded cycles (max 10 steps)
    """
# Global workflow definition (shared)
workflow = StateGraph(JarvisState)

# Add nodes
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("chat", chat_node)
workflow.add_node("tools", tools_node)
workflow.add_node("browser", browser_node)
workflow.add_node("call", call_node)

# Set entry point
workflow.set_entry_point("supervisor")

# Conditional routing from supervisor
workflow.add_conditional_edges(
    "supervisor",
    route_next,
    {
        "chat": "chat",
        "tools": "tools",
        "browser": "browser",
        "call": "call",
        "end": END
    }
)

# All nodes can loop back to supervisor or end
for node in ["chat", "tools", "browser", "call"]:
    workflow.add_conditional_edges(
        node,
        route_next,
        {
            "supervisor": "supervisor",
            "end": END,
            # Default to end
            "chat": END,
            "tools": END,
            "browser": END,
            "call": END
        }
    )

def build_jarvis_graph():
    """Build sync graph for CLI"""
    conn = sqlite3.connect("jarvis_memory.db", check_same_thread=False)
    # Handle context manager if needed
    checkpointer = SqliteSaver(conn)
    if hasattr(checkpointer, "__enter__"):
        sync_memory = checkpointer.__enter__()
    else:
        sync_memory = checkpointer
        
    return workflow.compile(checkpointer=sync_memory)

async def get_async_jarvis_graph():
    """Build async graph for API"""
    try:
        import aiosqlite
        from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
        
        # Async connection
        conn = await aiosqlite.connect("jarvis_memory.db")
        
        # FIX: Monkeypatch is_alive which is missing in some aiosqlite versions but required by LangGraph
        if not hasattr(conn, "is_alive"):
            # aiosqlite connection is alive if _running is True (usually)
            # We'll just return True as we are managing it
            conn.is_alive = lambda: True
            
        print("✅ Monkeypatched aiosqlite connection with is_alive()")
        
        checkpointer = AsyncSqliteSaver(conn)
        if hasattr(checkpointer, "__aenter__"):
            async_memory = await checkpointer.__aenter__()
        else:
            async_memory = checkpointer
            
        return workflow.compile(checkpointer=async_memory)
        
    except ImportError:
        print("⚠️ aiosqlite not installed")
        return None
    except Exception as e:
        print(f"⚠️ Error building async graph: {e}")
        return None


# Singleton sync graph instance
jarvis_graph = build_jarvis_graph()

