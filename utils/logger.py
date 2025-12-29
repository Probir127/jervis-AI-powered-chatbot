"""
Centralized Logging Module for JARVIS
Handles all application logging with rotation and formatting
"""
import logging
import os
from logging.handlers import RotatingFileHandler

# Ensure logs directory exists
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

LOG_FILE = os.path.join(LOG_DIR, 'jarvis.log')

def setup_logger(name="JARVIS", level=logging.INFO):
    """
    Setup and return a logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers if setup needed multiple times
    if logger.handlers:
        return logger

    # File Handler (Rotating)
    # Max file size: 5MB, Keep last 3 backups
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8')
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(level)
    
    # Console Handler (Optional: only critical stuff to console to keep CLI clean?)
    # For now, let's keep console clean and only log ERRORs or critical info
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.ERROR) # Only show errors in console, regular info goes to file

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Create global logger instance
logger = setup_logger()
