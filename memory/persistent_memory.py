"""
Persistent Memory - Manages long-term data (JSON)
"""
import json
import os

class PersistentMemory:
    """Stores data that survives restart"""
    
    def __init__(self, memory_file="data/memory.json"):
        self.memory_file = memory_file
        self.data = self._load()
        
    def _load(self):
        """Load memory from JSON"""
        if not os.path.exists(self.memory_file):
            return self._create_default()
            
        try:
            with open(self.memory_file, 'r') as f:
                return json.load(f)
        except:
            return self._create_default()
            
    def _create_default(self):
        """Default memory structure"""
        return {
            "user_name": "Sir",
            "preferences": {
                "require_confirmation": True
            },
            "stats": {
                "commands_run": 0
            }
        }
        
    def save(self):
        """Save to disk"""
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"Error saving memory: {e}")
            
    def get(self, key, default=None):
        return self.data.get(key, default)
        
    def update(self, key, value):
        self.data[key] = value
        self.save()
