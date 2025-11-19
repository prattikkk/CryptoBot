"""
Advanced Trading Strategies Module
Includes TWAP, Grid Trading, and OCO order implementations.
"""

import time
import logging
from typing import Dict, List, Any, Optional
from trading_bot import BasicBot


class AdvancedBot(BasicBot):
    """
    Extended trading bot with advanced order types and strategies.
    
    Additional features:
    - TWAP (Time-Weighted Average Price) orders
    - Grid Trading strategy
    - OCO (One-Cancels-the-Other) orders
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """Initialize the advanced trading bot."""
        super().__init__(api_key, api_secret, testnet)
        self.logger.info("AdvancedBot initialized with additional strategies")
    
    def place_oco_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        stop_limit_price: float
    ) -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-the-Other) order.
        
        OCO combines a limit order with a stop-limit order. When one is executed,
        the other is automatically cancelled.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Limit order price
            stop_price: Stop price for stop-limit order
            stop_limit_price: Limit price for stop-limit order
        
        Returns:
            OCO order response from Binance API
        """
        try:
            self.logger.info(
                f"Placing OCO {side} order: {quantity} {symbol} "
                f"(Limit: {price}, Stop: {stop_price}, Stop-Limit: {stop_limit_price})"
            )
            
            # Note: Binance Futures doesn't support native OCO orders
            # This implementation creates both orders and manages them
            self.logger.warning(
                "OCO orders are not natively supported on Futures. "
                "Creating separate orders with manual tracking."
            )
            
            # Place limit order
            limit_order = self.place_limit_order(symbol, side, quantity, price)
            
            # Determine stop order side (opposite for closing position)
            stop_side = 'SELL' if side == 'BUY' else 'BUY'
            
            # Place stop-limit order
            stop_order = self.place_stop_limit_order(
                symbol, 
                stop_side, 
                quantity, 
                stop_limit_price, 
                stop_price
            )
            
            result = {
                'type': 'OCO',
                'symbol': symbol,
                'limitOrder': limit_order,
                'stopOrder': stop_order,
                'message': 'OCO orders created. Manual monitoring required.'
            }
            
            self.logger.info(f"OCO orders created: Limit {limit_order['orderId']}, Stop {stop_order['orderId']}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error placing OCO order: {str(e)}")
            raise
    
    def execute_twap_order(
        self,
        symbol: str,
        side: str,
        total_quantity: float,
        duration_minutes: int,
        num_orders: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Execute a TWAP (Time-Weighted Average Price) order.
        
        Splits a large order into smaller chunks executed at regular intervals
        to minimize market impact and achieve average price.
        
        Args:
            symbol: Trading pair symbol
            side: Order side ('BUY' or 'SELL')
            total_quantity: Total quantity to trade
            duration_minutes: Duration to spread orders over (in minutes)
            num_orders: Number of orders to split into
        
        Returns:
            List of executed orders
        """
        try:
            self.logger.info(
                f"Starting TWAP order: {total_quantity} {symbol} over {duration_minutes} minutes "
                f"in {num_orders} chunks"
            )
            
            # Calculate order parameters
            quantity_per_order = total_quantity / num_orders
            interval_seconds = (duration_minutes * 60) / num_orders
            
            executed_orders = []
            
            print(f"\nTWAP Order Execution Plan:")
            print(f"  Total Quantity: {total_quantity}")
            print(f"  Order Size: {quantity_per_order} per order")
            print(f"  Interval: {interval_seconds:.1f} seconds")
            print(f"  Estimated Duration: {duration_minutes} minutes\n")
            
            for i in range(num_orders):
                try:
                    self.logger.info(f"Executing TWAP order {i + 1}/{num_orders}")
                    
                    # Place market order for this chunk
                    order = self.place_market_order(symbol, side, quantity_per_order)
                    executed_orders.append(order)
                    
                    print(f"  ✓ Order {i + 1}/{num_orders} executed - ID: {order['orderId']}")
                    
                    # Wait before next order (except for last order)
                    if i < num_orders - 1:
                        self.logger.info(f"Waiting {interval_seconds:.1f} seconds before next order")
                        time.sleep(interval_seconds)
                
                except Exception as e:
                    self.logger.error(f"Error executing TWAP order {i + 1}: {str(e)}")
                    print(f"  ✗ Order {i + 1} failed: {str(e)}")
                    # Continue with remaining orders
            
            # Calculate execution summary
            total_executed = sum(float(o.get('executedQty', 0)) for o in executed_orders)
            avg_price = sum(
                float(o.get('avgPrice', 0)) * float(o.get('executedQty', 0)) 
                for o in executed_orders
            ) / total_executed if total_executed > 0 else 0
            
            print(f"\nTWAP Execution Summary:")
            print(f"  Orders Executed: {len(executed_orders)}/{num_orders}")
            print(f"  Total Quantity: {total_executed}")
            print(f"  Average Price: ${avg_price:,.2f}")
            
            self.logger.info(
                f"TWAP order completed: {len(executed_orders)} orders, "
                f"avg price ${avg_price:,.2f}"
            )
            
            return executed_orders
            
        except Exception as e:
            self.logger.error(f"Error executing TWAP order: {str(e)}")
            raise
    
    def setup_grid_trading(
        self,
        symbol: str,
        lower_price: float,
        upper_price: float,
        num_grids: int,
        quantity_per_grid: float
    ) -> Dict[str, Any]:
        """
        Setup a grid trading strategy.
        
        Places buy and sell limit orders at regular price intervals to profit
        from price oscillation within a range.
        
        Args:
            symbol: Trading pair symbol
            lower_price: Lower bound of grid
            upper_price: Upper bound of grid
            num_grids: Number of grid levels
            quantity_per_grid: Quantity for each grid order
        
        Returns:
            Dictionary with grid setup details and placed orders
        """
        try:
            self.logger.info(
                f"Setting up grid trading for {symbol}: "
                f"${lower_price} - ${upper_price} with {num_grids} grids"
            )
            
            # Calculate grid spacing
            grid_spacing = (upper_price - lower_price) / (num_grids - 1)
            
            # Get current price
            current_price = self.get_current_price(symbol)
            
            buy_orders = []
            sell_orders = []
            
            print(f"\nGrid Trading Setup:")
            print(f"  Symbol: {symbol}")
            print(f"  Range: ${lower_price:,.2f} - ${upper_price:,.2f}")
            print(f"  Current Price: ${current_price:,.2f}")
            print(f"  Grid Levels: {num_grids}")
            print(f"  Grid Spacing: ${grid_spacing:,.2f}")
            print(f"  Quantity per Grid: {quantity_per_grid}\n")
            
            # Place grid orders
            for i in range(num_grids):
                grid_price = lower_price + (i * grid_spacing)
                
                try:
                    if grid_price < current_price:
                        # Place buy order below current price
                        order = self.place_limit_order(
                            symbol, 'BUY', quantity_per_grid, grid_price
                        )
                        buy_orders.append(order)
                        print(f"  ✓ Buy order at ${grid_price:,.2f} - ID: {order['orderId']}")
                    
                    elif grid_price > current_price:
                        # Place sell order above current price
                        order = self.place_limit_order(
                            symbol, 'SELL', quantity_per_grid, grid_price
                        )
                        sell_orders.append(order)
                        print(f"  ✓ Sell order at ${grid_price:,.2f} - ID: {order['orderId']}")
                
                except Exception as e:
                    self.logger.error(f"Error placing grid order at ${grid_price}: {str(e)}")
                    print(f"  ✗ Order at ${grid_price:,.2f} failed: {str(e)}")
            
            result = {
                'symbol': symbol,
                'lower_price': lower_price,
                'upper_price': upper_price,
                'current_price': current_price,
                'num_grids': num_grids,
                'grid_spacing': grid_spacing,
                'buy_orders': buy_orders,
                'sell_orders': sell_orders,
                'total_orders': len(buy_orders) + len(sell_orders)
            }
            
            print(f"\nGrid Setup Complete:")
            print(f"  Buy Orders: {len(buy_orders)}")
            print(f"  Sell Orders: {len(sell_orders)}")
            print(f"  Total Orders: {result['total_orders']}")
            
            self.logger.info(
                f"Grid trading setup complete: {len(buy_orders)} buy orders, "
                f"{len(sell_orders)} sell orders"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error setting up grid trading: {str(e)}")
            raise
    
    def cancel_all_orders(self, symbol: str) -> Dict[str, Any]:
        """
        Cancel all open orders for a symbol.
        
        Args:
            symbol: Trading pair symbol
        
        Returns:
            Cancellation results
        """
        try:
            self.logger.info(f"Cancelling all orders for {symbol}")
            
            result = self.client.futures_cancel_all_open_orders(symbol=symbol.upper())
            
            self.logger.info(f"All orders cancelled for {symbol}")
            print(f"\n✓ All orders for {symbol} have been cancelled")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error cancelling orders: {str(e)}")
            raise
    
    def get_all_orders(self, symbol: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get all orders (open and closed) for a symbol.
        
        Args:
            symbol: Trading pair symbol
            limit: Maximum number of orders to retrieve
        
        Returns:
            List of orders
        """
        try:
            self.logger.info(f"Fetching orders for {symbol}")
            
            orders = self.client.futures_get_all_orders(
                symbol=symbol.upper(),
                limit=limit
            )
            
            self.logger.info(f"Retrieved {len(orders)} orders for {symbol}")
            
            return orders
            
        except Exception as e:
            self.logger.error(f"Error getting orders: {str(e)}")
            raise
