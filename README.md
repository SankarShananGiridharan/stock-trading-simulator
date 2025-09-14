# Stock Trading Simulator

A comprehensive stock trading simulator with AI-powered price prediction using LSTM neural networks and portfolio management capabilities.

## Features

- **AI Price Prediction**: Uses LSTM neural networks to predict stock prices
- **Real-time Trading Simulation**: Buy and sell stocks with virtual money
- **Portfolio Management**: Track holdings, gains/losses, and performance
- **Interactive Web Interface**: Modern, responsive UI for easy trading
- **Real-time Data**: Fetches live stock data using Yahoo Finance API

## Installation

1. Clone or download this repository
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask application:
```bash
python app.py
```

2. Open your web browser and go to `http://localhost:5000`

3. Use the interface to:
   - Enter a stock symbol (e.g., AAPL, GOOGL, MSFT)
   - Select prediction timeframe (7-60 days)
   - Click "Predict Price" to see AI predictions
   - Set initial balance and buy/sell stocks
   - Monitor your portfolio performance

## How It Works

### Price Prediction
- Uses LSTM (Long Short-Term Memory) neural networks
- Trains on historical stock data
- Predicts future prices based on patterns in past data
- Automatically scales and preprocesses data

### Trading Simulation
- Virtual portfolio with configurable initial balance
- Real-time stock price fetching
- Transaction history tracking
- Performance metrics calculation

## File Structure

```
stock-trading-simulator/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── models/
│   ├── __init__.py
│   └── lstm_model.py     # LSTM prediction model
├── trading/
│   ├── __init__.py
│   ├── portfolio.py      # Portfolio management
│   └── simulator.py      # Trading simulation logic
├── templates/
│   └── index.html        # Web interface
└── README.md
```

## Dependencies

- Flask: Web framework
- TensorFlow: LSTM neural network implementation
- pandas: Data manipulation
- numpy: Numerical computing
- yfinance: Stock data fetching
- scikit-learn: Data preprocessing
- matplotlib/plotly: Data visualization

## Notes

- The LSTM model will train automatically on first use
- Model weights are saved for faster subsequent predictions
- All trading is simulated - no real money is involved
- Stock data is fetched from Yahoo Finance (free tier)

## Customization

You can modify:
- LSTM model architecture in `models/lstm_model.py`
- Trading rules in `trading/simulator.py`
- UI styling in `templates/index.html`
- Prediction parameters in the web interface

## Troubleshooting

- Ensure all dependencies are installed correctly
- Check internet connection for stock data fetching
- Verify Python version compatibility (3.7+)
- Check console for error messages

## Example Output
<img width="1470" height="956" alt="Screenshot 2025-09-14 at 3 43 40 PM" src="https://github.com/user-attachments/assets/e5afbb0e-7e25-4fee-a7af-5f354ec3e1fc" />



