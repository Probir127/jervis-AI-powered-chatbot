import sys
import os
import json
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent.intent_detector import IntentDetector
from executor.command_executor import CommandExecutor
from memory.session_memory import SessionMemory
from chat.chat_handler import ChatHandler

# Load env for HF_TOKEN
load_dotenv()

def print_result(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}: {details}")

def run_tests():
    print("🚀 Starting JARVIS System Integrity Test...\n")

    # Initialize Components
    try:
        print("Initializing components...")
        detector = IntentDetector()
        executor = CommandExecutor()
        memory = SessionMemory()
        chat_handler = ChatHandler()
        print("Components initialized successfully.\n")
    except Exception as e:
        print(f"❌ FATAL: Could not initialize components: {e}")
        return

    # TEST 1: Contact Calling (Fix for 'phone_number' KeyError)
    print("--- Test 1: Contact Calling 'Call my mother' ---")
    memory.add_message("user", "Call my mother")
    intent = detector.classify_intent("Call my mother", memory.conversation_history)
    print(f"Detected Intent: {intent}")
    
    if intent['intent'] == "CALL_CONTACT":
        result = executor.execute_intent(intent, memory)
        print(f"Execution Result: {result}")
        
        # Check if it found the number and is asking for confirmation
        # The fix ensured it looks for 'number' in contacts.json
        if result.get('confirmation_needed') and "Mother" in result.get('result', ''):
             print_result("Contact Resolution", True, "Correctly identified 'Mother' and asked for confirmation")
        else:
             print_result("Contact Resolution", False, f"Failed to resolve contact correctly. Result: {result}")
    else:
        print_result("Intent Classification", False, f"Expected CALL_CONTACT, got {intent['intent']}")
    print("")

    # TEST 2: Hello Intent (Fix for GET_TIME misclassification)
    print("--- Test 2: Greeting 'Hello' ---")
    intent = detector.classify_intent("Hello", [])
    print(f"Detected Intent: {intent}")
    
    if intent['intent'] == "CHAT":
        print_result("Greeting Classification", True, "Correctly classified 'Hello' as CHAT")
    else:
        print_result("Greeting Classification", False, f"Expected CHAT, got {intent['intent']}")
    print("")

    # TEST 3: Chat Logic & Loop Prevention (Fix for [/INST] and loops)
    print("--- Test 3: Chat Handler 'How are you' ---")
    chat_response = chat_handler.generate_response("How are you", [])
    print(f"Chat Response: '{chat_response}'")
    
    # Validation checks
    has_inst = "[/INST]" in chat_response
    has_assistant_token = "<|assistant|>" in chat_response
    is_too_long = len(chat_response) > 500
    
    if not has_inst and not has_assistant_token and not is_too_long:
        print_result("Chat Artifact Cleaning", True, "Response is clean and strictly formatted")
    else:
        print_result("Chat Artifact Cleaning", False, f"Failed. INST: {has_inst}, Token: {has_assistant_token}, Length: {len(chat_response)}")
    print("")

    # TEST 4: Web Search vs Chat ("Who is the president of USA" vs "Who are you")
    print("--- Test 4: Web Search vs Identity ---")
    
    # Case A: External Knowledge
    intent_search = detector.classify_intent("Who is the president of USA?", [])
    if intent_search['intent'] == "WEB_SEARCH":
         print_result("Web Search Detection", True, "Correctly identified factual question")
    else:
         print_result("Web Search Detection", False, f"Expected WEB_SEARCH, got {intent_search['intent']}")

    # Case B: Identity
    intent_identity = detector.classify_intent("Who are you?", [])
    if intent_identity['intent'] == "CHAT":
         print_result("Identity Detection", True, "Correctly identified identity question as CHAT")
    else:
         print_result("Identity Detection", False, f"Expected CHAT, got {intent_identity['intent']}")
    
    print("\n-------------------------------------------")
    print("🎉 Testing Complete")

if __name__ == "__main__":
    run_tests()
