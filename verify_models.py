import os
import sys
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

# Add project root
sys.path.append(os.getcwd())
load_dotenv()

from config.models import get_model_id

def verify():
    print("🧠 Verifying AI Models Connectivity...")
    token = os.getenv("HF_TOKEN")
    if not token:
        print("❌ HF_TOKEN not found in environment!")
        return

    client = InferenceClient(token=token)
    
    models = {
        "Intent (Zephyr)": get_model_id("intent"),
        "Chat (Mistral)": get_model_id("chat")
    }

    for name, model_id in models.items():
        print(f"\nTesting {name} [{model_id}]...")
        try:
            response = client.chat_completion(
                messages=[{"role": "user", "content": "Hello, are you online?"}],
                model=model_id,
                max_tokens=10
            )
            print(f"✅ Success! Response: {response.choices[0].message.content.strip()}")
        except Exception as e:
            print(f"❌ Failed: {e}")

if __name__ == "__main__":
    verify()
