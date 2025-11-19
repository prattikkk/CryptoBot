"""
Binance Futures Trading Bot
A comprehensive trading bot for Binance Futures Testnet with support for multiple order types.
"""

import logging
import os
from datetime import datetime
from typing import Dict, Optional, Any
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException


class BasicBot:
    """
    Basic Trading Bot for Binance Futures Testnet.
    
    Supports:
    - Market orders (buy/sell)
    - Limit orders (buy/sell)
    - Stop-Limit orders
    - OCO (One-Cancels-the-Other) orders
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Initialize the trading bot.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Whether to use testnet (default: True)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        
        # Setup logger
        self._setup_logger()
        
        # Initialize client
        self.client = self._initialize_client()
        
        self.logger.info("BasicBot initialized successfully")
    
    def _setup_logger(self):
        """Setup logging configuration."""
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        # Configure logger
        self.logger = logging.getLogger('BasicBot')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        self.logger.handlers = []
        
        # File handler
        log_filename = f"logs/bot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_filename)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def _initialize_client(self) -> Client:
        """
        Initialize Binance client with testnet configuration.
        
        Returns:
            Configured Binance Client instance
        """
        try:
            client = Client(self.api_key, self.api_secret, testnet=self.testnet)
            
            if self.testnet:
                # Set testnet URLs for futures
                client.API_URL = 'https://testnet.binancefuture.com'
                self.logger.info("Connected to Binance Futures Testnet")
            else:
                self.logger.info("Connected to Binance Futures Mainnet")
            
            # Test connection
            client.futures_ping()
            self.logger.info("API connection successful")
            
            return client
            
        except Exception as e:
            self.logger.error(f"Failed to initialize client: {str(e)}")
            raise
    
    def validate_order_params(
        self, 
        symbol: str, 
        side: str, 
        order_type: str, 
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> bool:
        """
        Validate order parameters.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            order_type: Order type ('MARKET', 'LIMIT', 'STOP_MARKET', 'STOP')
            quantity: Order quantity
            price: Limit price (required for LIMIT orders)
            stop_price: Stop price (required for STOP orders)
        
        Returns:
            True if valid, raises ValueError if invalid
        """
        # Validate symbol
        if not symbol or not isinstance(symbol, str):
            raise ValueError("Symbol must be a non-empty string")
        
        # Validate side
        if side not in ['BUY', 'SELL']:
            raise ValueError("Side must be 'BUY' or 'SELL'")
        
        # Validate order type
        valid_types = ['MARKET', 'LIMIT', 'STOP_MARKET', 'STOP', 'TAKE_PROFIT', 'TAKE_PROFIT_MARKET']
        if order_type not in valid_types:
            raise ValueError(f"Order type must be one of {valid_types}")
        
        # Validate quantity
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        # Validate price for LIMIT orders
        if order_type == 'LIMIT' and (price is None or price <= 0):
            raise ValueError("Price must be greater than 0 for LIMIT orders")
        
        # Validate stop_price for STOP orders
        if order_type in ['STOP', 'STOP_MARKET', 'TAKE_PROFIT', 'TAKE_PROFIT_MARKET']:
            if stop_price is None or stop_price <= 0:
                raise ValueError(f"Stop price must be greater than 0 for {order_type} orders")
        
        return True
    
    def place_market_order(
        self, 
        symbol: str, 
        side: str, 
        quantity: float
    ) -> Dict[str, Any]:
        """
        Place a market order on Binance Futures.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
        
        Returns:
            Order response from Binance API
        """
        try:
            # Validate parameters
            self.validate_order_params(symbol, side, 'MARKET', quantity)
            
            self.logger.info(f"Placing MARKET {side} order: {quantity} {symbol}")
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='MARKET',
                quantity=quantity
            )
            
            self.logger.info(f"Order placed successfully. Order ID: {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except BinanceOrderException as e:
            self.logger.error(f"Order error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error placing market order: {str(e)}")
            raise
    
    def place_limit_order(
        self, 
        symbol: str, 
        side: str, 
        quantity: float, 
        price: float,
        time_in_force: str = 'GTC'
    ) -> Dict[str, Any]:
        """
        Place a limit order on Binance Futures.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Limit price
            time_in_force: Time in force ('GTC', 'IOC', 'FOK')
        
        Returns:
            Order response from Binance API
        """
        try:
            # Validate parameters
            self.validate_order_params(symbol, side, 'LIMIT', quantity, price=price)
            
            self.logger.info(f"Placing LIMIT {side} order: {quantity} {symbol} at {price}")
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price
            )
            
            self.logger.info(f"Order placed successfully. Order ID: {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except BinanceOrderException as e:
            self.logger.error(f"Order error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error placing limit order: {str(e)}")
            raise
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = 'GTC'
    ) -> Dict[str, Any]:
        """
        Place a stop-limit order on Binance Futures.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Limit price to execute at
            stop_price: Stop price to trigger the order
            time_in_force: Time in force ('GTC', 'IOC', 'FOK')
        
        Returns:
            Order response from Binance API
        """
        try:
            # Validate parameters
            self.validate_order_params(symbol, side, 'STOP', quantity, price=price, stop_price=stop_price)
            
            self.logger.info(
                f"Placing STOP_LIMIT {side} order: {quantity} {symbol} "
                f"at price {price}, stop price {stop_price}"
            )
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='STOP',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price,
                stopPrice=stop_price
            )
            
            self.logger.info(f"Stop-limit order placed successfully. Order ID: {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except BinanceOrderException as e:
            self.logger.error(f"Order error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error placing stop-limit order: {str(e)}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response from Binance API
        """
        try:
            self.logger.info(f"Canceling order {order_id} for {symbol}")
            
            result = self.client.futures_cancel_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
            
            self.logger.info(f"Order {order_id} canceled successfully")
            return result
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error canceling order: {str(e)}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of an order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to query
        
        Returns:
            Order status information
        """
        try:
            self.logger.info(f"Querying order status for {order_id} on {symbol}")
            
            order = self.client.futures_get_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
            
            self.logger.info(f"Order status: {order['status']}")
            return order
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error getting order status: {str(e)}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information including balances.
        
        Returns:
            Account information
        """
        try:
            self.logger.info("Fetching account information")
            
            account = self.client.futures_account()
            
            # Log key account info
            total_balance = account.get('totalWalletBalance', 0)
            available_balance = account.get('availableBalance', 0)
            
            self.logger.info(f"Total Balance: {total_balance} USDT")
            self.logger.info(f"Available Balance: {available_balance} USDT")
            
            return account
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error getting account info: {str(e)}")
            raise
    
    def get_position_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get current position information.
        
        Args:
            symbol: Optional symbol to filter positions
        
        Returns:
            Position information
        """
        try:
            self.logger.info(f"Fetching position information{' for ' + symbol if symbol else ''}")
            
            if symbol:
                positions = self.client.futures_position_information(symbol=symbol.upper())
            else:
                positions = self.client.futures_position_information()
            
            return positions
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error getting position info: {str(e)}")
            raise
    
    def get_current_price(self, symbol: str) -> float:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading pair symbol
        
        Returns:
            Current price as float
        """
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol.upper())
            price = float(ticker['price'])
            self.logger.info(f"Current price for {symbol}: {price}")
            return price
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error getting current price: {str(e)}")
            raise
