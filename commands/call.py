"""
Call/Contact Commands
Enhanced with confirmation step - asks user to confirm before calling
"""
import webbrowser
from commands.contact_manager import search_contact, list_contacts, get_contact_display_name

# Pending call storage for confirmation
pending_call = {}

def make_call(name, skip_confirmation=True):
    """
    Initiate a call via WhatsApp Web with confirmation step
    
    Args:
        name: Contact name to search for
        skip_confirmation: Skip confirmation if True
    
    Returns:
        dict or string message
    """
    global pending_call
    
    if not name or not name.strip():
        return "Please specify who you'd like to call."
    
    # Search for contact
    contact = search_contact(name)
    
    if not contact:
        # Provide helpful suggestions
        favorites = list_contacts(favorites_only=True)
        if favorites:
            fav_names = ", ".join([c.get('display_name', c.get('name', '')) for c in favorites[:3]])
            return f"I couldn't find contact '{name}'. Try: {fav_names}"
        else:
            return f"I couldn't find contact '{name}'. Use 'list contacts' to see available contacts."
    
    # Get display name and number
    display_name = get_contact_display_name(contact)
    number = contact.get('number')
    
    if not number:
        return f"Contact '{display_name}' doesn't have a phone number saved."
    
    # Format number for display
    formatted_number = f"+{number}" if not number.startswith('+') else number
    
    # Store for confirmation
    pending_call['contact'] = contact
    pending_call['display_name'] = display_name
    pending_call['number'] = number
    
    # Ask for confirmation
    if not skip_confirmation:
        return {
            "needs_confirmation": True,
            "message": f"Found: {display_name} ({formatted_number}). Say 'yes' to call, or 'no' to cancel."
        }
    
    # Proceed with call
    return complete_call()

def complete_call():
    """Complete the pending call"""
    global pending_call
    
    if not pending_call:
        return "No pending call to complete."
    
    display_name = pending_call.get('display_name', 'Unknown')
    number = pending_call.get('number')
    
    if not number:
        pending_call = {}
        return "No phone number available."
    
    try:
        # Open WhatsApp Web
        whatsapp_url = f"https://wa.me/{number}"
        webbrowser.open(whatsapp_url)
        result = f"Opening WhatsApp to call {display_name}..."
        pending_call = {}  # Clear pending call
        return result
    except Exception as e:
        pending_call = {}
        return f"Failed to open WhatsApp. Error: {str(e)}"

def cancel_call():
    """Cancel the pending call"""
    global pending_call
    pending_call = {}
    return "Call cancelled."

def show_contacts(favorites_only=False):
    """
    List available contacts
    
    Args:
        favorites_only: If True, only show favorite contacts
    
    Returns:
        String message with contact list
    """
    contacts = list_contacts(favorites_only=favorites_only)
    
    if not contacts:
        if favorites_only:
            return "You don't have any favorite contacts saved."
        else:
            return "You don't have any contacts saved."
    
    # Build contact list
    if favorites_only:
        header = "Favorite contacts:"
    else:
        header = "Available contacts:"
    
    contact_list = []
    for contact in contacts:
        display_name = get_contact_display_name(contact)
        number = contact.get('number', '')
        formatted_number = f"+{number}" if number and not number.startswith('+') else number
        is_fav = " ⭐" if contact.get('favorite', False) else ""
        contact_list.append(f"  • {display_name}{is_fav} ({formatted_number})")
    
    return header + "\n" + "\n".join(contact_list)
