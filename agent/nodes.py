"""
LangGraph Nodes - 2025 Implementation
Each node is a focused, single-purpose function with error handling
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from agent.hf_wrapper import HFChatWrapper
from agent.state import JarvisState

load_dotenv()


def supervisor_node(state: JarvisState) -> Dict[str, Any]:
    """
    Supervisor routes requests to appropriate specialized agent.
    
    2025 Pattern: Use LLM for intelligent routing with validation fallback.
    """
    llm = HFChatWrapper(
        repo_id="mistralai/Mistral-7B-Instruct-v0.2",
        temperature=0.1,
        max_new_tokens=50
    )
    
    system_prompt = """You are JARVIS's routing supervisor. Route user requests EXACTLY to one of these:
    - chat: Conversations, greetings, questions, identity queries
    - tools: Time, weather, location, calculations, calendar
    - browser: Open websites, use platforms (Facebook, YouTube, Gmail), search
    - call: Make phone calls via Twilio
    - end: Task complete, user satisfied
    
    Respond with ONLY ONE WORD from the list above. Nothing else."""
    
    try:
        last_msg = state["messages"][-1].content if state["messages"] else ""
        
        # Quick checks for obvious routes
        if any(w in last_msg.lower() for w in ["call", "phone", "ring"]):
            return {"next_action": "call"}
        if any(w in last_msg.lower() for w in ["open", "youtube", "facebook", "gmail", "search on"]):
            return {"next_action": "browser"}
        if any(w in last_msg.lower() for w in ["time", "weather", "location", "calculate"]):
            return {"next_action": "tools"}
        if any(w in last_msg.lower() for w in ["bye", "exit", "quit", "goodbye", "thanks", "thank you"]):
            return {"next_action": "end"}
        
        # Use LLM for complex routing
        routing = llm.invoke(f"{system_prompt}\n\nUser: {last_msg}")
        
        # Clean response aggressively
        import string
        action = routing.strip().lower()
        # Remove punctuation (handle "chat." or "browser!")
        action = action.strip(string.punctuation)
        # Take only the first word (handle "tools\n(explanation)")
        if action:
            action = action.split()[0]
        
        # Validate
        valid_actions = {"chat", "tools", "browser", "call", "end"}
        if action not in valid_actions:
            print(f"⚠️ Invalid routing '{action}', defaulting to chat")
            action = "chat"
        
        return {"next_action": action}
        
    except Exception as e:
        print(f"⚠️ Supervisor error: {e}, defaulting to chat")
        return {"next_action": "chat"}


def chat_node(state: JarvisState) -> Dict[str, Any]:
    """
    Generate conversational responses.
    
    2025 Pattern: Concise responses with hardcoded shortcuts for common queries.
    """
    last_msg = state["messages"][-1].content.lower() if state["messages"] else ""
    
    # Hardcoded responses for speed
    if "who are you" in last_msg or "what are you" in last_msg:
        response = "I am JARVIS, your personal AI assistant."
        return {
            "messages": [AIMessage(content=response)],
            "next_action": "end"
        }
    
    if "how are you" in last_msg:
        response = "All systems operational, sir."
        return {
            "messages": [AIMessage(content=response)],
            "next_action": "end"
        }
    
    if any(greeting in last_msg for greeting in ["hello", "hi", "hey", "greetings"]):
        response = "Hello, sir. How may I assist you today?"
        return {
            "messages": [AIMessage(content=response)],
            "next_action": "end"
        }
    
    # Use LLM for other queries
    try:
        llm = HFChatWrapper(
            repo_id="mistralai/Mistral-7B-Instruct-v0.2",
            temperature=0.7,
            max_new_tokens=100
        )
        
        system = "You are JARVIS. Be concise, witty, and helpful. ONE sentence maximum."
        response = llm.invoke(f"{system}\n\n{state['messages'][-1].content}")
        
        # Clean response
        response = response.strip()
        if not response.endswith(('.', '!', '?')):
            response += '.'
        
        return {
            "messages": [AIMessage(content=response)],
            "next_action": "end"
        }
        
    except Exception as e:
        print(f"⚠️ Chat error: {e}")
        return {
            "messages": [AIMessage(content="I apologize, I'm having trouble processing that right now.")],
            "next_action": "end"
        }


def tools_node(state: JarvisState) -> Dict[str, Any]:
    """
    Execute tools: time, weather, location, calculations, calendar.
    
    2025 Pattern: Reuse existing tools from agent/tools.py
    """
    from agent.tools import ToolExecutor
    from datetime import datetime
    
    executor = ToolExecutor()
    last_msg = state["messages"][-1].content.lower()
    
    try:
        # Time
        if "time" in last_msg or "date" in last_msg:
            result = executor.execute("get_current_time", {})
            return {
                "messages": [AIMessage(content=result)],
                "next_action": "end"
            }
        
        # Weather
        if "weather" in last_msg:
            result = executor.execute("get_weather", {})
            return {
                "messages": [AIMessage(content=result)],
                "next_action": "end"
            }
        
        # Location
        if "location" in last_msg or "where am i" in last_msg:
            result = executor.execute("get_location", {})
            return {
                "messages": [AIMessage(content=result)],
                "next_action": "end"
            }
        
        # Calculate
        if "calculate" in last_msg or "solve" in last_msg or any(op in last_msg for op in ['+', '-', '*', '/', 'plus', 'minus']):
            # Extract expression
            import re
            expr = last_msg
            for word in ["calculate", "solve", "what is the", "what is", "what's"]:
                expr = expr.replace(word, "")
            expr = expr.strip()
            
            result = executor.execute("calculate", {"expression": expr})
            return {
                "messages": [AIMessage(content=result)],
                "next_action": "end"
            }
        
        # Default: list contacts
        result = executor.execute("list_contacts", {})
        return {
            "messages": [AIMessage(content=result)],
            "next_action": "end"
        }
        
    except Exception as e:
        print(f"⚠️ Tools error: {e}")
        return {
            "messages": [AIMessage(content=f"Error executing tool: {str(e)}")],
            "next_action": "end"
        }


def browser_node(state: JarvisState) -> Dict[str, Any]:
    """
    Browser automation - open sites and interact with platforms.
    
    2025 Pattern: Basic implementation, can be enhanced with Playwright later.
    """
    import webbrowser
    
    last_msg = state["messages"][-1].content.lower()
    
    # Extract platform/URL
    platforms = {
        "facebook": "https://facebook.com",
        "youtube": "https://youtube.com",
        "gmail": "https://gmail.com",
        "google": "https://google.com",
        "twitter": "https://twitter.com",
        "instagram": "https://instagram.com",
        "whatsapp": "https://web.whatsapp.com"
    }
    
    opened = None
    for platform, url in platforms.items():
        if platform in last_msg:
            try:
                webbrowser.open(url)
                opened = platform
                break
            except Exception as e:
                print(f"⚠️ Failed to open {platform}: {e}")
    
    if opened:
        return {
            "messages": [AIMessage(content=f"Opening {opened.title()}...")],
            "next_action": "end"
        }
    else:
        return {
            "messages": [AIMessage(content="I can open Facebook, YouTube, Gmail, Google, Twitter, Instagram, or WhatsApp Web.")],
            "next_action": "end"
        }


def call_node(state: JarvisState) -> Dict[str, Any]:
    """
    Make phone calls via Twilio.
    
    2025 Pattern: Graceful degradation if Twilio not configured.
    """
    from data.contact_manager import ContactManager
    
    cm = ContactManager()
    last_msg = state["messages"][-1].content.lower()
    
    # Extract contact name
    contact_name = last_msg.replace("call", "").replace("phone", "").strip()
    contact = cm.find_contact(contact_name)
    
    if not contact:
        return {
            "messages": [AIMessage(content=f"Contact '{contact_name}' not found in your contacts.")],
            "next_action": "end"
        }
    
    # Check if Twilio configured
    if not all([os.getenv("TWILIO_SID"), os.getenv("TWILIO_TOKEN"), os.getenv("TWILIO_NUMBER")]):
        # Fallback: Open WhatsApp  
        import webbrowser
        try:
            url = f"https://wa.me/{contact['phone']}"
            webbrowser.open(url)
            return {
                "messages": [AIMessage(content=f"Opening WhatsApp to call {contact['name']} (Twilio not configured)")],
                "next_action": "end"
            }
        except Exception as e:
            return {
                "messages": [AIMessage(content=f"Cannot initiate call: {str(e)}")],
                "next_action": "end"
            }
    
    # Use Twilio
    try:
        from twilio.rest import Client
        
        client = Client(os.getenv("TWILIO_SID"), os.getenv("TWILIO_TOKEN"))
        call = client.calls.create(
            to=contact['phone'],
            from_=os.getenv("TWILIO_NUMBER"),
            url="http://demo.twilio.com/docs/voice.xml"
        )
        
        return {
            "messages": [AIMessage(content=f"Calling {contact['name']} via Twilio...")],
            "call_history": state.get("call_history", []) + [{
                "contact": contact['name'],
                "phone": contact['phone'],
                "call_sid": call.sid
            }],
            "next_action": "end"
        }
    except Exception as e:
        print(f"⚠️ Twilio error: {e}")
        return {
            "messages": [AIMessage(content=f"Call failed: {str(e)}")],
            "next_action": "end"
        }
