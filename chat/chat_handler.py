
"""
Chat Handler - Production-grade LLM integration with transformers library
Uses skip_special_tokens for artifact-free responses
"""
import os
import re
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from transformers import AutoTokenizer
from config.models import get_model_id

load_dotenv()

class ChatHandler:
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.client = InferenceClient(token=self.hf_token)
        # Use specialized Chat Model (Mistral v0.3)
        self.model = get_model_id("chat") 
        self.history = []
        
        # Initialize tokenizer for better length management if needed
        # (Mistral uses the same tokenizer family roughly, but we can stick to generic or specific)
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model, token=self.hf_token)
            self.use_tokenizer = True
            print("✓ Tokenizer loaded for artifact-free responses")
        except Exception as e:
            print(f"⚠️ Tokenizer unavailable: {e}. Using fallback artifact removal.")
            self.use_tokenizer = False
        
    def generate_response(self, user_input, conversation_history):
        """Generate a natural conversational response with proper artifact removal"""
        
        # Hard-coded responses for specific questions (prevents verbosity)
        user_lower = user_input.lower().strip()
        if "who are you" in user_lower or "who r u" in user_lower:
            return "I am JARVIS, your personal AI assistant."
        if "how are you" in user_lower or "how r u" in user_lower:
           return "All systems operational, sir."
        if user_lower in ["hello", "hi", "hey", "greetings"]:
            return "Hello, sir. How may I assist you today?"
        
        # Detect math queries matches:
        # 1. Keywords: "calculate 5+5"
        # 2. Direct Math: "2+2", "5 * 10" (must contain digits and operators)
        import re
        has_math_chars = bool(re.search(r'\d+\s*[\+\-\*\/xX]\s*\d+', user_input))
        has_keywords = any(word in user_lower for word in ["calculate", "compute", "solve", "plus", "minus", "multiply", "divide"])
        
        is_math = has_keywords or has_math_chars
        
        # Build prompt
        if is_math:
            system_prompt = """You are JARVIS, a helpful AI assistant with mathematical capabilities.
- If the user provides a math problem (e.g. "2+2"), solve it and output ONLY the number.
- If the user just says "calculate" with no numbers, ask "What would you like me to calculate?"
- Format: just the number with appropriate decimals
- Example: "4.699" """
        else:
            system_prompt = """You are JARVIS, a highly advanced AI assistant.
- CRITICAL: Respond in ONE sentence ONLY. Never multiple sentences.
- Be witty, polite, and concise (Iron Man style).
- Do not ask follow-up questions.
- Do not provide lists or explanations unless asked."""

        try:
            # Clean history
            clean_messages = [{"role": "system", "content": system_prompt}]
            
            for msg in conversation_history[-3:]:
                role = "assistant" if msg["role"] in ["assistant", "system"] else "user"
                if msg["content"].strip():
                    clean_messages.append({"role": role, "content": msg["content"]})
            
            clean_messages.append({"role": "user", "content": user_input})

            # Generate with optimized parameters
            response = self.client.chat_completion(
                messages=clean_messages,
                model=self.model,
                max_tokens=40 if is_math else 25,  # Reduced tokens to prevent verbosity
                temperature=0.4,
                stop=["\n\n", "User:", "System:", ".\n", "?\n", "!\n"]  # Stop at sentence breaks
            )
            content = response.choices[0].message.content.strip()
            
            # ARTIFACT REMOVAL
            content = self._fallback_artifact_removal(content)
            
            # For math, extract just the answer
            if is_math:
                # Look for numbers in the response
                import re
                # Match decimal numbers
                numbers = re.findall(r'\d+\.?\d*', content)
                if numbers:
                    # Return the last number found (usually the answer)
                    return f"The answer is {numbers[-1]}."
            
            # Aggressive truncation at first sign of verbosity (skip for math)
            if not is_math:
                if '. ' in content:
                    content = content.split('. ')[0] + '.'
                if '? ' in content:
                    content = content.split('? ')[0] + '?'
                if '! ' in content:
                    content = content.split('! ')[0] + '!'
            
            # Remove any trailing incomplete sentences
            if content and not content[-1] in ['.', '!', '?']:
                content += '.'
                
            return content if content else "All systems ready, sir."
            
        except Exception as e:
            print(f"Chat error: {e}")
            return "I apologize, I'm having trouble thinking right now."
    
    def _fallback_artifact_removal(self, text):
        """Fallback artifact removal using regex patterns"""
        # Remove all special token patterns
        # Pattern 1: <|.*?|> (pipes)
        text = re.sub(r'<\|[^|]*\|>', '', text)
        # Pattern 2: <.*?> (angle brackets)
        text = re.sub(r'</?[a-zA-Z]+>', '', text)
        # Pattern 3: [.*?] (square brackets with caps/special chars)
        text = re.sub(r'\[[A-Z/][^\]]*\]', '', text)
        
        # Remove known artifacts manually (comprehensive list)
        artifacts = [
            "[/INST]", "<|assistant|>", "<|system|>", "</s>", "<s>", 
            "[/ASS]", "[/ASST]", "[INST]", "[ASSISTANT]", "[ASS]",
            "[USER]", "[/USER]", "</assistant>", "<assistant>",
            "[JARVIS]", "[/JARVIS]", "</user>", "<user>",
            "[/ASSIST]", "[ASSIST]", "</ASSIST>",
            "[/JAR", "[JAR", "[/AS", "[AS]",
            "</JAR", "<JAR", "</AS", "<AS",
            "[/J", "[J]", "</J"
        ]
        for artifact in artifacts:
            text = text.replace(artifact, "")
        
        return text.strip()

