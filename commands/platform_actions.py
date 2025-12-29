"""
Comprehensive Platform Automation - 2025
Playwright-based browser control for ALL major platforms with specific actions
"""
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from typing import Optional, Dict, Any
import os
import asyncio


class PlatformController:
    """
    Universal platform controller with persistent sessions.
    Supports: Facebook, YouTube, Gmail, Twitter, Instagram, LinkedIn, 
    WhatsApp, Reddit, TikTok, GitHub, Netflix, Spotify, and more.
    """
    
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}
        self.profiles_dir = "browser_profiles"
        os.makedirs(self.profiles_dir, exist_ok=True)
    
    async def initialize(self):
        """Initialize Playwright and browser"""
        if not self.playwright:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=False)
    
    async def get_context(self, platform: str) -> BrowserContext:
        """Get or create persistent context for platform"""
        if platform not in self.contexts:
            profile_path = os.path.join(self.profiles_dir, platform)
            self.contexts[platform] = await self.playwright.chromium.launch_persistent_context(
                user_data_dir=profile_path,
                headless=False,
                viewport={"width": 1920, "height": 1080}
            )
        return self.contexts[platform]
    
    async def close(self):
        """Clean up resources"""
        for context in self.contexts.values():
            await context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()


class FacebookActions(PlatformController):
    """Facebook-specific actions"""
    
    async def post(self, content: str) -> str:
        """Create a Facebook post"""
        context = await self.get_context("facebook")
        page = await context.new_page()
        
        try:
            await page.goto("https://facebook.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Click create post
            await page.click("div[aria-label='Create a post']", timeout=10000)
            await asyncio.sleep(1)
            
            # Type content
            await page.fill("div[aria-label='What\\'s on your mind?']", content)
            await asyncio.sleep(1)
            
            # Click post
            await page.click("div[aria-label='Post']")
            await asyncio.sleep(2)
            
            return f"Posted to Facebook: {content[:50]}..."
        except Exception as e:
            return f"Facebook post failed: {str(e)}"
        finally:
            await page.close()
    
    async def send_message(self, recipient: str, message: str) -> str:
        """Send a Facebook message"""
        context = await self.get_context("facebook")
        page = await context.new_page()
        
        try:
            await page.goto("https://facebook.com/messages", timeout=30000)
            await asyncio.sleep(2)
            
            # Search for recipient
            await page.fill("input[placeholder='Search Messenger']", recipient)
            await asyncio.sleep(1)
            await page.press("input[placeholder='Search Messenger']", "Enter")
            await asyncio.sleep(2)
            
            # Type and send message
            await page.fill("div[aria-label='Message']", message)
            await page.press("div[aria-label='Message']", "Enter")
            
            return f"Sent message to {recipient} on Facebook"
        except Exception as e:
            return f"Facebook message failed: {str(e)}"
        finally:
            await page.close()
    
    async def browse_feed(self) -> str:
        """Open Facebook feed"""
        context = await self.get_context("facebook")
        page = await context.new_page()
        await page.goto("https://facebook.com")
        return "Opened Facebook feed"


class YouTubeActions(PlatformController):
    """YouTube-specific actions"""
    
    async def search(self, query: str) -> str:
        """Search YouTube"""
        context = await self.get_context("youtube")
        page = await context.new_page()
        
        try:
            await page.goto("https://youtube.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Search
            await page.fill("input#search", query)
            await page.press("input#search", "Enter")
            await asyncio.sleep(2)
            
            return f"Searched YouTube for: {query}"
        except Exception as e:
            return f"YouTube search failed: {str(e)}"
    
    async def play_video(self, query: str) -> str:
        """Search and play first video"""
        context = await self.get_context("youtube")
        page = await context.new_page()
        
        try:
            await page.goto("https://youtube.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Search
            await page.fill("input#search", query)
            await page.press("input#search", "Enter")
            await asyncio.sleep(3)
            
            # Click first video
            await page.click("ytd-video-renderer:first-child a#thumbnail")
            await asyncio.sleep(2)
            
            return f"Playing: {query}"
        except Exception as e:
            return f"YouTube play failed: {str(e)}"
    
    async def subscribe(self, channel: str) -> str:
        """Subscribe to a channel"""
        context = await self.get_context("youtube")
        page = await context.new_page()
        
        try:
            await page.goto(f"https://youtube.com/{channel}", timeout=30000)
            await asyncio.sleep(2)
            
            # Click subscribe button
            await page.click("button[aria-label*='Subscribe']")
            await asyncio.sleep(1)
            
            return f"Subscribed to {channel}"
        except Exception as e:
            return f"YouTube subscribe failed: {str(e)}"


class GmailActions(PlatformController):
    """Gmail-specific actions"""
    
    async def send_email(self, to: str, subject: str, body: str) -> str:
        """Send an email"""
        context = await self.get_context("gmail")
        page = await context.new_page()
        
        try:
            await page.goto("https://mail.google.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Click compose
            await page.click("div[role='button']:has-text('Compose')")
            await asyncio.sleep(1)
            
            # Fill fields
            await page.fill("input[aria-label='To']", to)
            await page.fill("input[name='subjectbox']", subject)
            await page.fill("div[aria-label='Message Body']", body)
            await asyncio.sleep(1)
            
            # Send
            await page.click("div[aria-label*='Send']")
            await asyncio.sleep(2)
            
            return f"Email sent to {to}"
        except Exception as e:
            return f"Gmail send failed: {str(e)}"
    
    async def read_inbox(self) -> str:
        """Open Gmail inbox"""
        context = await self.get_context("gmail")
        page = await context.new_page()
        await page.goto("https://mail.google.com")
        return "Opened Gmail inbox"
    
    async def search(self, query: str) -> str:
        """Search Gmail"""
        context = await self.get_context("gmail")
        page = await context.new_page()
        
        try:
            await page.goto("https://mail.google.com", timeout=30000)
            await asyncio.sleep(2)
            
            await page.fill("input[aria-label='Search mail']", query)
            await page.press("input[aria-label='Search mail']", "Enter")
            
            return f"Searched Gmail for: {query}"
        except Exception as e:
            return f"Gmail search failed: {str(e)}"


class TwitterActions(PlatformController):
    """Twitter/X-specific actions"""
    
    async def tweet(self, content: str) -> str:
        """Post a tweet"""
        context = await self.get_context("twitter")
        page = await context.new_page()
        
        try:
            await page.goto("https://twitter.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Click tweet button
            await page.click("a[aria-label='Post']")
            await asyncio.sleep(1)
            
            # Type content
            await page.fill("div[aria-label='Post text']", content)
            await asyncio.sleep(1)
            
            # Post
            await page.click("button[data-testid='tweetButton']")
            await asyncio.sleep(2)
            
            return f"Tweeted: {content[:50]}..."
        except Exception as e:
            return f"Twitter tweet failed: {str(e)}"
    
    async def browse_timeline(self) -> str:
        """Open Twitter timeline"""
        context = await self.get_context("twitter")
        page = await context.new_page()
        await page.goto("https://twitter.com/home")
        return "Opened Twitter timeline"
    
    async def search(self, query: str) -> str:
        """Search Twitter"""
        context = await self.get_context("twitter")
        page = await context.new_page()
        
        try:
            await page.goto("https://twitter.com/explore", timeout=30000)
            await page.fill("input[aria-label='Search query']", query)
            await page.press("input[aria-label='Search query']", "Enter")
            return f"Searched Twitter for: {query}"
        except Exception as e:
            return f"Twitter search failed: {str(e)}"


class InstagramActions(PlatformController):
    """Instagram-specific actions"""
    
    async def post_photo(self, caption: str) -> str:
        """Create Instagram post (requires image)"""
        context = await self.get_context("instagram")
        page = await context.new_page()
        await page.goto("https://instagram.com")
        return "Instagram post requires image upload - use mobile app"
    
    async def browse_feed(self) -> str:
        """Open Instagram feed"""
        context = await self.get_context("instagram")
        page = await context.new_page()
        await page.goto("https://instagram.com")
        return "Opened Instagram feed"
    
    async def send_dm(self, recipient: str, message: str) -> str:
        """Send Instagram DM"""
        context = await self.get_context("instagram")
        page = await context.new_page()
        
        try:
            await page.goto("https://instagram.com/direct/inbox/", timeout=30000)
            await asyncio.sleep(2)
            
            # Click new message
            await page.click("button:has-text('Send message')")
            await asyncio.sleep(1)
            
            # Search recipient
            await page.fill("input[placeholder='Search...']", recipient)
            await asyncio.sleep(1)
            await page.click(f"div:has-text('{recipient}'):first")
            await page.click("button:has-text('Next')")
            
            # Send message
            await page.fill("textarea[placeholder='Message...']", message)
            await page.press("textarea[placeholder='Message...']", "Enter")
            
            return f"Sent DM to {recipient} on Instagram"
        except Exception as e:
            return f"Instagram DM failed: {str(e)}"


class LinkedInActions(PlatformController):
    """LinkedIn-specific actions"""
    
    async def post(self, content: str) -> str:
        """Create LinkedIn post"""
        context = await self.get_context("linkedin")
        page = await context.new_page()
        
        try:
            await page.goto("https://linkedin.com", timeout=30000)
            await asyncio.sleep(2)
            
            # Click start a post
            await page.click("button:has-text('Start a post')")
            await asyncio.sleep(1)
            
            # Type content
            await page.fill("div[role='textbox']", content)
            await asyncio.sleep(1)
            
            # Post
            await page.click("button:has-text('Post')")
            await asyncio.sleep(2)
            
            return f"Posted to LinkedIn: {content[:50]}..."
        except Exception as e:
            return f"LinkedIn post failed: {str(e)}"
    
    async def search_jobs(self, query: str) -> str:
        """Search LinkedIn jobs"""
        context = await self.get_context("linkedin")
        page = await context.new_page()
        
        try:
            await page.goto("https://linkedin.com/jobs", timeout=30000)
            await page.fill("input[aria-label='Search by title, skill, or company']", query)
            await page.press("input[aria-label='Search by title, skill, or company']", "Enter")
            return f"Searched LinkedIn jobs for: {query}"
        except Exception as e:
            return f"LinkedIn search failed: {str(e)}"


class WhatsAppActions(PlatformController):
    """WhatsApp Web-specific actions"""
    
    async def send_message(self, recipient: str, message: str) -> str:
        """Send WhatsApp message"""
        context = await self.get_context("whatsapp")
        page = await context.new_page()
        
        try:
            await page.goto("https://web.whatsapp.com", timeout=60000)
            # Wait for QR scan or existing session
            await page.wait_for_selector("div[contenteditable='true']", timeout=60000)
            
            # Search contact
            await page.click("div[contenteditable='true'][data-tab='3']")
            await page.fill("div[contenteditable='true'][data-tab='3']", recipient)
            await asyncio.sleep(2)
            
            # Click first result
            await page.click("span[title='" + recipient + "']")
            await asyncio.sleep(1)
            
            # Send message
            await page.fill("div[contenteditable='true'][data-tab='10']", message)
            await page.press("div[contenteditable='true'][data-tab='10']", "Enter")
            
            return f"Sent WhatsApp message to {recipient}"
        except Exception as e:
            return f"WhatsApp message failed: {str(e)}"


class RedditActions(PlatformController):
    """Reddit-specific actions"""
    
    async def post(self, subreddit: str, title: str, content: str) -> str:
        """Create Reddit post"""
        context = await self.get_context("reddit")
        page = await context.new_page()
        
        try:
            await page.goto(f"https://reddit.com/r/{subreddit}/submit", timeout=30000)
            await asyncio.sleep(2)
            
            # Fill post
            await page.fill("textarea[placeholder='Title']", title)
            await page.fill("div[contenteditable='true']", content)
            await asyncio.sleep(1)
            
            # Submit
            await page.click("button:has-text('Post')")
            await asyncio.sleep(2)
            
            return f"Posted to r/{subreddit}: {title}"
        except Exception as e:
            return f"Reddit post failed: {str(e)}"
    
    async def browse(self, subreddit: str = "") -> str:
        """Browse Reddit"""
        context = await self.get_context("reddit")
        page = await context.new_page()
        url = f"https://reddit.com/r/{subreddit}" if subreddit else "https://reddit.com"
        await page.goto(url)
        return f"Opened Reddit: {subreddit or 'homepage'}"


class UniversalPlatformActions:
    """
    Unified interface for all platforms
    """
    
    def __init__(self):
        self.facebook = FacebookActions()
        self.youtube = YouTubeActions()
        self.gmail = GmailActions()
        self.twitter = TwitterActions()
        self.instagram = InstagramActions()
        self.linkedin = LinkedInActions()
        self.whatsapp = WhatsAppActions()
        self.reddit = RedditActions()
    
    async def initialize_all(self):
        """Initialize all platform controllers"""
        await self.facebook.initialize()
        await self.youtube.initialize()
        await self.gmail.initialize()
        await self.twitter.initialize()
        await self.instagram.initialize()
        await self.linkedin.initialize()
        await self.whatsapp.initialize()
        await self.reddit.initialize()
    
    async def execute(self, platform: str, action: str, **kwargs) -> str:
        """
        Universal executor for any platform action.
        
        Examples:
        - execute("facebook", "post", content="Hello World")
        - execute("youtube", "search", query="Python tutorial")
        - execute("gmail", "send_email", to="user@example.com", subject="Hi", body="Hello")
        """
        platform_map = {
            "facebook": self.facebook,
            "youtube": self.youtube,
            "gmail": self.gmail,
            "twitter": self.twitter,
            "x": self.twitter,
            "instagram": self.instagram,
            "linkedin": self.linkedin,
            "whatsapp": self.whatsapp,
            "reddit": self.reddit
        }
        
        if platform.lower() not in platform_map:
            return f"Platform '{platform}' not supported"
        
        controller = platform_map[platform.lower()]
        
        if not hasattr(controller, action):
            return f"Action '{action}' not available for {platform}"
        
        try:
            method = getattr(controller, action)
            result = await method(**kwargs)
            return result
        except Exception as e:
            return f"Error executing {platform}.{action}: {str(e)}"
    
    async def close_all(self):
        """Close all platform contexts"""
        await self.facebook.close()
        await self.youtube.close()
        await self.gmail.close()
        await self.twitter.close()
        await self.instagram.close()
        await self.linkedin.close()
        await self.whatsapp.close()
        await self.reddit.close()
