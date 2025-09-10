"""
Configuration file for Web Scraping RAG System
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DOCS_DIR = PROJECT_ROOT / "docs"

# Web scraping settings
SCRAPING_CONFIG = {
    "timeout": 60,
    "max_retries": 3,
    "delay_between_requests": 1,
    "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "headless": True,
    "viewport": {"width": 1920, "height": 1080},
    "javascript_enabled": True,
    "wait_for_page_load": 10,
    "max_pages_per_site": 100,
    "max_depth": 3,
}

# Browser settings
BROWSER_CONFIG = {
    "chrome_options": [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-web-security",
        "--disable-features=VizDisplayCompositor",
        "--disable-extensions",
        "--disable-plugins",
        "--disable-images",
        "--disable-javascript-harmony-shipping",
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--disable-field-trial-config",
        "--disable-ipc-flooding-protection",
    ],
    "firefox_options": [
        "--headless",
        "--no-sandbox",
        "--disable-dev-shm-usage",
    ]
}

# Data extraction settings
EXTRACTION_CONFIG = {
    "extract_html": True,
    "extract_css": True,
    "extract_javascript": True,
    "extract_images": True,
    "extract_links": True,
    "extract_forms": True,
    "extract_tables": True,
    "extract_metadata": True,
    "extract_api_calls": True,
    "extract_ajax_requests": True,
    "extract_websocket_connections": True,
    "extract_local_storage": True,
    "extract_session_storage": True,
    "extract_cookies": True,
    "extract_console_logs": True,
    "extract_network_requests": True,
    "extract_performance_metrics": True,
}

# RAG settings
RAG_CONFIG = {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "embedding_model": "all-MiniLM-L6-v2",
    "vector_db_path": DATA_DIR / "vector_db",
    "similarity_threshold": 0.7,
    "max_results": 10,
}

# Export settings
EXPORT_CONFIG = {
    "excel_format": "xlsx",
    "json_format": "json",
    "csv_format": "csv",
    "include_metadata": True,
    "include_raw_data": True,
    "compress_output": False,
}

# Logging settings
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
    "file_path": PROJECT_ROOT / "logs" / "scraping.log",
    "max_size": "10 MB",
    "rotation": "1 day",
}

# API rate limiting
RATE_LIMITING = {
    "requests_per_second": 2,
    "requests_per_minute": 60,
    "requests_per_hour": 1000,
    "delay_between_requests": 0.5,
}

# Security settings
SECURITY_CONFIG = {
    "respect_robots_txt": True,
    "respect_rate_limits": True,
    "use_proxy": False,
    "proxy_list": [],
    "verify_ssl": True,
    "timeout": 30,
}

# Create necessary directories
for directory in [DATA_DIR, OUTPUT_DIR, DOCS_DIR, PROJECT_ROOT / "logs"]:
    directory.mkdir(exist_ok=True)
