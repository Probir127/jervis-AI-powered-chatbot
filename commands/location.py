"""
Location Command
Note: Accurate GPS location requires browser permissions
For now, provides general location or asks user to enable in browser
"""
import geocoder

def get_location():
    """
    Get location - IP-based fallback
    For GPS accuracy, use browser's built-in location services
    """
    try:
        g = geocoder.ip('me')
        if g.ok:
            city = g.city or "Unknown City"
            country = g.country or "BD"
            return f"Approximate location (IP-based): {city}, {country}. For precise GPS location, please enable location services in your browser settings."
        else:
            return "For accurate location, please enable GPS/location services in your browser and refresh the page."
    except Exception as e:
        return f"Location services unavailable. For GPS accuracy, enable location in your browser settings."
