"""
Contact Manager - Utility for managing contacts with fuzzy matching
"""
import json
import os
import re
from fuzzywuzzy import fuzz

class ContactManager:
    """Manages contact database with search and matching capabilities"""
    
    def __init__(self, contacts_file="data/contacts.json"):
        self.contacts_file = contacts_file
        self.contacts = self._load_contacts()
    
    def _load_contacts(self):
        """Load contacts from JSON file"""
        try:
            with open(self.contacts_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    
    def find_contact(self, query):
        """Find best matching contact with confidence score"""
        if not query:
            return None
        
        query = query.lower().strip()
        # Remove common filler words
        query = re.sub(r'\b(my|the|call|please|can you)\b', '', query, flags=re.IGNORECASE).strip()
        
        best_match = None
        best_score = 0
        
        for contact in self.contacts:
            # Score against display name
            score_name = fuzz.partial_ratio(query, contact['display_name'].lower())
            
            # Score against alternatives
            score_alt = 0
            if 'alternative_names' in contact:
                for alt in contact['alternative_names']:
                    s = fuzz.partial_ratio(query, alt.lower())
                    if s > score_alt:
                        score_alt = s
            
            # Take max score
            final_score = max(score_name, score_alt)
            
            if final_score > best_score:
                best_score = final_score
                best_match = contact
        
        # Return match if confidence is reasonable
        if best_score > 65:
            return {
                'match': best_match,
                'score': best_score,
                'name': best_match['display_name'],
                'phone': best_match.get('number') or best_match.get('phone_number', '')
            }
            
        return None
    
    def list_all(self):
        """List all contacts"""
        return [
            {
                'name': c['display_name'],
                'phone': c.get('number') or c.get('phone_number', ''),
                'is_favorite': c.get('is_favorite', False)
            }
            for c in self.contacts
        ]
    
    def list_favorites(self):
        """List only favorite contacts"""
        return [
            {
                'name': c['display_name'],
                'phone': c.get('number') or c.get('phone_number', ''),
                'is_favorite': True
            }
            for c in self.contacts if c.get('is_favorite', False)
        ]
