import requests
from bs4 import BeautifulSoup
import time
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EcommerceScraper:
    """Scraper for books.toscrape.com travel category"""
    
    def __init__(self):
        self.base_url = "http://books.toscrape.com/catalogue/category/books/travel_2/index.html"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def fetch_page(self, url, retries=3):
        """Fetch page with retry logic"""
        for attempt in range(retries):
            try:
                logger.info(f"Fetching {url} (attempt {attempt + 1}/{retries})")
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                logger.info(f"✅ Successfully fetched page")
                return response.text
                
            except requests.exceptions.Timeout:
                logger.warning(f"⏱️  Timeout on attempt {attempt + 1}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"❌ Request error: {e}")
                if attempt == retries - 1:
                    return None
                time.sleep(2)
        
        return None
    
    def clean_price(self, price_text):
        """Extract numeric value from price string"""
        try:
            # Remove all non-numeric characters except decimal point
            # This handles £, Â, $, etc.
            cleaned = re.sub(r'[^\d.]', '', price_text)
            return float(cleaned)
        except (ValueError, AttributeError) as e:
            logger.warning(f"Could not parse price '{price_text}': {e}")
            return None
    
    def parse_products(self, html):
        """Extract product data from HTML"""
        if not html:
            logger.error("No HTML to parse")
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        products = soup.find_all('article', class_='product_pod')
        
        logger.info(f"Found {len(products)} products")
        
        scraped_data = []
        
        for product in products:
            try:
                # Extract title
                title_elem = product.find('h3').find('a')
                title = title_elem['title'] if title_elem else "N/A"
                
                # Extract price with improved parsing
                price_elem = product.find('p', class_='price_color')
                if price_elem:
                    price_text = price_elem.text.strip()
                    price = self.clean_price(price_text)
                    
                    if price is None:
                        logger.warning(f"Skipping product '{title}' - invalid price")
                        continue
                else:
                    logger.warning(f"Skipping product '{title}' - no price found")
                    continue
                
                # Extract availability
                stock_elem = product.find('p', class_='instock availability')
                availability = stock_elem.text.strip() if stock_elem else "Unknown"
                
                # Extract rating
                rating_elem = product.find('p', class_='star-rating')
                rating = rating_elem['class'][1] if rating_elem else "N/A"
                
                # Extract URL
                link = title_elem['href'] if title_elem else ""
                product_url = f"http://books.toscrape.com/catalogue/{link}"
                
                # Create structured data
                item = {
                    'title': title,
                    'price_gbp': price,
                    'currency': 'GBP',
                    'rating': rating,
                    'availability': availability,
                    'url': product_url
                }
                
                scraped_data.append(item)
                logger.debug(f"✅ Scraped: {title} - £{price}")
                
            except Exception as e:
                logger.error(f"Unexpected error parsing product: {e}")
                continue
        
        return scraped_data
    
    def scrape(self, max_products=None):
        """Main scraping method"""
        logger.info("🕷️  Starting scrape...")
        
        html = self.fetch_page(self.base_url)
        products = self.parse_products(html)
        
        if max_products:
            products = products[:max_products]
        
        logger.info(f"✅ Scraped {len(products)} products successfully")
        return products


# Quick test
if __name__ == "__main__":
    scraper = EcommerceScraper()
    data = scraper.scrape(max_products=5)
    
    print("\n📊 Scraped Data:")
    for item in data:
        print(f"  {item['title']}: £{item['price_gbp']}")
