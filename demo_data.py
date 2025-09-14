"""
Demo data generator for when Yahoo Finance API is rate limited
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_demo_stock_data(symbol="AAPL", days=365):
    """Generate realistic demo stock data"""
    # Base price for different symbols
    base_prices = {
        "AAPL": 150.0,
        "GOOGL": 2800.0,
        "MSFT": 300.0,
        "TSLA": 200.0,
        "AMZN": 3200.0,
        "META": 350.0,
        "NVDA": 400.0
    }
    
    base_price = base_prices.get(symbol.upper(), 100.0)
    
    # Generate dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Generate price data with realistic volatility
    np.random.seed(42)  # For reproducible results
    
    # Generate random walk with trend
    returns = np.random.normal(0.0005, 0.02, len(dates))  # Daily returns
    prices = [base_price]
    
    for i in range(1, len(dates)):
        # Add some trend and volatility
        price_change = prices[-1] * returns[i]
        new_price = prices[-1] + price_change
        
        # Ensure price doesn't go negative
        new_price = max(new_price, base_price * 0.1)
        prices.append(new_price)
    
    # Create DataFrame
    df = pd.DataFrame({
        'Date': dates,
        'Close': prices,
        'Open': [p * (1 + np.random.normal(0, 0.01)) for p in prices],
        'High': [p * (1 + abs(np.random.normal(0, 0.02))) for p in prices],
        'Low': [p * (1 - abs(np.random.normal(0, 0.02))) for p in prices],
        'Volume': np.random.randint(1000000, 10000000, len(dates))
    })
    
    df.set_index('Date', inplace=True)
    return df

def generate_demo_predictions(historical_prices, days=30):
    """Generate demo predictions based on historical data"""
    # Simple trend-based prediction
    recent_prices = historical_prices[-30:]  # Last 30 days
    trend = np.polyfit(range(len(recent_prices)), recent_prices, 1)[0]
    
    # Generate predictions with some randomness
    predictions = []
    last_price = historical_prices[-1]
    
    for i in range(days):
        # Add trend and some random walk
        price_change = trend + np.random.normal(0, 0.01) * last_price
        new_price = last_price + price_change
        predictions.append(new_price)
        last_price = new_price
    
    return np.array(predictions)

if __name__ == "__main__":
    # Test the demo data generation
    demo_data = generate_demo_stock_data("AAPL", 365)
    print("Demo data shape:", demo_data.shape)
    print("Sample data:")
    print(demo_data.head())
    print("\nLast 5 prices:")
    print(demo_data['Close'].tail())
    
    # Test predictions
    predictions = generate_demo_predictions(demo_data['Close'].values, 7)
    print(f"\nDemo predictions for next 7 days: {predictions[:3]}...")
