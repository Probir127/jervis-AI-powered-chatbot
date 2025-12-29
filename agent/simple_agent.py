"""
Simplified Agent - Hybrid approach combining keyword detection + LLM intelligence
"""
import re
from agent.tools import ToolExecutor

class SimpleAgent:
    """
    Simpler, more reliable agent that:
    1. Detects intent via keywords first (fast, reliable)
    2. Uses LLM for complex queries only
    3. Always searches web for factual questions
    """
    
    def __init__(self):
        self.executor = ToolExecutor()
        self.last_query = ""
    
    def process(self, user_input: str) -> str:
        """Process user input with hybrid approach"""
        text = user_input.lower().strip()
        
        # 1. Direct keyword detection (most reliable)
        
        # Calling
        if any(word in text for word in ["call", "dial", "phone"]):
            # Extract name
            name = self._extract_name_for_call(text)
            if name:
                return self.executor.execute("call_contact", {"contact_name": name})
            return "Who would you like me to call?"
        
        # Weather
        if "weather" in text or "temperature" in text:
            return self.executor.execute("get_weather", {})
        
        # Time
        if "time" in text or "date" in text or "clock" in text:
            return self.executor.execute("get_current_time", {})
        
        # Location
        if ("where am i" in text or "my location" in text or 
            "current location" in text):
            return self.executor.execute("get_location", {})
        
        # Open website
        if "open" in text:
            site = self._extract_website(text)
            if site:
                return self.executor.execute("open_website", {"site": site})
        
        # List contacts
        if "contact" in text and ("list" in text or "show" in text):
            filter_type = "favorites" if "favorite" in text else None
            return self.executor.execute("list_contacts", {"filter": filter_type})
        
        # 2. Web search for ALL factual questions (default fallback)
        # Any question word triggers search
        question_words = ["who", "what", "when", "where", "why", "how", "is", "are", "was", "were", "did", "does"]
        
        if any(text.startswith(word) or f" {word} " in text for word in question_words):
            # Use conversation context for better queries
            query = self._build_search_query(text)
            return self.executor.execute("web_search", {"query": query})
        
        # 3. Greetings and casual responses
        greetings = ["hello", "hi", "hey", "good morning", "good evening"]
        if any(greet in text for greet in greetings):
            return "Hello! How can I assist you?"
        
        if any(word in text for word in ["thanks", "thank you"]):
            return "You're welcome!"
        
        # Default: treat as search
        query = self._build_search_query(text)
        return self.executor.execute("web_search", {"query": query})
    
    def _extract_name_for_call(self, text: str) -> str:
        """Extract contact name from call request"""
        # Remove filler words
        text = re.sub(r'\b(can you|please|i said|could you|call|my)\b', '', text, flags=re.IGNORECASE)
        text = text.strip()
        return text
    
    def _extract_website(self, text: str) -> str:
        """Extract website name"""
        for site in ["facebook", "youtube", "google", "gmail", "twitter", "instagram"]:
            if site in text:
                return site
        # Extract after "open"
        match = re.search(r'open\s+(\w+)', text)
        return match.group(1) if match else ""
    
    def _build_search_query(self, text: str) -> str:
        """Build search query from text, using context"""
        # Store for simple context
        query = text
        
        # If very short and we have context, combine
        if len(text.split()) <= 3 and self.last_query:
            # Check for follow-up indicators
            if any(word in text for word in ["what about", "and", "also", "there"]):
                query = f"{self.last_query} {text}"
        
        self.last_query = query
        return query
