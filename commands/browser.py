"""
Browser Automation Commands
"""
import webbrowser

SITES = {
    "facebook": "https://www.facebook.com",
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com"
}

def open_site(site_name):
    """Open a website by name"""
    url = SITES.get(site_name.lower())
    if url:
        webbrowser.open(url)
        return True
    return False
