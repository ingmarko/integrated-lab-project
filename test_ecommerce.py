import sys
import os

# Fix import path - add project root to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

import logging
from src.scraper import EcommerceScraper
from src.api_client import CurrencyAPIClient
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_full_pipeline():
    """Test complete e-commerce scraping + API enrichment"""
    
    print("="*70)
    print("🧪 TESTING E-COMMERCE PIPELINE")
    print("="*70)
    
    # Step 1: Scrape products
    print("\n📍 STEP 1: Web Scraping")
    print("-"*70)
    
    try:
        scraper = EcommerceScraper()
        products = scraper.scrape(max_products=5)  # Limit to 5 for testing
        
        if not products:
            print("❌ No products scraped. Exiting.")
            return
        
        print(f"\n✅ Scraped {len(products)} products:")
        for i, p in enumerate(products, 1):
            print(f"   {i}. {p['title']}: £{p['price_gbp']}")
    
    except Exception as e:
        print(f"❌ Scraping failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: API Enrichment
    print("\n📍 STEP 2: API Currency Enrichment")
    print("-"*70)
    
    try:
        api_client = CurrencyAPIClient()
        enriched_products = api_client.enrich_batch(products)
        
        if not enriched_products:
            print("❌ API enrichment failed. Exiting.")
            return
        
        print(f"✅ Successfully enriched {len(enriched_products)} products")
    
    except ValueError as e:
        print(f"❌ API Configuration Error: {e}")
        print("💡 Make sure you have API_KEY set in config/.env file")
        return
    
    except Exception as e:
        print(f"❌ API enrichment failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 3: Display Results
    print("\n📍 STEP 3: Enriched Results")
    print("-"*70)
    
    for i, product in enumerate(enriched_products, 1):
        print(f"\n📚 Product {i}: {product['title']}")
        print(f"   Rating: {product['rating']} stars")
        print(f"   Stock: {product['availability']}")
        print(f"   Prices:")
        print(f"      GBP: £{product['price_gbp']}")
        print(f"      USD: ${product.get('price_usd', 'N/A')}")
        print(f"      EUR: €{product.get('price_eur', 'N/A')}")
        print(f"      ALL: {product.get('price_all', 'N/A')} Lek")
        
        if 'exchange_rates' in product:
            print(f"   Exchange Rates:")
            print(f"      GBP→USD: {product['exchange_rates'].get('GBP_to_USD', 'N/A')}")
            print(f"      GBP→EUR: {product['exchange_rates'].get('GBP_to_EUR', 'N/A')}")
            print(f"      GBP→ALL: {product['exchange_rates'].get('GBP_to_ALL', 'N/A')}")
    
    # Step 4: Save to JSON
    print("\n📍 STEP 4: Saving Results")
    print("-"*70)
    
    try:
        output_file = 'data/raw/ecommerce_enriched.json'
        
        # Create directory if it doesn't exist
        os.makedirs('data/raw', exist_ok=True)
        
        # Save to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(enriched_products, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved {len(enriched_products)} products to {output_file}")
        
        # Also save a pretty CSV for easy viewing
        csv_file = 'data/raw/ecommerce_enriched.csv'
        save_to_csv(enriched_products, csv_file)
        print(f"✅ Saved CSV to {csv_file}")
    
    except Exception as e:
        print(f"❌ Failed to save data: {e}")
        import traceback
        traceback.print_exc()
    
    # Summary
    print("\n" + "="*70)
    print("📊 PIPELINE SUMMARY")
    print("="*70)
    print(f"✅ Products Scraped: {len(products)}")
    print(f"✅ Products Enriched: {len(enriched_products)}")
    print(f"✅ Currencies Added: USD, EUR, ALL")
    print(f"✅ Data Saved To:")
    print(f"   - JSON: {output_file}")
    print(f"   - CSV: {csv_file}")
    print("\n🎉 Pipeline test completed successfully!")
    print("\n💡 Next steps:")
    print("   1. Check the output files in data/raw/")
    print("   2. Review the enriched data")
    print("   3. Proceed to add encryption (src/security.py)")


def save_to_csv(products, filename):
    """Save products to CSV for easy viewing"""
    import csv
    
    if not products:
        return
    
    # Define CSV headers
    headers = [
        'title', 'rating', 'availability',
        'price_gbp', 'price_usd', 'price_eur', 'price_all',
        'url'
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
        writer.writeheader()
        
        for product in products:
            # Create a flat dictionary without nested exchange_rates
            row = {
                'title': product.get('title', ''),
                'rating': product.get('rating', ''),
                'availability': product.get('availability', ''),
                'price_gbp': product.get('price_gbp', ''),
                'price_usd': product.get('price_usd', ''),
                'price_eur': product.get('price_eur', ''),
                'price_all': product.get('price_all', ''),
                'url': product.get('url', '')
            }
            writer.writerow(row)


def test_scraper_only():
    """Test just the scraper without API"""
    print("\n🧪 Testing Scraper Only\n" + "="*70)
    
    try:
        scraper = EcommerceScraper()
        products = scraper.scrape(max_products=3)
        
        print(f"\n✅ Scraped {len(products)} products:")
        for i, p in enumerate(products, 1):
            print(f"\n{i}. {p['title']}")
            print(f"   Price: £{p['price_gbp']}")
            print(f"   Rating: {p['rating']}")
            print(f"   Stock: {p['availability']}")
        
        return True
    
    except Exception as e:
        print(f"❌ Scraper test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_only():
    """Test just the API without scraping"""
    print("\n🧪 Testing API Only\n" + "="*70)
    
    try:
        # Create mock product
        mock_product = {
            'title': 'Test Product',
            'price_gbp': 45.17,
            'currency': 'GBP',
            'rating': 'Five',
            'availability': 'In stock',
            'url': 'http://example.com'
        }
        
        print(f"Mock product: {mock_product['title']} - £{mock_product['price_gbp']}")
        
        api_client = CurrencyAPIClient()
        enriched = api_client.enrich_product(mock_product)
        
        print(f"\n✅ API enrichment successful:")
        print(f"   USD: ${enriched.get('price_usd', 'N/A')}")
        print(f"   EUR: €{enriched.get('price_eur', 'N/A')}")
        print(f"   ALL: {enriched.get('price_all', 'N/A')} Lek")
        
        return True
    
    except ValueError as e:
        print(f"❌ API Configuration Error: {e}")
        print("💡 Check that API_KEY is set in config/.env")
        return False
    
    except Exception as e:
        print(f"❌ API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # Check if user wants to run specific tests
    if len(sys.argv) > 1:
        if sys.argv[1] == '--scraper':
            test_scraper_only()
        elif sys.argv[1] == '--api':
            test_api_only()
        elif sys.argv[1] == '--full':
            test_full_pipeline()
        else:
            print("Usage:")
            print("  python3 test_ecommerce.py           # Run full pipeline")
            print("  python3 test_ecommerce.py --scraper # Test scraper only")
            print("  python3 test_ecommerce.py --api     # Test API only")
            print("  python3 test_ecommerce.py --full    # Run full pipeline")
    else:
        # Run full pipeline by default
        test_full_pipeline()
