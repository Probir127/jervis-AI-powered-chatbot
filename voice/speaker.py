"""
Text-to-Speech Module using pyttsx3
"""
import pyttsx3
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

class Speaker:
    def __init__(self):
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', settings.VOICE_RATE)
            self.engine.setProperty('volume', settings.VOICE_VOLUME)
            
            # Select a voice (usually index 1 is female/softer on Windows, 0 is male)
            voices = self.engine.getProperty('voices')
            if len(voices) > 1:
                self.engine.setProperty('voice', voices[1].id) # Try Zira (female) or David (male)
            
        except Exception as e:
            print(f"Error initializing TTS: {e}")

    def speak(self, text):
        """Speak the given text"""
        print(f"JARVIS: {text}")
        if not text:
            return
        
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"Error speaking: {e}")
