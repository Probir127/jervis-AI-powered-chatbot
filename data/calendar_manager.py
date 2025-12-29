import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class CalendarManager:
    """
    Manages local calendar events stored in a JSON file.
    """
    def __init__(self, storage_file: str = "data/events.json"):
        # Ensure data directory exists
        os.makedirs(os.path.dirname(storage_file), exist_ok=True)
        self.storage_file = storage_file
        self.events = self._load_events()

    def _load_events(self) -> List[Dict]:
        """Load events from JSON file"""
        if not os.path.exists(self.storage_file):
            return []
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def _save_events(self):
        """Save events to JSON file"""
        with open(self.storage_file, 'w') as f:
            json.dump(self.events, f, indent=2)

    def add_event(self, description: str, date_str: str = "today") -> str:
        """
        Add a new event. 
        date_str can be natural language, but for simplicity in V1 we store it as text 
        and the created_at timestamp. In V2 we could parse exact datetimes.
        """
        event = {
            "id": int(datetime.now().timestamp()),
            "description": description,
            "time_text": date_str,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.events.append(event)
        self._save_events()
        return f"Event added: '{description}' ({date_str})"

    def list_events(self) -> str:
        """List all events"""
        if not self.events:
            return "Your calendar is empty."
        
        summary = "📅 Your Calendar:\n"
        for i, event in enumerate(self.events, 1):
             summary += f"{i}. {event['description']} (Time: {event['time_text']})\n"
        
        return summary

    def clear_events(self) -> str:
        """Clear all events"""
        count = len(self.events)
        self.events = []
        self._save_events()
        return f"Cleared {count} events from your calendar."
