import json
import csv
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class DataStorage:
    """Handle data storage in multiple formats"""
    
    def __init__(self, output_dir='data/processed'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"✅ Storage initialized: {output_dir}")
    
    def save_json(self, data, filename=None):
        """Save data as JSON"""
        if not data:
            logger.warning("No data to save")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"data_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Saved JSON: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ Error saving JSON: {e}")
            return None
    
    def save_csv(self, data, filename=None):
        """Save data as CSV"""
        if not data:
            logger.warning("No data to save")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"data_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            # Flatten nested structures for CSV
            flattened_data = []
            for item in data:
                flat_item = {}
                for key, value in item.items():
                    if isinstance(value, dict):
                        # Skip nested dicts like exchange_rates
                        continue
                    else:
                        flat_item[key] = value
                flattened_data.append(flat_item)
            
            if not flattened_data:
                logger.warning("No data to write to CSV after flattening")
                return None
            
            # Get all unique keys
            keys = set()
            for item in flattened_data:
                keys.update(item.keys())
            
            keys = sorted(keys)
            
            # Write CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(flattened_data)
            
            logger.info(f"✅ Saved CSV: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ Error saving CSV: {e}")
            return None
    
    def load_json(self, filename):
        """Load data from JSON file"""
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"✅ Loaded JSON: {filepath}")
            return data
            
        except Exception as e:
            logger.error(f"❌ Error loading JSON: {e}")
            return None


# Test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    storage = DataStorage('data/test')
    
    test_data = [
        {'id': 1, 'name': 'Product A', 'price': 10.99},
        {'id': 2, 'name': 'Product B', 'price': 20.99}
    ]
    
    json_path = storage.save_json(test_data, 'test.json')
    csv_path = storage.save_csv(test_data, 'test.csv')
    
    print(f"\nJSON saved to: {json_path}")
    print(f"CSV saved to: {csv_path}")
