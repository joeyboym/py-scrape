import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import mysql.connector
from mysql.connector import Error

def scrape_quotes_by_topic(topic, base_url="https://quotes.toscrape.com"):
    """
    Scrape quotes from quotes.toscrape.com filtered by topic/tag.
    
    Args:
        topic: The topic/tag to filter quotes (e.g., 'inspirational', 'life', 'love')
        base_url: Base URL of the website
    
    Returns:
        List of dictionaries containing quote, author, and tags
    """
    quotes = []
    url = f"{base_url}/tag/{topic}/"
    
    try:
        while url:
            # Send GET request to the URL
            response = requests.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all quote containers
            quote_containers = soup.find_all('div', class_='quote')
            
            for container in quote_containers:
                # Extract quote text
                quote_text = container.find('span', class_='text')
                quote = quote_text.get_text().strip('"') if quote_text else ""
                
                # Extract author
                author = container.find('small', class_='author')
                author_name = author.get_text() if author else "Unknown"
                
                # Extract tags
                tag_elements = container.find_all('a', class_='tag')
                tags = [tag.get_text() for tag in tag_elements]
                
                quotes.append({
                    'quote': quote,
                    'author': author_name,
                    'tags': tags
                })
            
            # Check for next page
            next_button = soup.find('li', class_='next')
            if next_button:
                next_link = next_button.find('a')
                if next_link:
                    url = urljoin(base_url, next_link['href'])
                else:
                    url = None
            else:
                url = None
                
    except requests.RequestException as e:
        print(f"Error fetching the website: {e}")
        return None
    except Exception as e:
        print(f"Error parsing content: {e}")
        return None
    
    return quotes

def scrape_all_quotes(base_url="https://quotes.toscrape.com"):
    """
    Scrape all quotes from the main page (no topic filter).
    
    Args:
        base_url: Base URL of the website
    
    Returns:
        List of dictionaries containing quote, author, and tags
    """
    quotes = []
    url = base_url + "/"
    
    try:
        while url:
            response = requests.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            quote_containers = soup.find_all('div', class_='quote')
            
            for container in quote_containers:
                quote_text = container.find('span', class_='text')
                quote = quote_text.get_text().strip('"') if quote_text else ""
                
                author = container.find('small', class_='author')
                author_name = author.get_text() if author else "Unknown"
                
                tag_elements = container.find_all('a', class_='tag')
                tags = [tag.get_text() for tag in tag_elements]
                
                quotes.append({
                    'quote': quote,
                    'author': author_name,
                    'tags': tags
                })
            
            next_button = soup.find('li', class_='next')
            if next_button:
                next_link = next_button.find('a')
                if next_link:
                    url = urljoin(base_url, next_link['href'])
                else:
                    url = None
            else:
                url = None
                
    except requests.RequestException as e:
        print(f"Error fetching the website: {e}")
        return None
    except Exception as e:
        print(f"Error parsing content: {e}")
        return None
    
    return quotes

def connect_to_database(host, user, password, database):
    """
    Establish connection to MySQL database.
    
    Args:
        host: Database host (e.g., 'localhost')
        user: Database username
        password: Database password
        database: Database name
    
    Returns:
        Connection object or None if failed
    """
    try:
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        if connection.is_connected():
            print(f"Successfully connected to MySQL database: {database}")
            return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def create_quotes_table(connection):
    """
    Create quotes table if it doesn't exist.
    
    Args:
        connection: MySQL database connection object
    """
    try:
        cursor = connection.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS quotes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            quote TEXT NOT NULL,
            author VARCHAR(255) NOT NULL,
            tags VARCHAR(500),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_quote (quote(255))
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        cursor.execute(create_table_query)
        connection.commit()
        print("Quotes table created/verified successfully")
        cursor.close()
    except Error as e:
        print(f"Error creating table: {e}")

def save_quotes_to_database(connection, quotes):
    """
    Save scraped quotes to MySQL database.
    
    Args:
        connection: MySQL database connection object
        quotes: List of quote dictionaries
    
    Returns:
        Number of quotes inserted
    """
    if not connection or not quotes:
        return 0
    
    try:
        cursor = connection.cursor()
        insert_query = """
        INSERT INTO quotes (quote, author, tags)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            author = VALUES(author),
            tags = VALUES(tags)
        """
        
        inserted_count = 0
        for quote_data in quotes:
            tags_str = ', '.join(quote_data['tags'])
            values = (quote_data['quote'], quote_data['author'], tags_str)
            
            try:
                cursor.execute(insert_query, values)
                inserted_count += 1
            except Error as e:
                print(f"Error inserting quote: {e}")
                continue
        
        connection.commit()
        cursor.close()
        print(f"Successfully saved {inserted_count} quotes to database")
        return inserted_count
    except Error as e:
        print(f"Error saving quotes to database: {e}")
        return 0

if __name__ == "__main__":
    import sys
    import os
    
    # Get topic from command line argument or use default
    topic = sys.argv[1] if len(sys.argv) > 1 else "love"
    
    # Database configuration (can be set via environment variables)
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'test')
    }
    
    print(f"Scraping quotes with topic: '{topic}' from https://quotes.toscrape.com/\n")
    quotes = scrape_quotes_by_topic(topic)
    
    if quotes:
        print(f"Found {len(quotes)} quotes:\n")
        
        # Display first 5 quotes
        for i, quote_data in enumerate(quotes[:5], 1):
            print(f"{i}. \"{quote_data['quote']}\"")
            print(f"   — {quote_data['author']}")
            print(f"   Tags: {', '.join(quote_data['tags'])}\n")
        
        if len(quotes) > 5:
            print(f"... and {len(quotes) - 5} more quotes\n")
        
        # Save to MySQL database
        print("\n" + "="*50)
        print("Saving to MySQL database...")
        print("="*50 + "\n")
        
        connection = connect_to_database(
            DB_CONFIG['host'],
            DB_CONFIG['user'],
            DB_CONFIG['password'],
            DB_CONFIG['database']
        )
        
        if connection:
            create_quotes_table(connection)
            saved_count = save_quotes_to_database(connection, quotes)
            
            if connection.is_connected():
                connection.close()
                print("Database connection closed")
        else:
            print("Could not connect to database. Please check your configuration.")
            print("\nSet environment variables or modify DB_CONFIG in the code:")
            print("  DB_HOST=localhost")
            print("  DB_USER=root")
            print("  DB_PASSWORD=your_password")
            print("  DB_NAME=quotes_db")
    else:
        print("No quotes found or an error occurred.")