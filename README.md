# Binance Futures Trading Bot 🤖

A comprehensive Python trading bot for Binance Futures Testnet with support for multiple order types and advanced trading strategies.

## Features ✨

### Core Functionality
- ✅ **Market Orders** - Execute immediately at current market price
- ✅ **Limit Orders** - Execute at specific price or better
- ✅ **Stop-Limit Orders** - Trigger at stop price, execute at limit price
- ✅ **Order Management** - Check status, cancel orders
- ✅ **Account Management** - View balances and positions
- ✅ **Real-time Price Data** - Get current market prices

### Advanced Strategies (Bonus)
- 🎯 **TWAP (Time-Weighted Average Price)** - Split large orders over time
- 📊 **Grid Trading** - Automated buy/sell orders in a price range
- 🔄 **OCO (One-Cancels-the-Other)** - Paired limit and stop orders

### Additional Features
- 📝 **Comprehensive Logging** - All API requests, responses, and errors logged
- ✅ **Input Validation** - Robust parameter validation
- 🎨 **Colored CLI** - User-friendly command-line interface
- 🛡️ **Error Handling** - Graceful error management
- 🧪 **Testnet Support** - Practice without risking real funds

## Prerequisites 📋

- Python 3.8 or higher
- Binance Futures Testnet account
- API credentials from Binance Testnet

## Setup Instructions 🚀

### 1. Register for Binance Futures Testnet

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Click on "Register" or sign in with your GitHub account
3. Once logged in, you'll receive testnet USDT automatically

### 2. Generate API Credentials

1. Go to API Key section in your testnet account
2. Click "Create API Key"
3. Save your **API Key** and **Secret Key** securely
4. **Important**: These are for testnet only and cannot access real funds

### 3. Install the Bot

```powershell
# Clone or download this repository
cd "C:\Users\prati\Crypto trading bot"

# Install required dependencies
pip install -r requirements.txt
```

### 4. Configure API Credentials

1. Copy the example environment file:
```powershell
Copy-Item .env.example .env
```

2. Edit `.env` file and add your API credentials:
```
BINANCE_API_KEY=your_actual_api_key_here
BINANCE_API_SECRET=your_actual_api_secret_here
```

**⚠️ Security Note**: Never commit your `.env` file to version control!

## Usage 💻

### Running the CLI

Start the interactive command-line interface:

```powershell
python cli.py
```

### Available Commands

```
1. Place Market Order       - Execute immediately at market price
2. Place Limit Order        - Set your desired execution price
3. Place Stop-Limit Order   - Advanced order with trigger price
4. Check Order Status       - View order details
5. Cancel Order            - Cancel pending orders
6. View Account Balance    - Check your testnet balance
7. View Positions          - See open positions
8. Get Current Price       - Check real-time market price
9. Help                    - Display help information
0. Exit                    - Close the application
```

### Using Advanced Strategies

For advanced features like TWAP and Grid Trading, you can import the `AdvancedBot`:

```python
from advanced_strategies import AdvancedBot
from dotenv import load_dotenv
import os

# Load credentials
load_dotenv()
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Initialize bot
bot = AdvancedBot(api_key, api_secret, testnet=True)

# Example: TWAP Order
# Buy 1 BTC over 30 minutes in 10 chunks
bot.execute_twap_order('BTCUSDT', 'BUY', 1.0, duration_minutes=30, num_orders=10)

# Example: Grid Trading
# Setup grid between $40,000 and $45,000 with 10 levels
bot.setup_grid_trading('BTCUSDT', 40000, 45000, num_grids=10, quantity_per_grid=0.01)
```

## Example Workflows 📚

### Example 1: Place a Market Order

```
1. Select option: 1 (Place Market Order)
2. Enter symbol: BTCUSDT
3. Enter side: BUY
4. Enter quantity: 0.001
5. Review order summary
6. Confirm: yes
```

### Example 2: Place a Limit Order

```
1. Select option: 2 (Place Limit Order)
2. Enter symbol: ETHUSDT
3. Enter side: SELL
4. Enter quantity: 0.1
5. Enter limit price: 2500
6. Review order summary
7. Confirm: yes
```

### Example 3: Set Stop-Loss with Stop-Limit Order

```
1. Select option: 3 (Place Stop-Limit Order)
2. Enter symbol: BTCUSDT
3. Enter side: SELL
4. Enter quantity: 0.001
5. Enter stop price: 42000 (trigger price)
6. Enter limit price: 41900 (execution price)
7. Confirm: yes
```

## Project Structure 📁

```
Crypto trading bot/
├── trading_bot.py           # Core trading bot class
├── advanced_strategies.py   # Advanced order types and strategies
├── cli.py                   # Command-line interface
├── requirements.txt         # Python dependencies
├── .env.example            # Example environment variables
├── .env                    # Your API credentials (create this)
├── .gitignore             # Git ignore file
├── README.md              # This file
└── logs/                  # Log files (auto-created)
    └── bot_YYYYMMDD_HHMMSS.log
```

## Logging 📊

All activities are logged to both console and log files in the `logs/` directory:

- API requests and responses
- Order placements and executions
- Errors and exceptions
- Account queries

Log files are named with timestamps: `bot_20231119_143022.log`

## API Reference 🔌

The bot uses the Binance Futures Testnet API:
- **Base URL**: `https://testnet.binancefuture.com`
- **Library**: `python-binance`
- **Documentation**: [Binance API Docs](https://binance-docs.github.io/apidocs/futures/en/)

## Common Trading Pairs 💱

- **BTCUSDT** - Bitcoin/USDT
- **ETHUSDT** - Ethereum/USDT
- **BNBUSDT** - Binance Coin/USDT
- **ADAUSDT** - Cardano/USDT
- **DOGEUSDT** - Dogecoin/USDT
- **SOLUSDT** - Solana/USDT

## Error Handling 🛡️

The bot includes comprehensive error handling:

- **BinanceAPIException** - API-level errors (invalid parameters, rate limits)
- **BinanceOrderException** - Order-specific errors (insufficient balance, etc.)
- **ValueError** - Input validation errors
- **Connection Errors** - Network and connectivity issues

All errors are logged with details for debugging.

## Safety Features 🔒

1. **Testnet Only** - Configured for testnet by default
2. **Input Validation** - All parameters validated before API calls
3. **Confirmation Prompts** - Asks for confirmation before placing orders
4. **Price Warnings** - Alerts for limit orders far from market price
5. **Comprehensive Logging** - Full audit trail of all operations

## Tips for Success 💡

1. **Start Small** - Practice with small quantities first
2. **Check Prices** - Always verify current price before trading
3. **Monitor Positions** - Regularly check your open positions
4. **Use Limit Orders** - Better control over execution price
5. **Set Stop-Losses** - Protect your positions with stop-limit orders
6. **Review Logs** - Check logs if something unexpected happens

## Troubleshooting 🔧

### "API credentials not found"
- Ensure `.env` file exists with valid credentials
- Check that you copied `.env.example` to `.env`
- Verify API key and secret are correct

### "Connection failed"
- Check your internet connection
- Verify testnet URL is accessible
- Ensure API keys are for testnet, not mainnet

### "Insufficient balance"
- Log in to testnet and check your balance
- Request testnet funds if needed
- Reduce order quantity

### "Order validation failed"
- Check symbol format (e.g., BTCUSDT not BTC/USDT)
- Verify quantity meets minimum requirements
- Ensure price is reasonable for the market

## Advanced Usage 🎓

### Custom Scripts

Create your own trading scripts:

```python
from trading_bot import BasicBot
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize
bot = BasicBot(
    os.getenv('BINANCE_API_KEY'),
    os.getenv('BINANCE_API_SECRET'),
    testnet=True
)

# Your custom logic here
current_price = bot.get_current_price('BTCUSDT')
if current_price < 42000:
    bot.place_limit_order('BTCUSDT', 'BUY', 0.001, 41900)
```

### Monitoring Positions

```python
# Get all positions
positions = bot.get_position_info()

# Filter active positions
active = [p for p in positions if float(p['positionAmt']) != 0]

for pos in active:
    print(f"{pos['symbol']}: {pos['positionAmt']}")
```

## Important Notes ⚠️

- **This is for TESTNET only** - No real funds at risk
- **Not financial advice** - Educational purposes only
- **Test thoroughly** - Understand each feature before using
- **Monitor actively** - Don't leave unattended strategies running
- **Rate limits apply** - Don't spam API calls

## Support 🆘

If you encounter issues:

1. Check the logs in `logs/` directory
2. Verify your API credentials
3. Ensure you're using testnet credentials
4. Review the error message carefully
5. Check Binance API status

## License 📄

This project is for educational purposes. Use at your own risk.

## Disclaimer ⚖️

This software is provided "as is" without warranty of any kind. Trading cryptocurrencies carries risk. This bot is for educational and testing purposes on Binance Testnet only. Never use testnet API keys on mainnet or vice versa.

---

**Happy Testing! 🚀**

Remember: This is a learning tool. Always practice on testnet before considering any real trading!
