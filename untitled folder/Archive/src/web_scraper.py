"""
Advanced Web Scraper for Comprehensive Data Extraction
"""
import asyncio
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from urllib.parse import urljoin, urlparse, parse_qs
import re

from playwright.async_api import async_playwright, Browser, Page, Response
from bs4 import BeautifulSoup
import pandas as pd
from loguru import logger

from config import SCRAPING_CONFIG, BROWSER_CONFIG, EXTRACTION_CONFIG


class WebScraper:
    """
    Advanced web scraper that extracts comprehensive information from websites
    including JavaScript, HTML, AJAX calls, network requests, and more.
    """
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.extracted_data = {}
        self.network_requests = []
        self.console_logs = []
        self.api_calls = []
        self.visited_urls: Set[str] = set()
        self.max_pages = SCRAPING_CONFIG["max_pages_per_site"]
        self.max_depth = SCRAPING_CONFIG["max_depth"]
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.start_browser()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_browser()
        
    async def start_browser(self):
        """Start the browser with configured options"""
        self.playwright = await async_playwright().start()
        
        # Launch browser with options
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=BROWSER_CONFIG["chrome_options"]
        )
        
        # Create new page with viewport
        self.page = await self.browser.new_page(
            viewport=SCRAPING_CONFIG["viewport"]
        )
        
        # Set user agent
        await self.page.set_extra_http_headers({
            "User-Agent": SCRAPING_CONFIG["user_agent"]
        })
        
        # Setup event listeners
        await self._setup_event_listeners()
        
        logger.info("Browser started successfully")
        
    async def _setup_event_listeners(self):
        """Setup event listeners for network requests, console logs, etc."""
        if not self.page:
            return
            
        # Network request listener
        self.page.on("request", self._on_request)
        self.page.on("response", self._on_response)
        self.page.on("console", self._on_console)
        self.page.on("pageerror", self._on_page_error)
        
        # Listen for AJAX requests
        await self.page.add_init_script("""
            const originalXHR = window.XMLHttpRequest;
            const originalFetch = window.fetch;
            
            // Intercept XHR requests
            window.XMLHttpRequest = function() {
                const xhr = new originalXHR();
                const originalOpen = xhr.open;
                const originalSend = xhr.send;
                
                xhr.open = function(method, url, ...args) {
                    window.postMessage({
                        type: 'XHR_REQUEST',
                        method: method,
                        url: url,
                        timestamp: Date.now()
                    }, '*');
                    return originalOpen.apply(this, [method, url, ...args]);
                };
                
                xhr.send = function(data) {
                    window.postMessage({
                        type: 'XHR_SEND',
                        data: data,
                        timestamp: Date.now()
                    }, '*');
                    return originalSend.apply(this, [data]);
                };
                
                return xhr;
            };
            
            // Intercept Fetch requests
            window.fetch = function(url, options = {}) {
                window.postMessage({
                    type: 'FETCH_REQUEST',
                    url: url,
                    options: options,
                    timestamp: Date.now()
                }, '*');
                return originalFetch(url, options);
            };
        """)
        
    async def _on_request(self, request):
        """Handle network requests"""
        request_data = {
            "url": request.url,
            "method": request.method,
            "headers": request.headers,
            "post_data": request.post_data,
            "resource_type": request.resource_type,
            "timestamp": time.time()
        }
        self.network_requests.append(request_data)
        
        # Check if it's an API call
        if self._is_api_call(request.url):
            self.api_calls.append(request_data)
            
    async def _on_response(self, response: Response):
        """Handle network responses"""
        try:
            if response.status == 200:
                content_type = response.headers.get("content-type", "")
                if "application/json" in content_type:
                    try:
                        json_data = await response.json()
                        self._store_api_response(response.url, json_data)
                    except:
                        pass
        except Exception as e:
            logger.warning(f"Error processing response: {e}")
            
    async def _on_console(self, msg):
        """Handle console messages"""
        self.console_logs.append({
            "type": msg.type,
            "text": msg.text,
            "timestamp": time.time()
        })
        
    async def _on_page_error(self, error):
        """Handle page errors"""
        logger.error(f"Page error: {error}")
        
    def _is_api_call(self, url: str) -> bool:
        """Check if URL is an API call"""
        api_patterns = [
            r'/api/',
            r'/v\d+/',
            r'/rest/',
            r'/graphql',
            r'\.json$',
            r'\.xml$',
            r'ajax',
            r'xhr'
        ]
        return any(re.search(pattern, url.lower()) for pattern in api_patterns)
        
    def _store_api_response(self, url: str, data: Any):
        """Store API response data"""
        if url not in self.extracted_data:
            self.extracted_data[url] = {}
        self.extracted_data[url]["api_response"] = data
        
    async def scrape_website(self, url: str, depth: int = 0) -> Dict[str, Any]:
        """
        Scrape a website comprehensively
        
        Args:
            url: URL to scrape
            depth: Current depth level for recursive scraping
            
        Returns:
            Dictionary containing all extracted data
        """
        if depth > self.max_depth or len(self.visited_urls) >= self.max_pages:
            return {}
            
        if url in self.visited_urls:
            return {}
            
        self.visited_urls.add(url)
        logger.info(f"Scraping {url} at depth {depth}")
        
        try:
            # Navigate to page
            await self.page.goto(url, wait_until="networkidle", timeout=SCRAPING_CONFIG["timeout"] * 1000)
            
            # Wait for page to load completely
            await asyncio.sleep(SCRAPING_CONFIG["wait_for_page_load"])
            
            # Extract all data
            page_data = await self._extract_page_data(url)
            
            # Store extracted data
            self.extracted_data[url] = page_data
            
            # Extract internal links for recursive scraping
            if depth < self.max_depth:
                internal_links = await self._extract_internal_links(url)
                for link in internal_links[:10]:  # Limit to 10 links per level
                    try:
                        await self.scrape_website(link, depth + 1)
                    except Exception as e:
                        logger.warning(f"Error scraping {link}: {e}")
                        
            return page_data
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return {}
            
    async def _extract_page_data(self, url: str) -> Dict[str, Any]:
        """Extract comprehensive data from a single page"""
        page_data = {
            "url": url,
            "timestamp": time.time(),
            "title": "",
            "html": "",
            "css": [],
            "javascript": [],
            "images": [],
            "links": [],
            "forms": [],
            "tables": [],
            "metadata": {},
            "api_calls": [],
            "ajax_requests": [],
            "websocket_connections": [],
            "local_storage": {},
            "session_storage": {},
            "cookies": [],
            "console_logs": [],
            "network_requests": [],
            "performance_metrics": {},
            "bootstrap_info": {},
            "framework_info": {},
            "seo_data": {},
            "accessibility_info": {},
        }
        
        try:
            # Get page content
            content = await self.page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract basic information
            page_data["title"] = soup.title.string if soup.title else ""
            page_data["html"] = content
            
            # Extract CSS
            if EXTRACTION_CONFIG["extract_css"]:
                page_data["css"] = await self._extract_css(soup)
                
            # Extract JavaScript
            if EXTRACTION_CONFIG["extract_javascript"]:
                page_data["javascript"] = await self._extract_javascript(soup)
                
            # Extract images
            if EXTRACTION_CONFIG["extract_images"]:
                page_data["images"] = await self._extract_images(soup, url)
                
            # Extract links
            if EXTRACTION_CONFIG["extract_links"]:
                page_data["links"] = await self._extract_links(soup, url)
                
            # Extract forms
            if EXTRACTION_CONFIG["extract_forms"]:
                page_data["forms"] = await self._extract_forms(soup)
                
            # Extract tables
            if EXTRACTION_CONFIG["extract_tables"]:
                page_data["tables"] = await self._extract_tables(soup)
                
            # Extract metadata
            if EXTRACTION_CONFIG["extract_metadata"]:
                page_data["metadata"] = await self._extract_metadata(soup)
                
            # Extract framework information
            page_data["framework_info"] = await self._detect_frameworks(soup, content)
            
            # Extract Bootstrap information
            page_data["bootstrap_info"] = await self._detect_bootstrap(soup, content)
            
            # Extract SEO data
            page_data["seo_data"] = await self._extract_seo_data(soup)
            
            # Extract accessibility information
            page_data["accessibility_info"] = await self._extract_accessibility_info(soup)
            
            # Get browser storage
            if EXTRACTION_CONFIG["extract_local_storage"]:
                page_data["local_storage"] = await self._get_local_storage()
                
            if EXTRACTION_CONFIG["extract_session_storage"]:
                page_data["session_storage"] = await self._get_session_storage()
                
            if EXTRACTION_CONFIG["extract_cookies"]:
                page_data["cookies"] = await self._get_cookies()
                
            # Get performance metrics
            if EXTRACTION_CONFIG["extract_performance_metrics"]:
                page_data["performance_metrics"] = await self._get_performance_metrics()
                
            # Get console logs
            if EXTRACTION_CONFIG["extract_console_logs"]:
                page_data["console_logs"] = self.console_logs.copy()
                
            # Get network requests
            if EXTRACTION_CONFIG["extract_network_requests"]:
                page_data["network_requests"] = self.network_requests.copy()
                
            # Get API calls
            if EXTRACTION_CONFIG["extract_api_calls"]:
                page_data["api_calls"] = self.api_calls.copy()
                
        except Exception as e:
            logger.error(f"Error extracting page data: {e}")
            
        return page_data
        
    async def _extract_css(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract CSS information"""
        css_data = []
        
        # External CSS files
        for link in soup.find_all("link", rel="stylesheet"):
            css_data.append({
                "type": "external",
                "href": link.get("href", ""),
                "media": link.get("media", ""),
                "crossorigin": link.get("crossorigin", "")
            })
            
        # Inline CSS
        for style in soup.find_all("style"):
            css_data.append({
                "type": "inline",
                "content": style.string,
                "media": style.get("media", "")
            })
            
        return css_data
        
    async def _extract_javascript(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract JavaScript information"""
        js_data = []
        
        # External JavaScript files
        for script in soup.find_all("script", src=True):
            js_data.append({
                "type": "external",
                "src": script.get("src", ""),
                "async": script.get("async", False),
                "defer": script.get("defer", False),
                "type_attr": script.get("type", "")
            })
            
        # Inline JavaScript
        for script in soup.find_all("script", src=False):
            if script.string:
                js_data.append({
                    "type": "inline",
                    "content": script.string,
                    "type_attr": script.get("type", "")
                })
                
        return js_data
        
    async def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract image information"""
        images = []
        
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src:
                full_url = urljoin(base_url, src)
                images.append({
                    "src": full_url,
                    "alt": img.get("alt", ""),
                    "title": img.get("title", ""),
                    "width": img.get("width", ""),
                    "height": img.get("height", ""),
                    "loading": img.get("loading", "")
                })
                
        return images
        
    async def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract link information"""
        links = []
        
        for link in soup.find_all("a", href=True):
            href = link.get("href", "")
            if href:
                full_url = urljoin(base_url, href)
                links.append({
                    "href": full_url,
                    "text": link.get_text(strip=True),
                    "title": link.get("title", ""),
                    "target": link.get("target", ""),
                    "rel": link.get("rel", [])
                })
                
        return links
        
    async def _extract_forms(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract form information"""
        forms = []
        
        for form in soup.find_all("form"):
            form_data = {
                "action": form.get("action", ""),
                "method": form.get("method", "get"),
                "enctype": form.get("enctype", ""),
                "inputs": [],
                "buttons": []
            }
            
            # Extract form inputs
            for input_elem in form.find_all("input"):
                form_data["inputs"].append({
                    "type": input_elem.get("type", "text"),
                    "name": input_elem.get("name", ""),
                    "id": input_elem.get("id", ""),
                    "placeholder": input_elem.get("placeholder", ""),
                    "required": input_elem.get("required", False)
                })
                
            # Extract form buttons
            for button in form.find_all("button"):
                form_data["buttons"].append({
                    "type": button.get("type", "submit"),
                    "text": button.get_text(strip=True),
                    "name": button.get("name", ""),
                    "value": button.get("value", "")
                })
                
            forms.append(form_data)
            
        return forms
        
    async def _extract_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract table information"""
        tables = []
        
        for table in soup.find_all("table"):
            table_data = {
                "headers": [],
                "rows": [],
                "caption": table.find("caption").get_text(strip=True) if table.find("caption") else ""
            }
            
            # Extract headers
            thead = table.find("thead")
            if thead:
                for th in thead.find_all("th"):
                    table_data["headers"].append(th.get_text(strip=True))
                    
            # Extract rows
            tbody = table.find("tbody") or table
            for tr in tbody.find_all("tr"):
                row = []
                for td in tr.find_all(["td", "th"]):
                    row.append(td.get_text(strip=True))
                if row:
                    table_data["rows"].append(row)
                    
            tables.append(table_data)
            
        return tables
        
    async def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract page metadata"""
        metadata = {}
        
        # Meta tags
        for meta in soup.find_all("meta"):
            name = meta.get("name", meta.get("property", ""))
            content = meta.get("content", "")
            if name and content:
                metadata[name] = content
                
        # Open Graph tags
        for meta in soup.find_all("meta", property=True):
            if meta.get("property", "").startswith("og:"):
                metadata[meta["property"]] = meta.get("content", "")
                
        # Twitter Card tags
        for meta in soup.find_all("meta", name=True):
            if meta.get("name", "").startswith("twitter:"):
                metadata[meta["name"]] = meta.get("content", "")
                
        return metadata
        
    async def _detect_frameworks(self, soup: BeautifulSoup, content: str) -> Dict[str, Any]:
        """Detect web frameworks used"""
        frameworks = {}
        
        # React
        if "react" in content.lower() or "reactjs" in content.lower():
            frameworks["react"] = True
            
        # Vue.js
        if "vue" in content.lower() or "vuejs" in content.lower():
            frameworks["vue"] = True
            
        # Angular
        if "angular" in content.lower() or "ng-" in content.lower():
            frameworks["angular"] = True
            
        # jQuery
        if "jquery" in content.lower() or "$(" in content:
            frameworks["jquery"] = True
            
        # Bootstrap
        if "bootstrap" in content.lower():
            frameworks["bootstrap"] = True
            
        return frameworks
        
    async def _detect_bootstrap(self, soup: BeautifulSoup, content: str) -> Dict[str, Any]:
        """Detect Bootstrap version and components"""
        bootstrap_info = {
            "version": None,
            "components": [],
            "classes": []
        }
        
        # Check for Bootstrap CSS/JS files
        for link in soup.find_all("link", rel="stylesheet"):
            href = link.get("href", "")
            if "bootstrap" in href.lower():
                # Extract version from URL
                version_match = re.search(r'bootstrap[.-](\d+\.\d+\.\d+)', href)
                if version_match:
                    bootstrap_info["version"] = version_match.group(1)
                    
        # Check for Bootstrap classes
        bootstrap_classes = [
            "container", "row", "col", "btn", "card", "navbar", "modal",
            "alert", "badge", "breadcrumb", "carousel", "dropdown"
        ]
        
        for class_name in bootstrap_classes:
            if soup.find(class_=re.compile(f"\\b{class_name}\\b")):
                bootstrap_info["classes"].append(class_name)
                
        return bootstrap_info
        
    async def _extract_seo_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract SEO-related data"""
        seo_data = {
            "title": "",
            "description": "",
            "keywords": "",
            "canonical": "",
            "robots": "",
            "h1_tags": [],
            "h2_tags": [],
            "h3_tags": [],
            "h4_tags": [],
            "h5_tags": [],
            "h6_tags": []
        }
        
        # Basic SEO elements
        title_tag = soup.find("title")
        if title_tag:
            seo_data["title"] = title_tag.get_text(strip=True)
            
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc:
            seo_data["description"] = meta_desc.get("content", "")
            
        meta_keywords = soup.find("meta", attrs={"name": "keywords"})
        if meta_keywords:
            seo_data["keywords"] = meta_keywords.get("content", "")
            
        canonical = soup.find("link", attrs={"rel": "canonical"})
        if canonical:
            seo_data["canonical"] = canonical.get("href", "")
            
        robots = soup.find("meta", attrs={"name": "robots"})
        if robots:
            seo_data["robots"] = robots.get("content", "")
            
        # Heading tags
        for i in range(1, 7):
            headings = soup.find_all(f"h{i}")
            seo_data[f"h{i}_tags"] = [h.get_text(strip=True) for h in headings]
            
        return seo_data
        
    async def _extract_accessibility_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract accessibility information"""
        accessibility = {
            "aria_labels": [],
            "alt_texts": [],
            "skip_links": [],
            "landmarks": []
        }
        
        # ARIA labels
        for elem in soup.find_all(attrs={"aria-label": True}):
            accessibility["aria_labels"].append({
                "element": elem.name,
                "aria_label": elem.get("aria-label")
            })
            
        # Alt texts
        for img in soup.find_all("img"):
            if img.get("alt"):
                accessibility["alt_texts"].append({
                    "src": img.get("src", ""),
                    "alt": img.get("alt")
                })
                
        # Skip links
        for link in soup.find_all("a", href="#main"):
            accessibility["skip_links"].append(link.get_text(strip=True))
            
        # Landmarks
        landmarks = soup.find_all(["nav", "main", "aside", "header", "footer"])
        for landmark in landmarks:
            accessibility["landmarks"].append({
                "type": landmark.name,
                "role": landmark.get("role", landmark.name)
            })
            
        return accessibility
        
    async def _extract_internal_links(self, base_url: str) -> List[str]:
        """Extract internal links for recursive scraping"""
        internal_links = []
        base_domain = urlparse(base_url).netloc
        
        for link_data in self.extracted_data.get(base_url, {}).get("links", []):
            link_url = link_data.get("href", "")
            if link_url:
                parsed = urlparse(link_url)
                if parsed.netloc == base_domain or not parsed.netloc:
                    internal_links.append(link_url)
                    
        return list(set(internal_links))
        
    async def _get_local_storage(self) -> Dict[str, str]:
        """Get local storage data"""
        try:
            return await self.page.evaluate("() => Object.fromEntries(Object.entries(localStorage))")
        except:
            return {}
            
    async def _get_session_storage(self) -> Dict[str, str]:
        """Get session storage data"""
        try:
            return await self.page.evaluate("() => Object.fromEntries(Object.entries(sessionStorage))")
        except:
            return {}
            
    async def _get_cookies(self) -> List[Dict[str, str]]:
        """Get cookies"""
        try:
            return await self.page.context.cookies()
        except:
            return []
            
    async def _get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        try:
            return await self.page.evaluate("""
                () => {
                    const perf = performance.getEntriesByType('navigation')[0];
                    return {
                        loadEventEnd: perf.loadEventEnd,
                        domContentLoadedEventEnd: perf.domContentLoadedEventEnd,
                        firstPaint: performance.getEntriesByName('first-paint')[0]?.startTime,
                        firstContentfulPaint: performance.getEntriesByName('first-contentful-paint')[0]?.startTime
                    };
                }
            """)
        except:
            return {}
            
    async def close_browser(self):
        """Close the browser"""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
        logger.info("Browser closed")
        
    def get_extracted_data(self) -> Dict[str, Any]:
        """Get all extracted data"""
        return self.extracted_data
        
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of extracted data"""
        summary = {
            "total_pages": len(self.extracted_data),
            "total_links": 0,
            "total_images": 0,
            "total_forms": 0,
            "total_tables": 0,
            "total_api_calls": 0,
            "total_network_requests": 0,
            "frameworks_detected": set(),
            "bootstrap_detected": False,
            "domains": set()
        }
        
        for url, data in self.extracted_data.items():
            summary["total_links"] += len(data.get("links", []))
            summary["total_images"] += len(data.get("images", []))
            summary["total_forms"] += len(data.get("forms", []))
            summary["total_tables"] += len(data.get("tables", []))
            summary["total_api_calls"] += len(data.get("api_calls", []))
            summary["total_network_requests"] += len(data.get("network_requests", []))
            
            # Check frameworks
            frameworks = data.get("framework_info", {})
            for framework, detected in frameworks.items():
                if detected:
                    summary["frameworks_detected"].add(framework)
                    
            # Check Bootstrap
            if data.get("bootstrap_info", {}).get("version"):
                summary["bootstrap_detected"] = True
                
            # Add domain
            domain = urlparse(url).netloc
            if domain:
                summary["domains"].add(domain)
                
        # Convert sets to lists for JSON serialization
        summary["frameworks_detected"] = list(summary["frameworks_detected"])
        summary["domains"] = list(summary["domains"])
        
        return summary
