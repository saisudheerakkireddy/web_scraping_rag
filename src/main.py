"""
Main CLI interface for Web Scraping RAG System
"""
import asyncio
import click
import json
from pathlib import Path
from typing import Optional
import sys

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.web_scraper import WebScraper
from src.data_exporter import DataExporter
from src.rag_system import RAGSystem
from config import SCRAPING_CONFIG, OUTPUT_DIR


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Web Scraping RAG System - Comprehensive website data extraction and analysis"""
    pass


@cli.command()
@click.argument('url', required=True)
@click.option('--output-dir', '-o', default=str(OUTPUT_DIR), help='Output directory for results')
@click.option('--headless/--no-headless', default=True, help='Run browser in headless mode')
@click.option('--max-pages', '-m', default=SCRAPING_CONFIG['max_pages_per_site'], help='Maximum pages to scrape')
@click.option('--max-depth', '-d', default=SCRAPING_CONFIG['max_depth'], help='Maximum depth for recursive scraping')
@click.option('--export-format', '-f', type=click.Choice(['excel', 'json', 'csv', 'all']), default='all', help='Export format')
@click.option('--enable-rag/--disable-rag', default=True, help='Enable RAG system for data analysis')
def scrape(url: str, output_dir: str, headless: bool, max_pages: int, max_depth: int, export_format: str, enable_rag: bool):
    """Scrape a website and extract comprehensive data"""
    
    click.echo(f"🚀 Starting web scraping for: {url}")
    click.echo(f"📁 Output directory: {output_dir}")
    click.echo(f"🔍 Max pages: {max_pages}, Max depth: {max_depth}")
    click.echo(f"📊 Export format: {export_format}")
    click.echo(f"🤖 RAG system: {'Enabled' if enable_rag else 'Disabled'}")
    
    try:
        # Run async scraping operation
        async def run_scraping():
            async with WebScraper(headless=headless) as scraper:
                # Update configuration
                scraper.max_pages = max_pages
                scraper.max_depth = max_depth
                
                # Start scraping
                click.echo("🌐 Starting browser and navigating to website...")
                await scraper.scrape_website(url)
                
                # Get extracted data
                data = scraper.get_extracted_data()
                summary = scraper.get_summary()
                
                click.echo(f"✅ Scraping completed!")
                click.echo(f"📄 Total pages scraped: {summary['total_pages']}")
                click.echo(f"🔗 Total links found: {summary['total_links']}")
                click.echo(f"🖼️ Total images found: {summary['total_images']}")
                click.echo(f"📝 Total forms found: {summary['total_forms']}")
                click.echo(f"📊 Total tables found: {summary['total_tables']}")
                click.echo(f"🌐 Total API calls: {summary['total_api_calls']}")
                
                # Initialize RAG system if enabled
                rag_system = None
                if enable_rag:
                    click.echo("🤖 Initializing RAG system...")
                    rag_system = RAGSystem()
                    
                    # Process data for RAG
                    if rag_system.process_scraped_data(data):
                        click.echo("✅ RAG system initialized and data processed")
                        
                        # Get RAG summary
                        rag_summary = rag_system.get_data_summary(data)
                        click.echo(f"📈 RAG Analysis:")
                        click.echo(f"   - Frameworks detected: {', '.join(rag_summary['frameworks_detected'])}")
                        click.echo(f"   - Bootstrap detected: {'Yes' if rag_summary['bootstrap_detected'] else 'No'}")
                        click.echo(f"   - Domains analyzed: {', '.join(rag_summary['domains'])}")
                    else:
                        click.echo("⚠️ RAG system initialization failed, continuing without RAG features")
                
                # Export data
                click.echo("💾 Exporting data...")
                exporter = DataExporter(Path(output_dir))
                
                if export_format == 'all':
                    exported_files = exporter.export_all_formats(data)
                    click.echo("✅ Data exported to all formats:")
                    for format_name, file_path in exported_files.items():
                        click.echo(f"   📄 {format_name.upper()}: {file_path}")
                else:
                    if export_format == 'excel':
                        file_path = exporter.export_to_excel(data)
                        click.echo(f"✅ Excel file exported: {file_path}")
                    elif export_format == 'json':
                        file_path = exporter.export_to_json(data)
                        click.echo(f"✅ JSON file exported: {file_path}")
                    elif export_format == 'csv':
                        file_path = exporter.export_to_csv(data)
                        click.echo(f"✅ CSV file exported: {file_path}")
                
                # Export RAG data if available
                if rag_system:
                    rag_file = rag_system.export_rag_data()
                    if rag_file:
                        click.echo(f"🤖 RAG data exported: {rag_file}")
                
                return data, summary, rag_system
        
                # Run the async function
        import asyncio
        data, summary, rag_system = asyncio.run(run_scraping())
        
        click.echo("🎉 All operations completed successfully!")
            
    except Exception as e:
        click.echo(f"❌ Error during scraping: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('data_file', required=True)
@click.option('--output-dir', '-o', default=str(OUTPUT_DIR), help='Output directory for results')
@click.option('--export-format', '-f', type=click.Choice(['excel', 'json', 'csv', 'all']), default='all', help='Export format')
def export(data_file: str, output_dir: str, export_format: str):
    """Export previously scraped data to various formats"""
    
    click.echo(f"📁 Loading data from: {data_file}")
    click.echo(f"📁 Output directory: {output_dir}")
    click.echo(f"📊 Export format: {export_format}")
    
    try:
        # Load data
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        click.echo(f"✅ Data loaded successfully: {len(data)} pages")
        
        # Export data
        exporter = DataExporter(Path(output_dir))
        
        if export_format == 'all':
            exported_files = exporter.export_all_formats(data)
            click.echo("✅ Data exported to all formats:")
            for format_name, file_path in exported_files.items():
                click.echo(f"   📄 {format_name.upper()}: {file_path}")
        else:
            if export_format == 'excel':
                file_path = exporter.export_to_excel(data)
                click.echo(f"✅ Excel file exported: {file_path}")
            elif export_format == 'json':
                file_path = exporter.export_to_json(data)
                click.echo(f"✅ JSON file exported: {file_path}")
            elif export_format == 'csv':
                file_path = exporter.export_to_csv(data)
                click.echo(f"✅ CSV file exported: {file_path}")
        
        click.echo("🎉 Export completed successfully!")
        
    except Exception as e:
        click.echo(f"❌ Error during export: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('data_file', required=True)
@click.option('--query', '-q', help='Natural language query about the data')
@click.option('--search', '-s', help='Search for similar content')
@click.option('--summary', is_flag=True, help='Generate comprehensive data summary')
def analyze(data_file: str, query: Optional[str], search: Optional[str], summary: bool):
    """Analyze scraped data using RAG system"""
    
    click.echo(f"📁 Loading data from: {data_file}")
    
    try:
        # Load data
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        click.echo(f"✅ Data loaded successfully: {len(data)} pages")
        
        # Initialize RAG system
        click.echo("🤖 Initializing RAG system...")
        rag_system = RAGSystem()
        
        if not rag_system.process_scraped_data(data):
            click.echo("❌ Failed to initialize RAG system")
            sys.exit(1)
        
        click.echo("✅ RAG system initialized successfully")
        
        # Process queries
        if query:
            click.echo(f"❓ Query: {query}")
            answer = rag_system.query_data(query)
            click.echo(f"💡 Answer: {answer}")
        
        if search:
            click.echo(f"🔍 Searching for: {search}")
            results = rag_system.search_similar_content(search)
            click.echo(f"📋 Found {len(results)} similar results:")
            for i, result in enumerate(results, 1):
                click.echo(f"   {i}. Score: {result['similarity_score']:.3f}")
                click.echo(f"      Content: {result['content'][:100]}...")
                click.echo(f"      URL: {result['metadata'].get('url', 'N/A')}")
        
        if summary:
            click.echo("📊 Generating comprehensive summary...")
            summary_data = rag_system.get_data_summary(data)
            
            click.echo("📈 Data Summary:")
            click.echo(f"   - Total pages: {summary_data['total_pages']}")
            click.echo(f"   - Total links: {summary_data['total_links']}")
            click.echo(f"   - Total images: {summary_data['total_images']}")
            click.echo(f"   - Total forms: {summary_data['total_forms']}")
            click.echo(f"   - Total tables: {summary_data['total_tables']}")
            click.echo(f"   - Total API calls: {summary_data['total_api_calls']}")
            click.echo(f"   - Frameworks detected: {', '.join(summary_data['frameworks_detected'])}")
            click.echo(f"   - Bootstrap detected: {'Yes' if summary_data['bootstrap_detected'] else 'No'}")
            click.echo(f"   - Domains analyzed: {', '.join(summary_data['domains'])}")
        
        # Export RAG data
        rag_file = rag_system.export_rag_data()
        if rag_file:
            click.echo(f"🤖 RAG data exported: {rag_file}")
        
        click.echo("🎉 Analysis completed successfully!")
        
    except Exception as e:
        click.echo(f"❌ Error during analysis: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--url', '-u', help='Website URL to analyze')
@click.option('--data-file', '-f', help='Previously scraped data file')
def demo(url: Optional[str], data_file: Optional[str]):
    """Run a demonstration of the web scraping RAG system"""
    
    if not url and not data_file:
        click.echo("❌ Please provide either a URL or data file for the demo")
        sys.exit(1)
    
    click.echo("🎯 Web Scraping RAG System Demo")
    click.echo("=" * 50)
    
    if url:
        click.echo(f"🌐 Demo URL: {url}")
        click.echo("This will demonstrate:")
        click.echo("  1. Website scraping with comprehensive data extraction")
        click.echo("  2. RAG system initialization and data processing")
        click.echo("  3. Data export to multiple formats")
        click.echo("  4. Intelligent data analysis and querying")
        
        # Run scraping demo with direct function call
        async def run_demo_scraping():
            async with WebScraper(headless=True) as scraper:
                # Update configuration
                scraper.max_pages = 5
                scraper.max_depth = 2
                
                # Start scraping
                click.echo("🌐 Starting demo scraping...")
                await scraper.scrape_website(url)
                
                # Get extracted data
                data = scraper.get_extracted_data()
                summary = scraper.get_summary()
                
                click.echo(f"✅ Demo scraping completed!")
                click.echo(f"📄 Total pages scraped: {summary['total_pages']}")
                click.echo(f"🔗 Total links found: {summary['total_links']}")
                click.echo(f"🖼️ Total images found: {summary['total_images']}")
                
                # Initialize RAG system
                click.echo("🤖 Initializing RAG system...")
                rag_system = RAGSystem()
                
                # Process data for RAG
                if rag_system.process_scraped_data(data):
                    click.echo("✅ RAG system initialized and data processed")
                    
                    # Get RAG summary
                    rag_summary = rag_system.get_data_summary(data)
                    click.echo(f"📈 RAG Analysis:")
                    click.echo(f"   - Frameworks detected: {', '.join(rag_summary['frameworks_detected'])}")
                    click.echo(f"   - Bootstrap detected: {'Yes' if rag_summary['bootstrap_detected'] else 'No'}")
                    click.echo(f"   - Domains analyzed: {', '.join(rag_summary['domains'])}")
                
                # Export data
                click.echo("💾 Exporting demo data...")
                exporter = DataExporter(Path(OUTPUT_DIR))
                exported_files = exporter.export_all_formats(data)
                click.echo("✅ Demo data exported to all formats:")
                for format_name, file_path in exported_files.items():
                    click.echo(f"   📄 {format_name.upper()}: {file_path}")
                
                # Export RAG data
                rag_file = rag_system.export_rag_data()
                if rag_file:
                    click.echo(f"🤖 RAG data exported: {rag_file}")
                
                return data, summary, rag_system
        
        # Run the async demo function
        import asyncio
        asyncio.run(run_demo_scraping())
        
    elif data_file:
        click.echo(f"📁 Demo data file: {data_file}")
        click.echo("This will demonstrate:")
        click.echo("  1. Loading previously scraped data")
        click.echo("  2. RAG system analysis capabilities")
        click.echo("  3. Natural language querying")
        click.echo("  4. Data export to multiple formats")
        
        # Run analysis demo
        analyze.callback(
            data_file=data_file,
            query="What frameworks are used on this website?",
            search="bootstrap",
            summary=True
        )


@cli.command()
def config():
    """Show current configuration"""
    click.echo("⚙️ Current Configuration")
    click.echo("=" * 30)
    
    click.echo(f"📁 Project root: {Path(__file__).parent.parent}")
    click.echo(f"📁 Output directory: {OUTPUT_DIR}")
    click.echo(f"🌐 Max pages per site: {SCRAPING_CONFIG['max_pages_per_site']}")
    click.echo(f"🔍 Max depth: {SCRAPING_CONFIG['max_depth']}")
    click.echo(f"⏱️ Timeout: {SCRAPING_CONFIG['timeout']} seconds")
    click.echo(f"🔄 Max retries: {SCRAPING_CONFIG['max_retries']}")
    click.echo(f"🤖 Headless mode: {SCRAPING_CONFIG['headless']}")
    click.echo(f"📱 Viewport: {SCRAPING_CONFIG['viewport']['width']}x{SCRAPING_CONFIG['viewport']['height']}")


if __name__ == "__main__":
    cli()
