"""
Data export module for web scraping results
"""
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from loguru import logger

from config import OUTPUT_DIR, EXPORT_CONFIG


class DataExporter:
    """Export scraped data to various formats"""
    
    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True)
        
    def export_to_excel(self, data: Dict[str, Any], filename: str = None) -> str:
        """
        Export scraped data to Excel format
        
        Args:
            data: Scraped data dictionary
            filename: Output filename (optional)
            
        Returns:
            Path to the exported Excel file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"web_scraping_results_{timestamp}.xlsx"
            
        filepath = self.output_dir / filename
        
        try:
            # Create a new workbook
            wb = openpyxl.Workbook()
            
            # Remove default sheet
            wb.remove(wb.active)
            
            # Create summary sheet
            self._create_summary_sheet(wb, data)
            
            # Create detailed sheets
            self._create_pages_sheet(wb, data)
            self._create_links_sheet(wb, data)
            self._create_images_sheet(wb, data)
            self._create_forms_sheet(wb, data)
            self._create_tables_sheet(wb, data)
            self._create_api_calls_sheet(wb, data)
            self._create_network_requests_sheet(wb, data)
            self._create_frameworks_sheet(wb, data)
            self._create_seo_sheet(wb, data)
            self._create_accessibility_sheet(wb, data)
            
            # Save workbook
            wb.save(filepath)
            logger.info(f"Excel file exported successfully: {filepath}")
            
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")
            raise
            
    def _create_summary_sheet(self, wb, data: Dict[str, Any]):
        """Create summary sheet"""
        ws = wb.create_sheet("Summary")
        
        # Summary data
        summary_data = [
            ["Metric", "Value"],
            ["Total Pages Scraped", len(data)],
            ["Total Links Found", sum(len(page.get("links", [])) for page in data.values())],
            ["Total Images Found", sum(len(page.get("images", [])) for page in data.values())],
            ["Total Forms Found", sum(len(page.get("forms", [])) for page in data.values())],
            ["Total Tables Found", sum(len(page.get("tables", [])) for page in data.values())],
            ["Total API Calls", sum(len(page.get("api_calls", [])) for page in data.values())],
            ["Total Network Requests", sum(len(page.get("network_requests", [])) for page in data.values())],
        ]
        
        # Add data to sheet
        for row in summary_data:
            ws.append(row)
            
        # Style the header
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
            
    def _create_pages_sheet(self, wb, data: Dict[str, Any]):
        """Create pages overview sheet"""
        ws = wb.create_sheet("Pages")
        
        # Headers
        headers = ["URL", "Title", "Timestamp", "Frameworks", "Bootstrap Version", "Meta Description"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            frameworks = ", ".join([k for k, v in page_data.get("framework_info", {}).items() if v])
            bootstrap_version = page_data.get("bootstrap_info", {}).get("version", "")
            meta_desc = page_data.get("seo_data", {}).get("description", "")
            
            row = [
                url,
                page_data.get("title", ""),
                datetime.fromtimestamp(page_data.get("timestamp", 0)).strftime("%Y-%m-%d %H:%M:%S"),
                frameworks,
                bootstrap_version,
                meta_desc[:100] + "..." if len(meta_desc) > 100 else meta_desc
            ]
            ws.append(row)
            
        # Style headers
        self._style_headers(ws)
        
    def _create_links_sheet(self, wb, data: Dict[str, Any]):
        """Create links sheet"""
        ws = wb.create_sheet("Links")
        
        # Headers
        headers = ["Source Page", "Link URL", "Link Text", "Title", "Target", "Rel"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for link in page_data.get("links", []):
                row = [
                    url,
                    link.get("href", ""),
                    link.get("text", "")[:50],
                    link.get("title", "")[:50],
                    link.get("target", ""),
                    ", ".join(link.get("rel", []))
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_images_sheet(self, wb, data: Dict[str, Any]):
        """Create images sheet"""
        ws = wb.create_sheet("Images")
        
        # Headers
        headers = ["Source Page", "Image URL", "Alt Text", "Title", "Dimensions"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for img in page_data.get("images", []):
                dimensions = f"{img.get('width', '')}x{img.get('height', '')}"
                row = [
                    url,
                    img.get("src", ""),
                    img.get("alt", "")[:50],
                    img.get("title", "")[:50],
                    dimensions
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_forms_sheet(self, wb, data: Dict[str, Any]):
        """Create forms sheet"""
        ws = wb.create_sheet("Forms")
        
        # Headers
        headers = ["Source Page", "Form Action", "Method", "Inputs Count", "Buttons Count"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for form in page_data.get("forms", []):
                row = [
                    url,
                    form.get("action", ""),
                    form.get("method", ""),
                    len(form.get("inputs", [])),
                    len(form.get("buttons", []))
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_tables_sheet(self, wb, data: Dict[str, Any]):
        """Create tables sheet"""
        ws = wb.create_sheet("Tables")
        
        # Headers
        headers = ["Source Page", "Table Caption", "Headers Count", "Rows Count"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for table in page_data.get("tables", []):
                row = [
                    url,
                    table.get("caption", "")[:50],
                    len(table.get("headers", [])),
                    len(table.get("rows", []))
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_api_calls_sheet(self, wb, data: Dict[str, Any]):
        """Create API calls sheet"""
        ws = wb.create_sheet("API Calls")
        
        # Headers
        headers = ["Source Page", "API URL", "Method", "Resource Type", "Timestamp"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for api_call in page_data.get("api_calls", []):
                row = [
                    url,
                    api_call.get("url", ""),
                    api_call.get("method", ""),
                    api_call.get("resource_type", ""),
                    datetime.fromtimestamp(api_call.get("timestamp", 0)).strftime("%Y-%m-%d %H:%M:%S")
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_network_requests_sheet(self, wb, data: Dict[str, Any]):
        """Create network requests sheet"""
        ws = wb.create_sheet("Network Requests")
        
        # Headers
        headers = ["Source Page", "Request URL", "Method", "Resource Type", "Timestamp"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            for request in page_data.get("network_requests", []):
                row = [
                    url,
                    request.get("url", ""),
                    request.get("method", ""),
                    request.get("resource_type", ""),
                    datetime.fromtimestamp(request.get("timestamp", 0)).strftime("%Y-%m-%d %H:%M:%S")
                ]
                ws.append(row)
                
        # Style headers
        self._style_headers(ws)
        
    def _create_frameworks_sheet(self, wb, data: Dict[str, Any]):
        """Create frameworks detection sheet"""
        ws = wb.create_sheet("Frameworks")
        
        # Headers
        headers = ["Source Page", "React", "Vue", "Angular", "jQuery", "Bootstrap Version"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            frameworks = page_data.get("framework_info", {})
            bootstrap_version = page_data.get("bootstrap_info", {}).get("version", "")
            
            row = [
                url,
                "Yes" if frameworks.get("react") else "No",
                "Yes" if frameworks.get("vue") else "No",
                "Yes" if frameworks.get("angular") else "No",
                "Yes" if frameworks.get("jquery") else "No",
                bootstrap_version or "No"
            ]
            ws.append(row)
            
        # Style headers
        self._style_headers(ws)
        
    def _create_seo_sheet(self, wb, data: Dict[str, Any]):
        """Create SEO data sheet"""
        ws = wb.create_sheet("SEO Data")
        
        # Headers
        headers = ["Source Page", "Title", "Description", "Keywords", "H1 Tags Count", "H2 Tags Count"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            seo_data = page_data.get("seo_data", {})
            row = [
                url,
                seo_data.get("title", "")[:50],
                seo_data.get("description", "")[:100],
                seo_data.get("keywords", "")[:100],
                len(seo_data.get("h1_tags", [])),
                len(seo_data.get("h2_tags", []))
            ]
            ws.append(row)
            
        # Style headers
        self._style_headers(ws)
        
    def _create_accessibility_sheet(self, wb, data: Dict[str, Any]):
        """Create accessibility data sheet"""
        ws = wb.create_sheet("Accessibility")
        
        # Headers
        headers = ["Source Page", "ARIA Labels Count", "Alt Texts Count", "Landmarks Count"]
        ws.append(headers)
        
        # Data
        for url, page_data in data.items():
            accessibility = page_data.get("accessibility_info", {})
            row = [
                url,
                len(accessibility.get("aria_labels", [])),
                len(accessibility.get("alt_texts", [])),
                len(accessibility.get("landmarks", []))
            ]
            ws.append(row)
            
        # Style headers
        self._style_headers(ws)
        
    def _style_headers(self, ws):
        """Apply styling to headers"""
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
            
    def export_to_json(self, data: Dict[str, Any], filename: str = None) -> str:
        """
        Export scraped data to JSON format
        
        Args:
            data: Scraped data dictionary
            filename: Output filename (optional)
            
        Returns:
            Path to the exported JSON file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"web_scraping_results_{timestamp}.json"
            
        filepath = self.output_dir / filename
        
        try:
            # Prepare data for JSON serialization
            json_data = self._prepare_json_data(data)
            
            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)
                
            logger.info(f"JSON file exported successfully: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            raise
            
    def _prepare_json_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for JSON serialization"""
        # Create a copy to avoid modifying original data
        json_data = {}
        
        for url, page_data in data.items():
            # Convert any non-serializable objects
            page_copy = {}
            for key, value in page_data.items():
                if isinstance(value, (dict, list, str, int, float, bool, type(None))):
                    page_copy[key] = value
                else:
                    page_copy[key] = str(value)
            json_data[url] = page_copy
            
        return json_data
        
    def export_to_csv(self, data: Dict[str, Any], filename: str = None) -> str:
        """
        Export scraped data to CSV format
        
        Args:
            data: Scraped data dictionary
            filename: Output filename (optional)
            
        Returns:
            Path to the exported CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"web_scraping_results_{timestamp}.csv"
            
        filepath = self.output_dir / filename
        
        try:
            # Flatten data for CSV
            flattened_data = self._flatten_data_for_csv(data)
            
            # Convert to DataFrame and export
            df = pd.DataFrame(flattened_data)
            df.to_csv(filepath, index=False, encoding='utf-8')
            
            logger.info(f"CSV file exported successfully: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            raise
            
    def _flatten_data_for_csv(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Flatten nested data structure for CSV export"""
        flattened = []
        
        for url, page_data in data.items():
            # Basic page info
            row = {
                "url": url,
                "title": page_data.get("title", ""),
                "timestamp": page_data.get("timestamp", ""),
                "total_links": len(page_data.get("links", [])),
                "total_images": len(page_data.get("images", [])),
                "total_forms": len(page_data.get("forms", [])),
                "total_tables": len(page_data.get("tables", [])),
                "total_api_calls": len(page_data.get("api_calls", [])),
                "frameworks": ", ".join([k for k, v in page_data.get("framework_info", {}).items() if v]),
                "bootstrap_version": page_data.get("bootstrap_info", {}).get("version", ""),
                "meta_description": page_data.get("seo_data", {}).get("description", "")[:100]
            }
            flattened.append(row)
            
        return flattened
        
    def export_all_formats(self, data: Dict[str, Any], base_filename: str = None) -> Dict[str, str]:
        """
        Export data to all available formats
        
        Args:
            data: Scraped data dictionary
            base_filename: Base filename for exports (optional)
            
        Returns:
            Dictionary with paths to exported files
        """
        if not base_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"web_scraping_results_{timestamp}"
            
        exported_files = {}
        
        try:
            # Export to Excel
            excel_file = self.export_to_excel(data, f"{base_filename}.xlsx")
            exported_files["excel"] = excel_file
            
            # Export to JSON
            json_file = self.export_to_json(data, f"{base_filename}.json")
            exported_files["json"] = json_file
            
            # Export to CSV
            csv_file = self.export_to_csv(data, f"{base_filename}.csv")
            exported_files["csv"] = csv_file
            
            logger.info(f"All formats exported successfully: {exported_files}")
            return exported_files
            
        except Exception as e:
            logger.error(f"Error exporting to all formats: {e}")
            raise
