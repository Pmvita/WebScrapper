# Web Scraper

A free, user-friendly web scraper application with a clean PyQt6 GUI that allows you to scrape websites with minimal configuration.

## Features

- **Auto-detection**: Automatically identifies and extracts common web elements
  - Headings (H1-H6)
  - Text content and paragraphs
  - Links and URLs
  - Images with alt text
  - Tables and structured data
  - Metadata (meta tags, Open Graph tags)

- **Clean GUI**: Modern, intuitive interface built with PyQt6
- **Progress Feedback**: Real-time status updates during scraping
- **Results Preview**: View scraped data in organized tabs
- **Export Options**: Save results as JSON or CSV files
- **Error Handling**: Graceful error messages for invalid URLs or network issues

## Requirements

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Navigate to the project directory:**
   ```bash
   cd WebScraper
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment:**
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```
   
   On Windows:
   ```bash
   venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   Or install individually:
   ```bash
   pip install PyQt6 requests beautifulsoup4 pandas lxml selenium
   ```

## Usage

1. **Activate the virtual environment (if using one):**
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```
   
   On Windows:
   ```bash
   venv\Scripts\activate
   ```

2. **Run the application:**
   ```bash
   python3 main.py
   ```

3. **Enter a website URL:**
   - Type or paste the website URL in the input field
   - You can include or omit the `https://` prefix (it will be added automatically)

4. **Click "Scrape":**
   - The application will fetch and analyze the website
   - Progress will be shown in the status bar
   - Results will appear in organized tabs once scraping is complete

5. **View Results:**
   - **Summary**: Overview of scraped content with counts
   - **Headings**: All headings found on the page
   - **Links**: All links with their text and URLs
   - **Images**: All images with alt text and URLs
   - **Text Content**: Extracted paragraphs and text
   - **Tables**: Structured table data

6. **Export Data:**
   - Click **"Export JSON"** to save all data as a single JSON file
   - Click **"Export CSV"** to save data as multiple CSV files (one per data type)

## Project Structure

```
WebScraper/
├── main.py              # Application entry point
├── scraper.py           # Core scraping logic
├── gui/
│   ├── __init__.py
│   └── main_window.py   # Main GUI window
├── utils/
│   ├── __init__.py
│   └── export.py        # Export functionality
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## How It Works

1. **URL Validation**: The scraper validates and normalizes the input URL
2. **HTTP Request**: Fetches the webpage using the `requests` library
3. **HTML Parsing**: Parses the HTML content using BeautifulSoup4
4. **Auto-detection**: Automatically identifies and extracts:
   - Headings by tag (h1-h6)
   - Text content from paragraphs and divs
   - Links from anchor tags
   - Images from img tags
   - Tables with their row/column structure
   - Metadata from meta tags
5. **Data Organization**: Structures the data for easy viewing and export

## Export Formats

### JSON Export
- Single file containing all scraped data
- Preserves the complete data structure
- Easy to parse programmatically

### CSV Export
- Multiple files created for different data types:
  - `*_headings.csv` - All headings
  - `*_links.csv` - All links
  - `*_images.csv` - All images
  - `*_text.csv` - Text content
  - `*_table_N.csv` - Individual tables
  - `*_summary.csv` - Summary statistics

## Limitations

- Works best with static HTML content
- JavaScript-rendered content may not be fully captured (requires Selenium for dynamic sites)
- Some websites may block automated scraping (respect robots.txt and terms of service)
- Large websites may take longer to scrape

## Deactivating Virtual Environment

When you're done using the application, you can deactivate the virtual environment:
```bash
deactivate
```

## Troubleshooting

**Application won't start:**
- Ensure the virtual environment is activated (if using one)
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

**Scraping fails:**
- Verify the URL is correct and accessible
- Check your internet connection
- Some websites may block automated requests

**Export fails:**
- Ensure you have write permissions in the selected directory
- Check available disk space

## License

This is a free, open-source tool. Use responsibly and respect website terms of service and robots.txt files.

## Notes

- Always respect website terms of service
- Be mindful of rate limiting - don't overload servers with requests
- Some websites may require authentication or have anti-scraping measures
- For JavaScript-heavy sites, consider using Selenium (included but optional)

