import requests
import os
import json
from typing import List, Dict, Any, Optional
from .base_provider import BaseProvider


class AlphaVantageProvider(BaseProvider):
    """Alpha Vantage API provider"""
    
    def __init__(self):
        self.api_key = os.getenv('AV_API_KEY')
        self.base_url = 'https://www.alphavantage.co/query'
        self.authenticated = False
    
    def authenticate(self) -> bool:
        """Authenticate with Alpha Vantage API (check if API key is available)"""
        if not self.api_key:
            print("Error: Please set AV_API_KEY in .env file")
            return False
        
        print("Alpha Vantage API key found")
        self.authenticated = True
        return True
    
    def logout(self) -> None:
        """Logout from Alpha Vantage API (no actual logout needed)"""
        self.authenticated = False
        print("Alpha Vantage session closed")
    
    def get_supported_actions(self) -> List[str]:
        """Return list of supported actions for Alpha Vantage"""
        return ['overview', 'cash_flow', 'earnings_estimates', 'treasury_yield', 'balance_sheet']
    
    def execute_action(self, action: str, stocks: List[str] = None, **kwargs) -> Optional[Any]:
        """Execute the specified action for the given stocks"""
        if not self.authenticated:
            print("Error: Not authenticated with Alpha Vantage")
            return None
        
        if action == 'overview':
            return self._get_company_overview(stocks)
        elif action == 'cash_flow':
            return self._get_cash_flow(stocks)
        elif action == 'earnings_estimates':
            return self._get_earnings_estimates(stocks)
        elif action == 'treasury_yield':
            return self._get_treasury_yield(**kwargs)
        elif action == 'balance_sheet':
            return self._get_balance_sheet(stocks)
        else:
            print(f"Error: Unsupported action '{action}' for Alpha Vantage provider")
            return None
    
    def is_market_wide_action(self, action: str) -> bool:
        """Return True if the action doesn't require stock symbols"""
        return action == 'treasury_yield'
    
    @property
    def provider_name(self) -> str:
        """Return the name/identifier of this provider"""
        return "alphavantage"
    
    def _make_api_request(self, params: Dict[str, str]) -> Optional[Dict]:
        """Make an API request to Alpha Vantage with error handling"""
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API error messages
            if 'Error Message' in data:
                return {"error": f"API Error: {data['Error Message']}"}
            elif 'Note' in data:
                return {"error": f"API Note: {data['Note']}"}
            elif 'Information' in data:
                return {"error": f"API Information: {data['Information']}"}
            else:
                return data
                
        except requests.RequestException as e:
            return {"error": f"Network Error: {str(e)}"}
        except json.JSONDecodeError as e:
            return {"error": f"JSON Error: {str(e)}"}
        except Exception as e:
            return {"error": f"Error: {str(e)}"}
    
    def _process_stock_based_request(self, stocks: List[str], function_name: str, action_name: str) -> List[Dict]:
        """Process API requests for a list of stocks with common error handling"""
        print(f"Getting {action_name} for {len(stocks)} stocks...")
        results = []
        
        for stock in stocks:
            print(f"Fetching {action_name} for {stock}...")
            params = {
                'function': function_name,
                'symbol': stock,
                'apikey': self.api_key
            }
            
            data = self._make_api_request(params)
            
            if data and 'error' in data:
                print(f"{data['error']} for {stock}")
                results.append({stock: data['error']})
            else:
                results.append({stock: data})
        
        return results
    
    def _get_company_overview(self, stocks: List[str]) -> List[Dict]:
        """Get company overview data for a list of stocks"""
        return self._process_stock_based_request(stocks, 'OVERVIEW', 'company overview')
    
    def _get_cash_flow(self, stocks: List[str]) -> List[Dict]:
        """Get cash flow data for a list of stocks"""
        return self._process_stock_based_request(stocks, 'CASH_FLOW', 'cash flow data')
    
    def _get_earnings_estimates(self, stocks: List[str]) -> List[Dict]:
        """Get earnings estimates data for a list of stocks"""
        return self._process_stock_based_request(stocks, 'EARNINGS_ESTIMATES', 'earnings estimates')
    
    def _get_treasury_yield(self, maturity: str = "10year", interval: str = "monthly") -> Optional[Dict]:
        """Get treasury yield data for specified maturity and interval"""
        print(f"Getting {maturity} treasury yield data with {interval} interval...")
        
        # Validate maturity parameter
        valid_maturities = ['3month', '2year', '5year', '7year', '10year', '30year']
        if maturity not in valid_maturities:
            print(f"Error: Invalid maturity '{maturity}'. Valid options: {', '.join(valid_maturities)}")
            return None
        
        # Validate interval parameter
        valid_intervals = ['daily', 'weekly', 'monthly']
        if interval not in valid_intervals:
            print(f"Error: Invalid interval '{interval}'. Valid options: {', '.join(valid_intervals)}")
            return None
        
        params = {
            'function': 'TREASURY_YIELD',
            'interval': interval,
            'maturity': maturity,
            'apikey': self.api_key
        }
        
        data = self._make_api_request(params)
        
        if data and 'error' in data:
            print(data['error'])
            return data
        else:
            return data
    
    def _get_balance_sheet(self, stocks: List[str]) -> List[Dict]:
        """Get balance sheet data for a list of stocks"""
        return self._process_stock_based_request(stocks, 'BALANCE_SHEET', 'balance sheet data')
    
