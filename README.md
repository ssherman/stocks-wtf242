# stocks-wtf242

A Python command-line tool for fetching stock data using multiple API providers including Robinhood and Alpha Vantage, with advanced analytics capabilities.

## Features

- **Multiple API Providers**: Support for Robinhood and Alpha Vantage APIs
- **Advanced Analytics**: High-level analytical functions that aggregate data from multiple sources
- **Fundamentals**: Get comprehensive fundamental data for stocks (market cap, PE ratio, company info, etc.)
- **Ratings**: Fetch analyst ratings and recommendations 
- **Price**: Get current stock prices
- **Company Overview**: Get detailed company information via Alpha Vantage
- **Cash Flow Statements**: Get annual and quarterly cash flow data via Alpha Vantage
- **Earnings Estimates**: Get analyst earnings estimates and revenue forecasts via Alpha Vantage
- **Treasury Yields**: Get US Treasury yield data for various maturities and time intervals via Alpha Vantage
- **Balance Sheets**: Get annual and quarterly balance sheet statements via Alpha Vantage
- **DCF Valuation**: Calculate fair value using Discounted Cash Flow methodology (Analytics provider)
- **Batch Processing**: Process multiple stocks from a text file
- **JSON Output**: Clean, structured JSON output for easy parsing

## Setup

### 1. Clone and Navigate
```bash
git clone git@github.com:ssherman/stocks-wtf242.git
cd stocks-wtf242
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```bash
# Robinhood API credentials
ROBINHOOD_USERNAME=your_robinhood_username
ROBINHOOD_PASSWORD=your_robinhood_password

# Alpha Vantage API key
AV_API_KEY=your_alpha_vantage_api_key
```

**⚠️ Security Note**: Never commit your `.env` file to version control. It's already included in `.gitignore`.

**Get Alpha Vantage API Key**: Visit [https://www.alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key) to get a free API key.

## Usage

### Basic Command Structure
```bash
# For stock-specific actions
python main.py <provider>/<action> <stock_file>

# For market-wide actions (no stock file needed)
python main.py <provider>/<action> [options]
```

### API Providers and Actions

#### Robinhood Provider (`rh`)
- `rh/fundamentals` - Get fundamental data (market cap, PE ratio, company description, etc.)
- `rh/ratings` - Get analyst ratings and recommendations
- `rh/price` - Get current stock prices
- `rh/pricebook` - Get pricebook data for stocks
- `rh/instruments` - Get instrument data for stocks

#### Alpha Vantage Provider (`av`)
- `av/overview` - Get comprehensive company overview (financial ratios, key metrics, analyst ratings)
- `av/cash_flow` - Get annual and quarterly cash flow statements
- `av/earnings_estimates` - Get analyst earnings estimates for EPS and revenue (quarterly and annual)
- `av/treasury_yield` - Get US Treasury yield data for different maturities and intervals (market-wide data)
- `av/balance_sheet` - Get annual and quarterly balance sheet statements

#### Analytics Provider (`analytics`)
- `analytics/dcf_valuation` - Calculate DCF fair value for a single stock using multiple data sources

### Stock File Format
Create a text file (e.g., `stocks.txt`) with one stock symbol per line:
```
RCAT
META
AAPL
TSLA
```

### Examples

#### Robinhood Examples

##### Get Stock Fundamentals
```bash
python main.py rh/fundamentals @stocks.txt
```

##### Get Analyst Ratings
```bash
python main.py rh/ratings @stocks.txt
```

##### Get Current Prices
```bash
python main.py rh/price @stocks.txt
```

##### Get Pricebook Data
```bash
python main.py rh/pricebook @stocks.txt
```

#### Alpha Vantage Examples

##### Get Company Overview
```bash
python main.py av/overview @stocks.txt
```

##### Get Cash Flow Statements
```bash
python main.py av/cash_flow @stocks.txt
```

##### Get Earnings Estimates
```bash
python main.py av/earnings_estimates @stocks.txt
```

##### Get Treasury Yield Data
```bash
# Default: 10-year maturity, monthly interval
python main.py av/treasury_yield

# Custom maturity and interval
python main.py av/treasury_yield --maturity 2year --interval weekly
python main.py av/treasury_yield --maturity 30year --interval daily
```

##### Get Balance Sheet Statements
```bash
python main.py av/balance_sheet @stocks.txt
```

#### Analytics Examples

##### Get DCF Fair Value Calculation
```bash
# DCF valuation requires exactly one stock symbol
echo "AAPL" > single_stock.txt
python main.py analytics/dcf_valuation @single_stock.txt

# Or create a file with just one stock
python main.py analytics/dcf_valuation @single_stock_file.txt
```

### Sample Output

#### Robinhood Fundamentals Example
```json
[
  {
    "open": "780.00",
    "high": "785.00",
    "low": "775.00",
    "market_cap": "1968499336597.11",
    "pe_ratio": "28.61",
    "description": "Meta Platforms, Inc. engages in...",
    "ceo": "Mark Elliot Zuckerberg",
    "symbol": "META"
  }
]
```

#### Robinhood Ratings Example
```json
[
  {
    "META": {
      "summary": {
        "num_buy_ratings": 60,
        "num_hold_ratings": 9,
        "num_sell_ratings": 1
      },
      "ratings": [...],
      "ratings_published_at": "2025-08-02T00:57:36Z"
    }
  }
]
```

#### Robinhood Price Example
```json
[
  {
    "RCAT": "9.12"
  },
  {
    "META": "780.78"
  }
]
```

#### Alpha Vantage Company Overview Example
```json
[
  {
    "META": {
      "Symbol": "META",
      "AssetType": "Common Stock",
      "Name": "Meta Platforms Inc.",
      "Description": "Meta Platforms, Inc. develops products that enable people to connect...",
      "MarketCapitalization": "1959670186000",
      "EBITDA": "94279999000",
      "PERatio": "28.33",
      "EPS": "27.54",
      "RevenuePerShareTTM": "70.81",
      "ProfitMargin": "0.4",
      "OperatingMarginTTM": "0.43",
      "52WeekHigh": "795.46",
      "52WeekLow": "479.43",
      "AnalystTargetPrice": "861.06",
      "AnalystRatingStrongBuy": "10",
      "AnalystRatingBuy": "51",
      "AnalystRatingHold": "6"
    }
  }
]
```

#### Alpha Vantage Cash Flow Example
```json
[
  {
    "AAPL": {
      "symbol": "AAPL",
      "annualReports": [
        {
          "fiscalDateEnding": "2024-09-30",
          "reportedCurrency": "USD",
          "operatingCashflow": "118254000000",
          "depreciationDepletionAndAmortization": "11445000000",
          "capitalExpenditures": "10447000000",
          "cashflowFromInvestment": "-10447000000",
          "cashflowFromFinancing": "-93353000000",
          "netIncome": "93736000000"
        }
      ],
      "quarterlyReports": [
        {
          "fiscalDateEnding": "2024-09-30",
          "reportedCurrency": "USD",
          "operatingCashflow": "26769000000",
          "depreciationDepletionAndAmortization": "3020000000",
          "capitalExpenditures": "2906000000"
        }
      ]
    }
  }
]
```

#### Alpha Vantage Earnings Estimates Example
```json
[
  {
    "META": {
      "symbol": "META",
      "estimates": [
        {
          "date": "2025-12-31",
          "horizon": "current fiscal year",
          "eps_estimate_average": "28.0236",
          "eps_estimate_high": "31.8810",
          "eps_estimate_low": "24.8600",
          "eps_estimate_analyst_count": "63.0000",
          "revenue_estimate_average": "195820565730.00",
          "revenue_estimate_high": "200550000000.00",
          "revenue_estimate_low": "187973000000.00",
          "revenue_estimate_analyst_count": "61.00"
        },
        {
          "date": "2025-09-30",
          "horizon": "current fiscal quarter",
          "eps_estimate_average": "6.6459",
          "eps_estimate_high": "7.8470",
          "eps_estimate_low": "5.8100",
          "eps_estimate_analyst_count": "46.0000"
        }
      ]
    }
  }
]
```

#### Alpha Vantage Treasury Yield Example
```json
{
  "name": "10-Year Treasury Constant Maturity Rate",
  "interval": "monthly",
  "unit": "percent",
  "data": [
    {
      "date": "2025-07-01",
      "value": "4.39"
    },
    {
      "date": "2025-06-01",
      "value": "4.38"
    },
    {
      "date": "2025-05-01",
      "value": "4.42"
    },
    {
      "date": "2025-04-01",
      "value": "4.28"
    }
  ]
}
```

#### Alpha Vantage Balance Sheet Example
```json
[
  {
    "AAPL": {
      "symbol": "AAPL",
      "annualReports": [
        {
          "fiscalDateEnding": "2024-09-30",
          "reportedCurrency": "USD",
          "totalAssets": "364980000000",
          "totalCurrentAssets": "152987000000",
          "cashAndCashEquivalentsAtCarryingValue": "29943000000",
          "inventory": "7286000000",
          "currentNetReceivables": "66243000000",
          "totalLiabilities": "200992000000",
          "totalCurrentLiabilities": "167687000000",
          "totalShareholderEquity": "163988000000",
          "retainedEarnings": "2989000000",
          "commonStockSharesOutstanding": "15244200000"
        }
      ],
      "quarterlyReports": [
        {
          "fiscalDateEnding": "2024-09-30",
          "reportedCurrency": "USD",
          "totalAssets": "364980000000",
          "totalCurrentAssets": "152987000000",
          "cashAndCashEquivalentsAtCarryingValue": "29943000000"
        }
      ]
    }
  }
]
```

#### Analytics DCF Valuation Example
```json
{
  "AAPL": {
    "status": "not_implemented",
    "message": "DCF calculation routing is ready, but API data fetching needs to be implemented",
    "required_data": [
      "company_overview (beta, shares_outstanding)",
      "cash_flow (operating_cashflow, capital_expenditures)",
      "earnings_estimates (optional - for growth projections)",
      "treasury_yield (optional - for risk_free_rate)",
      "balance_sheet (optional - for net_debt_calculation)"
    ],
    "todo": "Implement data fetching and pass to fair_value_dcf_from_av algorithm",
    "data_sources": "Multi-provider analytics (primarily Alpha Vantage)"
  }
}
```

**Note**: The DCF valuation feature is currently in development. The routing and algorithm are implemented in the Analytics provider, but the actual data fetching from multiple API endpoints needs to be completed. When fully implemented, it will return calculated fair value per share along with detailed assumptions and components. The Analytics provider can aggregate data from multiple API sources for more comprehensive analysis.

## Requirements

- Python 3.7+
- Valid Robinhood account credentials (for Robinhood provider)
- Alpha Vantage API key (for Alpha Vantage provider)
- Internet connection for API calls

## Dependencies

- `robin-stocks` - Robinhood API wrapper
- `python-dotenv` - Environment variable management
- `requests` - HTTP library for API calls
- `pyotp` - 2FA support (robin-stocks dependency)

## Troubleshooting

### Robinhood Login Issues
- Verify your credentials in the `.env` file
- Check if 2FA is enabled on your Robinhood account
- Ensure your account is in good standing

### Alpha Vantage API Issues
- Verify your API key in the `.env` file
- Check your API call limits (25 requests/day for free tier)
- Some stocks may not be available in Alpha Vantage
- Treasury yield data covers different maturities: 3month, 2year, 5year, 7year, 10year, 30year
- Treasury yield intervals: daily, weekly, monthly

### General API Errors
- Some stocks may not have all data types available
- Market hours may affect data availability
- Rate limiting may occur with large stock lists
- Check internet connection if requests fail

### Analytics Provider Specific
- DCF valuation requires exactly one stock symbol (not multiple stocks)
- Analytics provider automatically authenticates with available data sources (Alpha Vantage, Robinhood)
- Currently returns placeholder data while the full implementation is being developed
- When fully implemented, will require multiple API calls (may count against Alpha Vantage rate limits)
- DCF calculations are highly sensitive to growth assumptions and discount rates
- Analytics provider is designed to handle multi-source data aggregation for future analytical functions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please review both Robinhood's and Alpha Vantage's API terms of service before use.

## Disclaimer

This tool is for informational purposes only. Not financial advice. Always do your own research before making investment decisions.