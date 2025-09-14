import yfinance as yf
from .portfolio import Portfolio
from typing import Dict, List

class TradingSimulator:
    def __init__(self, initial_balance: float = 10000):
        self.portfolio = Portfolio(initial_balance)
        self.current_prices = {}
    
    def update_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Update current prices for given symbols"""
        for symbol in symbols:
            try:
                stock = yf.Ticker(symbol)
                hist = stock.history(period='1d')
                if not hist.empty:
                    self.current_prices[symbol] = float(hist['Close'].iloc[-1])
            except Exception as e:
                print(f"Error fetching price for {symbol}: {e}")
        
        return self.current_prices
    
    def buy_stock(self, symbol: str, quantity: int, price: float = None) -> Dict:
        """Buy stock using current market price or provided price"""
        if price is None:
            self.update_prices([symbol])
            if symbol not in self.current_prices:
                return {
                    'success': False,
                    'message': f'Could not fetch current price for {symbol}'
                }
            price = self.current_prices[symbol]
        
        return self.portfolio.buy_stock(symbol, quantity, price)
    
    def sell_stock(self, symbol: str, quantity: int, price: float = None) -> Dict:
        """Sell stock using current market price or provided price"""
        if price is None:
            self.update_prices([symbol])
            if symbol not in self.current_prices:
                return {
                    'success': False,
                    'message': f'Could not fetch current price for {symbol}'
                }
            price = self.current_prices[symbol]
        
        return self.portfolio.sell_stock(symbol, quantity, price)
    
    def get_portfolio_summary(self) -> Dict:
        """Get portfolio summary with current prices"""
        # Update prices for all holdings
        symbols = list(self.portfolio.holdings.keys())
        if symbols:
            self.update_prices(symbols)
        
        return self.portfolio.get_portfolio_summary(self.current_prices)
    
    def get_transaction_history(self) -> List[Dict]:
        """Get all transaction history"""
        return self.portfolio.transactions
    
    def reset_portfolio(self, new_balance: float = None) -> Dict:
        """Reset portfolio to initial state"""
        if new_balance is None:
            new_balance = self.portfolio.initial_balance
        
        self.portfolio = Portfolio(new_balance)
        self.current_prices = {}
        
        return {
            'success': True,
            'message': f'Portfolio reset with ${new_balance:,.2f}'
        }
