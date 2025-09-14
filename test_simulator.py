#!/usr/bin/env python3
"""
Test script for the Stock Trading Simulator
This script demonstrates the core functionality without the web interface
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.lstm_model import StockPredictor
from trading.simulator import TradingSimulator
import yfinance as yf
import numpy as np

def test_lstm_prediction():
    """Test LSTM price prediction functionality"""
    print("🔮 Testing LSTM Price Prediction...")
    
    # Fetch some sample data
    stock = yf.Ticker("AAPL")
    hist = stock.history(period="1y")
    
    if hist.empty:
        print("❌ Failed to fetch stock data")
        return False
    
    # Prepare data
    data = hist['Close'].values.reshape(-1, 1)
    
    # Initialize predictor
    predictor = StockPredictor()
    
    # Train model (quick training for testing)
    print("   Training LSTM model...")
    predictor.train(data, epochs=10, batch_size=32)
    
    # Make prediction
    print("   Making price prediction...")
    predictions = predictor.predict(data, days=7)
    
    print(f"   ✅ Predicted next 7 days: {predictions.flatten()[:3]}... (showing first 3)")
    return True

def test_trading_simulator():
    """Test trading simulation functionality"""
    print("\n💼 Testing Trading Simulator...")
    
    # Initialize simulator
    simulator = TradingSimulator(initial_balance=10000)
    
    # Test buying stock
    print("   Testing stock purchase...")
    result = simulator.buy_stock("AAPL", 10)
    
    if result['success']:
        print(f"   ✅ {result['message']}")
    else:
        print(f"   ❌ {result['message']}")
        return False
    
    # Test selling stock
    print("   Testing stock sale...")
    result = simulator.sell_stock("AAPL", 5)
    
    if result['success']:
        print(f"   ✅ {result['message']}")
    else:
        print(f"   ❌ {result['message']}")
        return False
    
    # Get portfolio summary
    portfolio = simulator.get_portfolio_summary()
    print(f"   ✅ Portfolio Value: ${portfolio['total_value']:.2f}")
    print(f"   ✅ Cash: ${portfolio['cash']:.2f}")
    print(f"   ✅ Holdings Value: ${portfolio['holdings_value']:.2f}")
    
    return True

def main():
    """Run all tests"""
    print("🚀 Stock Trading Simulator - Test Suite")
    print("=" * 50)
    
    # Test LSTM prediction
    lstm_success = test_lstm_prediction()
    
    # Test trading simulator
    trading_success = test_trading_simulator()
    
    print("\n" + "=" * 50)
    if lstm_success and trading_success:
        print("🎉 All tests passed! The simulator is working correctly.")
        print("\n🌐 To use the web interface:")
        print("   1. Run: python app.py")
        print("   2. Open: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please check the error messages above.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
