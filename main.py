import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
from src.scraper import EcommerceScraper
from src.api_client import CurrencyAPIClient
from src.processor import DataProcessor
from src.security import SecurityManager
from src.storage import DataStorage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main data pipeline orchestration"""
    
    print("\n" + "="*70)
    print("🚀 INTEGRATED LAB PROJECT - DATA PIPELINE")
    print("="*70)
    
    try:
        # Step 1: Web Scraping
        print("\n📍 STEP 1: Web Scraping")
        print("-"*70)
        scraper = EcommerceScraper()
        raw_data = scraper.scrape(max_products=10)
        
        if not raw_data:
            logger.error("❌ No data scraped. Exiting pipeline.")
            return
        
        logger.info(f"✅ Scraped {len(raw_data)} products")
        
        # Step 2: API Enrichment
        print("\n📍 STEP 2: API Currency Enrichment")
        print("-"*70)
        api_client = CurrencyAPIClient()
        enriched_data = api_client.enrich_batch(raw_data)
        logger.info(f"✅ Enriched {len(enriched_data)} products with currency data")
        
        # Step 3: Data Processing
        print("\n📍 STEP 3: Data Processing")
        print("-"*70)
        processor = DataProcessor()
        processed_data = processor.process_batch(enriched_data)
        logger.info(f"✅ Processed {len(processed_data)} products")
        
        # Step 4: Security & Encryption
        print("\n📍 STEP 4: Applying Security (AES Encryption + SHA-256 Hashing)")
        print("-"*70)
        security = SecurityManager()
        secured_data = security.secure_batch(processed_data)
        logger.info(f"✅ Secured {len(secured_data)} products")
        
        # Step 5: Data Storage
        print("\n📍 STEP 5: Saving Data")
        print("-"*70)
        storage = DataStorage()
        
        json_path = storage.save_json(secured_data, 'final_secured_products.json')
        csv_path = storage.save_csv(secured_data, 'final_secured_products.csv')
        
        # Pipeline Summary
        print("\n" + "="*70)
        print("📊 PIPELINE EXECUTION SUMMARY")
        print("="*70)
        print(f"✅ Products Scraped: {len(raw_data)}")
        print(f"✅ Products Enriched with API: {len(enriched_data)}")
        print(f"✅ Products Processed: {len(processed_data)}")
        print(f"✅ Products Secured (Encrypted): {len(secured_data)}")
        print(f"\n📁 Output Files:")
        print(f"   • JSON: {json_path}")
        print(f"   • CSV: {csv_path}")
        print("\n🔒 Security Applied:")
        print(f"   • AES-128 Encryption (Fernet) on prices")
        print(f"   • SHA-256 Hashing on URLs")
        print("\n🎉 Pipeline completed successfully!")
        print("="*70 + "\n")
        
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Pipeline interrupted by user")
    except Exception as e:
        logger.error(f"\n❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
