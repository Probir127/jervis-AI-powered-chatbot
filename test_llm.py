import os
import sys
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

# Load env vars
load_dotenv()

token = os.getenv("HF_TOKEN")
print(f"Token found: {'Yes' if token else 'No'}")

# Try Mistral 7B again with direct client
repo_id = "mistralai/Mistral-7B-Instruct-v0.2"
print(f"Testing model directly: {repo_id}")

try:
    client = InferenceClient(model=repo_id, token=token)
    
    print("Invoking Client (Chat Completion)...")
    # Chat completion
    messages = [{"role": "user", "content": "Hello, who are you?"}]
    response = client.chat_completion(messages=messages, max_tokens=20)
    print(f"Response: {response.choices[0].message.content}")
    print("✅ Chat Completion Test PASSED")
    
except Exception as e:
    import traceback
    print("❌ Direct Client Test FAILED")
    traceback.print_exc()
    sys.exit(1)
