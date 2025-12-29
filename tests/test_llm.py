"""
LLM Test Script
Verifies that the LLM is responding using Hugging Face
"""
import sys
import os
from dotenv import load_dotenv

# Add parent path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from chat.llm_handler import LLMHandler
except ImportError:
    # If explicit import fails, try dynamic
    pass

def test_llm():
    print("Testing LLM Connection...")
    load_dotenv()
    
    token = os.getenv("HF_TOKEN")
    if not token or not token.startswith("hf_"):
        print("FAIL: No valid HF_TOKEN found in .env")
        return

    handler = LLMHandler()
    if handler.enabled:
        print("LLM Handler Initialized.")
        
        prompt = "Hello, who are you? Answer in 5 words."
        print(f"Sending prompt: '{prompt}'")
        
        response = handler.get_response(prompt)
        print(f"Response: {response}")
        
        if response:
            print("PASS: Got response from LLM")
        else:
            print("FAIL: No response (check network/token)")
    else:
        print("FAIL: LLM Handler disabled (check logs)")

if __name__ == "__main__":
    test_llm()
