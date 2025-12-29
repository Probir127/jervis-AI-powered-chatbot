"""
LLM Handler for Hugging Face Inference
Provides intelligent, conversational responses using Hugging Face API
"""
import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

try:
    from utils.logger import logger
except ImportError:
    import logging
    logger = logging.getLogger("LLMHandler")

# Load environment variables
load_dotenv()

class LLMHandler:
    def __init__(self):
        self.token = os.getenv("HF_TOKEN")
        self.client = None
        self.enabled = False
        
        if self.token and self.token.startswith("hf_"):
            try:
                # Use a lightweight but smart model for speed
                # Zephyr 7B Beta is excellent for chat
                self.repo_id = "HuggingFaceH4/zephyr-7b-beta" 
                self.client = InferenceClient(model=self.repo_id, token=self.token)
                self.enabled = True
                logger.info(f"LLM Handler initialized with model: {self.repo_id}")
            except Exception as e:
                logger.error(f"Failed to init Hugging Face client: {e}")
        else:
            logger.warning("No valid HF_TOKEN found. LLM disabled.")

    def get_response(self, user_input, context=None):
        """
        Generate a response using the LLM
        """
        if not self.enabled:
            return None

        try:
            # Construct a prompt that enforces brevity and role
            system_prompt = (
                "You are JARVIS, a helpful, concise voice assistant. "
                "Keep answers short (1-2 sentences). "
                "Be polite and helpful. Do not use markdown or emojis unless necessary."
            )
            
            if context:
                 # Add memory context if available (simple version)
                 system_prompt += f"\nContext: User's name is {context.get('user_name', 'User')}."

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ]

            response = ""
            # Stream response to get first sentence quickly (optional, but for now just wait)
            # We use chat_completion which handles cleaning up the prompt
            completion = self.client.chat_completion(
                messages, 
                max_tokens=150, 
                temperature=0.7
            )
            
            response = completion.choices[0].message.content.strip()
            
            # Post-processing to remove any "Assistant:" prefix if it leaks
            if "JARVIS:" in response:
                response = response.replace("JARVIS:", "").strip()
                
            logger.info(f"LLM Response: {response}")
            return response

        except Exception as e:
            logger.error(f"LLM Inference Error: {e}")
            return None
