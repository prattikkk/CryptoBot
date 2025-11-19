"""
Command-Line Interface for Binance Futures Trading Bot
Interactive CLI for placing orders and managing positions.
"""

import os
import sys
from typing import Optional
from dotenv import load_dotenv
from trading_bot import BasicBot
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)


class TradingBotCLI:
    """Command-line interface for the trading bot."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.bot: Optional[BasicBot] = None
        self.running = False
    
    def print_header(self):
        """Print CLI header."""
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}  Binance Futures Trading Bot - Testnet")
        print(f"{Fore.CYAN}{'=' * 60}\n")
    
    def print_menu(self):
        """Print main menu."""
        print(f"\n{Fore.GREEN}Available Commands:")
        print(f"{Fore.YELLOW}  1. {Fore.WHITE}Place Market Order")
        print(f"{Fore.YELLOW}  2. {Fore.WHITE}Place Limit Order")
        print(f"{Fore.YELLOW}  3. {Fore.WHITE}Place Stop-Limit Order")
        print(f"{Fore.YELLOW}  4. {Fore.WHITE}Check Order Status")
        print(f"{Fore.YELLOW}  5. {Fore.WHITE}Cancel Order")
        print(f"{Fore.YELLOW}  6. {Fore.WHITE}View Account Balance")
        print(f"{Fore.YELLOW}  7. {Fore.WHITE}View Positions")
        print(f"{Fore.YELLOW}  8. {Fore.WHITE}Get Current Price")
        print(f"{Fore.YELLOW}  9. {Fore.WHITE}Help")
        print(f"{Fore.YELLOW}  0. {Fore.WHITE}Exit")
        print()
    
    def initialize_bot(self):
        """Initialize the trading bot with API credentials."""
        # Load environment variables
        load_dotenv()
        
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        
        if not api_key or not api_secret:
            print(f"{Fore.RED}Error: API credentials not found!")
            print(f"{Fore.YELLOW}Please create a .env file with your API credentials.")
            print(f"{Fore.YELLOW}See .env.example for the format.")
            sys.exit(1)
        
        if api_key == 'your_api_key_here' or api_secret == 'your_api_secret_here':
            print(f"{Fore.RED}Error: Please update your API credentials in the .env file!")
            sys.exit(1)
        
        try:
            print(f"{Fore.CYAN}Initializing trading bot...")
            self.bot = BasicBot(api_key, api_secret, testnet=True)
            print(f"{Fore.GREEN}✓ Bot initialized successfully!\n")
        except Exception as e:
            print(f"{Fore.RED}Error initializing bot: {str(e)}")
            sys.exit(1)
    
    def get_input(self, prompt: str, input_type=str, allow_empty: bool = False):
        """
        Get user input with type validation.
        
        Args:
            prompt: Input prompt message
            input_type: Expected type (str, int, float)
            allow_empty: Whether to allow empty input
        
        Returns:
            Validated input
        """
        while True:
            try:
                value = input(f"{Fore.CYAN}{prompt}: {Style.RESET_ALL}").strip()
                
                if not value and allow_empty:
                    return None
                
                if not value:
                    print(f"{Fore.RED}Input cannot be empty. Please try again.")
                    continue
                
                if input_type == str:
                    return value
                elif input_type == int:
                    return int(value)
                elif input_type == float:
                    return float(value)
                else:
                    return value
                    
            except ValueError:
                print(f"{Fore.RED}Invalid input. Please enter a valid {input_type.__name__}.")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Operation cancelled.")
                return None
    
    def handle_market_order(self):
        """Handle market order placement."""
        print(f"\n{Fore.CYAN}=== Place Market Order ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return
        
        quantity = self.get_input("Enter quantity", float)
        if quantity is None:
            return
        
        try:
            # Get current price first
            current_price = self.bot.get_current_price(symbol)
            estimated_cost = current_price * quantity
            
            print(f"\n{Fore.YELLOW}Order Summary:")
            print(f"  Symbol: {symbol}")
            print(f"  Side: {side}")
            print(f"  Type: MARKET")
            print(f"  Quantity: {quantity}")
            print(f"  Current Price: ${current_price:,.2f}")
            print(f"  Estimated Cost: ${estimated_cost:,.2f}")
            
            confirm = self.get_input("\nConfirm order? (yes/no)").lower()
            if confirm not in ['yes', 'y']:
                print(f"{Fore.YELLOW}Order cancelled.")
                return
            
            order = self.bot.place_market_order(symbol, side, quantity)
            
            print(f"\n{Fore.GREEN}✓ Order placed successfully!")
            self.print_order_details(order)
            
        except Exception as e:
            print(f"{Fore.RED}Error placing order: {str(e)}")
    
    def handle_limit_order(self):
        """Handle limit order placement."""
        print(f"\n{Fore.CYAN}=== Place Limit Order ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return
        
        quantity = self.get_input("Enter quantity", float)
        if quantity is None:
            return
        
        price = self.get_input("Enter limit price", float)
        if price is None:
            return
        
        try:
            # Get current price for reference
            current_price = self.bot.get_current_price(symbol)
            estimated_cost = price * quantity
            
            print(f"\n{Fore.YELLOW}Order Summary:")
            print(f"  Symbol: {symbol}")
            print(f"  Side: {side}")
            print(f"  Type: LIMIT")
            print(f"  Quantity: {quantity}")
            print(f"  Limit Price: ${price:,.2f}")
            print(f"  Current Price: ${current_price:,.2f}")
            print(f"  Total Cost: ${estimated_cost:,.2f}")
            
            if side == 'BUY' and price > current_price:
                print(f"{Fore.YELLOW}  ⚠ Warning: Buy limit price is above current market price")
            elif side == 'SELL' and price < current_price:
                print(f"{Fore.YELLOW}  ⚠ Warning: Sell limit price is below current market price")
            
            confirm = self.get_input("\nConfirm order? (yes/no)").lower()
            if confirm not in ['yes', 'y']:
                print(f"{Fore.YELLOW}Order cancelled.")
                return
            
            order = self.bot.place_limit_order(symbol, side, quantity, price)
            
            print(f"\n{Fore.GREEN}✓ Order placed successfully!")
            self.print_order_details(order)
            
        except Exception as e:
            print(f"{Fore.RED}Error placing order: {str(e)}")
    
    def handle_stop_limit_order(self):
        """Handle stop-limit order placement."""
        print(f"\n{Fore.CYAN}=== Place Stop-Limit Order ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return
        
        quantity = self.get_input("Enter quantity", float)
        if quantity is None:
            return
        
        stop_price = self.get_input("Enter stop price (trigger price)", float)
        if stop_price is None:
            return
        
        limit_price = self.get_input("Enter limit price (execution price)", float)
        if limit_price is None:
            return
        
        try:
            # Get current price for reference
            current_price = self.bot.get_current_price(symbol)
            
            print(f"\n{Fore.YELLOW}Order Summary:")
            print(f"  Symbol: {symbol}")
            print(f"  Side: {side}")
            print(f"  Type: STOP-LIMIT")
            print(f"  Quantity: {quantity}")
            print(f"  Stop Price: ${stop_price:,.2f}")
            print(f"  Limit Price: ${limit_price:,.2f}")
            print(f"  Current Price: ${current_price:,.2f}")
            
            confirm = self.get_input("\nConfirm order? (yes/no)").lower()
            if confirm not in ['yes', 'y']:
                print(f"{Fore.YELLOW}Order cancelled.")
                return
            
            order = self.bot.place_stop_limit_order(symbol, side, quantity, limit_price, stop_price)
            
            print(f"\n{Fore.GREEN}✓ Order placed successfully!")
            self.print_order_details(order)
            
        except Exception as e:
            print(f"{Fore.RED}Error placing order: {str(e)}")
    
    def handle_order_status(self):
        """Handle order status check."""
        print(f"\n{Fore.CYAN}=== Check Order Status ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        order_id = self.get_input("Enter order ID", int)
        if order_id is None:
            return
        
        try:
            order = self.bot.get_order_status(symbol, order_id)
            
            print(f"\n{Fore.GREEN}Order Information:")
            self.print_order_details(order)
            
        except Exception as e:
            print(f"{Fore.RED}Error getting order status: {str(e)}")
    
    def handle_cancel_order(self):
        """Handle order cancellation."""
        print(f"\n{Fore.CYAN}=== Cancel Order ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        order_id = self.get_input("Enter order ID to cancel", int)
        if order_id is None:
            return
        
        try:
            confirm = self.get_input(f"Confirm cancellation of order {order_id}? (yes/no)").lower()
            if confirm not in ['yes', 'y']:
                print(f"{Fore.YELLOW}Cancellation aborted.")
                return
            
            result = self.bot.cancel_order(symbol, order_id)
            
            print(f"\n{Fore.GREEN}✓ Order cancelled successfully!")
            print(f"  Order ID: {result.get('orderId')}")
            print(f"  Symbol: {result.get('symbol')}")
            print(f"  Status: {result.get('status')}")
            
        except Exception as e:
            print(f"{Fore.RED}Error cancelling order: {str(e)}")
    
    def handle_account_balance(self):
        """Handle account balance display."""
        print(f"\n{Fore.CYAN}=== Account Balance ===\n")
        
        try:
            account = self.bot.get_account_info()
            
            total_balance = float(account.get('totalWalletBalance', 0))
            available_balance = float(account.get('availableBalance', 0))
            unrealized_pnl = float(account.get('totalUnrealizedProfit', 0))
            
            print(f"{Fore.GREEN}Account Summary:")
            print(f"  Total Balance: ${total_balance:,.2f} USDT")
            print(f"  Available Balance: ${available_balance:,.2f} USDT")
            print(f"  Unrealized PnL: ${unrealized_pnl:,.2f} USDT")
            
            # Show assets with balance
            assets = account.get('assets', [])
            print(f"\n{Fore.CYAN}Assets:")
            for asset in assets:
                balance = float(asset.get('walletBalance', 0))
                if balance > 0:
                    print(f"  {asset.get('asset')}: {balance:,.8f}")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting account balance: {str(e)}")
    
    def handle_positions(self):
        """Handle position display."""
        print(f"\n{Fore.CYAN}=== Current Positions ===\n")
        
        symbol = self.get_input("Enter symbol (optional, press Enter for all)", allow_empty=True)
        
        try:
            positions = self.bot.get_position_info(symbol)
            
            # Filter positions with non-zero amount
            active_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
            
            if not active_positions:
                print(f"{Fore.YELLOW}No open positions found.")
                return
            
            print(f"{Fore.GREEN}Open Positions:")
            for pos in active_positions:
                symbol = pos.get('symbol')
                position_amt = float(pos.get('positionAmt', 0))
                entry_price = float(pos.get('entryPrice', 0))
                unrealized_pnl = float(pos.get('unRealizedProfit', 0))
                leverage = pos.get('leverage', 1)
                
                side = "LONG" if position_amt > 0 else "SHORT"
                pnl_color = Fore.GREEN if unrealized_pnl >= 0 else Fore.RED
                
                print(f"\n  {Fore.CYAN}{symbol}:")
                print(f"    Side: {side}")
                print(f"    Amount: {abs(position_amt)}")
                print(f"    Entry Price: ${entry_price:,.2f}")
                print(f"    Leverage: {leverage}x")
                print(f"    {pnl_color}Unrealized PnL: ${unrealized_pnl:,.2f}")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting positions: {str(e)}")
    
    def handle_current_price(self):
        """Handle current price check."""
        print(f"\n{Fore.CYAN}=== Get Current Price ===\n")
        
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)")
        if not symbol:
            return
        
        try:
            price = self.bot.get_current_price(symbol)
            print(f"\n{Fore.GREEN}Current Price for {symbol}: ${price:,.2f}")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting price: {str(e)}")
    
    def print_order_details(self, order: dict):
        """
        Print formatted order details.
        
        Args:
            order: Order dictionary from API
        """
        print(f"\n{Fore.CYAN}Order Details:")
        print(f"  Order ID: {order.get('orderId')}")
        print(f"  Symbol: {order.get('symbol')}")
        print(f"  Side: {order.get('side')}")
        print(f"  Type: {order.get('type')}")
        print(f"  Status: {order.get('status')}")
        
        if 'price' in order and order.get('price') != '0':
            print(f"  Price: ${float(order.get('price')):,.2f}")
        
        if 'stopPrice' in order and order.get('stopPrice') != '0':
            print(f"  Stop Price: ${float(order.get('stopPrice')):,.2f}")
        
        if 'origQty' in order:
            print(f"  Quantity: {order.get('origQty')}")
        
        if 'executedQty' in order:
            print(f"  Executed: {order.get('executedQty')}")
        
        if 'avgPrice' in order and order.get('avgPrice') != '0':
            print(f"  Average Price: ${float(order.get('avgPrice')):,.2f}")
        
        if 'updateTime' in order:
            from datetime import datetime
            update_time = datetime.fromtimestamp(order.get('updateTime') / 1000)
            print(f"  Updated: {update_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    def print_help(self):
        """Print help information."""
        print(f"\n{Fore.CYAN}=== Help ===\n")
        print(f"{Fore.GREEN}Trading Bot Commands:\n")
        print(f"{Fore.YELLOW}Market Order:{Fore.WHITE} Executes immediately at current market price")
        print(f"{Fore.YELLOW}Limit Order:{Fore.WHITE} Executes at a specific price or better")
        print(f"{Fore.YELLOW}Stop-Limit Order:{Fore.WHITE} Triggers at stop price, executes at limit price")
        print(f"\n{Fore.GREEN}Tips:")
        print(f"{Fore.WHITE}  • Always check current price before placing orders")
        print(f"{Fore.WHITE}  • Use limit orders to control execution price")
        print(f"{Fore.WHITE}  • Monitor your positions regularly")
        print(f"{Fore.WHITE}  • This is a testnet - practice without risk!")
        print(f"\n{Fore.GREEN}Common Symbols:")
        print(f"{Fore.WHITE}  • BTCUSDT - Bitcoin")
        print(f"{Fore.WHITE}  • ETHUSDT - Ethereum")
        print(f"{Fore.WHITE}  • BNBUSDT - Binance Coin")
    
    def run(self):
        """Run the CLI main loop."""
        self.print_header()
        self.initialize_bot()
        
        self.running = True
        
        while self.running:
            try:
                self.print_menu()
                choice = self.get_input("Enter your choice", allow_empty=True)
                
                if choice == '1':
                    self.handle_market_order()
                elif choice == '2':
                    self.handle_limit_order()
                elif choice == '3':
                    self.handle_stop_limit_order()
                elif choice == '4':
                    self.handle_order_status()
                elif choice == '5':
                    self.handle_cancel_order()
                elif choice == '6':
                    self.handle_account_balance()
                elif choice == '7':
                    self.handle_positions()
                elif choice == '8':
                    self.handle_current_price()
                elif choice == '9':
                    self.print_help()
                elif choice == '0':
                    print(f"\n{Fore.CYAN}Thank you for using the Trading Bot. Goodbye!")
                    self.running = False
                else:
                    print(f"{Fore.RED}Invalid choice. Please try again.")
                
            except KeyboardInterrupt:
                print(f"\n\n{Fore.YELLOW}Interrupted. Exiting...")
                self.running = False
            except Exception as e:
                print(f"{Fore.RED}Unexpected error: {str(e)}")


def main():
    """Main entry point."""
    cli = TradingBotCLI()
    cli.run()


if __name__ == "__main__":
    main()
