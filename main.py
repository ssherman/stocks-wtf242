import robin_stocks.robinhood as r
import os
import sys
import json
import argparse
from dotenv import load_dotenv

def read_stocks_from_file(file_path):
    """Read stock symbols from a text file, one per line"""
    try:
        with open(file_path, 'r') as f:
            stocks = [line.strip().upper() for line in f if line.strip()]
        return stocks
    except FileNotFoundError:
        print(f"Error: File {file_path} not found")
        return []
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return []

def get_fundamentals_data(stocks):
    """Get fundamentals data for a list of stocks"""
    print(f"Getting fundamentals for {len(stocks)} stocks...")
    fundamentals = r.stocks.get_fundamentals(stocks)
    return fundamentals

def get_ratings_data(stocks):
    """Get ratings data for a list of stocks"""
    print(f"Getting ratings for {len(stocks)} stocks...")
    all_ratings = []
    for stock in stocks:
        try:
            rating = r.stocks.get_ratings(stock)
            if rating:
                all_ratings.append({stock: rating})
        except Exception as e:
            print(f"Error getting ratings for {stock}: {e}")
    return all_ratings

def get_price_data(stocks):
    """Get latest price data for a list of stocks"""
    print(f"Getting latest prices for {len(stocks)} stocks...")
    prices = r.stocks.get_latest_price(stocks)
    price_data = []
    for i, stock in enumerate(stocks):
        if i < len(prices) and prices[i] is not None:
            price_data.append({stock: prices[i]})
        else:
            price_data.append({stock: "N/A"})
    return price_data

def main():
    parser = argparse.ArgumentParser(description='Stock data lookup using Robinhood API')
    parser.add_argument('action', choices=['fundamentals', 'ratings', 'price'], help='Action to perform')
    parser.add_argument('file_path', help='Path to file containing stock symbols (use @filename format)')
    
    args = parser.parse_args()
    
    # Handle @filename format
    file_path = args.file_path
    if file_path.startswith('@'):
        file_path = file_path[1:]
    
    load_dotenv()
    
    username = os.getenv('ROBINHOOD_USERNAME')
    password = os.getenv('ROBINHOOD_PASSWORD')
    
    if not username or not password:
        print("Error: Please set ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD in .env file")
        return
    
    # Read stocks from file
    stocks = read_stocks_from_file(file_path)
    if not stocks:
        print("No stocks found in file")
        return
    
    print(f"Found stocks: {stocks}")
    
    print("Logging into Robinhood...")
    login = r.login(username, password)
    
    if login:
        print("Login successful!")
        
        if args.action == 'fundamentals':
            data = get_fundamentals_data(stocks)
            if data:
                print("\nFundamentals Data:")
                print(json.dumps(data, indent=2))
            else:
                print("Failed to get fundamentals data")
        
        elif args.action == 'ratings':
            data = get_ratings_data(stocks)
            if data:
                print("\nRatings Data:")
                try:
                    print(json.dumps(data, indent=2, default=str))
                except Exception as e:
                    print(f"JSON serialization error: {e}")
                    print("Raw data:")
                    print(data)
            else:
                print("Failed to get ratings data")
        
        elif args.action == 'price':
            data = get_price_data(stocks)
            if data:
                print("\nPrice Data:")
                print(json.dumps(data, indent=2))
            else:
                print("Failed to get price data")
        
        r.logout()
        print("Logged out successfully")
    else:
        print("Login failed")

if __name__ == "__main__":
    main()