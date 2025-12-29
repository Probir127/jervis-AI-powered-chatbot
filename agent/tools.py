"""
JARVIS Tool Registry - Function calling system for LLM
"""
import json
import webbrowser
from datetime import datetime
from commands.weather import get_weather as weather_cmd
from commands.location import get_location as location_cmd
from commands.call import make_call
from data.contact_manager import ContactManager
from data.calendar_manager import CalendarManager

# Tool Registry
TOOLS = [
    {
        "name": "call_contact",
        "description": "Call a contact on WhatsApp. Use this when user wants to call someone.",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {
                    "type": "string",
                    "description": "The name of the person to call (e.g., 'mother', 'father', 'Rahim')"
                }
            },
            "required": ["contact_name"]
        }
    },
    {
        "name": "get_weather",
        "description": "Get current weather for a location. Use this when user asks about weather, temperature, or climate.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city/location name (default: Dhaka if not specified)"
                }
            },
            "required": []
        }
    },
    {
        "name": "get_current_time",
        "description": "Get the current date and time. Use this when user asks 'what time is it', 'what's the date', etc.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_location",
        "description": "Get user's current location (city, country). Use when user asks 'where am I', 'current location', etc.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "open_website",
        "description": "Open a website in the browser. Use when user wants to open Facebook, YouTube, Google, or any URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "site": {
                    "type": "string",
                    "description": "The website name or URL (e.g., 'facebook', 'youtube', 'google', or full URL)"
                }
            },
            "required": ["site"]
        }
    },
    {
        "name": "list_contacts",
        "description": "List all saved contacts or search for a specific contact.",
        "parameters": {
            "type": "object",
            "properties": {
                "filter": {
                    "type": "string",
                    "description": "Optional filter: 'favorites' to show only favorite contacts, or a name to search"
                }
            },
            "required": []
        }
    },
    {
        "name": "manage_calendar",
        "description": "Manage calendar events: add new events, list upcoming schedule, or wipe calendar.",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "One of: 'add', 'list', 'clear'"
                },
                "event_text": {
                    "type": "string",
                    "description": "For 'add': The event description and time (e.g. 'Meeting with Boss tomorrow at 10am'). For 'list': Optional filter."
                }
            },
            "required": ["action"]
        }
    }
]


class ToolExecutor:
    """Executes tools called by the LLM"""
    
    def __init__(self):
        self.contact_manager = ContactManager()
        self.calendar_manager = CalendarManager()
    
    def execute(self, tool_name: str, parameters: dict) -> str:
        """Execute a tool and return the result"""
        try:
            if tool_name == "call_contact":
                return self._call_contact(parameters.get("contact_name", ""))
            
            elif tool_name == "get_weather":
                location = parameters.get("location", "Dhaka")
                result = weather_cmd(location)
                return result if result else "Unable to fetch weather information."
            
            elif tool_name == "get_current_time":
                now = datetime.now()
                return f"It is {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}."
            
            elif tool_name == "get_location":
                result = location_cmd()
                return result if result else "Unable to determine location."
            
            elif tool_name == "open_website":
                return self._open_website(parameters.get("site", ""))
            
            elif tool_name == "list_contacts":
                return self._list_contacts(parameters.get("filter"))
            
            elif tool_name == "manage_calendar":
                return self._manage_calendar(parameters.get("action"), parameters.get("event_text", ""))
            
            elif tool_name == "calculate":
                return self._calculate(parameters.get("expression", ""))
            
            else:
                return f"Unknown tool: {tool_name}"
        
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def _calculate(self, expression: str) -> str:
        """
        Safe calculator tool using Python's eval with restricted globals/locals.
        Supports: basic math, math library functions (sin, cos, sqrt, etc.)
        """
        import math
        
        # clean expression
        expression = expression.lower().replace("×", "*").replace("÷", "/")
        expression = expression.replace("times", "*").replace("divided by", "/")
        expression = expression.replace("plus", "+").replace("minus", "-")
        expression = expression.replace("square root", "sqrt").replace("power of", "**")
        expression = expression.replace(" of ", " ") # remove 'of' e.g. sqrt of 144 -> sqrt 144
        # Fix sqrt syntax (sqrt 144 -> sqrt(144)) if needed, but eval might not syntax match
        # Let's try to wrap sqrt argument in parens if missing
        if "sqrt" in expression and "(" not in expression:
             # simplistic fix: sqrt 144 -> sqrt(144)
             parts = expression.split("sqrt")
             if len(parts) > 1:
                 val = parts[1].strip()
                 expression = parts[0] + f"sqrt({val})"
        
        # Safe eval environment
        allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
        allowed_names.update({"abs": abs, "round": round, "min": min, "max": max})
        
        try:
            # Dangerous if not restricted, but we only allow math functions
            code = compile(expression, "<string>", "eval")
            for name in code.co_names:
                if name not in allowed_names:
                    return f"Error: Use of '{name}' is not allowed in calculations."
            
            result = eval(code, {"__builtins__": {}}, allowed_names)
            return f"The result is {result}"
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def _call_contact(self, name: str) -> str:
        """Call a contact"""
        contact = self.contact_manager.find_contact(name)
        if contact:
            url = f"https://wa.me/{contact['phone']}"
            try:
                webbrowser.open(url)
                return f"Opening WhatsApp to call {contact['name']}..."
            except:
                return f"Found {contact['name']} ({contact['phone']}), but couldn't open browser."
        else:
            # Suggest similar contacts
            all_contacts = self.contact_manager.list_all()
            suggestions = [c['name'] for c in all_contacts[:3]]
            return f"Contact '{name}' not found. Available contacts: {', '.join(suggestions)}"
    
    def _open_website(self, site: str) -> str:
        """Open a website"""
        site_map = {
            "facebook": "https://www.facebook.com",
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "gmail": "https://mail.google.com",
            "twitter": "https://www.twitter.com",
            "instagram": "https://www.instagram.com",
            "whatsapp": "https://web.whatsapp.com"
        }
        
        site_lower = site.lower()
        url = site_map.get(site_lower, site)
        
        # Add https:// if not present
        if not url.startswith("http"):
            url = "https://" + url
        
        try:
            webbrowser.open(url)
            return f"Opening {site}..."
        except:
            return f"Unable to open {site}"
    
    def _list_contacts(self, filter_type: str = None) -> str:
        """List contacts"""
        if filter_type == "favorites":
            contacts = self.contact_manager.list_favorites()
            header = "Favorite contacts:"
        else:
            contacts = self.contact_manager.list_all()
            header = "All contacts:"
        
        if not contacts:
            return "No contacts found."
        
        lines = [header]
        for c in contacts:
            star = "⭐" if c.get("is_favorite") else ""
            lines.append(f"  • {c['name']} {star}")
        
        return "\n".join(lines)
    
    def _manage_calendar(self, action: str, event_text: str) -> str:
        """Manage calendar events"""
        if action == "add":
            # For V1, store the whole text as description/time
            return self.calendar_manager.add_event(event_text)
        elif action == "list":
            return self.calendar_manager.list_events()
        elif action == "clear":
            return self.calendar_manager.clear_events()
        else:
            return "Invalid calendar action."


def get_tools_description() -> str:
    """Get formatted tool descriptions for LLM prompt"""
    return json.dumps(TOOLS, indent=2)
