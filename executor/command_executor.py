"""
Command Executor - Safely executes structured intents
"""
from agent.tools import ToolExecutor
from data.contact_manager import ContactManager

class CommandExecutor:
    """
    Executes intents after validation and confirmation
    """
    
    def __init__(self):
        self.tools = ToolExecutor()
        self.contacts = ContactManager()
        
    def execute_intent(self, intent_data, session_memory):
        """
        Execute an intent.
        Returns: { "success": bool, "result": str, "confirmation_needed": bool }
        """
        intent = intent_data.get("intent")
        params = intent_data.get("parameters", {})
        
        # 1. Check Confirmation
        if intent_data.get("needs_confirmation"):
            if not session_memory.pending_confirmation:
                # Store pending and ask user
                session_memory.set_pending_confirmation(intent, params)
                return {
                    "success": True, 
                    "result": self._get_confirmation_message(intent, params),
                    "confirmation_needed": True
                }
            else:
                # Trying to execute something else while confirming?
                # Ideally check if this IS the confirmation
                pass
                
        # 2. Execute directly
        return self._run_tool(intent, params)
        
    def confirm_and_execute(self, session_memory):
        """Execute the pending action"""
        pending = session_memory.pending_confirmation
        if not pending:
            return {"success": False, "result": "Nothing to confirm."}
            
        result = self._run_tool(pending["intent"], pending["parameters"])
        session_memory.clear_confirmation()
        return result
        
    def cancel_pending(self, session_memory):
        """Cancel pending action"""
        session_memory.clear_confirmation()
        return {"success": True, "result": "Action cancelled."}

    def _get_confirmation_message(self, intent, params):
        """Generate friendly confirmation text"""
        if intent == "CALL_CONTACT":
            # Try to resolve name to be more helpful
            contact_name = params.get('contact_name')
            match = self.contacts.find_contact(contact_name)
            if match:
                return f"I found '{match['name']}'. I'm about to call them. Is that correct?"
            return f"I'm about to call {contact_name}. Is that correct?"
            
        if intent == "OPEN_WEBSITE":
            return f"Opening {params.get('website')}. Confirm?"
        return "Are you sure?"

    def _run_tool(self, intent, params):
        """Map intent to specific tool execution"""
        try:
            if intent == "CALL_CONTACT":
                # Enhance contact name with fuzzy match if needed
                name = params.get("contact_name")
                match = self.contacts.find_contact(name)
                if match:
                    # Use the resolved name
                    return {"success": True, "result": self.tools.execute("call_contact", {"contact_name": match['name']})}
                else:
                    return {"success": False, "result": f"Could not find contact '{name}' in your list."}

            elif intent == "OPEN_WEBSITE":
                return {"success": True, "result": self.tools.execute("open_website", {"site": params.get("website")})}

            elif intent == "CHECK_WEATHER":
                return {"success": True, "result": self.tools.execute("get_weather", {})}

            elif intent == "GET_TIME":
                return {"success": True, "result": self.tools.execute("get_current_time", {})}

            elif intent == "GET_LOCATION":
                return {"success": True, "result": self.tools.execute("get_location", {})}
                
            elif intent == "LIST_CONTACTS":
                return {"success": True, "result": self.tools.execute("list_contacts", {})}

            elif intent == "WEB_SEARCH":
                return {"success": True, "result": self.tools.execute("web_search", {"query": params.get("query")})}

            elif intent == "CHAT":
                # Handled by LLM directly, but if here, return empty
                return {"success": True, "result": ""}

            return {"success": False, "result": "Unknown intent."}

        except Exception as e:
            return {"success": False, "result": f"Error executing command: {str(e)}"}
