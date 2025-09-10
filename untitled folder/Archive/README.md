# Web Scraping RAG System 🕷️🤖

A comprehensive web scraping system with Retrieval-Augmented Generation (RAG) capabilities that extracts all information from websites including JavaScript, HTML, XML, JSON, AJAX calls, Bootstrap, internal links, API calls, and more. Data is exported to both Excel and JSON formats for easy analysis.

## 🌟 Features

### 🔍 Comprehensive Data Extraction
- **HTML Content**: Full page HTML, meta tags, and structured data
- **CSS Analysis**: External stylesheets, inline styles, and framework detection
- **JavaScript Analysis**: External scripts, inline code, and framework detection
- **Image Analysis**: Image URLs, alt text, dimensions, and accessibility
- **Link Analysis**: Internal/external links, anchor text, and link relationships
- **Form Analysis**: Form structures, input fields, and submission methods
- **Table Analysis**: Table structures, headers, and data content
- **API Detection**: AJAX calls, REST endpoints, and GraphQL queries
- **Network Analysis**: HTTP requests, responses, and performance metrics
- **Framework Detection**: React, Vue, Angular, jQuery, Bootstrap versions
- **SEO Analysis**: Meta descriptions, keywords, heading tags, and canonical URLs
- **Accessibility Analysis**: ARIA labels, alt text, landmarks, and skip links

### 🤖 RAG (Retrieval-Augmented Generation) System
- **Vector Embeddings**: Convert scraped data to searchable vectors
- **Semantic Search**: Find similar content using natural language queries
- **Intelligent Analysis**: AI-powered data analysis and insights
- **Natural Language Queries**: Ask questions about scraped data in plain English
- **Content Clustering**: Group related content for better understanding

### 📊 Data Export
- **Excel Export**: Multiple sheets with formatted data and styling
- **JSON Export**: Structured data for API integration and analysis
- **CSV Export**: Flat data format for spreadsheet applications
- **Comprehensive Reports**: Summary statistics and detailed breakdowns

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Chrome/Chromium browser
- Internet connection

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd web_scraping_rag
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Install Playwright browsers**
```bash
playwright install chromium
```

### Basic Usage

#### Scrape a website with full analysis
```bash
python src/main.py scrape "https://example.com" --max-pages 10 --export-format all
```

#### Export previously scraped data
```bash
python src/main.py export data.json --export-format excel
```

#### Analyze scraped data with RAG
```bash
python src/main.py analyze data.json --query "What frameworks are used?" --summary
```

#### Run a demo
```bash
python src/main.py demo --url "https://example.com"
```

## 📖 Detailed Usage

### Command Line Interface

The system provides a comprehensive CLI with the following commands:

#### `scrape` - Website Scraping
```bash
python src/main.py scrape [URL] [OPTIONS]
```

**Options:**
- `--output-dir, -o`: Output directory for results
- `--headless/--no-headless`: Run browser in headless mode
- `--max-pages, -m`: Maximum pages to scrape
- `--max-depth, -d`: Maximum depth for recursive scraping
- `--export-format, -f`: Export format (excel, json, csv, all)
- `--enable-rag/--disable-rag`: Enable/disable RAG system

#### `export` - Data Export
```bash
python src/main.py export [DATA_FILE] [OPTIONS]
```

**Options:**
- `--output-dir, -o`: Output directory for results
- `--export-format, -f`: Export format (excel, json, csv, all)

#### `analyze` - RAG Analysis
```bash
python src/main.py analyze [DATA_FILE] [OPTIONS]
```

**Options:**
- `--query, -q`: Natural language query about the data
- `--search, -s`: Search for similar content
- `--summary`: Generate comprehensive data summary

#### `demo` - System Demonstration
```bash
python src/main.py demo [OPTIONS]
```

**Options:**
- `--url, -u`: Website URL to analyze
- `--data-file, -f`: Previously scraped data file

#### `config` - Configuration Display
```bash
python src/main.py config
```

### Configuration

The system is highly configurable through the `config.py` file:

- **Scraping Settings**: Timeouts, retries, page limits, depth limits
- **Browser Settings**: Chrome options, viewport, user agents
- **Extraction Settings**: What data types to extract
- **RAG Settings**: Chunk sizes, embedding models, similarity thresholds
- **Export Settings**: File formats, compression, metadata inclusion

## 🏗️ Architecture

### Core Components

1. **WebScraper** (`src/web_scraper.py`)
   - Browser automation with Playwright
   - Network request interception
   - Comprehensive data extraction
   - Recursive link following

2. **DataExtractors** (`src/data_extractors.py`)
   - Specialized extraction methods
   - Framework detection
   - SEO analysis
   - Accessibility analysis

3. **DataExporter** (`src/data_exporter.py`)
   - Multi-format export (Excel, JSON, CSV)
   - Structured data organization
   - Professional formatting and styling

4. **RAGSystem** (`src/rag_system.py`)
   - Vector embeddings with ChromaDB
   - Semantic search capabilities
   - Natural language querying
   - Intelligent data analysis

5. **Main CLI** (`src/main.py`)
   - Command-line interface
   - Async operation handling
   - Error handling and logging

### Data Flow

```
Website → WebScraper → Raw Data → DataExtractors → Structured Data → RAGSystem → Vector Store
                                                                    ↓
                                                              DataExporter → Excel/JSON/CSV
```

## 📊 Output Formats

### Excel Export
- **Summary Sheet**: Overview statistics and metrics
- **Pages Sheet**: Page-by-page information
- **Links Sheet**: All discovered links
- **Images Sheet**: Image analysis results
- **Forms Sheet**: Form structure analysis
- **Tables Sheet**: Table content analysis
- **API Calls Sheet**: API endpoint discovery
- **Network Requests Sheet**: HTTP request analysis
- **Frameworks Sheet**: Technology stack detection
- **SEO Data Sheet**: Search engine optimization analysis
- **Accessibility Sheet**: Accessibility compliance analysis

### JSON Export
- **Structured Data**: Hierarchical data representation
- **Metadata**: Timestamps, URLs, and extraction details
- **Raw Content**: Original HTML and extracted text
- **Analysis Results**: Framework detection, SEO scores, etc.

### CSV Export
- **Flattened Data**: Tabular format for analysis
- **Key Metrics**: Page counts, link counts, framework detection
- **Summary Statistics**: Aggregated data for reporting

## 🔧 Advanced Features

### Custom Extraction Rules
```python
from src.web_scraper import WebScraper

# Custom extraction configuration
scraper = WebScraper(headless=True)
scraper.max_pages = 50
scraper.max_depth = 5

# Extract data
data = await scraper.scrape_website("https://example.com")
```

### RAG System Integration
```python
from src.rag_system import RAGSystem

# Initialize RAG system
rag = RAGSystem()

# Process scraped data
rag.process_scraped_data(data)

# Query the data
answer = rag.query_data("What JavaScript frameworks are used?")
results = rag.search_similar_content("bootstrap components")
```

### Custom Export Formats
```python
from src.data_exporter import DataExporter

# Initialize exporter
exporter = DataExporter()

# Export to specific format
excel_file = exporter.export_to_excel(data, "custom_filename.xlsx")
json_file = exporter.export_to_json(data, "custom_filename.json")
```

## 🚨 Important Notes

### Legal and Ethical Considerations
- **Respect robots.txt**: The system respects website robots.txt files
- **Rate Limiting**: Built-in delays to avoid overwhelming servers
- **Terms of Service**: Always check website terms before scraping
- **Data Privacy**: Be mindful of personal data and privacy laws

### Performance Considerations
- **Memory Usage**: Large websites may require significant memory
- **Processing Time**: Complex sites with many pages take time to process
- **Storage**: Raw HTML and extracted data can be large
- **Network**: Ensure stable internet connection for large scraping jobs

### Browser Requirements
- **Chrome/Chromium**: Required for Playwright automation
- **Headless Mode**: Default for server environments
- **JavaScript Support**: Full JavaScript execution for dynamic content

## 🐛 Troubleshooting

### Common Issues

1. **Browser Installation**
   ```bash
   playwright install chromium
   ```

2. **Permission Errors**
   ```bash
   sudo chmod +x /path/to/chromium
   ```

3. **Memory Issues**
   - Reduce `max_pages` and `max_depth` in config
   - Use headless mode
   - Process data in smaller batches

4. **Network Timeouts**
   - Increase timeout values in config
   - Check internet connection
   - Verify website accessibility

### Debug Mode
```bash
python src/main.py scrape "https://example.com" --no-headless
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Playwright**: Browser automation framework
- **BeautifulSoup**: HTML parsing and extraction
- **LangChain**: RAG system implementation
- **ChromaDB**: Vector database for embeddings
- **OpenPyXL**: Excel file generation
- **Click**: Command-line interface framework

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the documentation
- Review the configuration options
- Test with simple websites first

---

**Happy Scraping! 🕷️✨**
