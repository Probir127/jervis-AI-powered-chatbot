"""
Chat Logic and Fallback
Enhanced with concise, natural responses (1-2 sentences max)
"""
import sys
import os
import random
import re

# Add parent to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from memory.memory_handler import MemoryHandler


try:
    from utils.logger import logger
except ImportError:
    import logging
    logger = logging.getLogger("ChatLogic")

class ChatLogic:
    def __init__(self):
        self.memory = MemoryHandler()
        # Use new getter
        self.user_name = self.memory.get_user_name()
        
    def get_response(self, text):
        """
        Conversational fallback with regex matching
        """
        original_text = text
        text = text.lower().strip()
        response = None
        
        # 1. Identity & Name
        if re.search(r"my name is (\w+)", text):
            name = re.search(r"my name is (\w+)", text).group(1)
            formatted_name = name.capitalize()
            self.memory.set_user_name(formatted_name)
            self.user_name = formatted_name
            response = f"Nice to meet you, {self.user_name}."


        if not response:
            if re.search(r"who am i|what('s| is) my name", text):
                response = f"You are {self.user_name}."

        # 2. Greetings
        if not response and re.search(r"\b(hi|hello|hey|greetings|good morning|good evening)\b", text):
            responses = [
                f"Hello, {self.user_name}.",
                "Hi there!",
                "Greetings.",
                f"Good to see you, {self.user_name}."
            ]
            response = random.choice(responses)
            
        if not response and re.search(r"how are you|how('re| are) you doing", text):
            response = "All systems operational. Ready to assist."

        # 3. Identity & Creator
        if not response and re.search(r"who (made|created|built) you", text):
            response = "I was created by Sohom as a local voice assistant."
            
        if not response and re.search(r"who are you|what are you", text):
            response = "I am JARVIS, your personal assistant."

        # 4. Capability Questions
        if not response and re.search(r"what can you do|your (capabilities|functions)", text):
            response = "I can check weather, tell time, open websites, call contacts, and chat with you."

        if not response and re.search(r"help|what (commands|can i say)", text):
            response = "Try: 'weather', 'what time is it', 'open Facebook', 'call [name]', or 'list contacts'."

        # 5. Casual Responses
        if not response and re.search(r"(thank you|thanks|thank u)", text):
            response = random.choice(["You're welcome.", "Anytime.", "Happy to help."])
            
        if not response and re.search(r"(bye|goodbye|see you|talk to you later)", text):
            response = "Goodbye. Say 'exit' to shut me down completely."

        if not response and re.search(r"(good job|well done|nice|great work)", text):
            response = "Thank you. I aim to serve."

        # 6. Hearing & Understanding Checks
        if not response and (re.search(r"can you (hear|listen|understand) me", text) or "listen" in text or "hearing" in text):
            response = "Yes, I can hear you clearly."

        # 7. Affirmations / Acknowledgements
        if not response and re.search(r"\b(ok|okay|cool|fine|alright|great|yes|yeah)\b", text):
            response = "Standing by."

        # 8. Clarification for unclear commands
        if not response and any(word in text for word in ["open", "call", "weather", "time"]):
            if "open" in text:
                response = "Which site? I can open Facebook, YouTube, or Google."
            elif "call" in text:
                response = "Who would you like me to call?"
            elif "weather" in text:
                response = "Checking weather..."
            elif "time" in text:
                response = "Checking time..."

        # 9. Fallback -> LLM
        if not response:
            try:
                # Load LLM Handler lazily
                if not hasattr(self, 'llm'):
                    try:
                        from chat.llm_handler import LLMHandler
                        self.llm = LLMHandler()
                    except:
                        self.llm = None
                
                # Use LLM if available
                if self.llm and self.llm.enabled:
                    # Provide recent context if available
                    context = {"user_name": self.user_name}
                    llm_response = self.llm.get_response(original_text, context)
                    if llm_response:
                        response = llm_response
            except Exception as e:
                logger.error(f"Error calling LLM: {e}")

        # 10. Ultimate Fallback (if LLM fails or disabled)
        if not response:
            unknowns = [
                "I'm listening.",
                "Go ahead.",
                "I'm here.",
                "Could you repeat that?",
                "Command not recognized."
            ]
            response = random.choice(unknowns)
            
        # --- Memory & Logging ---
        self.memory.add_conversation(original_text, response)
        logger.info(f"Chat - User: {original_text} | JARVIS: {response}")
        
        return response

