import pandas as pd
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

# --- Configuration ---
START_URL = 'https://www.myntra.com/personal-care?f=Categories%3ALipstick'
MAX_PAGES = 5  # Adjust this to scrape more or fewer pages

# Common user agents to mimic real browsers
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0'
]

def setup_driver():
    """Set up and return a configured Chrome WebDriver with enhanced anti-detection measures."""
    chrome_options = Options()
    
    # Decide whether to use headless mode (80% chance)
    use_headless = random.random() < 0.8
    
    if use_headless:
        print("Using headless mode")
        chrome_options.add_argument("--headless=new")  # New headless mode in Chrome
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
    else:
        print("Using visible browser mode")
    
    # Set a random user agent
    user_agent = random.choice(USER_AGENTS)
    chrome_options.add_argument(f"--user-agent={user_agent}")
    print(f"Using user agent: {user_agent}")
    
    # Additional options to avoid detection
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-browser-side-navigation")
    chrome_options.add_argument("--disable-features=IsolateOrigins,site-per-process")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    
    # Add language randomization
    languages = ["en-US,en;q=0.9", "en-GB,en;q=0.9", "en;q=0.9"]
    chrome_options.add_argument(f"--lang={random.choice(languages)}")
    
    # Standard options
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Initialize the Chrome WebDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Set page load timeout
    driver.set_page_load_timeout(30)
    
    # Mask WebDriver to avoid detection with enhanced scripts
    driver.execute_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        
        // Overwrite the 'plugins' property to use a custom getter
        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        
        // Overwrite the 'languages' property to use a custom getter
        Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en', 'es']});
    """)
    
    # Set a custom viewport size with slight randomization
    width = 1900 + random.randint(0, 40)
    height = 1000 + random.randint(0, 80)
    driver.set_window_size(width, height)
    
    return driver

def wait_for_products(driver, timeout=30):
    """Wait for product elements to load on the page with improved waiting strategy."""
    try:
        # First wait for the page to be fully loaded
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Scroll down slowly to trigger lazy loading
        scroll_down_gradually(driver)
        
        # Now wait for products to appear with multiple selectors
        product_selectors = [
            "li.product-base",
            "div.product-base", 
            "li.product-list-item", 
            "div.product-productMetaInfo",
            "ul.results-base li",
            ".product-grid .product",
            ".product-grid-container .product-container"
        ]
        
        for selector in product_selectors:
            try:
                elements = WebDriverWait(driver, timeout/2).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector))
                )
                if elements and len(elements) > 0:
                    print(f"Found {len(elements)} products with selector: {selector}")
                    # Additional wait to ensure all products are fully loaded
                    time.sleep(2)
                    return True
            except TimeoutException:
                continue
        
        print("Timed out waiting for products to load with all selectors")
        
        # Check if we're facing a CAPTCHA or login wall
        captcha_indicators = ["captcha", "robot", "verification", "login", "sign in", "access denied"]
        page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
        
        for indicator in captcha_indicators:
            if indicator in page_text:
                print(f"Possible {indicator} challenge detected. Site may be blocking scraping.")
                try:
                    driver.save_screenshot("myntra_blocked.png")
                    print("Screenshot saved as myntra_blocked.png")
                except Exception:
                    pass
                break
        
        return False
    except Exception as e:
        print(f"Error while waiting for products: {e}")
        return False

def scroll_down_gradually(driver):
    """Scroll down the page gradually to mimic human behavior and trigger lazy loading."""
    # Get scroll height
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    # Define number of steps (more steps = more human-like)
    steps = 10
    
    for step in range(steps):
        # Calculate scroll amount for this step
        scroll_amount = (step + 1) * (last_height / steps)
        
        # Scroll to that position
        driver.execute_script(f"window.scrollTo(0, {scroll_amount});")
        
        # Add random delay between scrolls (250-750ms)
        time.sleep(0.25 + random.random() * 0.5)
    
    # Scroll back to top
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)

def extract_product_data(product_element, driver):
    """Extract data from a single product element with improved error handling."""
    try:
        # Scroll element into view to ensure it's loaded
        driver.execute_script("arguments[0].scrollIntoView(true);", product_element)
        time.sleep(0.5 + random.random() * 0.5)  # Random delay to appear more human-like
        
        # Try multiple selectors for brand and name
        brand_selectors = ["h3.product-brand", ".product-brand", ".brand-name"]
        name_selectors = ["h4.product-product", ".product-product", ".product-name", ".name"]
        
        # Extract brand
        brand = None
        for selector in brand_selectors:
            try:
                brand = product_element.find_element(By.CSS_SELECTOR, selector).text
                if brand:
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        if not brand:
            brand = "Brand not available"
        
        # Extract name
        name = None
        for selector in name_selectors:
            try:
                name = product_element.find_element(By.CSS_SELECTOR, selector).text
                if name:
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        if not name:
            name = "Product name not available"
        
        # Extract price information with multiple selectors
        price_selectors = ["div.product-price", ".product-price", ".price"]
        current_price = "Price not available"
        original_price = "N/A"
        discount = "0% OFF"
        
        for price_selector in price_selectors:
            try:
                price_element = product_element.find_element(By.CSS_SELECTOR, price_selector)
                
                # Try different selectors for current price
                for current_price_selector in ["span.product-discountedPrice", ".product-discountedPrice", ".actual-price", ".price"]:
                    try:
                        price_text = price_element.find_element(By.CSS_SELECTOR, current_price_selector).text
                        current_price = price_text.replace('Rs. ', '').replace('₹', '').strip()
                        break
                    except (NoSuchElementException, StaleElementReferenceException):
                        continue
                
                # Try to get original price (if available)
                try:
                    original_price_text = price_element.find_element(By.CSS_SELECTOR, "span.product-strike, .product-strike, .strike-price").text
                    original_price = original_price_text.replace('Rs. ', '').replace('₹', '').strip()
                    
                    discount_text = price_element.find_element(By.CSS_SELECTOR, "span.product-discountPercentage, .product-discountPercentage, .discount").text
                    discount = discount_text.strip()
                except (NoSuchElementException, StaleElementReferenceException):
                    original_price = current_price
                    discount = "0% OFF"
                
                break  # Break out of price_selectors loop if we found the price
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        # Get product link with retry
        product_link = "Link not available"
        link_selectors = ["a.product-base", "a", ".product-link"]
        for selector in link_selectors:
            try:
                link_element = product_element.find_element(By.CSS_SELECTOR, selector)
                product_link = link_element.get_attribute("href")
                if product_link:
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        # Get image URL with retry
        image_url = "Image not available"
        img_selectors = ["img.product-image", "img", ".product-thumb img"]
        for selector in img_selectors:
            try:
                image_element = product_element.find_element(By.CSS_SELECTOR, selector)
                image_url = image_element.get_attribute("src")
                if not image_url:
                    image_url = image_element.get_attribute("data-src")
                if image_url:
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        # Get ratings if available with retry
        rating = "No ratings"
        rating_selectors = ["div.product-ratingsContainer", ".product-ratingsContainer", ".ratings"]
        for selector in rating_selectors:
            try:
                rating_element = product_element.find_element(By.CSS_SELECTOR, selector)
                rating = rating_element.text
                if rating:
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        return {
            "brand": brand,
            "name": name,
            "current_price": current_price,
            "original_price": original_price,
            "discount": discount,
            "rating": rating,
            "product_link": product_link,
            "image_url": image_url
        }
    except Exception as e:
        print(f"Error extracting product data: {e}")
        return None

def go_to_next_page(driver):
    """Navigate to the next page of products with improved waiting and retry logic."""
    try:
        # Try multiple selectors for pagination
        pagination_selectors = [
            "li.pagination-next a", 
            ".pagination-next a", 
            "a.pagination-next",
            ".pagination a[rel='next']",
            ".pagination-next",
            "ul.pagination li:last-child a"
        ]
        
        for selector in pagination_selectors:
            try:
                next_buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                if next_buttons:
                    next_button = next_buttons[0]
                    
                    # Check if the button is disabled
                    if "disable" not in next_button.get_attribute("class"):
                        # Scroll to the button to make it visible
                        driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                        time.sleep(1)
                        
                        # Click with JavaScript to avoid potential overlay issues
                        driver.execute_script("arguments[0].click();", next_button)
                        
                        # Wait for page to load
                        time.sleep(3 + random.random() * 2)  # Random delay between 3-5 seconds
                        return True
                    else:
                        print("Next page button is disabled")
                        return False
            except (NoSuchElementException, StaleElementReferenceException):
                continue
        
        # If we get here, we couldn't find a working next button
        print("No working next page button found")
        
        # Try URL-based pagination as a fallback
        try:
            current_url = driver.current_url
            if "p=" in current_url:
                # Extract current page number
                current_page = int(current_url.split("p=")[1].split("&")[0])
                next_page = current_page + 1
                next_url = current_url.replace(f"p={current_page}", f"p={next_page}")
                driver.get(next_url)
                time.sleep(3)
                return True
        except Exception as e:
            print(f"URL-based pagination failed: {e}")
        
        return False
    except Exception as e:
        print(f"Error navigating to next page: {e}")
        return False

def scrape_myntra_data():
    """Main function to scrape Myntra product data with improved error handling and retry logic."""
    print("Starting Selenium Scraper...")
    
    driver = setup_driver()
    all_products = []
    current_page = 1
    max_retries = 3
    
    try:
        # Navigate to the starting URL
        driver.get(START_URL)
        print(f"Navigated to: {START_URL}")
        
        # Accept cookies if present
        try:
            cookie_buttons = driver.find_elements(By.CSS_SELECTOR, "button.cookie-accept, .cookie-btn, .accept-cookies")
            if cookie_buttons:
                driver.execute_script("arguments[0].click();", cookie_buttons[0])
                print("Accepted cookies")
        except Exception:
            pass  # Ignore if no cookie dialog
        
        # Loop through pages
        while current_page <= MAX_PAGES:
            print(f"Scraping page {current_page}...")
            
            # Wait for products to load with retries
            products_loaded = False
            retries = 0
            
            while not products_loaded and retries < max_retries:
                products_loaded = wait_for_products(driver)
                if not products_loaded:
                    print(f"Retry {retries + 1}/{max_retries} for page {current_page}")
                    retries += 1
                    
                    # Refresh the page on retry
                    if retries < max_retries:
                        driver.refresh()
                        time.sleep(3)
            
            if not products_loaded:
                print(f"Failed to load products on page {current_page} after {max_retries} retries")
                break
            
            # Try multiple selectors for product elements
            product_selectors = [
                "li.product-base", 
                "div.product-base", 
                "li.product-list-item", 
                "div.product-productMetaInfo",
                "ul.results-base li"
            ]
            
            product_elements = []
            for selector in product_selectors:
                product_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if product_elements and len(product_elements) > 0:
                    print(f"Found {len(product_elements)} products on page {current_page} using selector: {selector}")
                    break
            
            if not product_elements:
                print(f"No products found on page {current_page}")
                break
            
            # Process each product with random delays to appear more human-like
            for product in product_elements:
                product_data = extract_product_data(product, driver)
                if product_data:
                    all_products.append(product_data)
                
                # Add small random delay between processing products
                time.sleep(0.1 + random.random() * 0.3)
            
            # Go to next page if available and if we haven't reached MAX_PAGES
            if current_page < MAX_PAGES:
                if not go_to_next_page(driver):
                    print(f"Reached last page at page {current_page}")
                    break
                current_page += 1
            else:
                break
                
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Close the browser
        driver.quit()
        
    print(f"Scraping completed. Total products scraped: {len(all_products)}")
    return pd.DataFrame(all_products)

if __name__ == "__main__":
    # Run the scraper
    df = scrape_myntra_data()
    
    # Save to CSV
    csv_filename = 'myntra_products_selenium.csv'
    df.to_csv(csv_filename, index=False)
    print(f"Data saved to {csv_filename}")