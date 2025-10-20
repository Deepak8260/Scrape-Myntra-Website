# Myntra Web Scraper

A simple web scraper for extracting product information from Myntra's website.

## What This Project Does

This project contains Python scripts that can scrape product information from Myntra, specifically focusing on lipstick products. The scraper collects the following details:

- Brand name
- Product name
- Current price
- Original price
- Discount percentage
- Rating
- Product link
- Image URL

All data is saved to a CSV file for easy analysis.

## Files in This Project

- `myntra_selenium_scraper.py` - The main scraper using Selenium for browser automation
- `myntra_products_selenium.csv` - The output file containing scraped product data

## How to Set Up

1. Make sure you have Python installed (Python 3.6 or higher recommended)

2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install required packages:
   ```
   pip install selenium pandas
   ```

5. Download ChromeDriver that matches your Chrome browser version from [here](https://sites.google.com/chromium.org/driver/) and place it in your PATH or in the project directory.

## How to Use

1. Activate your virtual environment if you created one

2. Run the scraper:
   ```
   python myntra_selenium_scraper.py
   ```

3. The script will:
   - Open a headless Chrome browser
   - Navigate to Myntra's lipstick page
   - Scrape product information
   - Save the data to `myntra_products_selenium.csv`

## Customizing the Scraper

You can modify the script to:
- Change the product category by updating the URL
- Adjust the number of pages to scrape
- Change the output file name
- Toggle headless mode on/off

## Troubleshooting

If you encounter issues:
- Make sure your ChromeDriver version matches your Chrome browser
- Check your internet connection
- Myntra might have updated their website structure, requiring selector updates
- The site may have anti-scraping measures that need to be addressed

## Legal Note

Web scraping may violate the terms of service of some websites. This tool is for educational purposes only. Always check Myntra's robots.txt and terms of service before scraping their website.