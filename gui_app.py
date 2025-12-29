"""
Modern GUI for JARVIS using CustomTkinter
LLM-First Architecture Enabled
"""
import customtkinter as ctk
import threading
import sys
import os
from datetime import datetime

# Import Logic
from voice.listener import Listener
from voice.speaker import Speaker
from chat.chat_logic import ChatLogic
from commands import weather, browser, call, time_cmd
from commands.contact_manager import list_contacts, get_contact_display_name

# Configuration
ctk.set_appearance_mode("Dark")  # Dark mode by default
ctk.set_default_color_theme("blue")

class JarvisGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Setup Window ---
        self.title("JARVIS Voice Assistant")
        self.geometry("1000x700")
        self.minsize(900, 600)
        
        # --- Backend Components ---
        try:
            self.speaker = Speaker()
            self.listener = Listener()
            self.chat = ChatLogic()
            self.is_listening = False
            self.is_running = True
        except Exception as e:
            print(f"❌ Error initializing components: {e}")
            self.quit()

        # --- GUI Layout ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ==== LEFT SIDEBAR ====
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew", padx=0, pady=0)
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        # Logo
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="⚡ JARVIS", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Status
        self.status_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="● Online", 
            text_color="green",
            font=ctk.CTkFont(size=14)
        )
        self.status_label.grid(row=1, column=0, padx=20, pady=5)

        # Microphone Button
        mic_text = "🎙️ Voice Input" if self.listener.use_mic else "⌨️ Text Mode"
        self.mic_button = ctk.CTkButton(
            self.sidebar_frame, 
            text=mic_text, 
            command=self.toggle_listening,
            height=40
        )
        self.mic_button.grid(row=2, column=0, padx=20, pady=15)
        
        if not self.listener.use_mic:
            self.mic_button.configure(state="disabled", text="⌨️ Text Only")

        # === QUICK COMMANDS ===
        self.quick_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Quick Commands",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.quick_label.grid(row=3, column=0, padx=20, pady=(15, 5))

        quick_commands = [
            ("🌤️ Weather", "weather"),
            ("🕐 Time", "what time is it"),
            ("📋 Contacts", "list contacts"),
        ]

        for idx, (label, cmd) in enumerate(quick_commands):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=label,
                command=lambda c=cmd: self.quick_command(c),
                height=32,
                font=ctk.CTkFont(size=12)
            )
            btn.grid(row=4+idx, column=0, padx=20, pady=5)

        # ==== CONTACTS PANEL ====
        self.contacts_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="⭐ Favorites",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.contacts_label.grid(row=7, column=0, padx=20, pady=(15, 5))

        # Contacts Scrollable Frame
        self.contacts_frame = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            width=180,
            height=150
        )
        self.contacts_frame.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.load_favorite_contacts()

        # ==== MAIN CHAT AREA ====
        self.chat_display = ctk.CTkTextbox(
            self,
            width=250,
            font=ctk.CTkFont(size=13),
            wrap="word"
        )
        self.chat_display.grid(row=0, column=1, columnspan=2, padx=(20, 20), pady=(20, 0), sticky="nsew")
        self.chat_display.configure(state="disabled")

        # ==== INPUT AREA ====
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text="Type your command or message...",
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.entry.grid(row=1, column=1, padx=(20, 10), pady=(15, 20), sticky="ew")
        self.entry.bind("<Return>", self.send_message_event)

        self.send_button = ctk.CTkButton(
            self,
            text="Send",
            command=self.send_message_event,
            width=100,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.send_button.grid(row=1, column=2, padx=(0, 20), pady=(15, 20))

        # ==== Initial Greeting ====
        self.add_message("System", "Initializing JARVIS...")
        self.after(500, self.startup_sequence)

    def startup_sequence(self):
        """Startup sequence with system status"""
        try:
            mode = "Voice + Text" if self.listener.use_mic else "Text Only"
            self.process_system_message(f"Jarvis online. Mode: {mode}")
            self.add_message("System", f"✓ All systems ready")
        except Exception as e:
            self.add_message("System", f"⚠️ Error: {e}")

    def load_favorite_contacts(self):
        """Load and display favorite contacts"""
        try:
            favorites = list_contacts(favorites_only=True)
            
            # Clear existing
            for widget in self.contacts_frame.winfo_children():
                widget.destroy()
            
            if not favorites:
                label = ctk.CTkLabel(
                    self.contacts_frame,
                    text="No favorites",
                    font=ctk.CTkFont(size=11),
                    text_color="gray"
                )
                label.pack(pady=5)
                return
            
            # Add contact buttons
            for contact in favorites[:6]:  # Show max 6
                display_name = get_contact_display_name(contact)
                btn = ctk.CTkButton(
                    self.contacts_frame,
                    text=f"📞 {display_name}",
                    command=lambda n=contact.get('name'): self.quick_call(n),
                    height=28,
                    font=ctk.CTkFont(size=11)
                )
                btn.pack(fill="x", pady=2)
                
        except Exception as e:
            print(f"❌ Error loading contacts: {e}")

    def quick_call(self, contact_name):
        """Quick call button action"""
        self.entry.delete(0, "end")
        self.entry.insert(0, f"call {contact_name}")
        self.send_message_event()

    def quick_command(self, command):
        """Execute a quick command"""
        self.entry.delete(0, "end")
        self.entry.insert(0, command)
        self.send_message_event()

    def add_message(self, sender, text, color=None):
        """Add text to chat window with optional color"""
        try:
            self.chat_display.configure(state="normal")
            timestamp = datetime.now().strftime("%H:%M")
            
            # Format message
            if sender == "System":
                msg = f"[{timestamp}] ⚙️ {text}\n\n"
            elif sender == "You":
                msg = f"[{timestamp}] 💬 You: {text}\n\n"
            else:
                msg = f"[{timestamp}] 🤖 JARVIS: {text}\n\n"
            
            self.chat_display.insert("end", msg)
            self.chat_display.configure(state="disabled")
            self.chat_display.see("end")
        except Exception as e:
            print(f"❌ Error adding message: {e}")

    def send_message_event(self, event=None):
        """Handle send message event"""
        text = self.entry.get().strip()
        if not text:
            return "break"
            
        self.entry.delete(0, "end")
        self.process_user_message(text)
        return "break"

    def process_user_message(self, text):
        """Process user message in background"""
        self.add_message("You", text)
        
        # Run command processing in background thread
        threading.Thread(target=self.execute_command, args=(text,), daemon=True).start()

    def process_system_message(self, text):
        """Process and speak system message"""
        self.add_message("JARVIS", text)
        try:
            self.speaker.speak(text)
        except Exception as e:
            print(f"❌ Speaker error: {e}")

    def execute_command(self, text):
        """Execute command using LLM-First Architecture"""
        try:
            text_lower = text.lower().strip()
            
            # Exit
            if any(w in text_lower for w in ["exit", "quit", "goodbye jarvis"]):
                self.after(0, lambda: self.process_system_message("Shutting down. Goodbye."))
                self.after(2000, self.quit)
                return

            # Initialize Architecture Lazy
            if not hasattr(self, 'intent_detector'):
                from agent.intent_detector import IntentDetector
                from executor.command_executor import CommandExecutor
                from memory.session_memory import SessionMemory
                
                self.intent_detector = IntentDetector()
                self.executor = CommandExecutor()
                self.memory = SessionMemory()

            # 1. Check Pending Confirmation
            if self.memory.pending_confirmation:
                if any(w in text_lower for w in ["yes", "confirm", "sure", "do it", "yeah", "okay"]):
                    result = self.executor.confirm_and_execute(self.memory)
                    self.after(0, lambda r=result: self.process_system_message(r.get("result")))
                    return
                elif any(w in text_lower for w in ["no", "cancel", "stop", "don't"]):
                    result = self.executor.cancel_pending(self.memory)
                    self.after(0, lambda r=result: self.process_system_message(r.get("result")))
                    return

            # 2. Detect Intent
            self.memory.add_message("user", text)
            self.after(0, lambda: self.status_label.configure(text="● Thinking...", text_color="orange"))
            
            intent_data = self.intent_detector.classify_intent(text, self.memory.conversation_history)
            
            # Internal logging only (not shown to user)
            intent_name = intent_data.get("intent", "UNKNOWN")

            # 3. Execute
            if intent_name == "UNKNOWN":
                 # Fallback to web search
                if any(w in text_lower for w in ["who", "what", "where", "when", "how", "why"]):
                    result = self.executor.execute_intent(
                        {"intent": "WEB_SEARCH", "parameters": {"query": text}}, 
                        self.memory
                    )
                else:
                    self.after(0, lambda: self.process_system_message("I didn't understanding that."))
                    self.after(0, lambda: self.status_label.configure(text="● Online", text_color="green"))
                    return
            else:
                result = self.executor.execute_intent(intent_data, self.memory)

            # 4. Handle Result
            res_text = result.get("result", "")
            
            if result.get("confirmation_needed"):
                self.after(0, lambda r=res_text: self.process_system_message(f"⚠️ {r}"))
            elif result.get("success"):
                if intent_name == "CHAT":
                    if not hasattr(self, 'chat_assistant'):
                        from chat.chat_handler import ChatHandler
                        self.chat_assistant = ChatHandler()
                        
                    response = self.chat_assistant.generate_response(text, self.memory.conversation_history)
                    self.after(0, lambda r=response: self.process_system_message(r))
                    self.memory.add_message("assistant", response)
                else:
                    self.after(0, lambda r=res_text: self.process_system_message(r))
                    self.memory.add_message("assistant", res_text)
            else:
                 self.after(0, lambda r=res_text: self.add_message("System", f"❌ {r}"))

            self.after(0, lambda: self.status_label.configure(text="● Online", text_color="green"))

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"❌ {error_msg}")
            self.after(0, lambda: self.add_message("System", error_msg))

    def toggle_listening(self):
        """Toggle voice listening mode"""
        if not self.listener.use_mic:
            self.process_system_message("Microphone not available. Using text mode.")
            return

        if self.is_listening:
            self.is_listening = False
            self.mic_button.configure(text="🎙️ Start Listen", fg_color=["#3B8ED0", "#1F6AA5"])
            self.status_label.configure(text="● Online", text_color="green")
        else:
            self.is_listening = True
            self.mic_button.configure(text="🛑 Stop Listen", fg_color="red")
            self.status_label.configure(text="● Listening...", text_color="red")
            threading.Thread(target=self.listen_loop, daemon=True).start()

    def listen_loop(self):
        """Background listening loop"""
        while self.is_listening:
            try:
                if self.listener.use_mic:
                    text = self.listener.listen()
                    if text:
                        self.after(0, lambda t=text: self.process_user_message(t))
                else:
                    self.is_listening = False
                    break
            except Exception as e:
                print(f"❌ Listen error: {e}")
                break

    def on_closing(self):
        """Handle window close"""
        self.is_running = False
        self.is_listening = False
        self.quit()

if __name__ == "__main__":
    try:
        app = JarvisGUI()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
