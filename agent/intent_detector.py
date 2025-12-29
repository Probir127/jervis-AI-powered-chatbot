"""
LLM Intent Detector - Classifies user input into structured intents
"""
import json
import os
import re
from typing import Dict, Any, List
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
from config.models import get_model_id

load_dotenv()

class IntentDetector:
    """
    Uses LLM to classify user input into structured intents.
    Output is always strict JSON.
    """
    
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.client = InferenceClient(token=self.hf_token)
        self.model = get_model_id("intent") # Use specialized Intent Model
        
    def classify_intent(self, user_input: str, history: List[Dict] = None) -> Dict[str, Any]:
        """
        Classify input into one of:
        - CALL_CONTACT
        - OPEN_WEBSITE
        - CHECK_WEATHER
        - GET_TIME
        - GET_LOCATION
        - LIST_CONTACTS
        - WEB_SEARCH
        - CHAT
        - UNKNOWN
        """
        prompt = self._build_prompt(user_input, history)
        
        try:
            response = self.client.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                max_tokens=200,
                temperature=0.1  # Low temp for consistent JSON
            )
            
            content = response.choices[0].message.content.strip()
            intent_data = self._parse_json(content)
            
            # VALIDATION LAYER: Reject hallucinated intents
            VALID_INTENTS = {
                "CALL_CONTACT", "OPEN_WEBSITE", "CHECK_WEATHER", 
                "GET_TIME", "GET_LOCATION", "LIST_CONTACTS",
                "CALENDAR", "CHAT", "CALCULATE", "UNKNOWN"
            }
            
            detected_intent = intent_data.get("intent", "UNKNOWN")
            
            # Trigger fallback if intent is INVALID or UNKNOWN
            if detected_intent not in VALID_INTENTS:
                # Hallucinated intent detected - apply smart fallback
                question_words = ["who", "what", "when", "where", "why", "how", "which"]
                user_lower = user_input.lower()
                
                # Check for Math (digits and operators) or Math words
                math_terms = ["calculate", "solve", "compute", "plus", "minus", "multiply", "divide", "square root", "power of", "percent"]
                has_math_terms = any(w in user_lower for w in math_terms)
                has_math_chars = re.search(r'\d+\s*[\+\-\*\/]\s*\d+', user_input)
                
                if has_math_chars or has_math_terms:
                    intent_data["intent"] = "CALCULATE"
                    # Clean params
                    expr = user_input.lower()
                    for w in ["calculate", "solve", "compute", "what is the", "what is", "what's"]:
                        expr = expr.replace(w, "")
                    intent_data["parameters"] = {"expression": expr.strip()}
                    print(f"✓ Fallback: Detected math in '{detected_intent}' -> CALCULATE")
                
                # Check for Calendar words
                elif any(w in user_lower for w in ["schedule", "remind", "calendar", "appointment", "meeting"]):
                     intent_data["intent"] = "CALENDAR"
                     if "list" in user_lower or "show" in user_lower or "what" in user_lower:
                        intent_data["parameters"] = {"action": "list"}
                     else:
                        intent_data["parameters"] = {"action": "add", "event_text": user_input}

                # Check if it's a question - DEFAULT TO CHAT (not UNKNOWN)
                elif any(q in user_lower for q in question_words):
                    intent_data["intent"] = "CHAT"
                    intent_data["parameters"] = {}
                else:
                    intent_data["intent"] = "UNKNOWN"
                
                intent_data["confidence"] = 0.5
                print(f"⚠️ Rejected hallucinated intent '{detected_intent}' - fallback to {intent_data['intent']}")
            
            # Helper: Force CALCULATE for math even if valid intent was WEB_SEARCH ( LLMs love to search for math)
            if detected_intent in ["WEB_SEARCH", "CHAT"]:
                 math_terms = ["calculate", "solve", "compute", "plus", "minus", "multiply", "divide", "square root", "power of"]
                 if re.search(r'\d+\s*[\+\-\*\/]\s*\d+', user_input) or \
                    any(w in user_input.lower() for w in math_terms):
                     intent_data["intent"] = "CALCULATE"
                     # Clean params
                     expr = user_input.lower()
                     for w in ["calculate", "solve", "compute", "what is the", "what is", "what's"]:
                        expr = expr.replace(w, "")
                     intent_data["parameters"] = {"expression": expr.strip()}
                     print(f"✓ Re-routed math query to CALCULATE")

            return intent_data
            
        except Exception as e:
            print(f"Intent detection error: {e}")
            return {"intent": "UNKNOWN", "confidence": 0.0, "error": str(e)}

    def _build_prompt(self, user_input: str, history: List[Dict]) -> str:
        """Build the strict classification prompt"""
        context = ""
        if history:
            # Add simple context summary if available
            last_msgs = history[-2:]
            context = "Previous context:\n" + "\n".join([f"{m['role']}: {m['content']}" for m in last_msgs])
        
        return f"""You are the BRAIN of JARVIS. Your job is to classify user input into a JSON intent.
        
INTENT CATEGORIES (THESE ARE THE ONLY 10 VALID INTENTS):
1. CALL_CONTACT: Calling someone (Whatsapp/Phone)
2. OPEN_WEBSITE: Opening a specific site (Facebook/YouTube/Google/WhatsApp)
3. CHECK_WEATHER: Asking about weather/temperature
4. GET_TIME: Asking time/date
5. GET_LOCATION: Asking current location
6. LIST_CONTACTS: Showing contact list
7. CALENDAR: Managing schedule (Add event, List events, Reminders)
8. CHAT: Casual conversation, Greetings, Jokes, IDENTITY questions, FACTUAL questions
9. CALCULATE: Math problems, calculations, conversions ("2+2", "solve 5*5")
10. UNKNOWN: Gibberish or empty

CRITICAL RULES:
- **STRICT ENUM**: Output ONLY ONE of these 10 intent names above. 
- **DO NOT INVENT NEW INTENTS**.
- **IF UNSURE**: Use CHAT for conversation/questions.
- **CALENDAR Actions**:
  - "Add meeting..." -> {{ "action": "add", "event_text": "meeting..." }}
  - "Show my schedule" -> {{ "action": "list" }}
  - "Clear calendar" -> {{ "action": "clear" }}

FACTUAL vs IDENTITY vs MATH: 
  - "Who are you?" -> CHAT (Identity)
  - "Who is the president?" -> CHAT (Answer from knowledge)
  - "What is HR?" -> CHAT (Knowledge question)
  - "Calculate 25 * 4" -> CALCULATE (expression: "25 * 4")
  - "Schedule meeting tomorrow" -> CALENDAR (action: "add")
  
EDGE CASES & CRITICAL RULES:
  - "What time is it?" -> GET_TIME (ONLY for time queries)
  - "Hello" / "Hi" -> CHAT
  - "Who is Shakespeare?" -> CHAT
  - "What is [any topic]?" -> CHAT (NOT GET_TIME!)
  - DO NOT route "what is" questions to GET_TIME unless specifically asking for time

FORMAT:
{{
  "intent": "INTENT_NAME",
  "confidence": 0.0-1.0,
  "parameters": {{ "key": "value" }},
  "needs_confirmation": boolean
}}

EXAMPLES:
"Call mom" -> {{"intent": "CALL_CONTACT", "parameters": {{"contact_name": "mom"}}, "needs_confirmation": true}}
"Open youtube" -> {{"intent": "OPEN_WEBSITE", "parameters": {{"website": "youtube"}}, "needs_confirmation": false}}
"Who are you?" -> {{"intent": "CHAT", "parameters": {{}}, "needs_confirmation": false}}
"Calculate 2+2" -> {{"intent": "CALCULATE", "parameters": {{"expression": "2+2"}}, "needs_confirmation": false}}
"Remind me to call boss tomorrow" -> {{"intent": "CALENDAR", "parameters": {{"action": "add", "event_text": "call boss tomorrow"}}, "needs_confirmation": false}}
"What is on my calendar?" -> {{"intent": "CALENDAR", "parameters": {{"action": "list"}}, "needs_confirmation": false}}
"Who is the PM of BD?" -> {{"intent": "CHAT", "parameters": {{}}, "needs_confirmation": false}}

{context}

CURRENT USER INPUT: "{user_input}"

JSON RESPONSE:"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        """Clean and parse JSON from LLM response"""
        try:
            # Find JSON block if wrapped
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
            
            # Always find the outermost braces
            # Find the first opening brace
            start = text.find("{")
            if start == -1:
                return {"intent": "UNKNOWN", "confidence": 0.0}
                
            # Find the matching closing brace
            count = 0
            end = -1
            for i, char in enumerate(text[start:], start):
                if char == '{':
                    count += 1
                elif char == '}':
                    count -= 1
                    if count == 0:
                        end = i
                        break
            
            if end != -1:
                text = text[start:end+1]
                return json.loads(text)
            else:
                return {"intent": "UNKNOWN", "confidence": 0.0}
                
        except (json.JSONDecodeError, Exception) as e:
            print(f"Failed to parse JSON: {e}")
            return {"intent": "UNKNOWN", "confidence": 0.0}
