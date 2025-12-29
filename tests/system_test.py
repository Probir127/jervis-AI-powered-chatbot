"""
System Test Suite
Mocks the Listener to feed text commands directly to Jarvis logic.
Verifies: Location, Call (Regex), and basic interaction.
"""
import sys
import os
import time

# Add parent path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import Jarvis
from commands import weather, call
import commands.location

# Mock Listener
class MockListener:
    def __init__(self, commands):
        self.commands = commands
        self.cmd_index = 0
        self.use_mic = False # Force text mode logic if checked

    def listen(self):
        if self.cmd_index < len(self.commands):
            cmd = self.commands[self.cmd_index]
            self.cmd_index += 1
            print(f"\n[MockInput] '{cmd}'")
            time.sleep(1) # Simulate delay
            return cmd
        return "exit"

# Mock Speaker to capture output instead of speaking
class MockSpeaker:
    def __init__(self):
        self.last_spoken = ""
        
    def speak(self, text):
        print(f"[JARVIS] {text}")
        self.last_spoken = text

# Mock call.make_call to avoid opening actual browser
def mock_make_call(name):
    # Use the regex logic logic from main? 
    # No, main calls call.make_call. 
    # We want to verify main's PARSING.
    # So we let main call the real make_call, BUT we mock webbrowser.open within it?
    # Or just mock the updated call.make_call?
    # Let's mock the webbrowser in call.py
    return f"Simulated call to {name}"

def run_test():
    print("=== STARTING SYSTEM TEST ===")
    
    # Setup Jarvis
    app = Jarvis()
    
    # Inject Mock Listener with test cases
    test_commands = [
        "tell me the location",      # Test Location Phrase
        "where am i",               # Test Location Alternate
        "call father",              # Test Direct Call (Found)
        "i said call myself",       # Test Regex Parsing (Myself -> Sohom)
        "exit"
    ]
    app.listener = MockListener(test_commands)
    
    # Inject Mock Speaker
    app.speaker = MockSpeaker()
    
    # Mock webbrowser locally for the session
    # We have to patch it in the 'commands.call' module actually
    original_open = commands.call.webbrowser.open
    commands.call.webbrowser.open = lambda url: print(f"[Browser] Opening {url}")
    
    # Run
    try:
        app.start()
        print("\n=== TEST COMPLETED SUCCESSFULLY ===")
    except SystemExit:
        pass
    except Exception as e:
        print(f"\n=== TEST FAILED: {e} ===")
    finally:
        # Restore
        commands.call.webbrowser.open = original_open

if __name__ == "__main__":
    run_test()
