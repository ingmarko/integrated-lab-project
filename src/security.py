from cryptography.fernet import Fernet
import os
import hashlib
import json
import logging
from dotenv import load_dotenv

load_dotenv('config/.env')
logger = logging.getLogger(__name__)

class SecurityManager:
    """Handle encryption and hashing of sensitive data"""
    
    def __init__(self):
        # Load or generate encryption key
        key = os.getenv('ENCRYPTION_KEY')
        
        if not key:
            # Generate a new key if none exists
            key = Fernet.generate_key().decode()
            logger.warning(f"⚠️  Generated new encryption key: {key}")
            logger.warning("💡 Add this to your config/.env file as ENCRYPTION_KEY")
        
        self.cipher = Fernet(key.encode() if isinstance(key, str) else key)
        logger.info("✅ Security manager initialized")
    
    def encrypt_field(self, data):
        """Encrypt sensitive data using AES (Fernet)"""
        if data is None:
            return None
        
        try:
            # Convert to string and encode
            data_str = str(data)
            data_bytes = data_str.encode('utf-8')
            
            # Encrypt
            encrypted = self.cipher.encrypt(data_bytes)
            
            # Return as string for JSON serialization
            return encrypted.decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Encryption error: {e}")
            return None
    
    def decrypt_field(self, encrypted_data):
        """Decrypt data"""
        if not encrypted_data:
            return None
        
        try:
            # Decrypt
            encrypted_bytes = encrypted_data.encode('utf-8')
            decrypted = self.cipher.decrypt(encrypted_bytes)
            
            # Return as string
            return decrypted.decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Decryption error: {e}")
            return None
    
    def hash_field(self, data):
        """Create one-way hash of data using SHA-256"""
        if data is None:
            return None
        
        try:
            data_str = str(data)
            data_bytes = data_str.encode('utf-8')
            
            # Create SHA-256 hash
            hash_obj = hashlib.sha256(data_bytes)
            return hash_obj.hexdigest()
            
        except Exception as e:
            logger.error(f"❌ Hashing error: {e}")
            return None
    
    def secure_product(self, product):
        """Apply encryption and hashing to sensitive product fields"""
        secured = product.copy()
        
        logger.debug(f"Securing product: {product.get('title', 'Unknown')}")
        
        # Encrypt price data (business sensitive information)
        if 'price_gbp' in secured:
            secured['price_gbp_encrypted'] = self.encrypt_field(secured['price_gbp'])
            # Keep original for comparison in testing
            secured['price_gbp_original'] = secured['price_gbp']
        
        if 'price_usd' in secured:
            secured['price_usd_encrypted'] = self.encrypt_field(secured['price_usd'])
        
        if 'price_eur' in secured:
            secured['price_eur_encrypted'] = self.encrypt_field(secured['price_eur'])
        
        if 'price_all' in secured:
            secured['price_all_encrypted'] = self.encrypt_field(secured['price_all'])
        
        # Hash the URL (privacy - don't expose exact source)
        if 'url' in secured:
            secured['url_hash'] = self.hash_field(secured['url'])
            secured['url_original'] = secured['url']  # Keep for testing
        
        # Hash exchange rates (sensitive business data)
        if 'exchange_rates' in secured:
            rates_str = json.dumps(secured['exchange_rates'])
            secured['exchange_rates_hash'] = self.hash_field(rates_str)
        
        logger.debug(f"✅ Secured product: {product.get('title', 'Unknown')}")
        
        return secured
    
    def secure_batch(self, products):
        """Secure multiple products"""
        logger.info(f"Securing {len(products)} products...")
        
        secured = []
        for product in products:
            try:
                secured_product = self.secure_product(product)
                secured.append(secured_product)
            except Exception as e:
                logger.error(f"Failed to secure product: {e}")
                continue
        
        logger.info(f"✅ Secured {len(secured)} products")
        return secured
    
    def verify_encryption(self, original, encrypted_field):
        """Verify that encryption/decryption works correctly"""
        decrypted = self.decrypt_field(encrypted_field)
        
        if decrypted is None:
            return False
        
        # Compare as strings
        return str(original) == str(decrypted)


# Test the security module
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("🔒 Testing Security Module\n" + "="*60)
    
    security = SecurityManager()
    
    # Test encryption
    print("\n1️⃣ Testing Encryption:")
    original_price = 45.17
    encrypted = security.encrypt_field(original_price)
    decrypted = security.decrypt_field(encrypted)
    
    print(f"   Original: {original_price}")
    print(f"   Encrypted: {encrypted[:50]}...")
    print(f"   Decrypted: {decrypted}")
    print(f"   Match: {str(original_price) == decrypted} ✅" if str(original_price) == decrypted else "   Match: False ❌")
    
    # Test hashing
    print("\n2️⃣ Testing Hashing:")
    url = "http://books.toscrape.com/catalogue/product-123"
    url_hash = security.hash_field(url)
    
    print(f"   Original URL: {url}")
    print(f"   SHA-256 Hash: {url_hash}")
    print(f"   Hash Length: {len(url_hash)} characters")
    
    # Test product security
    print("\n3️⃣ Testing Product Security:")
    sample_product = {
        'title': 'Sample Book',
        'price_gbp': 45.17,
        'price_usd': 57.12,
        'url': 'http://example.com/product/123',
        'exchange_rates': {'GBP_to_USD': 1.2641}
    }
    
    secured = security.secure_product(sample_product)
    
    print(f"   Title: {secured['title']}")
    print(f"   Price GBP (encrypted): {secured['price_gbp_encrypted'][:40]}...")
    print(f"   Price USD (encrypted): {secured['price_usd_encrypted'][:40]}...")
    print(f"   URL Hash: {secured['url_hash'][:40]}...")
    
    # Verify encryption works
    print("\n4️⃣ Verifying Encryption:")
    is_valid = security.verify_encryption(
        sample_product['price_gbp'],
        secured['price_gbp_encrypted']
    )
    print(f"   Encryption valid: {'✅ YES' if is_valid else '❌ NO'}")
    
    print("\n" + "="*60)
    print("🎉 Security module test complete!")
