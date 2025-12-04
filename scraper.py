"""Core web scraping functionality with auto-detection."""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
import time


class WebScraper:
    """Web scraper with automatic content detection."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.scraped_data = {}
    
    def scrape(self, url: str) -> Dict:
        """
        Scrape a website and auto-detect common content types.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Dictionary containing scraped data organized by content type
        """
        try:
            # Validate URL
            parsed = urlparse(url)
            if not parsed.scheme:
                url = 'https://' + url
            
            # Fetch the page
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Initialize data structure
            self.scraped_data = {
                'url': url,
                'title': self._extract_title(soup),
                'headings': self._extract_headings(soup),
                'text_content': self._extract_text(soup),
                'links': self._extract_links(soup, url),
                'images': self._extract_images(soup, url),
                'tables': self._extract_tables(soup),
                'metadata': self._extract_metadata(soup)
            }
            
            return self.scraped_data
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch URL: {str(e)}")
        except Exception as e:
            raise Exception(f"Error during scraping: {str(e)}")
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        title_tag = soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else ""
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract all headings (h1-h6)."""
        headings = []
        for level in range(1, 7):
            for heading in soup.find_all(f'h{level}'):
                text = heading.get_text(strip=True)
                if text:
                    headings.append({
                        'level': level,
                        'text': text,
                        'tag': f'h{level}'
                    })
        return headings
    
    def _extract_text(self, soup: BeautifulSoup) -> List[str]:
        """Extract paragraph text and other text content."""
        # Remove script and style elements
        for script in soup(["script", "style", "meta", "link"]):
            script.decompose()
        
        paragraphs = []
        for p in soup.find_all(['p', 'div', 'span', 'article', 'section']):
            text = p.get_text(strip=True)
            if text and len(text) > 10:  # Filter out very short text
                paragraphs.append(text)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_paragraphs = []
        for p in paragraphs:
            if p not in seen:
                seen.add(p)
                unique_paragraphs.append(p)
        
        return unique_paragraphs[:100]  # Limit to first 100 paragraphs
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """Extract all links with their text and URLs."""
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            text = a.get_text(strip=True)
            
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            
            links.append({
                'text': text or href,
                'url': absolute_url,
                'href': href
            })
        
        return links[:200]  # Limit to first 200 links
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """Extract all images with their sources and alt text."""
        images = []
        for img in soup.find_all('img', src=True):
            src = img['src']
            alt = img.get('alt', '')
            
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, src)
            
            images.append({
                'src': absolute_url,
                'alt': alt,
                'original_src': src
            })
        
        return images[:100]  # Limit to first 100 images
    
    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract table data."""
        tables = []
        for table in soup.find_all('table'):
            table_data = []
            rows = table.find_all('tr')
            
            for row in rows:
                cells = row.find_all(['td', 'th'])
                row_data = [cell.get_text(strip=True) for cell in cells]
                if row_data:
                    table_data.append(row_data)
            
            if table_data:
                tables.append({
                    'rows': table_data,
                    'row_count': len(table_data),
                    'column_count': len(table_data[0]) if table_data else 0
                })
        
        return tables[:20]  # Limit to first 20 tables
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict:
        """Extract meta tags and other metadata."""
        metadata = {}
        
        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            metadata['description'] = meta_desc.get('content', '')
        
        # Meta keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords:
            metadata['keywords'] = meta_keywords.get('content', '')
        
        # Open Graph tags
        og_tags = {}
        for tag in soup.find_all('meta', property=lambda x: x and x.startswith('og:')):
            prop = tag.get('property', '').replace('og:', '')
            og_tags[prop] = tag.get('content', '')
        if og_tags:
            metadata['open_graph'] = og_tags
        
        return metadata
    
    def get_summary(self) -> Dict:
        """Get a summary of scraped data."""
        if not self.scraped_data:
            return {}
        
        return {
            'url': self.scraped_data.get('url', ''),
            'title': self.scraped_data.get('title', ''),
            'headings_count': len(self.scraped_data.get('headings', [])),
            'text_paragraphs_count': len(self.scraped_data.get('text_content', [])),
            'links_count': len(self.scraped_data.get('links', [])),
            'images_count': len(self.scraped_data.get('images', [])),
            'tables_count': len(self.scraped_data.get('tables', []))
        }

