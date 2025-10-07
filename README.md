# Square Product Image Downloader

This script downloads all product images from your Square POS system.

## Setup Instructions

### 1. Get Your Square Access Token

1. Go to [Square Developer Dashboard](https://developer.squareup.com/apps)
2. Select your application (or create a new one)
3. Go to the "Credentials" tab
4. Copy your access token:
   - For testing: Use the **Sandbox** access token
   - For production: Use the **Production** access token

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Script

**Option 1: Create a config.py file (Recommended)**
```bash
# Copy the example config
copy config_example.py config.py
```

Then edit `config.py` and update:
```python
ACCESS_TOKEN = "your_actual_access_token_here"
ENVIRONMENT = "sandbox"  # or "production"
```

**Option 2: Edit the script directly**
Open `app.py` and update the configuration section.

### 4. Test Your Connection (Optional)

```bash
python test_connection.py
```

This will verify your API credentials work without downloading anything.

### 5. Run the Image Downloader

```bash
python app.py
```

## What the Script Does

1. **Connects to Square API** using your access token
2. **Searches all catalog items** in your Square system
3. **Identifies items with images** and retrieves image URLs
4. **Downloads images** to a local `downloaded_images` folder
5. **Creates a summary file** (`download_summary.json`) with metadata

## Output

- **Images**: Saved in `downloaded_images/` folder
- **Summary**: `downloaded_images/download_summary.json` contains:
  - Item names and IDs
  - Image names and IDs
  - Original URLs
  - Local filenames
  - Image captions

## File Naming

Images are saved with descriptive names:
- Format: `{item_name}_{image_name}.{extension}`
- Special characters are sanitized for file system compatibility
- Duplicate names get numbered suffixes

## Configuration Options

You can customize the behavior by editing `config.py`:

```python
# Square API Configuration
ACCESS_TOKEN = "your_token_here"
ENVIRONMENT = "sandbox"  # or "production"

# Download settings
DOWNLOAD_DIR = "downloaded_images"  # Custom directory name
RATE_LIMIT_DELAY = 0.1  # Seconds between API requests
```

## Rate Limiting

The script includes built-in rate limiting to respect Square's API limits.

## Troubleshooting

### Common Issues

1. **"Invalid access token"**: 
   - Verify your token is correct and matches your environment
   - Make sure you're using the right token (sandbox vs production)

2. **"No items found"**: 
   - Check if your catalog has items with images
   - Try running `test_connection.py` to verify API access

3. **Download failures**: 
   - Check internet connection and image URLs
   - Some images might be temporarily unavailable

4. **"Import config could not be resolved"**:
   - This warning is normal if you haven't created `config.py` yet
   - The script will use default values and prompt you to configure

### Environment Notes

- **Sandbox**: Use for testing with fake data
- **Production**: Use for real store data (be careful!)

### Getting Help

1. Run `python test_connection.py` to test your setup
2. Check the console output for specific error messages
3. Verify your access token is valid and has the right permissions

## Security

- Never commit your access token to version control
- The `.gitignore` file protects your `config.py` file
- Consider using environment variables for production:

```python
import os
ACCESS_TOKEN = os.getenv('SQUARE_ACCESS_TOKEN')
```

## Files Created

- `downloaded_images/` - Directory containing all downloaded images
- `downloaded_images/download_summary.json` - Metadata about downloaded images
- `config.py` - Your configuration file (if created)
