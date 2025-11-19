"""
Example usage scripts for the Trading Bot.
Demonstrates various order types and strategies.
"""

from trading_bot import BasicBot
from advanced_strategies import AdvancedBot
from dotenv import load_dotenv
import os


def example_basic_orders():
    """Example: Basic market and limit orders."""
    print("\n=== Example: Basic Orders ===\n")
    
    # Load credentials
    load_dotenv()
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    # Initialize bot
    bot = BasicBot(api_key, api_secret, testnet=True)
    
    # Example 1: Check current price
    print("1. Checking current BTC price...")
    btc_price = bot.get_current_price('BTCUSDT')
    print(f"   Current BTC price: ${btc_price:,.2f}\n")
    
    # Example 2: Place a market order
    print("2. Placing a small market buy order...")
    # Uncomment to execute:
    # order = bot.place_market_order('BTCUSDT', 'BUY', 0.001)
    # print(f"   Order ID: {order['orderId']}\n")
    print("   (Commented out - uncomment to execute)\n")
    
    # Example 3: Place a limit order
    print("3. Placing a limit buy order below market...")
    limit_price = btc_price * 0.99  # 1% below current price
    # Uncomment to execute:
    # order = bot.place_limit_order('BTCUSDT', 'BUY', 0.001, limit_price)
    # print(f"   Order ID: {order['orderId']}")
    # print(f"   Limit Price: ${limit_price:,.2f}\n")
    print(f"   Would place at: ${limit_price:,.2f}")
    print("   (Commented out - uncomment to execute)\n")
    
    # Example 4: Check account balance
    print("4. Checking account balance...")
    account = bot.get_account_info()
    total_balance = float(account.get('totalWalletBalance', 0))
    print(f"   Total Balance: ${total_balance:,.2f} USDT\n")


def example_stop_limit_order():
    """Example: Stop-limit order for risk management."""
    print("\n=== Example: Stop-Limit Order ===\n")
    
    load_dotenv()
    bot = BasicBot(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_API_SECRET'),
        testnet=True
    )
    
    # Get current price
    current_price = bot.get_current_price('ETHUSDT')
    print(f"Current ETH price: ${current_price:,.2f}\n")
    
    # Set stop-loss 5% below current price
    stop_price = current_price * 0.95
    limit_price = current_price * 0.94
    
    print(f"Setting up stop-loss:")
    print(f"  Stop Price: ${stop_price:,.2f} (trigger)")
    print(f"  Limit Price: ${limit_price:,.2f} (execution)")
    print(f"  This will trigger a sell if price drops to ${stop_price:,.2f}\n")
    
    # Uncomment to execute:
    # order = bot.place_stop_limit_order(
    #     'ETHUSDT', 'SELL', 0.01, limit_price, stop_price
    # )
    # print(f"Stop-limit order placed: {order['orderId']}")
    print("(Commented out - uncomment to execute)\n")


def example_twap_strategy():
    """Example: TWAP (Time-Weighted Average Price) order."""
    print("\n=== Example: TWAP Strategy ===\n")
    
    load_dotenv()
    bot = AdvancedBot(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_API_SECRET'),
        testnet=True
    )
    
    print("TWAP Strategy:")
    print("  Buy 0.01 BTC over 10 minutes")
    print("  Split into 5 orders (0.002 BTC each)")
    print("  One order every 2 minutes")
    print("  This minimizes market impact\n")
    
    # Uncomment to execute:
    # orders = bot.execute_twap_order(
    #     symbol='BTCUSDT',
    #     side='BUY',
    #     total_quantity=0.01,
    #     duration_minutes=10,
    #     num_orders=5
    # )
    # print(f"\nExecuted {len(orders)} orders")
    print("(Commented out - uncomment to execute)\n")


def example_grid_trading():
    """Example: Grid trading strategy."""
    print("\n=== Example: Grid Trading ===\n")
    
    load_dotenv()
    bot = AdvancedBot(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_API_SECRET'),
        testnet=True
    )
    
    # Get current price
    current_price = bot.get_current_price('BTCUSDT')
    print(f"Current BTC price: ${current_price:,.2f}\n")
    
    # Setup grid 2% above and below current price
    lower_price = current_price * 0.98
    upper_price = current_price * 1.02
    
    print("Grid Trading Setup:")
    print(f"  Range: ${lower_price:,.2f} - ${upper_price:,.2f}")
    print(f"  Grid Levels: 5")
    print(f"  Quantity per Grid: 0.001 BTC")
    print(f"  This places buy orders below and sell orders above current price\n")
    
    # Uncomment to execute:
    # result = bot.setup_grid_trading(
    #     symbol='BTCUSDT',
    #     lower_price=lower_price,
    #     upper_price=upper_price,
    #     num_grids=5,
    #     quantity_per_grid=0.001
    # )
    # print(f"Grid setup complete: {result['total_orders']} orders placed")
    print("(Commented out - uncomment to execute)\n")


def example_position_management():
    """Example: Managing positions."""
    print("\n=== Example: Position Management ===\n")
    
    load_dotenv()
    bot = BasicBot(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_API_SECRET'),
        testnet=True
    )
    
    # Check current positions
    print("1. Checking current positions...")
    positions = bot.get_position_info()
    
    active_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
    
    if active_positions:
        print(f"   Found {len(active_positions)} active position(s):\n")
        for pos in active_positions:
            symbol = pos.get('symbol')
            amount = float(pos.get('positionAmt', 0))
            entry_price = float(pos.get('entryPrice', 0))
            unrealized_pnl = float(pos.get('unRealizedProfit', 0))
            
            side = "LONG" if amount > 0 else "SHORT"
            
            print(f"   {symbol}:")
            print(f"     Side: {side}")
            print(f"     Amount: {abs(amount)}")
            print(f"     Entry Price: ${entry_price:,.2f}")
            print(f"     Unrealized PnL: ${unrealized_pnl:,.2f}\n")
    else:
        print("   No active positions\n")
    
    # Example: Close a position (if any exists)
    if active_positions:
        pos = active_positions[0]
        symbol = pos.get('symbol')
        amount = abs(float(pos.get('positionAmt', 0)))
        side = 'SELL' if float(pos.get('positionAmt', 0)) > 0 else 'BUY'
        
        print(f"2. To close {symbol} position:")
        print(f"   Would execute: {side} {amount} {symbol} at market")
        print("   (Commented out - uncomment to execute)\n")
        
        # Uncomment to execute:
        # order = bot.place_market_order(symbol, side, amount)
        # print(f"   Position closed: {order['orderId']}")


def example_order_tracking():
    """Example: Tracking and managing orders."""
    print("\n=== Example: Order Tracking ===\n")
    
    load_dotenv()
    bot = AdvancedBot(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_API_SECRET'),
        testnet=True
    )
    
    symbol = 'BTCUSDT'
    
    # Get recent orders
    print(f"1. Fetching recent orders for {symbol}...")
    orders = bot.get_all_orders(symbol, limit=10)
    
    if orders:
        print(f"   Found {len(orders)} recent orders:\n")
        for order in orders[-5:]:  # Show last 5
            order_id = order.get('orderId')
            side = order.get('side')
            order_type = order.get('type')
            status = order.get('status')
            qty = order.get('origQty')
            
            print(f"   Order {order_id}:")
            print(f"     Type: {order_type} {side}")
            print(f"     Quantity: {qty}")
            print(f"     Status: {status}\n")
    else:
        print("   No recent orders found\n")


def main():
    """Run all examples."""
    print("=" * 60)
    print("Trading Bot - Example Usage Scripts")
    print("=" * 60)
    print("\nThese examples demonstrate various features.")
    print("Most order placements are commented out for safety.")
    print("Uncomment the lines to actually execute trades.\n")
    
    try:
        # Run examples
        example_basic_orders()
        example_stop_limit_order()
        example_twap_strategy()
        example_grid_trading()
        example_position_management()
        example_order_tracking()
        
        print("=" * 60)
        print("Examples completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError running examples: {str(e)}")
        print("Make sure your .env file is configured with valid API credentials.")


if __name__ == "__main__":
    main()
