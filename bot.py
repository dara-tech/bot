#!/usr/bin/env python3
"""
Web Bot with Ad Clicking and IP Rotation
Supports country-based proxy rotation for visiting websites and clicking ads
"""

import asyncio
import random
import time
from typing import List, Optional, Dict
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

try:
    from proxy_providers import get_proxy_provider
except ImportError:
    get_proxy_provider = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ProxyConfig:
    """Proxy configuration"""
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    country: Optional[str] = None


@dataclass
class SessionStats:
    """Session statistics"""
    total_visits: int = 0
    successful_visits: int = 0
    failed_visits: int = 0
    total_ads_found: int = 0
    total_ads_clicked: int = 0
    start_time: Optional[datetime] = None
    last_update: Optional[datetime] = None
    visits_by_url: Dict[str, int] = field(default_factory=dict)
    visits_by_country: Dict[str, int] = field(default_factory=dict)


class AdBot:
    """Bot for visiting websites and clicking ads with IP rotation"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config = self._load_config(config_file)
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.proxies: List[ProxyConfig] = []
        self.current_proxy: Optional[ProxyConfig] = None
        self.stats = SessionStats()
        self.stats.start_time = datetime.now()
        self.progress_file = self.config.get("progress_file", "progress.json")
        self.stats_file = self.config.get("stats_file", "stats.json")
        self._load_progress()
        
    def _load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Config file {config_file} not found. Using defaults.")
            return {
                "target_urls": [],
                "countries": ["US", "UK", "CA", "DE", "FR"],
                "proxy_provider": "manual",
                "proxies": [],
                "ad_selectors": [
                    "a[href*='googleadservices.com']",
                    "a[href*='doubleclick.net']",
                    ".advertisement",
                    "[class*='ad']",
                    "[id*='ad']",
                    "iframe[src*='ads']"
                ],
                "visit_duration_min": 5,
                "visit_duration_max": 15,
                "click_delay_min": 2,
                "click_delay_max": 5,
                "headless": False,
                "user_agent_rotation": True
            }
    
    def load_proxies(self):
        """Load proxy list from config or proxy provider"""
        provider_name = self.config.get("proxy_provider", "manual")
        
        if provider_name == "manual":
            proxies_data = self.config.get("proxies", [])
            for proxy_data in proxies_data:
                self.proxies.append(ProxyConfig(
                    host=proxy_data.get("host"),
                    port=proxy_data.get("port"),
                    username=proxy_data.get("username"),
                    password=proxy_data.get("password"),
                    country=proxy_data.get("country", "US")
                ))
        else:
            # Use proxy provider
            if get_proxy_provider:
                provider_config = self.config.get("provider_config", {})
                provider = get_proxy_provider(provider_name, **provider_config)
                
                if provider:
                    countries = self.config.get("countries", ["US"])
                    for country in countries:
                        country_proxies = provider.get_proxies_by_country(country)
                        self.proxies.extend(country_proxies)
                else:
                    logger.warning(f"Unknown proxy provider: {provider_name}")
            else:
                logger.warning("Proxy provider module not available")
        
        logger.info(f"Loaded {len(self.proxies)} proxies")
    
    def _load_progress(self):
        """Load progress from file if exists"""
        if self.config.get("save_progress", True) and Path(self.progress_file).exists():
            try:
                with open(self.progress_file, 'r') as f:
                    data = json.load(f)
                    self.stats.total_visits = data.get("total_visits", 0)
                    self.stats.successful_visits = data.get("successful_visits", 0)
                    self.stats.failed_visits = data.get("failed_visits", 0)
                    self.stats.total_ads_found = data.get("total_ads_found", 0)
                    self.stats.total_ads_clicked = data.get("total_ads_clicked", 0)
                    self.stats.visits_by_url = data.get("visits_by_url", {})
                    self.stats.visits_by_country = data.get("visits_by_country", {})
                    logger.info(f"Loaded progress: {self.stats.total_visits} visits completed")
            except Exception as e:
                logger.warning(f"Could not load progress: {e}")
    
    def _save_progress(self):
        """Save progress to file"""
        if self.config.get("save_progress", True):
            try:
                self.stats.last_update = datetime.now()
                data = {
                    "total_visits": self.stats.total_visits,
                    "successful_visits": self.stats.successful_visits,
                    "failed_visits": self.stats.failed_visits,
                    "total_ads_found": self.stats.total_ads_found,
                    "total_ads_clicked": self.stats.total_ads_clicked,
                    "visits_by_url": self.stats.visits_by_url,
                    "visits_by_country": self.stats.visits_by_country,
                    "last_update": self.stats.last_update.isoformat() if self.stats.last_update else None,
                    "start_time": self.stats.start_time.isoformat() if self.stats.start_time else None
                }
                with open(self.progress_file, 'w') as f:
                    json.dump(data, f, indent=2)
            except Exception as e:
                logger.warning(f"Could not save progress: {e}")
    
    def _save_stats(self):
        """Save detailed statistics"""
        try:
            elapsed = (datetime.now() - self.stats.start_time).total_seconds() if self.stats.start_time else 0
            stats_data = {
                "summary": {
                    "total_visits": self.stats.total_visits,
                    "successful_visits": self.stats.successful_visits,
                    "failed_visits": self.stats.failed_visits,
                    "success_rate": f"{(self.stats.successful_visits / self.stats.total_visits * 100):.2f}%" if self.stats.total_visits > 0 else "0%",
                    "total_ads_found": self.stats.total_ads_found,
                    "total_ads_clicked": self.stats.total_ads_clicked,
                    "avg_ads_per_visit": f"{(self.stats.total_ads_found / self.stats.total_visits):.2f}" if self.stats.total_visits > 0 else "0",
                    "elapsed_seconds": elapsed,
                    "visits_per_hour": f"{(self.stats.total_visits / (elapsed / 3600)):.2f}" if elapsed > 0 else "0"
                },
                "by_url": self.stats.visits_by_url,
                "by_country": self.stats.visits_by_country,
                "start_time": self.stats.start_time.isoformat() if self.stats.start_time else None,
                "last_update": datetime.now().isoformat()
            }
            with open(self.stats_file, 'w') as f:
                json.dump(stats_data, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save stats: {e}")
    
    def _print_stats(self):
        """Print current statistics"""
        elapsed = (datetime.now() - self.stats.start_time).total_seconds() if self.stats.start_time else 0
        hours = elapsed / 3600
        
        print("\n" + "="*60)
        print("SESSION STATISTICS")
        print("="*60)
        print(f"Total Visits: {self.stats.total_visits}")
        print(f"Successful: {self.stats.successful_visits}")
        print(f"Failed: {self.stats.failed_visits}")
        if self.stats.total_visits > 0:
            print(f"Success Rate: {(self.stats.successful_visits / self.stats.total_visits * 100):.2f}%")
        print(f"Total Ads Found: {self.stats.total_ads_found}")
        print(f"Total Ads Clicked: {self.stats.total_ads_clicked}")
        if self.stats.total_visits > 0:
            print(f"Avg Ads/Visit: {(self.stats.total_ads_found / self.stats.total_visits):.2f}")
        if hours > 0:
            print(f"Visits/Hour: {(self.stats.total_visits / hours):.2f}")
        print(f"Elapsed Time: {int(elapsed//3600)}h {int((elapsed%3600)//60)}m {int(elapsed%60)}s")
        print("="*60 + "\n")
    
    def get_random_proxy_by_country(self, country: Optional[str] = None) -> Optional[ProxyConfig]:
        """Get a random proxy for a specific country"""
        if not self.proxies:
            return None
        
        if country:
            country_proxies = [p for p in self.proxies if p.country == country.upper()]
            if country_proxies:
                return random.choice(country_proxies)
        
        # If no country specified or no proxies for that country, return random
        return random.choice(self.proxies)
    
    def get_random_user_agent(self) -> str:
        """Get a random user agent string"""
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
        ]
        return random.choice(user_agents)
    
    def _get_stealth_script(self) -> str:
        """Get comprehensive stealth script to avoid bot detection"""
        return """
        // Remove webdriver property
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        
        // Override plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
        
        // Override languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        
        // Override permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        
        // Chrome runtime
        window.chrome = {
            runtime: {}
        };
        
        // Override getParameter
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) {
                return 'Intel Inc.';
            }
            if (parameter === 37446) {
                return 'Intel Iris OpenGL Engine';
            }
            return getParameter(parameter);
        };
        
        // Canvas fingerprint protection
        const toBlob = HTMLCanvasElement.prototype.toBlob;
        const toDataURL = HTMLCanvasElement.prototype.toDataURL;
        const getImageData = CanvasRenderingContext2D.prototype.getImageData;
        
        // Add noise to canvas
        const noise = () => Math.random() * 0.0001;
        HTMLCanvasElement.prototype.toBlob = function(callback, type, quality) {
            const canvas = this;
            const context = canvas.getContext('2d');
            if (context) {
                const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
                for (let i = 0; i < imageData.data.length; i += 4) {
                    imageData.data[i] += noise();
                }
                context.putImageData(imageData, 0, 0);
            }
            return toBlob.apply(this, [callback, type, quality]);
        };
        
        HTMLCanvasElement.prototype.toDataURL = function(type, quality) {
            const canvas = this;
            const context = canvas.getContext('2d');
            if (context) {
                const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
                for (let i = 0; i < imageData.data.length; i += 4) {
                    imageData.data[i] += noise();
                }
                context.putImageData(imageData, 0, 0);
            }
            return toDataURL.apply(this, [type, quality]);
        };
        
        // Override automation indicators
        Object.defineProperty(navigator, 'hardwareConcurrency', {
            get: () => 8
        });
        
        Object.defineProperty(navigator, 'deviceMemory', {
            get: () => 8
        });
        
        // Override connection
        Object.defineProperty(navigator, 'connection', {
            get: () => ({
                effectiveType: '4g',
                rtt: 50,
                downlink: 10,
                saveData: false
            })
        });
        
        // Override battery API
        if (navigator.getBattery) {
            navigator.getBattery = () => Promise.resolve({
                charging: true,
                chargingTime: 0,
                dischargingTime: Infinity,
                level: 1
            });
        }
        
        // Remove automation flags
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
        """
    
    async def _apply_stealth_measures(self):
        """Apply additional stealth measures to the page"""
        if not self.page:
            return
        
        # Override navigator properties
        await self.page.add_init_script("""
            // Override timezone
            Date.prototype.getTimezoneOffset = function() {
                return -300; // EST timezone
            };
            
            // Override screen properties
            Object.defineProperty(screen, 'availWidth', { get: () => 1920 });
            Object.defineProperty(screen, 'availHeight', { get: () => 1080 });
            Object.defineProperty(screen, 'width', { get: () => 1920 });
            Object.defineProperty(screen, 'height', { get: () => 1080 });
        """)
        
        # Set extra HTTP headers
        await self.context.set_extra_http_headers({
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Cache-Control": "max-age=0"
        })
    
    async def init_browser(self, proxy: Optional[ProxyConfig] = None):
        """Initialize browser with optional proxy"""
        playwright = await async_playwright().start()
        
        proxy_dict = None
        if proxy:
            proxy_dict = {
                "server": f"http://{proxy.host}:{proxy.port}"
            }
            if proxy.username and proxy.password:
                proxy_dict["username"] = proxy.username
                proxy_dict["password"] = proxy.password
        
        browser_args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-infobars",
            "--disable-web-security",
            "--disable-features=IsolateOrigins,site-per-process",
            "--disable-site-isolation-trials",
            "--disable-background-networking",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-breakpad",
            "--disable-client-side-phishing-detection",
            "--disable-component-extensions-with-background-pages",
            "--disable-default-apps",
            "--disable-extensions",
            "--disable-hang-monitor",
            "--disable-popup-blocking",
            "--disable-prompt-on-repost",
            "--disable-sync",
            "--disable-translate",
            "--metrics-recording-only",
            "--no-first-run",
            "--safebrowsing-disable-auto-update",
            "--enable-automation",
            "--password-store=basic",
            "--use-mock-keychain"
        ]
        
        self.browser = await playwright.chromium.launch(
            headless=self.config.get("headless", False),
            args=browser_args
        )
        
        context_options = {
            "viewport": {"width": 1920, "height": 1080},
            "user_agent": self.get_random_user_agent() if self.config.get("user_agent_rotation") else None,
            "locale": "en-US",
            "timezone_id": "America/New_York"
        }
        
        if proxy_dict:
            context_options["proxy"] = proxy_dict
        
        self.context = await self.browser.new_context(**context_options)
        
        # Add comprehensive stealth settings to avoid detection
        await self.context.add_init_script(self._get_stealth_script())
        
        self.page = await self.context.new_page()
        
        # Additional stealth measures
        await self._apply_stealth_measures()
        self.current_proxy = proxy
        
        logger.info(f"Browser initialized with proxy: {proxy.host if proxy else 'None'}")
    
    async def visit_website(self, url: str):
        """Visit a website with human-like behavior"""
        if not self.page:
            raise Exception("Browser not initialized")
        
        logger.info(f"Visiting: {url}")
        
        try:
            # Navigate to the page
            await self.page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Random scroll to simulate human behavior
            await self._human_like_scroll()
            
            # Random wait time
            wait_time = random.uniform(
                self.config.get("visit_duration_min", 5),
                self.config.get("visit_duration_max", 15)
            )
            logger.info(f"Waiting {wait_time:.2f} seconds on page...")
            await asyncio.sleep(wait_time)
            
        except Exception as e:
            logger.error(f"Error visiting {url}: {str(e)}")
            raise
    
    async def _human_like_scroll(self):
        """Simulate human-like scrolling behavior"""
        scroll_steps = random.randint(3, 7)
        for _ in range(scroll_steps):
            scroll_amount = random.randint(200, 800)
            await self.page.evaluate(f"window.scrollBy(0, {scroll_amount})")
            await asyncio.sleep(random.uniform(0.5, 2.0))
        
        # Sometimes scroll back up
        if random.random() > 0.5:
            await self.page.evaluate("window.scrollTo(0, 0)")
            await asyncio.sleep(random.uniform(0.5, 1.5))
    
    async def find_ads(self) -> List:
        """Find ad elements on the page, including specific ad provider URLs"""
        if not self.page:
            return []
        
        ads = []
        selectors = self.config.get("ad_selectors", [])
        
        # Wait for page to load ads (configurable)
        wait_time = self.config.get("wait_for_ads_seconds", 5)
        await asyncio.sleep(random.uniform(wait_time - 1, wait_time + 2))
        
        # Try multiple times to catch dynamically loaded ads
        for attempt in range(3):
            for selector in selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    ads.extend(elements)
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {str(e)}")
            
            # Also search for links containing specific ad provider domains
            try:
                all_links = await self.page.query_selector_all("a[href]")
                ad_domains = ["otieu.com", "effectivegatecpm.com", "googleadservices.com", 
                             "doubleclick.net", "googlesyndication.com"]
                
                for link in all_links:
                    try:
                        href = await link.get_attribute("href")
                        if href and any(domain in href.lower() for domain in ad_domains):
                            ads.append(link)
                    except:
                        pass
            except Exception as e:
                logger.debug(f"Link search failed: {str(e)}")
            
            if ads:
                break
            await asyncio.sleep(1)
        
        # Remove duplicates and filter visible ads
        unique_ads = []
        seen = set()
        for ad in ads:
            try:
                # Check if element is visible
                is_visible = await ad.evaluate("""
                    el => {
                        const rect = el.getBoundingClientRect();
                        const style = window.getComputedStyle(el);
                        return rect.width > 0 && rect.height > 0 && 
                               style.display !== 'none' && 
                               style.visibility !== 'hidden' &&
                               style.opacity !== '0';
                    }
                """)
                
                if not is_visible:
                    continue
                
                # Use a combination of tag name and href for uniqueness
                tag_name = await ad.evaluate("el => el.tagName")
                href = await ad.get_attribute("href") or ""
                ad_id = f"{tag_name}:{href[:100]}"
                
                if ad_id not in seen:
                    seen.add(ad_id)
                    unique_ads.append(ad)
            except:
                pass
        
        logger.info(f"Found {len(unique_ads)} potential ad elements")
        return unique_ads
    
    async def _human_like_mouse_movement(self, element):
        """Simulate human-like mouse movement to element"""
        if not self.page:
            return
        
        try:
            # Get element bounding box
            box = await element.bounding_box()
            if not box:
                return
            
            # Get current mouse position (center of viewport)
            current_x = 960  # Center of 1920px viewport
            current_y = 540  # Center of 1080px viewport
            
            # Target position (center of element)
            target_x = box['x'] + box['width'] / 2
            target_y = box['y'] + box['height'] / 2
            
            # Create bezier curve path for natural movement
            steps = random.randint(20, 40)
            for i in range(steps):
                t = i / steps
                # Bezier curve with random control points
                cp1_x = current_x + (target_x - current_x) * 0.3 + random.uniform(-50, 50)
                cp1_y = current_y + (target_y - current_y) * 0.3 + random.uniform(-50, 50)
                cp2_x = current_x + (target_x - current_x) * 0.7 + random.uniform(-50, 50)
                cp2_y = current_y + (target_y - current_y) * 0.7 + random.uniform(-50, 50)
                
                # Bezier formula
                x = (1-t)**3 * current_x + 3*(1-t)**2*t * cp1_x + 3*(1-t)*t**2 * cp2_x + t**3 * target_x
                y = (1-t)**3 * current_y + 3*(1-t)**2*t * cp1_y + 3*(1-t)*t**2 * cp2_y + t**3 * target_y
                
                await self.page.mouse.move(x, y)
                await asyncio.sleep(random.uniform(0.005, 0.02))
            
            # Small random movement before click
            await self.page.mouse.move(
                target_x + random.uniform(-5, 5),
                target_y + random.uniform(-5, 5)
            )
            await asyncio.sleep(random.uniform(0.1, 0.3))
        except Exception as e:
            logger.debug(f"Mouse movement simulation failed: {str(e)}")
    
    async def click_ad(self, ad_element):
        """Click on an ad element with human-like behavior"""
        try:
            # Scroll to element if configured
            if self.config.get("scroll_before_click", True):
                await ad_element.scroll_into_view_if_needed()
                await asyncio.sleep(random.uniform(1.0, 2.5))
            
            # Random delay before clicking (simulate reading)
            click_delay = random.uniform(
                self.config.get("click_delay_min", 2),
                self.config.get("click_delay_max", 5)
            )
            await asyncio.sleep(click_delay)
            
            # Get ad info
            try:
                href = await ad_element.get_attribute("href")
                text = await ad_element.inner_text()
                logger.info(f"Clicking ad: {text[:50] if text else 'N/A'}... -> {href[:100] if href else 'N/A'}")
            except:
                logger.info("Clicking ad element...")
            
            # Human-like mouse movement before click
            await self._human_like_mouse_movement(ad_element)
            
            # Random hover time before click
            await asyncio.sleep(random.uniform(0.3, 0.8))
            
            # Click with human-like timing
            box = await ad_element.bounding_box()
            if box:
                # Randomize click position if configured
                if self.config.get("randomize_click_position", True):
                    click_x = box['x'] + box['width'] / 2 + random.uniform(-15, 15)
                    click_y = box['y'] + box['height'] / 2 + random.uniform(-15, 15)
                else:
                    click_x = box['x'] + box['width'] / 2
                    click_y = box['y'] + box['height'] / 2
                
                await self.page.mouse.click(click_x, click_y, delay=random.randint(50, 150))
            else:
                await ad_element.click(timeout=5000)
            
            # Wait a bit after clicking (simulate reading the new page)
            await asyncio.sleep(random.uniform(3, 6))
            
            return True
        except Exception as e:
            logger.error(f"Error clicking ad: {str(e)}")
            return False
    
    async def run_session(self, url: str, country: Optional[str] = None, retry_count: int = 0):
        """Run a complete session: visit site and click ads"""
        max_retries = self.config.get("max_retries", 2)
        
        try:
            # Get proxy for country
            proxy = self.get_random_proxy_by_country(country)
            
            if proxy:
                logger.info(f"Using proxy from {proxy.country}: {proxy.host}:{proxy.port}")
            else:
                logger.warning("No proxy available, using direct connection")
            
            # Initialize browser with proxy
            await self.init_browser(proxy)
            
            try:
                # Visit the website
                await self.visit_website(url)
                
                # Find and click ads
                ads = await self.find_ads()
                self.stats.total_ads_found += len(ads)
                
                if ads:
                    # Click random ads (configurable range)
                    min_ads = self.config.get("min_ads_per_page", 1)
                    max_ads = self.config.get("max_ads_per_page", 3)
                    num_clicks = min(random.randint(min_ads, max_ads), len(ads))
                    selected_ads = random.sample(ads, num_clicks)
                    
                    logger.info(f"Clicking {num_clicks} ad(s) out of {len(ads)} found")
                    
                    for i, ad in enumerate(selected_ads, 1):
                        logger.info(f"Clicking ad {i}/{num_clicks}")
                        success = await self.click_ad(ad)
                        if success:
                            self.stats.total_ads_clicked += 1
                            await asyncio.sleep(random.uniform(3, 8))
                        else:
                            logger.warning(f"Failed to click ad {i}, continuing...")
                else:
                    logger.info("No ads found on the page")
                
                # Stay on page a bit longer
                await asyncio.sleep(random.uniform(5, 10))
                
                # Update statistics
                self.stats.successful_visits += 1
                self.stats.visits_by_url[url] = self.stats.visits_by_url.get(url, 0) + 1
                if country:
                    self.stats.visits_by_country[country] = self.stats.visits_by_country.get(country, 0) + 1
                
                return True
                
            except Exception as e:
                logger.error(f"Error during session: {str(e)}")
                if retry_count < max_retries and self.config.get("retry_failed_sessions", True):
                    logger.info(f"Retrying session (attempt {retry_count + 1}/{max_retries})...")
                    await asyncio.sleep(random.uniform(5, 10))
                    return await self.run_session(url, country, retry_count + 1)
                raise
            finally:
                await self.cleanup()
                
        except Exception as e:
            logger.error(f"Session failed: {str(e)}")
            self.stats.failed_visits += 1
            return False
    
    async def cleanup(self):
        """Clean up browser resources"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        logger.info("Browser closed")
    
    async def run_multiple_sessions(self, urls: List[str], countries: List[str] = None):
        """Run multiple sessions with different IPs"""
        if not countries:
            countries = self.config.get("countries", ["US"])
        
        total_visits = self.config.get("total_visits", 0)
        report_interval = self.config.get("report_interval", 100)
        
        if total_visits > 0:
            logger.info(f"Target: {total_visits} total visits")
            logger.info(f"Starting from visit #{self.stats.total_visits + 1}")
        
        visit_count = 0
        
        try:
            while True:
                # Check if we've reached the target
                if total_visits > 0 and self.stats.total_visits >= total_visits:
                    logger.info(f"\n✓ Reached target of {total_visits} visits!")
                    break
                
                # Select random URL and country
                url = random.choice(urls)
                country = random.choice(countries) if countries else None
                
                self.stats.total_visits += 1
                visit_count += 1
                
                logger.info(f"\n{'='*60}")
                logger.info(f"Visit #{self.stats.total_visits} | Session for {url} from {country or 'random'}")
                if total_visits > 0:
                    progress = (self.stats.total_visits / total_visits) * 100
                    logger.info(f"Progress: {self.stats.total_visits}/{total_visits} ({progress:.2f}%)")
                logger.info(f"{'='*60}\n")
                
                try:
                    success = await self.run_session(url, country)
                    if success:
                        self._save_progress()
                except Exception as e:
                    logger.error(f"Session failed: {str(e)}")
                    self._save_progress()
                
                # Print stats at intervals
                if visit_count % report_interval == 0:
                    self._print_stats()
                    self._save_stats()
                
                # Wait between sessions
                delay_min = self.config.get("session_delay_min", 15)
                delay_max = self.config.get("session_delay_max", 45)
                wait_time = random.uniform(delay_min, delay_max)
                logger.info(f"Waiting {wait_time:.2f} seconds before next session...")
                await asyncio.sleep(wait_time)
                
        except KeyboardInterrupt:
            logger.info("\n\nBot stopped by user. Saving progress...")
            self._save_progress()
            self._save_stats()
            self._print_stats()
        finally:
            # Final stats
            self._save_progress()
            self._save_stats()
            self._print_stats()


async def main():
    """Main entry point"""
    bot = AdBot("config.json")
    bot.load_proxies()
    
    urls = bot.config.get("target_urls", [])
    countries = bot.config.get("countries", ["US"])
    
    if not urls:
        logger.error("No target URLs configured. Please add URLs to config.json")
        return
    
    # Run multiple sessions
    await bot.run_multiple_sessions(urls, countries)


if __name__ == "__main__":
    asyncio.run(main())

