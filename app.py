import os
import requests
import json
from urllib.parse import urlparse
from pathlib import Path
import time
from typing import List, Dict, Optional

class SquareImageDownloader:
    def __init__(self, access_token: str, environment: str = 'sandbox', download_dir: str = 'downloaded_images', rate_limit_delay: float = 0.1):
        """
        Initialize the Square Image Downloader
        
        Args:
            access_token: Your Square access token
            environment: 'sandbox' or 'production'
            download_dir: Directory to save downloaded images
            rate_limit_delay: Delay between API requests in seconds
        """
        self.access_token = access_token
        self.environment = environment
        self.base_url = f"https://connect.squareup{'sandbox' if environment == 'sandbox' else ''}.com"
        self.rate_limit_delay = rate_limit_delay
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
            'Square-Version': '2024-10-17'
        }
        
        # Create downloads directory
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        
    def search_catalog_objects(self, object_types: List[str] = None, cursor: str = None) -> Dict:
        """
        Search for catalog objects using the Square API
        
        Args:
            object_types: List of object types to search for
            cursor: Pagination cursor
            
        Returns:
            API response containing catalog objects
        """
        url = f"{self.base_url}/v2/catalog/search"
        
        payload = {
            "include_related_objects": True,
            "limit": 100
        }
        
        if object_types:
            payload["object_types"] = object_types
            
        if cursor:
            payload["cursor"] = cursor
            
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching catalog objects: {e}")
            return {}
    
    def get_all_items_with_images(self) -> List[Dict]:
        """
        Get all catalog items that have associated images
        
        Returns:
            List of items with image information
        """
        all_items = []
        cursor = None
        
        print("Searching for catalog items...")
        
        while True:
            # Search for ITEM and IMAGE objects
            response = self.search_catalog_objects(
                object_types=["ITEM", "IMAGE"], 
                cursor=cursor
            )
            
            if not response or 'objects' not in response:
                break
                
            objects = response.get('objects', [])
            related_objects = response.get('related_objects', [])
            
            # Combine all objects
            all_objects = objects + related_objects
            
            # Create a mapping of object IDs to objects
            object_map = {obj['id']: obj for obj in all_objects}
            
            # Find items and their associated images
            for obj in all_objects:
                if obj['type'] == 'ITEM':
                    item_data = obj.get('item_data', {})
                    image_ids = item_data.get('image_ids', [])
                    
                    if image_ids:
                        item_info = {
                            'item_id': obj['id'],
                            'item_name': item_data.get('name', 'Unknown'),
                            'images': []
                        }
                        
                        # Get image details
                        for image_id in image_ids:
                            if image_id in object_map:
                                image_obj = object_map[image_id]
                                if image_obj['type'] == 'IMAGE':
                                    image_data = image_obj.get('image_data', {})
                                    item_info['images'].append({
                                        'image_id': image_id,
                                        'name': image_data.get('name', 'Unknown'),
                                        'url': image_data.get('url', ''),
                                        'caption': image_data.get('caption', '')
                                    })
                        
                        if item_info['images']:
                            all_items.append(item_info)
            
            # Check for pagination
            cursor = response.get('cursor')
            if not cursor:
                break
                
            print(f"Found {len(all_items)} items with images so far...")
            time.sleep(self.rate_limit_delay)  # Rate limiting
        
        return all_items
    
    def download_image(self, image_url: str, filename: str) -> bool:
        """
        Download an image from URL and save it locally
        
        Args:
            image_url: URL of the image to download
            filename: Local filename to save the image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.get(image_url, stream=True)
            response.raise_for_status()
            
            file_path = self.download_dir / filename
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"Downloaded: {filename}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Error downloading {filename}: {e}")
            return False
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename for safe file system storage
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        if len(filename) > 200:
            filename = filename[:200]
            
        return filename
    
    def get_file_extension(self, url: str) -> str:
        """
        Extract file extension from URL
        
        Args:
            url: Image URL
            
        Returns:
            File extension (e.g., '.jpg', '.png')
        """
        parsed_url = urlparse(url)
        path = parsed_url.path
        _, ext = os.path.splitext(path)
        
        # Default to .jpg if no extension found
        return ext if ext else '.jpg'
    
    def download_all_images(self) -> None:
        """
        Download all product images from Square catalog
        """
        print("Starting Square product image download...")
        
        # Get all items with images
        items_with_images = self.get_all_items_with_images()
        
        if not items_with_images:
            print("No items with images found.")
            return
        
        print(f"Found {len(items_with_images)} items with images.")
        
        total_images = sum(len(item['images']) for item in items_with_images)
        print(f"Total images to download: {total_images}")
        
        downloaded_count = 0
        failed_count = 0
        
        # Create a summary file
        summary_file = self.download_dir / 'download_summary.json'
        summary_data = []
        
        for item in items_with_images:
            item_name = self.sanitize_filename(item['item_name'])
            
            for i, image in enumerate(item['images']):
                if not image['url']:
                    print(f"Skipping image with no URL for item: {item_name}")
                    failed_count += 1
                    continue
                
                # Create filename
                image_name = image.get('name', f"image_{i+1}")
                file_extension = self.get_file_extension(image['url'])
                filename = f"{item_name}_{image_name}{file_extension}"
                filename = self.sanitize_filename(filename)
                
                # Ensure unique filename
                counter = 1
                original_filename = filename
                while (self.download_dir / filename).exists():
                    name_part = original_filename.rsplit('.', 1)[0]
                    ext_part = original_filename.rsplit('.', 1)[1] if '.' in original_filename else ''
                    filename = f"{name_part}_{counter}.{ext_part}" if ext_part else f"{name_part}_{counter}"
                    counter += 1
                
                # Download the image
                if self.download_image(image['url'], filename):
                    downloaded_count += 1
                    
                    # Add to summary
                    summary_data.append({
                        'item_id': item['item_id'],
                        'item_name': item['item_name'],
                        'image_id': image['image_id'],
                        'image_name': image['name'],
                        'filename': filename,
                        'original_url': image['url'],
                        'caption': image.get('caption', '')
                    })
                else:
                    failed_count += 1
                
                time.sleep(self.rate_limit_delay)  # Rate limiting
        
        # Save summary
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nDownload complete!")
        print(f"Successfully downloaded: {downloaded_count} images")
        print(f"Failed downloads: {failed_count}")
        print(f"Images saved to: {self.download_dir.absolute()}")
        print(f"Summary saved to: {summary_file.absolute()}")


def load_config():
    """
    Load configuration from config.py file or use defaults
    """
    try:
        import config
        return {
            'ACCESS_TOKEN': getattr(config, 'ACCESS_TOKEN', 'YOUR_SQUARE_ACCESS_TOKEN_HERE'),
            'ENVIRONMENT': getattr(config, 'ENVIRONMENT', 'sandbox'),
            'DOWNLOAD_DIR': getattr(config, 'DOWNLOAD_DIR', 'downloaded_images'),
            'RATE_LIMIT_DELAY': getattr(config, 'RATE_LIMIT_DELAY', 0.1)
        }
    except ImportError:
        return {
            'ACCESS_TOKEN': 'YOUR_SQUARE_ACCESS_TOKEN_HERE',
            'ENVIRONMENT': 'sandbox',
            'DOWNLOAD_DIR': 'downloaded_images',
            'RATE_LIMIT_DELAY': 0.1
        }

def main():
    """
    Main function to run the image download process
    """
    # Load configuration
    config = load_config()
    ACCESS_TOKEN = config['ACCESS_TOKEN']
    ENVIRONMENT = config['ENVIRONMENT']
    
    # Validate configuration
    if ACCESS_TOKEN == "YOUR_SQUARE_ACCESS_TOKEN_HERE":
        print("ERROR: Please configure your Square access token.")
        print("\nOption 1 - Create a config.py file:")
        print("1. Copy config_example.py to config.py")
        print("2. Update ACCESS_TOKEN with your actual token")
        print("\nOption 2 - Update the script directly:")
        print("1. Go to https://developer.squareup.com/apps")
        print("2. Select your application")
        print("3. Go to the 'Credentials' tab")
        print("4. Copy your access token")
        print("5. Update the ACCESS_TOKEN variable in this script")
        return
    
    try:
        # Create downloader instance
        downloader = SquareImageDownloader(
            ACCESS_TOKEN, 
            ENVIRONMENT,
            config['DOWNLOAD_DIR'],
            config['RATE_LIMIT_DELAY']
        )
        
        # Start the download process
        downloader.download_all_images()
        
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()