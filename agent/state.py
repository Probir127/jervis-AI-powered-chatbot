"""
JARVIS State Schema - 2025 Best Practices
Strongly typed state with reducers for reliable operation
"""
from typing import TypedDict, Annotated, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class JarvisState(TypedDict):
    """
    Main state for JARVIS agent.
    
    Uses TypedDict for type safety and IDE support.
    The 'messages' field uses add_messages reducer to automatically append.
    """
    messages: Annotated[list[BaseMessage], add_messages]
    next_action: str  # "chat" | "tools" | "browser" | "call" | "end"
    browser_contexts: dict  # {platform: context_info}
    call_history: list[dict]  # List of call records
    error_count: int  # Track failures for retry logic
