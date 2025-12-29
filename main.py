"""
JARVIS Main Application - 2025 LangGraph Implementation
CLI interface with streaming support and persistent memory
"""
import sys
import os
from datetime import datetime
from langchain_core.messages import HumanMessage

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from voice.listener import Listener
from voice.speaker import Speaker
from agent.graph import jarvis_graph

# Import Logger
try:
    from utils.logger import logger
except ImportError:
    import logging
    logger = logging.getLogger("Main")


class Jarvis:
    def __init__(self):
        """Initialize JARVIS with LangGraph"""
        try:
            logger.info("Initializing JARVIS...")
            self.speaker = Speaker()
            self.listener = Listener()
            self.is_running = True
            
            # LangGraph configuration
            self.thread_id = f"cli_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.graph = jarvis_graph
            
            logger.info("✅ LangGraph initialized with persistent memory")
            logger.info(f"Thread ID: {self.thread_id}")
            
        except Exception as e:
            logger.critical(f"Fatal error during initialization: {e}")
            print(f"❌ Fatal error during initialization: {e}")
            sys.exit(1)

    def start(self):
        """Start the main event loop"""
        try:
            self.speaker.speak("Jarvis online. LangGraph system ready.")
            print(f"💡 Thread ID: {self.thread_id}")
            print("💬 Type your commands or use voice input...\n")
            
            while self.is_running:
                try:
                    command = self.listener.listen()
                    
                    # Handle empty/None input
                    if command is None or not command.strip():
                        continue
                    
                    self.process_command(command)
                    
                except KeyboardInterrupt:
                    print("\n⚠️ Interrupted by user")
                    self.speaker.speak("Shutting down. Goodbye, Sir.")
                    break
                except Exception as e:
                    print(f"❌ Error in main loop: {e}")
                    # Don't crash, just continue
                    continue
                    
        except Exception as e:
            print(f"❌ Fatal error in main loop: {e}")
        finally:
            self.is_running = False

    def process_command(self, text):
        """
        Process command using LangGraph with streaming
        """
        if not text:
            return
            
        print(f"💬 You: {text}")
        
        try:
            # Normalize text
            text_lower = text.lower().strip()
            
            # Safety exit
            if any(w in text_lower for w in ["exit", "quit", "stop", "shutdown", "goodbye jarvis"]):
                self.speaker.speak("Shutting down. Goodbye, Sir.")
                self.is_running = False
                return

            # Configure graph
            config = {
                "configurable": {"thread_id": self.thread_id},
                "recursion_limit": 10
            }
            
            # Initial state
            initial_state = {
                "messages": [HumanMessage(content=text)],
                "next_action": "",
                "browser_contexts": {},
                "call_history": [],
                "error_count": 0
            }
            
            # Stream response for real-time feedback
            print("🤖 JARVIS: ", end="", flush=True)
            response_text = ""
            
            for event in self.graph.stream(
                initial_state,
                config=config,
                stream_mode="values"
            ):
                # Extract latest message
                if "messages" in event and event["messages"]:
                    last_msg = event["messages"][-1]
                    if hasattr(last_msg, 'content') and hasattr(last_msg, '__class__'):
                        # Only show AI messages
                        if 'AI' in last_msg.__class__.__name__:
                            content = last_msg.content
                            # Only print new content
                            if content != response_text:
                                # Print delta
                                delta = content[len(response_text):]
                                print(delta, end="", flush=True)
                                response_text = content
            
            print()  # New line after streaming
            
            # Speak final response
            if response_text:
                self.speaker.speak(response_text)
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            print(f"❌ Error: {e}")
            self.speaker.speak("I encountered an error processing that.")


if __name__ == "__main__":
    try:
        app = Jarvis()
        app.start()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
