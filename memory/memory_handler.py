"""
Central Memory Handler
Manages both Long-term (JSON) and Short-term (Session) memory
"""
import json
import os
import sys
from .session_memory import SessionMemory

# Add parent dir to path for logger if needed, though usually main handles path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
try:
    from utils.logger import logger
except ImportError:
    import logging
    logger = logging.getLogger("Memory")

MEMORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'memory', 'memory.json')

class MemoryHandler:
    def __init__(self):
        # Long-term specific storage
        self._memory = {
            "user_profile": {
                "name": "Sir",
                "preferences": {}
            },
            "system": {
                "first_run": True,
                "total_runs": 0
            }
        }
        self.session = SessionMemory()
        self._load()
        
        # Update run stats
        self._memory["system"]["total_runs"] += 1
        self._memory["system"]["first_run"] = False
        self.save()

    def _load(self):
        """Load long-term memory from JSON"""
        try:
            if os.path.exists(MEMORY_FILE):
                with open(MEMORY_FILE, 'r') as f:
                    data = json.load(f)
                    # Merge with default structure to ensure keys exist
                    self._merge_defaults(data)
            else:
                logger.info("No memory file found. Creating new one.")
                self.save()
        except Exception as e:
            logger.error(f"Memory load error: {e}")

    def _merge_defaults(self, loaded_data):
        """Recursively update self._memory with loaded_data"""
        if "user_profile" in loaded_data:
            self._memory["user_profile"].update(loaded_data["user_profile"])
        if "system" in loaded_data:
            self._memory["system"].update(loaded_data["system"])
            
    def save(self):
        """Save long-term memory to JSON"""
        try:
            with open(MEMORY_FILE, 'w') as f:
                json.dump(self._memory, f, indent=4)
        except Exception as e:
            logger.error(f"Memory save error: {e}")

    # --- Long Term Accessors ---
    
    def get(self, key, default=None):
        """Legacy getter for backward compatibility"""
        # Checks user_profile first, then root
        if key in self._memory["user_profile"]:
            return self._memory["user_profile"][key]
        return self._memory.get(key, default)

    def set(self, key, value):
        """Legacy setter for backward compatibility"""
        # Default to setting in user_profile for simple keys like 'user_name'
        if key == "user_name":
            self._memory["user_profile"]["name"] = value
        else:
            self._memory[key] = value
        self.save()

    def get_user_name(self):
        return self._memory["user_profile"].get("name", "Sir")

    def set_user_name(self, name):
        self._memory["user_profile"]["name"] = name
        self.save()

    def set_preference(self, key, value):
        self._memory["user_profile"]["preferences"][key] = value
        self.save()
        
    def get_preference(self, key):
        return self._memory["user_profile"]["preferences"].get(key)

    # --- Session Accessors ---
    
    def add_conversation(self, user_text, jarvis_text):
        self.session.add_interaction(user_text, jarvis_text)
        
    def get_last_input(self):
        return self.session.get_last_user_input()
        
    def set_context(self, key, value):
        self.session.set_context(key, value)
        
    def get_context(self, key):
        return self.session.get_context(key)

