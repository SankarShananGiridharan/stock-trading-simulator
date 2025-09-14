from datetime import datetime
from typing import Dict, List

class Portfolio:
    def __init__(self, initial_balance: float = 10000):
        self.initial_balance = initial_balance
        self.cash = initial_balance
        self.holdings = {}  # {symbol: {'quantity': int, 'avg_price': float}}
        self.transactions = []  # List of all transactions
        self.total_value = initial_balance
        
    def buy_stock(self, symbol: str, quantity: int, price: float) -> Dict:
        """Buy stock and update portfolio"""
        total_cost = quantity * price
        
        if total_cost > self.cash:
            return {
                'success': False,
                'message': f'Insufficient funds. Need ${total_cost:.2f}, have ${self.cash:.2f}'
            }
        
        # Update cash
        self.cash -= total_cost
        
        # Update holdings
        if symbol in self.holdings:
            # Calculate new average price
            current_quantity = self.holdings[symbol]['quantity']
            current_avg_price = self.holdings[symbol]['avg_price']
            new_quantity = current_quantity + quantity
            new_avg_price = ((current_quantity * current_avg_price) + total_cost) / new_quantity
            
            self.holdings[symbol]['quantity'] = new_quantity
            self.holdings[symbol]['avg_price'] = new_avg_price
        else:
            self.holdings[symbol] = {
                'quantity': quantity,
                'avg_price': price
            }
        
        # Record transaction
        transaction = {
            'timestamp': datetime.now(),
            'type': 'BUY',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'total': total_cost
        }
        self.transactions.append(transaction)
        
        return {
            'success': True,
            'message': f'Bought {quantity} shares of {symbol} at ${price:.2f}'
        }
    
    def sell_stock(self, symbol: str, quantity: int, price: float) -> Dict:
        """Sell stock and update portfolio"""
        if symbol not in self.holdings:
            return {
                'success': False,
                'message': f'No holdings of {symbol}'
            }
        
        if quantity > self.holdings[symbol]['quantity']:
            return {
                'success': False,
                'message': f'Insufficient shares. Have {self.holdings[symbol]["quantity"]}, trying to sell {quantity}'
            }
        
        # Calculate proceeds
        proceeds = quantity * price
        
        # Update cash
        self.cash += proceeds
        
        # Update holdings
        self.holdings[symbol]['quantity'] -= quantity
        
        # Remove symbol if no shares left
        if self.holdings[symbol]['quantity'] == 0:
            del self.holdings[symbol]
        
        # Record transaction
        transaction = {
            'timestamp': datetime.now(),
            'type': 'SELL',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'total': proceeds
        }
        self.transactions.append(transaction)
        
        return {
            'success': True,
            'message': f'Sold {quantity} shares of {symbol} at ${price:.2f}'
        }
    
    def get_portfolio_value(self, current_prices: Dict[str, float] = None) -> float:
        """Calculate total portfolio value"""
        holdings_value = 0
        
        for symbol, holding in self.holdings.items():
            if current_prices and symbol in current_prices:
                current_price = current_prices[symbol]
            else:
                # Use average price if current price not available
                current_price = holding['avg_price']
            
            holdings_value += holding['quantity'] * current_price
        
        return self.cash + holdings_value
    
    def get_portfolio_summary(self, current_prices: Dict[str, float] = None) -> Dict:
        """Get comprehensive portfolio summary"""
        total_value = self.get_portfolio_value(current_prices)
        holdings_value = total_value - self.cash
        
        # Calculate performance
        total_return = total_value - self.initial_balance
        return_percentage = (total_return / self.initial_balance) * 100
        
        # Prepare holdings summary
        holdings_summary = []
        for symbol, holding in self.holdings.items():
            current_price = current_prices.get(symbol, holding['avg_price']) if current_prices else holding['avg_price']
            market_value = holding['quantity'] * current_price
            cost_basis = holding['quantity'] * holding['avg_price']
            gain_loss = market_value - cost_basis
            gain_loss_pct = (gain_loss / cost_basis) * 100 if cost_basis > 0 else 0
            
            holdings_summary.append({
                'symbol': symbol,
                'quantity': holding['quantity'],
                'avg_price': holding['avg_price'],
                'current_price': current_price,
                'market_value': market_value,
                'cost_basis': cost_basis,
                'gain_loss': gain_loss,
                'gain_loss_pct': gain_loss_pct
            })
        
        return {
            'cash': self.cash,
            'holdings_value': holdings_value,
            'total_value': total_value,
            'initial_balance': self.initial_balance,
            'total_return': total_return,
            'return_percentage': return_percentage,
            'holdings': holdings_summary,
            'transaction_count': len(self.transactions)
        }
