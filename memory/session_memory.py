"""
Session Memory - Manages short-term context/RAM
"""

class SessionMemory:
    """Stores temporary session data reset on restart"""
    
    def __init__(self):
        self.last_intent = None
        self.last_response = None
        self.current_topic = None
        self.pending_confirmation = None  # { "action": ..., "data": ... }
        self.conversation_history = []
        
    def add_message(self, role, content):
        """Add message to history"""
        self.conversation_history.append({"role": role, "content": content})
        # Keep last 10 messages max
        if len(self.conversation_history) > 10:
            self.conversation_history.pop(0)
            
    def set_pending_confirmation(self, intent, parameters):
        """Set an action waiting for user approval"""
        self.pending_confirmation = {
            "intent": intent,
            "parameters": parameters,
            "timestamp": "Now"  # Could use real time
        }
        
    def clear_confirmation(self):
        """Clear pending confirmation"""
        self.pending_confirmation = None
        
    def get_recent_context(self) -> str:
        """Get recent conversation as string"""
        return "\n".join([f"{m['role'].upper()}: {m['content']}" for m in self.conversation_history[-4:]])
