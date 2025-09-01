"""
Effective Twitter/X Scraper for Public Transport Data in Bogotá
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import time
import json
import logging
from datetime import datetime
from urllib.parse import quote

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TwitterScraper:
    """Enhanced Twitter scraper with robust error handling"""
    
    def __init__(self, chromedriver_path=None, headless=True):
        self.chromedriver_path = chromedriver_path
        self.headless = headless
        self.driver = None
        
    def setup_driver(self):
        """Set up Chrome driver with optimized options"""
        options = Options()
        
        if self.headless:
            options.add_argument('--headless')
        
        # Anti-detection options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            if self.chromedriver_path:
                service = Service(self.chromedriver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                # Try using system PATH
                self.driver = webdriver.Chrome(options=options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome driver initialized successfully")
            return True
            
        except WebDriverException as e:
            logger.error(f"Failed to initialize driver: {e}")
            return False
    
    def search_tweets(self, query, max_tweets=50, timeout=30):
        """
        Search for tweets with enhanced data extraction
        
        Args:
            query (str): Search term
            max_tweets (int): Maximum number of tweets to collect
            timeout (int): Maximum time to wait for elements
            
        Returns:
            list: List of tweet dictionaries
        """
        if not self.driver:
            if not self.setup_driver():
                return []
        
        # Encode query for URL
        encoded_query = quote(query)
        search_url = f"https://twitter.com/search?q={encoded_query}&src=typed_query&f=live"
        
        try:
            logger.info(f"Searching for: {query}")
            self.driver.get(search_url)
            
            # Wait for initial tweets to load
            wait = WebDriverWait(self.driver, timeout)
            
            try:
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'article[data-testid="tweet"]')))
                logger.info("Tweets loaded successfully")
            except TimeoutException:
                logger.warning("Initial tweets didn't load - checking for login requirement")
                # Check if login is required
                if "login" in self.driver.current_url.lower():
                    logger.error("Login required - cannot proceed")
                    return []
            
            tweets_data = []
            last_height = 0
            scroll_attempts = 0
            max_scrolls = 10
            
            while len(tweets_data) < max_tweets and scroll_attempts < max_scrolls:
                # Get current tweets
                tweets = self.driver.find_elements(By.CSS_SELECTOR, 'article[data-testid="tweet"]')
                
                for tweet in tweets:
                    if len(tweets_data) >= max_tweets:
                        break
                    
                    try:
                        tweet_data = self._extract_tweet_data(tweet)
                        if tweet_data and not self._is_duplicate(tweet_data, tweets_data):
                            tweets_data.append(tweet_data)
                            
                    except Exception as e:
                        logger.debug(f"Error extracting tweet: {e}")
                        continue
                
                # Scroll to load more tweets
                if len(tweets_data) < max_tweets:
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                    
                    # Check if new content loaded
                    new_height = self.driver.execute_script("return document.body.scrollHeight")
                    if new_height == last_height:
                        scroll_attempts += 1
                    else:
                        scroll_attempts = 0
                    last_height = new_height
            
            logger.info(f"Collected {len(tweets_data)} tweets")
            return tweets_data
            
        except Exception as e:
            logger.error(f"Error during scraping: {e}")
            return []
    
    def _extract_tweet_data(self, tweet_element):
        """Extract comprehensive data from a tweet element"""
        try:
            # Extract tweet text
            text_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
            tweet_text = text_element.text.strip()
            
            if not tweet_text:
                return None
            
            # Extract username
            try:
                user_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="User-Name"] a')
                username = user_element.get_attribute('href').split('/')[-1]
            except:
                username = "unknown"
            
            # Extract timestamp
            try:
                time_element = tweet_element.find_element(By.CSS_SELECTOR, 'time')
                timestamp = time_element.get_attribute('datetime')
            except:
                timestamp = datetime.now().isoformat()
            
            # Extract engagement metrics (if available)
            try:
                reply_count = self._get_engagement_count(tweet_element, 'reply')
                retweet_count = self._get_engagement_count(tweet_element, 'retweet')
                like_count = self._get_engagement_count(tweet_element, 'like')
            except:
                reply_count = retweet_count = like_count = 0
            
            return {
                'text': tweet_text,
                'username': username,
                'timestamp': timestamp,
                'reply_count': reply_count,
                'retweet_count': retweet_count,
                'like_count': like_count,
                'collected_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.debug(f"Error extracting tweet data: {e}")
            return None
    
    def _get_engagement_count(self, tweet_element, metric_type):
        """Extract engagement counts (replies, retweets, likes)"""
        selectors = {
            'reply': '[data-testid="reply"]',
            'retweet': '[data-testid="retweet"]',
            'like': '[data-testid="like"]'
        }
        
        try:
            element = tweet_element.find_element(By.CSS_SELECTOR, selectors[metric_type])
            count_text = element.get_attribute('aria-label') or '0'
            # Extract number from aria-label
            import re
            numbers = re.findall(r'\d+', count_text)
            return int(numbers[0]) if numbers else 0
        except:
            return 0
    
    def _is_duplicate(self, new_tweet, existing_tweets):
        """Check if tweet is duplicate based on text"""
        return any(tweet['text'] == new_tweet['text'] for tweet in existing_tweets)
    
    def save_data(self, data, filename=None):
        """Save data to JSON file with timestamp"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"twitter_data_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Data saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            return None
    
    def close(self):
        """Clean up driver resources"""
        if self.driver:
            self.driver.quit()
            logger.info("Driver closed")

def main():
    """Main execution function"""
    scraper = TwitterScraper(headless=True)
    
    try:
        # Search queries for Bogotá public transport
        queries = [
            "transporte publico Bogota",
            "TransMilenio Bogota",
            "SITP Bogota",
            "movilidad Bogota"
        ]
        
        all_data = []
        
        for query in queries:
            logger.info(f"Searching for: {query}")
            tweets = scraper.search_tweets(query, max_tweets=25)
            
            if tweets:
                # Add query metadata
                for tweet in tweets:
                    tweet['search_query'] = query
                
                all_data.extend(tweets)
                logger.info(f"Found {len(tweets)} tweets for '{query}'")
            else:
                logger.warning(f"No tweets found for '{query}'")
            
            # Delay between searches to avoid rate limiting
            time.sleep(5)
        
        if all_data:
            filename = scraper.save_data(all_data)
            print(f"\nScraping completed successfully!")
            print(f"Total tweets collected: {len(all_data)}")
            print(f"Data saved to: {filename}")
            
            # Show sample data
            print("\nSample tweets:")
            for i, tweet in enumerate(all_data[:3]):
                print(f"\n{i+1}. @{tweet['username']}")
                print(f"   {tweet['text'][:100]}...")
                print(f"   Likes: {tweet['like_count']}, RTs: {tweet['retweet_count']}")
        else:
            print("No data collected. Check your internet connection and ChromeDriver setup.")
    
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        scraper.close()
