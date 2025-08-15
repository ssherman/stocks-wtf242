import robin_stocks.robinhood as r
import os
import json
from typing import List, Dict, Any, Optional
from .base_provider import BaseProvider


class RobinhoodProvider(BaseProvider):
    """Robinhood API provider"""
    
    def __init__(self):
        self.username = os.getenv('ROBINHOOD_USERNAME')
        self.password = os.getenv('ROBINHOOD_PASSWORD')
        self.authenticated = False
    
    def authenticate(self) -> bool:
        """Authenticate with Robinhood API"""
        if not self.username or not self.password:
            print("Error: Please set ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD in .env file")
            return False
        
        print("Logging into Robinhood...")
        login = r.login(self.username, self.password)
        
        if login:
            print("Login successful!")
            self.authenticated = True
            return True
        else:
            print("Login failed")
            return False
    
    def logout(self) -> None:
        """Logout from Robinhood API"""
        if self.authenticated:
            r.logout()
            print("Logged out successfully")
            self.authenticated = False
    
    def get_supported_actions(self) -> List[str]:
        """Return list of supported actions for Robinhood"""
        return ['fundamentals', 'ratings', 'price', 'pricebook', 'instruments']
    
    def execute_action(self, action: str, stocks: List[str] = None, **kwargs) -> Optional[Any]:
        """Execute the specified action for the given stocks"""
        if not self.authenticated:
            print("Error: Not authenticated with Robinhood")
            return None
        
        if not stocks:
            print("Error: Robinhood actions require stock symbols")
            return None
        
        if action == 'fundamentals':
            return self._get_fundamentals_data(stocks)
        elif action == 'ratings':
            return self._get_ratings_data(stocks)
        elif action == 'price':
            return self._get_price_data(stocks)
        elif action == 'pricebook':
            return self._get_pricebook_data(stocks)
        elif action == 'instruments':
            return self._get_instruments_data(stocks)
        else:
            print(f"Error: Unsupported action '{action}' for Robinhood provider")
            return None
    
    def is_market_wide_action(self, action: str) -> bool:
        """Return True if the action doesn't require stock symbols"""
        return False  # Robinhood actions always require stocks
    
    @property
    def provider_name(self) -> str:
        """Return the name/identifier of this provider"""
        return "robinhood"
    
    def _get_fundamentals_data(self, stocks: List[str]) -> Any:
        """Get fundamentals data for a list of stocks"""
        print(f"Getting fundamentals for {len(stocks)} stocks...")
        fundamentals = r.stocks.get_fundamentals(stocks)
        return fundamentals
    
    def _get_ratings_data(self, stocks: List[str]) -> List[Dict]:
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
    
    def _get_price_data(self, stocks: List[str]) -> List[Dict]:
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
    
    def _get_pricebook_data(self, stocks: List[str]) -> List[Dict]:
        """Get pricebook data for a list of stocks (calls API individually for each)"""
        print(f"Getting pricebook data for {len(stocks)} stocks...")
        all_pricebooks = []
        for stock in stocks:
            try:
                print(f"Fetching pricebook for {stock}...")
                pricebook = r.stocks.get_pricebook_by_symbol(stock)
                if pricebook:
                    all_pricebooks.append({stock: pricebook})
                else:
                    all_pricebooks.append({stock: "No data available"})
            except Exception as e:
                print(f"Error getting pricebook for {stock}: {e}")
                all_pricebooks.append({stock: f"Error: {str(e)}"})
        return all_pricebooks
    
    def _get_instruments_data(self, stocks: List[str]) -> Any:
        """Get instruments data for a list of stocks"""
        print(f"Getting instruments for {len(stocks)} stocks...")
        instruments = r.stocks.get_instruments_by_symbols(stocks)
        return instruments