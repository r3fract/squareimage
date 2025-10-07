"""
Test script to verify Square API connection
This script tests the connection without downloading any images
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from app import SquareImageDownloader, load_config

def test_connection():
    """Test the Square API connection"""
    config = load_config()
    ACCESS_TOKEN = config['ACCESS_TOKEN']
    ENVIRONMENT = config['ENVIRONMENT']
    
    if ACCESS_TOKEN == "YOUR_SQUARE_ACCESS_TOKEN_HERE":
        print("Please configure your access token first!")
        return False
    
    try:
        downloader = SquareImageDownloader(ACCESS_TOKEN, ENVIRONMENT)
        
        print(f"Testing connection to Square API ({ENVIRONMENT} environment)...")
        
        # Test with a small search to verify API access
        response = downloader.search_catalog_objects(object_types=["ITEM"], cursor=None)
        
        if 'objects' in response or 'cursor' in response or len(response) == 0:
            print("✅ API connection successful!")
            
            if 'objects' in response:
                item_count = len([obj for obj in response['objects'] if obj.get('type') == 'ITEM'])
                print(f"Found {item_count} items in your catalog")
            else:
                print("No items found in catalog (this might be normal for empty stores)")
            
            return True
        else:
            print("❌ API connection failed - unexpected response format")
            print("Response:", response)
            return False
            
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()
