"""
Data extraction methods for web scraping
"""
import re
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


class DataExtractors:
    """Collection of data extraction methods"""
    
    @staticmethod
    async def extract_css(soup: BeautifulSoup) -> List[Dict[str, str]]:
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
        
    @staticmethod
    async def extract_javascript(soup: BeautifulSoup) -> List[Dict[str, str]]:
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
        
    @staticmethod
    async def extract_images(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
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
        
    @staticmethod
    async def extract_links(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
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
        
    @staticmethod
    async def extract_forms(soup: BeautifulSoup) -> List[Dict[str, Any]]:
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
        
    @staticmethod
    async def extract_tables(soup: BeautifulSoup) -> List[Dict[str, Any]]:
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
        
    @staticmethod
    async def extract_metadata(soup: BeautifulSoup) -> Dict[str, str]:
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
        
    @staticmethod
    async def detect_frameworks(soup: BeautifulSoup, content: str) -> Dict[str, Any]:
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
        
    @staticmethod
    async def detect_bootstrap(soup: BeautifulSoup, content: str) -> Dict[str, Any]:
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
        
    @staticmethod
    async def extract_seo_data(soup: BeautifulSoup) -> Dict[str, Any]:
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
            seo_data["keywords"] = meta_desc.get("content", "")
            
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
        
    @staticmethod
    async def extract_accessibility_info(soup: BeautifulSoup) -> Dict[str, Any]:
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
