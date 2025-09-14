import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import MinMaxScaler
import os
import joblib

class StockPredictor:
    def __init__(self, sequence_length=60):
        self.sequence_length = sequence_length
        self.scaler = MinMaxScaler()
        self.model = None
        self.is_trained = False
        
    def prepare_data(self, data):
        """Prepare data for LSTM training/prediction"""
        # Scale the data
        scaled_data = self.scaler.fit_transform(data)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i, 0])
            y.append(scaled_data[i, 0])
        
        return np.array(X), np.array(y)
    
    def build_model(self, input_shape):
        """Build LSTM model architecture"""
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            LSTM(50),
            Dropout(0.2),
            Dense(1)
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
        return model
    
    def train(self, data, epochs=100, batch_size=32):
        """Train the LSTM model"""
        X, y = self.prepare_data(data)
        
        # Reshape for LSTM input
        X = X.reshape((X.shape[0], X.shape[1], 1))
        
        # Split data
        split = int(0.8 * len(X))
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Build and train model
        self.model = self.build_model((X.shape[1], 1))
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=(X_test, y_test),
            verbose=1
        )
        
        self.is_trained = True
        
        # Save model and scaler
        self.save_model()
        
        return history
    
    def predict(self, data, days=30):
        """Make predictions for the next 'days' days"""
        if not self.is_trained:
            # Train a quick model if not trained
            self.train(data, epochs=50)
        
        # Use last sequence_length data points for prediction
        last_sequence = data[-self.sequence_length:].reshape(1, self.sequence_length, 1)
        last_sequence_scaled = self.scaler.transform(last_sequence.reshape(-1, 1)).reshape(1, self.sequence_length, 1)
        
        predictions = []
        current_sequence = last_sequence_scaled.copy()
        
        for _ in range(days):
            # Predict next value
            next_pred = self.model.predict(current_sequence, verbose=0)
            predictions.append(next_pred[0, 0])
            
            # Update sequence for next prediction
            current_sequence = np.roll(current_sequence, -1, axis=1)
            current_sequence[0, -1, 0] = next_pred[0, 0]
        
        # Inverse transform predictions
        predictions = np.array(predictions).reshape(-1, 1)
        predictions = self.scaler.inverse_transform(predictions)
        
        return predictions
    
    def save_model(self):
        """Save the trained model and scaler"""
        os.makedirs('models/saved', exist_ok=True)
        if self.model:
            self.model.save('models/saved/lstm_model.h5')
        joblib.dump(self.scaler, 'models/saved/scaler.pkl')
    
    def load_model(self):
        """Load pre-trained model and scaler"""
        try:
            if os.path.exists('models/saved/lstm_model.h5'):
                self.model = load_model('models/saved/lstm_model.h5')
                self.scaler = joblib.load('models/saved/scaler.pkl')
                self.is_trained = True
            else:
                # If no saved model exists, we'll train when needed
                self.is_trained = False
        except Exception as e:
            print(f"Error loading model: {e}")
            self.is_trained = False
