# M3U8 URL Scraper

A Python script that scrapes HTML from web pages and extracts M3U8 video file URLs.

## Features

- Scrapes HTML content from any URL
- Finds M3U8 URLs embedded in HTML, JavaScript, and JSON data
- Supports multiple M3U8 URL formats and patterns
- Can copy URLs to clipboard (optional)
- **NEW: Automatically opens M3U8 streams in VLC player**
- Interactive GUI mode for easy use
- Command-line interface for automation

## Prerequisites

- Python 3.6 or higher
- **VLC Media Player** (for automatic video playback)
  - Windows: Download from [videolan.org](https://www.videolan.org/vlc/)
  - macOS: Install via App Store or download from website
  - Linux: `sudo apt install vlc` (Ubuntu/Debian) or equivalent for your distro

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Interactive Command-Line Mode
For continuous URL processing in the terminal:
```bash
python m3u8_scraper.py --interactive
# or
python m3u8_scraper.py -i
```

This mode:
1. Runs in your terminal/command prompt
2. Asks for URLs one by one
3. Automatically copies M3U8 URLs to clipboard
4. Asks if you want to open each video in VLC
5. Continues until you type 'quit' or press Ctrl+C

### GUI Mode (Default)
Simply run the script without any arguments to open the GUI:
```bash
python m3u8_scraper.py
```

This will open a dialog box where you can:
1. Enter a URL to scrape
2. The script automatically finds M3U8 URLs and copies the first one to clipboard
3. **Asks if you want to open the stream in VLC player**
4. Shows a success message with the found URL
5. Asks for the next URL (or cancel to exit)

### Command Line Mode
```bash
# Basic usage - find and display M3U8 URLs
python m3u8_scraper.py "https://example.com/video-page"

# Copy first M3U8 URL to clipboard
python m3u8_scraper.py --copy "https://example.com/video-page"

# Open first M3U8 URL in VLC player
python m3u8_scraper.py --vlc "https://example.com/video-page"

# Copy to clipboard AND open in VLC
python m3u8_scraper.py --vlc-copy "https://example.com/video-page"

# Force GUI mode
python m3u8_scraper.py --gui

# Interactive command-line mode (keeps asking for URLs)
python m3u8_scraper.py --interactive

# Show help
python m3u8_scraper.py --help
```

### Example
```bash
python m3u8_scraper.py "https://www.reelshort.com/episodes/episode-24-found-a-homeless-billionaire-husband-for-christmas-6752885d3d9eb9334300b6ca-fdwxdn9cae"
```

This would find and display M3U8 URLs like:
```
https://v-mps.crazymaplestudios.com/vod-112094/10bb3f40c18e71ef80725114c1ca0102/9db01d117d804757a56fe6989890c8b8-462fb07cb64f2213f7f42ee8359fbd0a-sd.m3u8
```

## How It Works

The scraper:
1. Fetches HTML content from the provided URL
2. Uses multiple methods to find M3U8 URLs:
   - Regular expression search in raw HTML
   - Parsing JavaScript code in `<script>` tags
   - Checking `data-src` and `src` attributes
   - Searching JSON-like structures
3. Returns all found M3U8 URLs
4. Optionally copies the first URL to clipboard

## Dependencies

- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `pyperclip` - Clipboard operations (optional)
- `lxml` - XML/HTML parser backend