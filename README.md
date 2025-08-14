# stocks-wtf242

A Python command-line tool for fetching stock data using the Robinhood API via the `robin-stocks` library.

## Features

- **Fundamentals**: Get comprehensive fundamental data for stocks (market cap, PE ratio, company info, etc.)
- **Ratings**: Fetch analyst ratings and recommendations 
- **Price**: Get current stock prices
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
ROBINHOOD_USERNAME=your_robinhood_username
ROBINHOOD_PASSWORD=your_robinhood_password
```

**⚠️ Security Note**: Never commit your `.env` file to version control. It's already included in `.gitignore`.

## Usage

### Basic Command Structure
```bash
python main.py <action> <stock_file>
```

### Actions Available
- `fundamentals` - Get fundamental data (market cap, PE ratio, company description, etc.)
- `ratings` - Get analyst ratings and recommendations
- `price` - Get current stock prices

### Stock File Format
Create a text file (e.g., `stocks.txt`) with one stock symbol per line:
```
RCAT
META
AAPL
TSLA
```

### Examples

#### Get Stock Fundamentals
```bash
python main.py fundamentals @stocks.txt
```

#### Get Analyst Ratings
```bash
python main.py ratings @stocks.txt
```

#### Get Current Prices
```bash
python main.py price @stocks.txt
```

### Sample Output

#### Fundamentals Example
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

#### Ratings Example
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

#### Price Example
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

## Requirements

- Python 3.7+
- Valid Robinhood account credentials
- Internet connection for API calls

## Dependencies

- `robin-stocks` - Robinhood API wrapper
- `python-dotenv` - Environment variable management
- `requests` - HTTP library (robin-stocks dependency)
- `pyotp` - 2FA support (robin-stocks dependency)

## Troubleshooting

### Login Issues
- Verify your credentials in the `.env` file
- Check if 2FA is enabled on your Robinhood account
- Ensure your account is in good standing

### API Errors
- Some stocks may not have ratings data available
- Market hours may affect data availability
- Rate limiting may occur with large stock lists

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please review Robinhood's API terms of service before use.

## Disclaimer

This tool is for informational purposes only. Not financial advice. Always do your own research before making investment decisions.