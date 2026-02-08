import requests
import os
from dotenv import load_dotenv
import logging

load_dotenv('config/.env')
logger = logging.getLogger(__name__)

class CurrencyAPIClient:
    """API client for currency conversion"""
    
    def __init__(self):
        self.api_key = os.getenv('API_KEY')
        if not self.api_key:
            raise ValueError("❌ API_KEY not found in .env file!")
        
        self.base_url = "https://v6.exchangerate-api.com/v6"
        logger.info("✅ API Client initialized")
    
    def get_exchange_rates(self, base_currency='GBP'):
        """Get all exchange rates for base currency"""
        try:
            url = f"{self.base_url}/{self.api_key}/latest/{base_currency}"
            logger.info(f"Fetching exchange rates for {base_currency}")
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data['result'] == 'success':
                rates = data['conversion_rates']
                logger.info(f"✅ Retrieved {len(rates)} exchange rates")
                return rates
            else:
                logger.error(f"API returned error: {data}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None
    
    def convert_price(self, amount, from_currency, to_currency):
        """Convert single price between currencies"""
        rates = self.get_exchange_rates(from_currency)
        
        if not rates or to_currency not in rates:
            logger.warning(f"Cannot convert {from_currency} to {to_currency}")
            return None
        
        rate = rates[to_currency]
        converted = round(amount * rate, 2)
        
        logger.debug(f"Converted {amount} {from_currency} → {converted} {to_currency} (rate: {rate})")
        return converted
    
    def enrich_product(self, product):
        """Enrich product with multiple currency prices"""
        logger.info(f"Enriching: {product['title']}")
        
        # Get exchange rates for GBP
        rates = self.get_exchange_rates('GBP')
        
        if not rates:
            logger.warning("Failed to get exchange rates")
            return product
        
        # Add converted prices
        price_gbp = product['price_gbp']
        
        product['price_usd'] = round(price_gbp * rates.get('USD', 0), 2)
        product['price_eur'] = round(price_gbp * rates.get('EUR', 0), 2)
        product['price_all'] = round(price_gbp * rates.get('ALL', 0), 2)  # Albanian Lek
        
        # Add exchange rates used
        product['exchange_rates'] = {
            'GBP_to_USD': rates.get('USD'),
            'GBP_to_EUR': rates.get('EUR'),
            'GBP_to_ALL': rates.get('ALL')
        }
        
        logger.info(f"✅ Enriched with USD: ${product['price_usd']}, EUR: €{product['price_eur']}")
        
        return product
    
    def enrich_batch(self, products):
        """Enrich multiple products (more efficient - single API call)"""
        logger.info(f"Enriching {len(products)} products...")
        
        # Get rates once for all products
        rates = self.get_exchange_rates('GBP')
        
        if not rates:
            logger.error("Failed to fetch exchange rates")
            return products
        
        enriched = []
        for product in products:
            price_gbp = product['price_gbp']
            
            product['price_usd'] = round(price_gbp * rates['USD'], 2)
            product['price_eur'] = round(price_gbp * rates['EUR'], 2)
            product['price_all'] = round(price_gbp * rates['ALL'], 2)
            
            product['exchange_rates'] = {
                'GBP_to_USD': rates['USD'],
                'GBP_to_EUR': rates['EUR'],
                'GBP_to_ALL': rates['ALL']
            }
            
            enriched.append(product)
        
        logger.info(f"✅ Enriched {len(enriched)} products")
        return enriched


# Quick test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    client = CurrencyAPIClient()
    
    # Test with sample product
    sample_product = {
        'title': 'Sample Book',
        'price_gbp': 45.17,
        'currency': 'GBP'
    }
    
    enriched = client.enrich_product(sample_product)
    print(f"\n💰 Enriched Product:")
    print(f"   GBP: £{enriched['price_gbp']}")
    print(f"   USD: ${enriched['price_usd']}")
    print(f"   EUR: €{enriched['price_eur']}")
    print(f"   ALL: {enriched['price_all']} Lek")
