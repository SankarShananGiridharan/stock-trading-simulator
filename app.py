from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import json
import os
import time
import random
from models.lstm_model import StockPredictor
from trading.portfolio import Portfolio
from trading.simulator import TradingSimulator
from demo_data import generate_demo_stock_data, generate_demo_predictions

app = Flask(__name__)

# Global variables for the simulator
predictor = None
simulator = None
current_data = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    global predictor, current_data
    
    data = request.get_json()
    symbol = data.get('symbol', 'AAPL')
    days = int(data.get('days', 30))
    
    try:
        # Add small delay to avoid rate limiting
        time.sleep(random.uniform(0.5, 1.5))
        
        # Fetch stock data with retry logic
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)  # 1 year of data
        
        stock = yf.Ticker(symbol)
        
        # Try to fetch data with retries
        max_retries = 3
        for attempt in range(max_retries):
            try:
                hist = stock.history(start=start_date, end=end_date)
                if not hist.empty:
                    break
                elif attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    return jsonify({'error': 'No data found for symbol after retries'}), 400
            except Exception as e:
                if "rate limit" in str(e).lower() or "too many requests" in str(e).lower():
                    if attempt < max_retries - 1:
                        wait_time = (2 ** attempt) + random.uniform(1, 3)
                        time.sleep(wait_time)
                        continue
                    else:
                        # Use demo data as fallback when rate limited
                        print(f"Rate limited for {symbol}, using demo data...")
                        hist = generate_demo_stock_data(symbol, 365)
                        if hist.empty:
                            return jsonify({'error': 'Rate limited and demo data generation failed'}), 429
                        is_demo = True
                        break
                else:
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
                    else:
                        return jsonify({'error': f'Failed to fetch data: {str(e)}'}), 500
        
        if hist.empty:
            return jsonify({'error': 'No data found for symbol'}), 400
        
        # Prepare data for prediction
        current_data = hist['Close'].values.reshape(-1, 1)
        
        # Initialize predictor if not exists
        if predictor is None:
            predictor = StockPredictor()
            predictor.load_model()  # Load pre-trained model or train new one
        
        # Make prediction
        predictions = predictor.predict(current_data, days)
        
        # Prepare response data
        dates = pd.date_range(start=end_date, periods=days+1, freq='D')[1:]
        actual_prices = hist['Close'].tail(30).tolist()
        predicted_prices = predictions.flatten().tolist()
        
        # Check if we used demo data (set flag when using fallback)
        is_demo = False
        
        return jsonify({
            'symbol': symbol,
            'actual_prices': actual_prices,
            'predicted_prices': predicted_prices,
            'dates': [d.strftime('%Y-%m-%d') for d in dates],
            'current_price': float(hist['Close'].iloc[-1]),
            'is_demo': is_demo,
            'demo_warning': 'Using demo data due to API rate limiting' if is_demo else None
        })
        
    except Exception as e:
        error_msg = str(e)
        if "rate limit" in error_msg.lower() or "too many requests" in error_msg.lower():
            return jsonify({'error': 'Rate limited. Please try again in a few minutes.'}), 429
        else:
            return jsonify({'error': f'Prediction failed: {error_msg}'}), 500

@app.route('/simulate', methods=['POST'])
def simulate():
    global simulator
    
    data = request.get_json()
    symbol = data.get('symbol', 'AAPL')
    initial_balance = float(data.get('initial_balance', 10000))
    action = data.get('action')  # 'buy' or 'sell'
    quantity = int(data.get('quantity', 1))
    
    try:
        # Initialize simulator if not exists
        if simulator is None:
            simulator = TradingSimulator(initial_balance)
        
        # Handle reset action
        if action == 'reset':
            simulator = TradingSimulator(initial_balance)
            return jsonify({
                'success': True,
                'portfolio': simulator.get_portfolio_summary(),
                'message': f'Portfolio reset with ${initial_balance:,.2f}'
            })
        
        # Add small delay to avoid rate limiting
        time.sleep(random.uniform(0.3, 0.8))
        
        # Get current price with retry logic
        stock = yf.Ticker(symbol)
        max_retries = 3
        current_price = None
        
        for attempt in range(max_retries):
            try:
                hist = stock.history(period='1d')
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    break
                elif attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                else:
                    return jsonify({'error': 'Could not fetch current price'}), 400
            except Exception as e:
                if "rate limit" in str(e).lower() or "too many requests" in str(e).lower():
                    if attempt < max_retries - 1:
                        wait_time = (2 ** attempt) + random.uniform(1, 2)
                        time.sleep(wait_time)
                        continue
                    else:
                        return jsonify({'error': 'Rate limited. Please try again in a few minutes.'}), 429
                else:
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
                    else:
                        return jsonify({'error': f'Failed to fetch price: {str(e)}'}), 500
        
        if current_price is None:
            return jsonify({'error': 'Could not fetch current price'}), 400
        
        # Execute trade
        if action == 'buy':
            result = simulator.buy_stock(symbol, quantity, current_price)
        elif action == 'sell':
            result = simulator.sell_stock(symbol, quantity, current_price)
        else:
            return jsonify({'error': 'Invalid action'}), 400
        
        if result['success']:
            return jsonify({
                'success': True,
                'portfolio': simulator.get_portfolio_summary(),
                'message': result['message']
            })
        else:
            return jsonify({'error': result['message']}), 400
            
    except Exception as e:
        error_msg = str(e)
        if "rate limit" in error_msg.lower() or "too many requests" in error_msg.lower():
            return jsonify({'error': 'Rate limited. Please try again in a few minutes.'}), 429
        else:
            return jsonify({'error': f'Trading failed: {error_msg}'}), 500

@app.route('/portfolio')
def get_portfolio():
    global simulator
    
    if simulator is None:
        return jsonify({'error': 'Simulator not initialized'}), 400
    
    return jsonify(simulator.get_portfolio_summary())

if __name__ == '__main__':
    app.run(debug=True)
