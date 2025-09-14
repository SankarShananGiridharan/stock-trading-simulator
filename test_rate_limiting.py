#!/usr/bin/env python3
"""
Test script to verify rate limiting handling and demo data fallback
"""

import requests
import json
import time

def test_prediction_endpoint():
    """Test the prediction endpoint with rate limiting"""
    print("🧪 Testing Prediction Endpoint...")
    
    url = "http://localhost:5000/predict"
    data = {
        "symbol": "AAPL",
        "days": 7
    }
    
    try:
        response = requests.post(url, json=data, timeout=30)
        result = response.json()
        
        if response.status_code == 200:
            print("✅ Prediction successful!")
            print(f"   Symbol: {result.get('symbol')}")
            print(f"   Current Price: ${result.get('current_price', 0):.2f}")
            print(f"   Is Demo Data: {result.get('is_demo', False)}")
            if result.get('demo_warning'):
                print(f"   Warning: {result['demo_warning']}")
            print(f"   Predicted prices: {result.get('predicted_prices', [])[:3]}...")
        elif response.status_code == 429:
            print("⚠️ Rate limited (expected)")
            print(f"   Error: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Error {response.status_code}: {result.get('error', 'Unknown error')}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_trading_endpoint():
    """Test the trading endpoint"""
    print("\n💼 Testing Trading Endpoint...")
    
    url = "http://localhost:5000/simulate"
    data = {
        "symbol": "AAPL",
        "quantity": 1,
        "initial_balance": 10000,
        "action": "buy"
    }
    
    try:
        response = requests.post(url, json=data, timeout=30)
        result = response.json()
        
        if response.status_code == 200:
            print("✅ Trading successful!")
            print(f"   Message: {result.get('message')}")
            portfolio = result.get('portfolio', {})
            print(f"   Portfolio Value: ${portfolio.get('total_value', 0):.2f}")
            print(f"   Cash: ${portfolio.get('cash', 0):.2f}")
        elif response.status_code == 429:
            print("⚠️ Rate limited (expected)")
            print(f"   Error: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Error {response.status_code}: {result.get('error', 'Unknown error')}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    """Run all tests"""
    print("🚀 Rate Limiting Test Suite")
    print("=" * 50)
    
    # Test prediction endpoint
    test_prediction_endpoint()
    
    # Wait a bit between requests
    time.sleep(2)
    
    # Test trading endpoint
    test_trading_endpoint()
    
    print("\n" + "=" * 50)
    print("✅ Rate limiting tests completed!")
    print("\n💡 Note: If you see rate limiting errors, the demo data fallback should activate.")

if __name__ == "__main__":
    main()
