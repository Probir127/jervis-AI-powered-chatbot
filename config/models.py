"""
JARVIS Model Registry 🧠
Defines the specific LLMs used for different components of the system.
Verified Configuration: Zephyr (Intent) + Qwen (Chat).
"""

MODELS = {
    # INTENT MODEL: Verified Active
    "intent": "HuggingFaceH4/zephyr-7b-beta",
    
    # CHAT MODEL: Verified Active & Smart
    "chat": "Qwen/Qwen2.5-72B-Instruct" 
}

def get_model_id(role: str) -> str:
    """Get the model ID for a specific role (intent/chat)"""
    return MODELS.get(role, MODELS["chat"])
