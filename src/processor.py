import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataProcessor:
    """Process and transform scraped data"""
    
    def clean_title(self, title):
        """Clean and normalize title"""
        if not title:
            return "Unknown"
        
        # Remove extra whitespace
        cleaned = ' '.join(title.split())
        return cleaned
    
    def validate_price(self, price):
        """Validate price is a positive number"""
        try:
            price_float = float(price)
            return price_float > 0
        except (ValueError, TypeError):
            return False
    
    def process_product(self, product):
        """Clean and transform a single product"""
        try:
            processed = {
                'id': hash(product.get('url', '')),
                'title': self.clean_title(product.get('title')),
                'price_gbp': product.get('price_gbp'),
                'price_usd': product.get('price_usd'),
                'price_eur': product.get('price_eur'),
                'price_all': product.get('price_all'),
                'rating': product.get('rating', 'N/A'),
                'availability': product.get('availability', 'Unknown'),
                'url': product.get('url'),
                'exchange_rates': product.get('exchange_rates'),
                'processed_at': datetime.now().isoformat(),
                'currency_original': product.get('currency', 'GBP')
            }
            
            # Validate prices
            if not self.validate_price(processed['price_gbp']):
                logger.warning(f"Invalid price for {processed['title']}")
            
            return processed
            
        except Exception as e:
            logger.error(f"Error processing product: {e}")
            return None
    
    def process_batch(self, products):
        """Process multiple products"""
        logger.info(f"Processing {len(products)} products...")
        
        processed = []
        for product in products:
            result = self.process_product(product)
            if result:
                processed.append(result)
        
        logger.info(f"✅ Processed {len(processed)} products")
        return processed


# Test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    processor = DataProcessor()
    
    sample = {
        'title': '  Extra   Spaces   Book  ',
        'price_gbp': 45.17,
        'price_usd': 57.12,
        'url': 'http://example.com/book',
        'rating': 'Five',
        'availability': 'In stock'
    }
    
    processed = processor.process_product(sample)
    print(f"\nOriginal title: '{sample['title']}'")
    print(f"Processed title: '{processed['title']}'")
    print(f"ID: {processed['id']}")
    print(f"Processed at: {processed['processed_at']}")
