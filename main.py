import os
import sys
import json
import argparse
from dotenv import load_dotenv
from providers.robinhood_provider import RobinhoodProvider
from providers.alphavantage_provider import AlphaVantageProvider
from providers.analytics_provider import AnalyticsProvider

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

def get_provider(provider_name):
    """Get the appropriate provider instance"""
    if provider_name == 'rh' or provider_name == 'robinhood':
        return RobinhoodProvider()
    elif provider_name == 'av' or provider_name == 'alphavantage':
        return AlphaVantageProvider()
    elif provider_name == 'analytics' or provider_name == 'an':
        return AnalyticsProvider()
    else:
        return None

def main():
    parser = argparse.ArgumentParser(description='Stock data lookup using multiple API providers')
    parser.add_argument('provider_action', help='Provider and action in format: provider/action (e.g., rh/fundamentals, av/overview, analytics/dcf_valuation)')
    parser.add_argument('file_path', nargs='?', help='Path to file containing stock symbols (use @filename format) - optional for market-wide actions')
    
    # Treasury yield specific parameters
    parser.add_argument('--maturity', choices=['3month', '2year', '5year', '7year', '10year', '30year'], 
                        default='10year', help='Treasury yield maturity (default: 10year)')
    parser.add_argument('--interval', choices=['daily', 'weekly', 'monthly'], 
                        default='monthly', help='Treasury yield interval (default: monthly)')
    
    args = parser.parse_args()
    
    # Parse provider and action
    if '/' not in args.provider_action:
        print("Error: Please specify provider and action in format: provider/action")
        print("Examples: rh/fundamentals, av/overview, analytics/dcf_valuation")
        print("Available providers: rh (Robinhood), av (Alpha Vantage), analytics (Analytics)")
        return
    
    provider_name, action = args.provider_action.split('/', 1)
    
    load_dotenv()
    
    # Get the appropriate provider
    provider = get_provider(provider_name)
    if not provider:
        print(f"Error: Unknown provider '{provider_name}'")
        print("Available providers: rh (Robinhood), av (Alpha Vantage), analytics (Analytics)")
        return
    
    # Check if action is supported
    supported_actions = provider.get_supported_actions()
    if action not in supported_actions:
        print(f"Error: Action '{action}' not supported by {provider.provider_name} provider")
        print(f"Supported actions: {', '.join(supported_actions)}")
        return
    
    # Handle market-wide actions vs stock-specific actions
    stocks = None
    if provider.is_market_wide_action(action):
        # Market-wide action - file_path is optional
        if args.file_path:
            print(f"Warning: {action} is a market-wide action and doesn't use stock symbols. Ignoring file path.")
    else:
        # Stock-specific action - file_path is required
        if not args.file_path:
            print(f"Error: Action '{action}' requires a stock file. Please provide file path.")
            return
        
        # Handle @filename format
        file_path = args.file_path
        if file_path.startswith('@'):
            file_path = file_path[1:]
        
        # Read stocks from file
        stocks = read_stocks_from_file(file_path)
        if not stocks:
            print("No stocks found in file")
            return
        
        # Special handling for analytics actions that require exactly one stock
        if provider_name in ['analytics', 'an'] and action == 'dcf_valuation' and len(stocks) != 1:
            print(f"Error: DCF valuation requires exactly one stock symbol. Found {len(stocks)} stocks.")
            print("Please provide a file with exactly one stock symbol for DCF calculation.")
            return
        
        print(f"Found stocks: {stocks}")
    
    # Authenticate with the provider
    if not provider.authenticate():
        return
    
    try:
        # Execute the action with appropriate parameters
        if action == 'treasury_yield':
            data = provider.execute_action(action, stocks, maturity=args.maturity, interval=args.interval)
        else:
            data = provider.execute_action(action, stocks)
        
        if data:
            print(f"\n{action.title().replace('_', ' ')} Data:")
            try:
                print(json.dumps(data, indent=2, default=str))
            except Exception as e:
                print(f"JSON serialization error: {e}")
                print("Raw data:")
                print(data)
        else:
            print(f"Failed to get {action} data")
    
    finally:
        # Always logout
        provider.logout()

if __name__ == "__main__":
    main()