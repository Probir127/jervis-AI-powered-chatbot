"""
Contact Management Utilities
"""
import json
import os
import re

CONTACTS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'contacts.json')

def load_contacts():
    """Load contacts from JSON file"""
    try:
        with open(CONTACTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("Error: contacts.json is corrupted")
        return []
    except Exception as e:
        print(f"Error loading contacts: {e}")
        return []

def save_contacts(contacts):
    """Save contacts to JSON file"""
    try:
        with open(CONTACTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(contacts, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving contacts: {e}")
        return False

def normalize_name(name):
    """Normalize a name for comparison"""
    if not name:
        return ""
    # Convert to lowercase, remove extra spaces
    return ' '.join(name.lower().strip().split())

def validate_phone_number(number):
    """Validate phone number format (Bangladesh format)"""
    if not number:
        return False
    # Remove spaces, dashes, etc.
    clean = re.sub(r'[^\d+]', '', number)
    # Check if it's a valid Bangladesh number (880XXXXXXXXXX or +880XXXXXXXXXX)
    if re.match(r'^(\+?880|0)?1[3-9]\d{8}$', clean):
        return True
    return False

def format_phone_number(number):
    """Format phone number to standard format (880XXXXXXXXXX)"""
    if not number:
        return None
    # Remove all non-digit characters except +
    clean = re.sub(r'[^\d+]', '', number)
    # Convert to 880XXXXXXXXXX format
    if clean.startswith('+880'):
        return clean[1:]  # Remove +
    elif clean.startswith('880'):
        return clean
    elif clean.startswith('0'):
        return '880' + clean[1:]
    elif clean.startswith('1'):
        return '880' + clean
    return clean

def search_contact(query):
    """
    Search for a contact by name (supports partial matching and alternatives)
    Returns the contact dict if found, None otherwise
    """
    if not query:
        return None
    
    contacts = load_contacts()
    query_norm = normalize_name(query)
    
    # First try: exact match on primary name
    for contact in contacts:
        if normalize_name(contact.get('name', '')) == query_norm:
            return contact
    
    # Second try: exact match on display name
    for contact in contacts:
        if normalize_name(contact.get('display_name', '')) == query_norm:
            return contact
    
    # Third try: exact match on alternative names
    for contact in contacts:
        alt_names = contact.get('alternative_names', [])
        for alt in alt_names:
            if normalize_name(alt) == query_norm:
                return contact
    
    # Fourth try: partial match (query is part of name)
    for contact in contacts:
        if query_norm in normalize_name(contact.get('name', '')):
            return contact
        if query_norm in normalize_name(contact.get('display_name', '')):
            return contact
        alt_names = contact.get('alternative_names', [])
        for alt in alt_names:
            if query_norm in normalize_name(alt):
                return contact
    
    return None

def list_contacts(favorites_only=False):
    """
    List all contacts or only favorites
    Returns list of contact dicts
    """
    contacts = load_contacts()
    if favorites_only:
        return [c for c in contacts if c.get('favorite', False)]
    return contacts

def add_contact(name, display_name, number, alternative_names=None, favorite=False):
    """
    Add a new contact
    Returns True if successful, False otherwise
    """
    if not name or not number:
        return False
    
    # Validate phone number
    if not validate_phone_number(number):
        print(f"Invalid phone number: {number}")
        return False
    
    # Format phone number
    formatted_number = format_phone_number(number)
    
    # Check if contact already exists
    if search_contact(name):
        print(f"Contact '{name}' already exists")
        return False
    
    # Create new contact
    new_contact = {
        "name": normalize_name(name),
        "display_name": display_name or name,
        "alternative_names": alternative_names or [],
        "number": formatted_number,
        "favorite": favorite
    }
    
    # Add to contacts
    contacts = load_contacts()
    contacts.append(new_contact)
    
    return save_contacts(contacts)

def remove_contact(name):
    """
    Remove a contact by name
    Returns True if successful, False otherwise
    """
    contact = search_contact(name)
    if not contact:
        print(f"Contact '{name}' not found")
        return False
    
    contacts = load_contacts()
    contacts = [c for c in contacts if c.get('name') != contact.get('name')]
    
    return save_contacts(contacts)

def get_contact_display_name(contact):
    """Get the display name for a contact"""
    if not contact:
        return "Unknown"
    return contact.get('display_name', contact.get('name', 'Unknown'))
