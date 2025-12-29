"""
Time and Date Commands
"""
from datetime import datetime

def get_time_date():
    """Return current time and date string"""
    now = datetime.now()
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%A, %B %d")
    return f"It is {time_str} on {date_str}."
