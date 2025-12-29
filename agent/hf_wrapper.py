import os
from huggingface_hub import InferenceClient

class HFChatWrapper:
    """
    Custom wrapper for Hugging Face InferenceClient using chat_completion.
    Bypasses standard LangChain wrappers to fix task-type mismatch issues.
    """
    def __init__(self, repo_id, huggingfacehub_api_token=None, **kwargs):
        self.repo_id = repo_id
        self.client = InferenceClient(
            model=repo_id, 
            token=huggingfacehub_api_token or os.getenv("HF_TOKEN")
        )
        self.model_kwargs = kwargs

    def invoke(self, prompt: str) -> str:
        """
        Mimics LLM.invoke by taking a string and returning a string.
        Uses chat_completion under the hood.
        """
        try:
            messages = [{"role": "user", "content": prompt}]
            
            # Extract parameters used in nodes.py
            max_tokens = self.model_kwargs.get("max_new_tokens", 100)
            temperature = self.model_kwargs.get("temperature", 0.7)
            
            response = self.client.chat_completion(
                messages=messages, 
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"⚠️ HFChatWrapper Error: {e}")
            return "I apologize, I'm having trouble connecting to the AI services right now."
