"""
RAG (Retrieval-Augmented Generation) System for Web Scraping Data
"""
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_core.documents import Document
    LANGCHAIN_AVAILABLE = True
    print("LangChain text splitters available")
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Warning: LangChain not available. RAG features will be limited.")
    
    # Fallback Document class when langchain is not available
    class Document:
        def __init__(self, page_content: str, metadata: Dict[str, Any] = None):
            self.page_content = page_content
            self.metadata = metadata or {}

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not available. RAG features will be limited.")

from config import RAG_CONFIG, DATA_DIR


class RAGSystem:
    """
    RAG system for intelligent analysis of scraped web data
    """
    
    def __init__(self, vector_db_path: Path = None):
        self.vector_db_path = vector_db_path or RAG_CONFIG["vector_db_path"]
        self.vector_db_path.mkdir(exist_ok=True)
        
        self.text_splitter = None
        self.embeddings = None
        self.vector_store = None
        self.qa_chain = None
        
        if LANGCHAIN_AVAILABLE:
            self._initialize_langchain()
            
    def _initialize_langchain(self):
        """Initialize LangChain components"""
        try:
            # Initialize text splitter
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=RAG_CONFIG["chunk_size"],
                chunk_overlap=RAG_CONFIG["chunk_overlap"]
            )
            
            print("LangChain text splitter initialized successfully")
            
        except Exception as e:
            print(f"Error initializing LangChain: {e}")
            
    def process_scraped_data(self, data: Dict[str, Any]) -> bool:
        """
        Process scraped data and create vector embeddings
        
        Args:
            data: Scraped data dictionary
            
        Returns:
            True if successful, False otherwise
        """
        if not LANGCHAIN_AVAILABLE:
            print("LangChain not available. Cannot process data.")
            return False
            
        try:
            # Convert data to documents
            documents = self._create_documents(data)
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Store chunks for later use
            self.chunks = chunks
            
            print(f"Processed {len(chunks)} chunks")
            return True
            
        except Exception as e:
            print(f"Error processing scraped data: {e}")
            return False
            
    def _create_documents(self, data: Dict[str, Any]) -> List[Document]:
        """Convert scraped data to LangChain documents"""
        documents = []
        
        for url, page_data in data.items():
            # Create main page document
            content = self._extract_text_content(page_data)
            metadata = {
                "url": url,
                "title": page_data.get("title", ""),
                "timestamp": page_data.get("timestamp", ""),
                "type": "page_content"
            }
            
            documents.append(Document(
                page_content=content,
                metadata=metadata
            ))
            
            # Create separate documents for different data types
            if page_data.get("links"):
                links_content = self._format_links_content(page_data["links"])
                documents.append(Document(
                    page_content=links_content,
                    metadata={**metadata, "type": "links"}
                ))
                
            if page_data.get("images"):
                images_content = self._format_images_content(page_data["images"])
                documents.append(Document(
                    page_content=images_content,
                    metadata={**metadata, "type": "images"}
                ))
                
            if page_data.get("forms"):
                forms_content = self._format_forms_content(page_data["forms"])
                documents.append(Document(
                    page_content=forms_content,
                    metadata={**metadata, "type": "forms"}
                ))
                
            if page_data.get("api_calls"):
                api_content = self._format_api_content(page_data["api_calls"])
                documents.append(Document(
                    page_content=api_content,
                    metadata={**metadata, "type": "api_calls"}
                ))
                
        return documents
        
    def _extract_text_content(self, page_data: Dict[str, Any]) -> str:
        """Extract text content from page data"""
        content_parts = []
        
        # Title
        if page_data.get("title"):
            content_parts.append(f"Title: {page_data['title']}")
            
        # HTML content - extract text from HTML
        if page_data.get("html"):
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(page_data["html"], 'html.parser')
                # Get text content, removing extra whitespace
                text_content = ' '.join(soup.get_text().split())
                if text_content:
                    content_parts.append(f"Page Content: {text_content}")
            except Exception as e:
                content_parts.append(f"HTML Content: {page_data['html'][:500]}...")
            
        # Meta description
        if page_data.get("seo_data", {}).get("description"):
            content_parts.append(f"Description: {page_data['seo_data']['description']}")
            
        # Heading tags
        for i in range(1, 7):
            h_tags = page_data.get("seo_data", {}).get(f"h{i}_tags", [])
            if h_tags:
                content_parts.append(f"H{i} Headings: {', '.join(h_tags)}")
                
        # Framework information
        frameworks = page_data.get("framework_info", {})
        if frameworks:
            detected_frameworks = [k for k, v in frameworks.items() if v]
            if detected_frameworks:
                content_parts.append(f"Frameworks: {', '.join(detected_frameworks)}")
                
        # Bootstrap information
        bootstrap_info = page_data.get("bootstrap_info", {})
        if bootstrap_info.get("version"):
            content_parts.append(f"Bootstrap Version: {bootstrap_info['version']}")
            
        return "\n".join(content_parts)
        
    def _format_links_content(self, links: List[Dict[str, Any]]) -> str:
        """Format links data as text content"""
        content_parts = ["Links found on this page:"]
        
        for link in links:
            link_text = link.get("text", "").strip()
            if link_text:
                content_parts.append(f"- {link_text}: {link.get('href', '')}")
                
        return "\n".join(content_parts)
        
    def _format_images_content(self, images: List[Dict[str, Any]]) -> str:
        """Format images data as text content"""
        content_parts = ["Images found on this page:"]
        
        for img in images:
            alt_text = img.get("alt", "").strip()
            if alt_text:
                content_parts.append(f"- {alt_text}: {img.get('src', '')}")
                
        return "\n".join(content_parts)
        
    def _format_forms_content(self, forms: List[Dict[str, Any]]) -> str:
        """Format forms data as text content"""
        content_parts = ["Forms found on this page:"]
        
        for form in forms:
            action = form.get("action", "")
            method = form.get("method", "")
            inputs_count = len(form.get("inputs", []))
            content_parts.append(f"- Form: {method.upper()} to {action} with {inputs_count} inputs")
            
        return "\n".join(content_parts)
        
    def _format_api_content(self, api_calls: List[Dict[str, Any]]) -> str:
        """Format API calls data as text content"""
        content_parts = ["API calls made from this page:"]
        
        for api_call in api_calls:
            method = api_call.get("method", "")
            url = api_call.get("url", "")
            content_parts.append(f"- {method} request to {url}")
            
        return "\n".join(content_parts)
        
    def search_similar_content(self, query: str, k: int = None) -> List[Dict[str, Any]]:
        """
        Search for similar content in the vector store
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of similar documents with metadata
        """
        if not self.vector_store:
            print("Vector store not available")
            return []
            
        try:
            k = k or RAG_CONFIG["max_results"]
            
            # Search for similar documents
            results = self.vector_store.similarity_search_with_score(
                query, k=k
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                if score >= RAG_CONFIG["similarity_threshold"]:
                    formatted_results.append({
                        "content": doc.page_content,
                        "metadata": doc.metadata,
                        "similarity_score": score
                    })
                    
            return formatted_results
            
        except Exception as e:
            print(f"Error searching similar content: {e}")
            return []
            
    def query_data(self, question: str) -> str:
        """
        Query the scraped data using natural language
        
        Args:
            question: Natural language question about the data
            
        Returns:
            Answer to the question
        """
        try:
            # Simple text-based search for now
            if not hasattr(self, 'chunks') or not self.chunks:
                return "No data has been processed yet. Please process scraped data first."
                
            # Simple keyword matching
            question_lower = question.lower()
            relevant_chunks = []
            
            for chunk in self.chunks:
                if any(keyword in chunk.page_content.lower() for keyword in question_lower.split()):
                    relevant_chunks.append(chunk)
                    
            if not relevant_chunks:
                return "No relevant information found to answer your question."
                
            # Format answer based on retrieved chunks
            answer_parts = ["Based on the scraped data:"]
            
            for i, chunk in enumerate(relevant_chunks[:3], 1):
                answer_parts.append(f"\n{i}. {chunk.page_content[:200]}...")
                
            return "\n".join(answer_parts)
            
        except Exception as e:
            return f"Error processing question: {e}"
            
    def get_data_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive summary of the scraped data
        
        Args:
            data: Scraped data dictionary
            
        Returns:
            Summary dictionary
        """
        summary = {
            "total_pages": len(data),
            "total_links": 0,
            "total_images": 0,
            "total_forms": 0,
            "total_tables": 0,
            "total_api_calls": 0,
            "frameworks_detected": set(),
            "bootstrap_detected": False,
            "domains": set(),
            "content_types": {},
            "seo_analysis": {},
            "accessibility_analysis": {},
            "performance_metrics": {}
        }
        
        for url, page_data in data.items():
            # Count elements
            summary["total_links"] += len(page_data.get("links", []))
            summary["total_images"] += len(page_data.get("images", []))
            summary["total_forms"] += len(page_data.get("forms", []))
            summary["total_tables"] += len(page_data.get("tables", []))
            summary["total_api_calls"] += len(page_data.get("api_calls", []))
            
            # Detect frameworks
            frameworks = page_data.get("framework_info", {})
            for framework, detected in frameworks.items():
                if detected:
                    summary["frameworks_detected"].add(framework)
                    
            # Check Bootstrap
            if page_data.get("bootstrap_info", {}).get("version"):
                summary["bootstrap_detected"] = True
                
            # Add domain
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            if domain:
                summary["domains"].add(domain)
                
            # Analyze content types
            content_type = page_data.get("content_type", "unknown")
            summary["content_types"][content_type] = summary["content_types"].get(content_type, 0) + 1
            
            # SEO analysis
            seo_data = page_data.get("seo_data", {})
            if seo_data.get("title"):
                summary["seo_analysis"]["pages_with_title"] = summary["seo_analysis"].get("pages_with_title", 0) + 1
            if seo_data.get("description"):
                summary["seo_analysis"]["pages_with_description"] = summary["seo_analysis"].get("pages_with_description", 0) + 1
                
            # Accessibility analysis
            accessibility = page_data.get("accessibility_info", {})
            if accessibility.get("alt_texts"):
                summary["accessibility_analysis"]["images_with_alt"] = summary["accessibility_analysis"].get("images_with_alt", 0) + len(accessibility["alt_texts"])
                
        # Convert sets to lists for JSON serialization
        summary["frameworks_detected"] = list(summary["frameworks_detected"])
        summary["domains"] = list(summary["domains"])
        
        return summary
        
    def export_rag_data(self, output_path: Path = None) -> str:
        """
        Export RAG system data for analysis
        
        Args:
            output_path: Path to export RAG data
            
        Returns:
            Path to exported file
        """
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = DATA_DIR / f"rag_data_{timestamp}.json"
            
        try:
            # Get collection info
            if self.vector_store and hasattr(self.vector_store, '_collection'):
                collection_info = {
                    "collection_name": self.vector_store._collection.name,
                    "count": self.vector_store._collection.count(),
                    "metadata": self.vector_store._collection.metadata
                }
            else:
                collection_info = {"status": "No collection available"}
                
            # Export RAG data
            rag_data = {
                "timestamp": datetime.now().isoformat(),
                "vector_store_info": collection_info,
                "config": RAG_CONFIG,
                "status": "active" if self.vector_store else "inactive"
            }
            
            with open(output_path, 'w') as f:
                json.dump(rag_data, f, indent=2, default=str)
                
            print(f"RAG data exported to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"Error exporting RAG data: {e}")
            return ""
            
    def clear_vector_store(self):
        """Clear the vector store"""
        if self.vector_store:
            try:
                self.vector_store.delete_collection()
                print("Vector store cleared")
            except Exception as e:
                print(f"Error clearing vector store: {e}")
                
    def get_statistics(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        stats = {
            "vector_store_available": bool(self.vector_store),
            "embeddings_available": bool(self.embeddings),
            "text_splitter_available": bool(self.text_splitter),
            "qa_chain_available": bool(self.qa_chain)
        }
        
        if self.vector_store and hasattr(self.vector_store, '_collection'):
            try:
                stats["total_documents"] = self.vector_store._collection.count()
            except:
                stats["total_documents"] = 0
        else:
            stats["total_documents"] = 0
            
        return stats
