# Complete Guide: Stock Market Price Prediction Software using AI/ML

## Table of Contents
1. [Introduction & Important Disclaimers](#introduction)
2. [Project Architecture](#architecture)
3. [Data Collection & Preparation](#data)
4. [Feature Engineering](#features)
5. [ML Models for Price Prediction](#models)
6. [Implementation Guide](#implementation)
7. [Evaluation & Validation](#evaluation)
8. [Deployment](#deployment)

---

## Introduction & Important Disclaimers {#introduction}

### Critical Warnings ⚠️
- **Markets are complex**: Historical patterns don't guarantee future results
- **No guarantee of accuracy**: Even the best models fail in unprecedented market conditions
- **Use cautiously**: Never invest based solely on model predictions
- **Risk management**: Always implement stop losses and diversification
- **Regulatory compliance**: Ensure your software complies with financial regulations in your jurisdiction

### What This Software Can Do
✅ Identify trends and patterns from historical data
✅ Estimate price ranges with confidence intervals
✅ Provide probability-based predictions, not certainties
✅ Help in analytical decision-making (not trading automation)

### What It Cannot Do
❌ Predict black swan events
❌ Account for unpredictable geopolitical events
❌ Guarantee profitable trades
❌ Replace human analysis and risk management

---

## Project Architecture {#architecture}

```
Stock Market Prediction System
│
├── Data Pipeline
│   ├── Historical Data Collection (Yahoo Finance, Alpha Vantage, IEX)
│   ├── Data Cleaning & Validation
│   ├── Feature Engineering
│   └── Data Normalization
│
├── ML Components
│   ├── Time Series Forecasting Models
│   ├── Regression Models for Price Targets
│   ├── Classification Models (Up/Down/Stable)
│   └── Ensemble Methods
│
├── Backend API
│   ├── FastAPI/Flask Server
│   ├── Model Serving Layer
│   ├── Database (PostgreSQL/MongoDB)
│   └── Caching Layer (Redis)
│
├── Frontend
│   ├── Web Dashboard (React/Vue)
│   ├── Visualization (Plotly/Matplotlib)
│   └── Alert System
│
└── Monitoring & Logging
    ├── Model Performance Tracking
    ├── Prediction Accuracy Metrics
    └── Error Logging & Alerts
```

---

## Data Collection & Preparation {#data}

### Step 1: Data Sources

**Free/Low-Cost Options:**
```python
# 1. yfinance - Most popular for stock data
pip install yfinance

import yfinance as yf
import pandas as pd

# Download historical data
data = yf.download('RELIANCE.NS', start='2019-01-01', end='2024-01-01')
# Columns: Open, High, Low, Close, Adj Close, Volume

# 2. Alpha Vantage - Real-time and historical
pip install alpha_vantage

from alpha_vantage.timeseries import TimeSeries
ts = TimeSeries(key='YOUR_API_KEY', output_format='pandas')
data, meta_data = ts.get_daily(symbol='IBM', outputsize='full')

# 3. Finnhub - Comprehensive financial data
pip install finnhub-python

import finnhub
finnhub_client = finnhub.Client(api_key="YOUR_API_KEY")
candles = finnhub_client.stock_candle('AAPL', 'D', 1609459200, 1640908800)
```

### Step 2: Data Exploration & Cleaning

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = yf.download('INFY', start='2019-01-01', end='2024-01-01')

# Check data structure
print(df.head())
print(df.info())
print(df.describe())

# Handle missing values
df = df.dropna()  # Remove rows with NaN
# Or interpolate: df = df.interpolate(method='linear')

# Remove duplicates
df = df[~df.index.duplicated(keep='first')]

# Detect outliers using IQR method
Q1 = df['Close'].quantile(0.25)
Q3 = df['Close'].quantile(0.75)
IQR = Q3 - Q1
df = df[~((df['Close'] < (Q1 - 3 * IQR)) | (df['Close'] > (Q3 + 3 * IQR)))]

# Visualize
plt.figure(figsize=(12, 6))
plt.plot(df['Close'])
plt.title('Stock Price Over Time')
plt.xlabel('Date')
plt.ylabel('Price')
plt.show()
```

### Step 3: Train-Test Split (Time Series)

```python
# IMPORTANT: Never shuffle time series data!

# 80-20 split
train_size = int(len(df) * 0.8)
train_data = df[:train_size]
test_data = df[train_size:]

print(f"Train period: {train_data.index[0]} to {train_data.index[-1]}")
print(f"Test period: {test_data.index[0]} to {test_data.index[-1]}")

# For validation: use walk-forward analysis
# Split into multiple folds without shuffling
```

---

## Feature Engineering {#features}

### Step 1: Technical Indicators

```python
import ta  # Technical Analysis library
# pip install ta

def create_features(df):
    df = df.copy()
    
    # Price-based features
    df['Returns'] = df['Close'].pct_change()
    df['Log_Returns'] = np.log(df['Close'] / df['Close'].shift(1))
    
    # Volatility
    df['Volatility_20'] = df['Returns'].rolling(window=20).std()
    df['Volatility_50'] = df['Returns'].rolling(window=50).std()
    
    # Moving Averages
    df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
    df['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
    df['SMA_200'] = ta.trend.sma_indicator(df['Close'], window=200)
    df['EMA_20'] = ta.trend.ema_indicator(df['Close'], window=20)
    
    # Momentum
    df['RSI'] = ta.momentum.rsi(df['Close'], window=14)  # 0-100
    df['MACD'] = ta.trend.macd_diff(df['Close'])
    
    # Bollinger Bands
    bb = ta.volatility.BollingerBands(df['Close'], window=20, window_dev=2)
    df['BB_High'] = bb.bollinger_hband()
    df['BB_Low'] = bb.bollinger_lband()
    df['BB_Position'] = (df['Close'] - df['BB_Low']) / (df['BB_High'] - df['BB_Low'])
    
    # Volume-based
    df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
    df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
    
    # ATR (Average True Range)
    df['ATR'] = ta.volatility.average_true_range(df['High'], df['Low'], df['Close'], window=14)
    
    # Rate of Change
    df['ROC'] = df['Close'].pct_change(periods=12)
    
    # Lag features (historical prices)
    for lag in [1, 2, 5, 10]:
        df[f'Close_Lag_{lag}'] = df['Close'].shift(lag)
        df[f'Volume_Lag_{lag}'] = df['Volume'].shift(lag)
    
    # Remove NaN values created by rolling windows
    df = df.dropna()
    
    return df

df_features = create_features(df)
print(df_features.head())
```

### Step 2: Target Variable Engineering

```python
def create_target(df, days_ahead=5):
    """
    Create target variables for prediction
    """
    df = df.copy()
    
    # Target 1: Future price (regression)
    df['Future_Close'] = df['Close'].shift(-days_ahead)
    
    # Target 2: Price change (regression)
    df['Price_Change'] = df['Future_Close'] - df['Close']
    df['Pct_Change'] = (df['Price_Change'] / df['Close']) * 100
    
    # Target 3: Direction (classification)
    df['Direction'] = (df['Price_Change'] > 0).astype(int)  # 1: Up, 0: Down
    
    # Target 4: Target price range
    df['Min_Next_Days'] = df['Close'].shift(-days_ahead).rolling(window=days_ahead).min()
    df['Max_Next_Days'] = df['Close'].shift(-days_ahead).rolling(window=days_ahead).max()
    
    # Remove rows where future data doesn't exist
    df = df[:-days_ahead]
    
    return df

df_with_targets = create_target(df_features, days_ahead=5)
print(df_with_targets[['Close', 'Future_Close', 'Price_Change', 'Direction']].head())
```

### Step 3: Feature Normalization

```python
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# For regression models
scaler = StandardScaler()
X_columns = [col for col in df_with_targets.columns if col not in 
             ['Close', 'Future_Close', 'Price_Change', 'Pct_Change', 
              'Direction', 'Min_Next_Days', 'Max_Next_Days', 'High', 'Low', 'Open', 'Volume']]

X = df_with_targets[X_columns].values
X_scaled = scaler.fit_transform(X)

# For LSTM/RNN models, use MinMaxScaler (0-1 range)
minmax_scaler = MinMaxScaler(feature_range=(0, 1))
X_normalized = minmax_scaler.fit_transform(df_with_targets[X_columns].values)
```

---

## ML Models for Price Prediction {#models}

### Model 1: LSTM (Long Short-Term Memory) - Best for Time Series

```python
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

def create_lstm_model(input_shape):
    """
    LSTM model for stock price prediction
    input_shape: (sequence_length, num_features)
    """
    model = Sequential([
        LSTM(units=50, activation='relu', return_sequences=True, 
             input_shape=input_shape),
        Dropout(0.2),
        LSTM(units=50, activation='relu', return_sequences=True),
        Dropout(0.2),
        LSTM(units=50, activation='relu'),
        Dropout(0.2),
        Dense(units=25, activation='relu'),
        Dense(units=1)  # Output: predicted price
    ])
    
    model.compile(optimizer='adam', loss='mean_squared_error', 
                  metrics=['mae', 'mape'])
    return model

# Prepare sequences for LSTM
def create_sequences(data, seq_length=60):
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i:i+seq_length])
        y.append(data[i+seq_length, 0])  # Close price
    return np.array(X), np.array(y)

# Create sequences
seq_length = 60  # Use 60 days to predict next day
X_seq, y_seq = create_sequences(X_normalized, seq_length)

# Split data
train_size = int(len(X_seq) * 0.8)
X_train, X_test = X_seq[:train_size], X_seq[train_size:]
y_train, y_test = y_seq[:train_size], y_seq[train_size:]

# Train model
lstm_model = create_lstm_model((seq_length, X_normalized.shape[1]))
history = lstm_model.fit(X_train, y_train, epochs=50, batch_size=32, 
                         validation_split=0.2, verbose=1)

# Predict
y_pred_lstm = lstm_model.predict(X_test)
```

### Model 2: Gradient Boosting (XGBoost)

```python
import xgboost as xgb
from sklearn.metrics import mean_squared_error, r2_score

# Prepare data
X_train = X_scaled[:train_size]
y_train = df_with_targets['Price_Change'].values[:train_size]
X_test = X_scaled[train_size:]
y_test = df_with_targets['Price_Change'].values[train_size:]

# Create and train model
xgb_model = xgb.XGBRegressor(
    n_estimators=100,
    max_depth=5,
    learning_rate=0.1,
    random_state=42,
    subsample=0.8,
    colsample_bytree=0.8
)

xgb_model.fit(X_train, y_train, 
              eval_set=[(X_test, y_test)],
              early_stopping_rounds=10,
              verbose=10)

# Predict
y_pred_xgb = xgb_model.predict(X_test)

# Feature importance
print("Top 10 Important Features:")
feature_importance = xgb_model.feature_importances_
top_indices = np.argsort(feature_importance)[-10:]
for idx in reversed(top_indices):
    print(f"{X_columns[idx]}: {feature_importance[idx]:.4f}")
```

### Model 3: ARIMA (AutoRegressive Integrated Moving Average)

```python
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

# ARIMA typically works on univariate data (Close price only)
close_prices = df['Close'].values

# Find optimal parameters (p, d, q)
# This is automatic ARIMA
from auto_arima import auto_arima

auto_model = auto_arima(close_prices[:train_size], 
                        seasonal=True, 
                        stepwise=True,
                        trace=True)

# Train ARIMA
arima_model = ARIMA(close_prices[:train_size], order=auto_model.order)
arima_fit = arima_model.fit()

# Forecast
forecast_steps = len(close_prices[train_size:])
arima_forecast = arima_fit.get_forecast(steps=forecast_steps)
arima_pred = arima_forecast.predicted_mean.values
arima_ci = arima_forecast.conf_int()  # Confidence intervals!

print("ARIMA Confidence Intervals (95%):")
print(arima_ci.head())
```

### Model 4: Random Forest (Classification)

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# For predicting direction (Up/Down)
rf_model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, (y_train > 0).astype(int))
y_pred_direction = rf_model.predict(X_test)

# Evaluate
print(classification_report((y_test > 0).astype(int), y_pred_direction))
print("Confusion Matrix:\n", confusion_matrix((y_test > 0).astype(int), y_pred_direction))
```

### Model 5: Ensemble Model (Combining Multiple Models)

```python
from sklearn.linear_model import LinearRegression

# Combine predictions from multiple models
def ensemble_predict(lstm_pred, xgb_pred, arima_pred, weights=[0.4, 0.4, 0.2]):
    """
    Weighted ensemble of multiple models
    """
    # Ensure same shape
    min_len = min(len(lstm_pred), len(xgb_pred), len(arima_pred))
    
    ensemble_pred = (weights[0] * lstm_pred[:min_len] + 
                     weights[1] * xgb_pred[:min_len] + 
                     weights[2] * arima_pred[:min_len])
    
    return ensemble_pred

ensemble_predictions = ensemble_predict(y_pred_lstm, y_pred_xgb, arima_pred)
```

---

## Implementation Guide {#implementation}

### Complete Working Example

```python
# pip install yfinance ta scikit-learn tensorflow xgboost pandas numpy matplotlib

import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.metrics import mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt

class StockPricePredictor:
    def __init__(self, stock_symbol, start_date='2019-01-01', end_date='2024-01-01'):
        self.symbol = stock_symbol
        self.start_date = start_date
        self.end_date = end_date
        self.df = None
        self.model = None
        self.scaler = None
        self.minmax_scaler = None
        
    def download_data(self):
        """Download historical data"""
        print(f"Downloading data for {self.symbol}...")
        self.df = yf.download(self.symbol, start=self.start_date, 
                              end=self.end_date, progress=False)
        self.df = self.df.dropna()
        return self.df
    
    def create_features(self, days_ahead=5):
        """Create technical indicators and features"""
        print("Creating features...")
        import ta
        
        df = self.df.copy()
        
        # Technical indicators
        df['Returns'] = df['Close'].pct_change()
        df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
        df['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
        df['RSI'] = ta.momentum.rsi(df['Close'], window=14)
        df['MACD'] = ta.trend.macd_diff(df['Close'])
        df['ATR'] = ta.volatility.average_true_range(df['High'], df['Low'], 
                                                      df['Close'], window=14)
        
        # Volume indicators
        df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
        
        # Target variable
        df['Future_Close'] = df['Close'].shift(-days_ahead)
        df['Target'] = df['Future_Close'] - df['Close']
        
        # Lag features
        for lag in [1, 2, 5]:
            df[f'Close_Lag_{lag}'] = df['Close'].shift(lag)
        
        df = df.dropna()
        self.df = df
        return df
    
    def prepare_data(self, test_size=0.2):
        """Prepare and normalize data"""
        print("Preparing data...")
        
        # Features and target
        feature_cols = [col for col in self.df.columns if col not in 
                       ['Close', 'Future_Close', 'Target', 'Open', 'High', 'Low']]
        X = self.df[feature_cols].values
        y = self.df['Target'].values
        
        # Normalize
        self.scaler = StandardScaler()
        self.minmax_scaler = MinMaxScaler(feature_range=(0, 1))
        
        X_scaled = self.scaler.fit_transform(X)
        X_normalized = self.minmax_scaler.fit_transform(X_scaled)
        
        # Train-test split
        train_size = int(len(X_normalized) * (1 - test_size))
        
        self.X_train = X_normalized[:train_size]
        self.X_test = X_normalized[train_size:]
        self.y_train = y[:train_size]
        self.y_test = y[train_size:]
        self.feature_cols = feature_cols
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def create_lstm_sequences(self, seq_length=60):
        """Create sequences for LSTM"""
        X_train_seq, y_train_seq = [], []
        X_test_seq, y_test_seq = [], []
        
        for i in range(len(self.X_train) - seq_length):
            X_train_seq.append(self.X_train[i:i+seq_length])
            y_train_seq.append(self.y_train[i+seq_length])
        
        for i in range(len(self.X_test) - seq_length):
            X_test_seq.append(self.X_test[i:i+seq_length])
            y_test_seq.append(self.y_test[i+seq_length])
        
        return (np.array(X_train_seq), np.array(y_train_seq),
                np.array(X_test_seq), np.array(y_test_seq))
    
    def build_and_train_lstm(self, seq_length=60, epochs=50):
        """Build and train LSTM model"""
        print("Building and training LSTM model...")
        
        X_train_seq, y_train_seq, X_test_seq, y_test_seq = \
            self.create_lstm_sequences(seq_length)
        
        # Build model
        self.model = Sequential([
            LSTM(units=50, activation='relu', return_sequences=True,
                 input_shape=(seq_length, X_train_seq.shape[2])),
            Dropout(0.2),
            LSTM(units=50, activation='relu'),
            Dropout(0.2),
            Dense(units=25, activation='relu'),
            Dense(units=1)
        ])
        
        self.model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        # Train
        history = self.model.fit(X_train_seq, y_train_seq, epochs=epochs,
                                batch_size=32, validation_split=0.2, verbose=1)
        
        # Evaluate
        train_loss = self.model.evaluate(X_train_seq, y_train_seq, verbose=0)
        test_loss = self.model.evaluate(X_test_seq, y_test_seq, verbose=0)
        
        print(f"Train Loss: {train_loss[0]:.6f}")
        print(f"Test Loss: {test_loss[0]:.6f}")
        
        return history
    
    def predict_next_price(self, days=5):
        """Predict price for next 5 days"""
        if self.model is None:
            raise ValueError("Model not trained. Call build_and_train_lstm first.")
        
        # Use last 60 days for prediction
        last_sequence = self.X_train[-60:].reshape(1, 60, self.X_train.shape[2])
        
        predictions = []
        current_seq = last_sequence.copy()
        
        for _ in range(days):
            next_pred = self.model.predict(current_seq, verbose=0)[0][0]
            predictions.append(next_pred)
            
            # Update sequence (simplified)
            current_seq = np.roll(current_seq, -1, axis=1)
        
        current_price = self.df['Close'].iloc[-1]
        
        results = []
        for i, pred in enumerate(predictions):
            target_price = current_price + pred
            results.append({
                'Day': i + 1,
                'Current_Price': current_price,
                'Predicted_Target': target_price,
                'Expected_Change': pred,
                'Expected_Change_Pct': (pred / current_price) * 100
            })
        
        return pd.DataFrame(results)

# Usage
if __name__ == "__main__":
    predictor = StockPricePredictor('RELIANCE.NS', start_date='2020-01-01')
    predictor.download_data()
    predictor.create_features(days_ahead=5)
    predictor.prepare_data()
    predictor.build_and_train_lstm(epochs=20)
    
    predictions = predictor.predict_next_price(days=5)
    print("\n5-Day Price Predictions:")
    print(predictions)
```

---

## Evaluation & Validation {#evaluation}

### Key Metrics

```python
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error, r2_score

def evaluate_model(y_true, y_pred):
    """
    Calculate evaluation metrics
    """
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_true, y_pred)
    mape = mean_absolute_percentage_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    
    print(f"MSE: {mse:.6f}")
    print(f"RMSE: {rmse:.6f}")
    print(f"MAE: {mae:.6f}")
    print(f"MAPE: {mape:.2f}%")
    print(f"R² Score: {r2:.4f}")
    
    return {'MSE': mse, 'RMSE': rmse, 'MAE': mae, 'MAPE': mape, 'R2': r2}

# Evaluate
metrics = evaluate_model(y_test, y_pred_lstm)

# Visualization
plt.figure(figsize=(14, 6))
plt.plot(y_test, label='Actual', color='blue')
plt.plot(y_pred_lstm, label='Predicted', color='red', alpha=0.7)
plt.legend()
plt.title('Price Change Prediction')
plt.xlabel('Days')
plt.ylabel('Price Change ($)')
plt.grid(True)
plt.show()
```

### Walk-Forward Validation (Important for Time Series!)

```python
def walk_forward_validation(df, n_splits=5):
    """
    Time series cross-validation without shuffling
    """
    total_size = len(df)
    split_size = total_size // n_splits
    
    scores = []
    
    for i in range(n_splits):
        # Training data expands with each fold
        train_end = split_size * (i + 1)
        test_end = train_end + split_size if i < n_splits - 1 else total_size
        
        train_data = df[:train_end]
        test_data = df[train_end:test_end]
        
        # Train model on train_data
        # Test on test_data
        # Record scores
        
        print(f"Fold {i+1}: Train {len(train_data)} samples, Test {len(test_data)} samples")
    
    return scores
```

---

## Deployment {#deployment}

### Backend API (FastAPI)

```python
# pip install fastapi uvicorn

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pickle

app = FastAPI(title="Stock Price Predictor API")

# Load trained model
with open('trained_model.pkl', 'rb') as f:
    model = pickle.load(f)

class PredictionRequest(BaseModel):
    stock_symbol: str
    days_ahead: int = 5
    confidence_level: float = 0.95

class PredictionResponse(BaseModel):
    symbol: str
    current_price: float
    predictions: list
    confidence_interval: list

@app.post("/predict")
async def predict(request: PredictionRequest):
    try:
        # Get data
        data = yf.download(request.stock_symbol, period='1y')
        
        # Preprocess and predict
        current_price = data['Close'].iloc[-1]
        prediction = model.predict(data)
        
        return PredictionResponse(
            symbol=request.stock_symbol,
            current_price=current_price,
            predictions=prediction.tolist(),
            confidence_interval=[prediction - 2*std, prediction + 2*std]
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy"}

# Run: uvicorn main:app --reload
```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### React Frontend Component

```jsx
import React, { useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

function PricePredictor() {
  const [symbol, setSymbol] = useState('AAPL');
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(false);

  const handlePredict = async () => {
    setLoading(true);
    try {
      const response = await axios.post('/api/predict', {
        stock_symbol: symbol,
        days_ahead: 5
      });
      setPredictions(response.data.predictions);
    } catch (error) {
      console.error('Prediction failed:', error);
    }
    setLoading(false);
  };

  return (
    <div className="predictor-container">
      <h1>Stock Price Predictor</h1>
      <input 
        value={symbol} 
        onChange={(e) => setSymbol(e.target.value)}
        placeholder="Enter stock symbol"
      />
      <button onClick={handlePredict} disabled={loading}>
        {loading ? 'Predicting...' : 'Predict'}
      </button>
      
      {predictions.length > 0 && (
        <LineChart width={600} height={300} data={predictions}>
          <CartesianGrid />
          <XAxis dataKey="day" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="predicted_price" stroke="#8884d8" />
          <Line type="monotone" dataKey="confidence_high" stroke="#82ca9d" strokeDasharray="5 5" />
          <Line type="monotone" dataKey="confidence_low" stroke="#ffc658" strokeDasharray="5 5" />
        </LineChart>
      )}
    </div>
  );
}

export default PricePredictor;
```

---

## Advanced Topics

### 1. Handling Multiple Time Horizons

```python
# Predict different timeframes simultaneously
def multi_horizon_prediction(data, horizons=[1, 5, 10]):
    """
    Predict prices at 1 day, 5 days, 10 days ahead
    """
    targets = {}
    models = {}
    
    for horizon in horizons:
        y = data['Close'].shift(-horizon)
        # Train separate model for each horizon
        models[horizon] = train_model(data, y)
        targets[horizon] = y
    
    return models, targets
```

### 2. Handling Market Regimes

```python
# Detect bull/bear markets
def detect_market_regime(returns, window=60):
    """
    Classify into bull, bear, or sideways market
    """
    sma = returns.rolling(window=window).mean()
    regime = np.where(sma > 0, 'BULL', np.where(sma < 0, 'BEAR', 'SIDEWAYS'))
    return regime
```

### 3. Monte Carlo Simulation

```python
def monte_carlo_simulation(returns, days=30, simulations=1000):
    """
    Simulate possible price paths
    """
    mean_return = returns.mean()
    std_return = returns.std()
    
    simulated_paths = np.zeros((simulations, days))
    current_price = returns.iloc[-1]
    
    for sim in range(simulations):
        for day in range(days):
            random_return = np.random.normal(mean_return, std_return)
            current_price = current_price * (1 + random_return)
            simulated_paths[sim, day] = current_price
    
    # Calculate statistics
    percentiles = np.percentile(simulated_paths, [5, 25, 50, 75, 95], axis=0)
    
    return simulated_paths, percentiles
```

---

## Deployment Checklist

- [ ] Backtest model on historical data
- [ ] Validate predictions on out-of-sample data
- [ ] Implement comprehensive error handling
- [ ] Set up monitoring and alerting
- [ ] Create audit trail for predictions
- [ ] Implement risk controls
- [ ] Use confidence intervals, not point estimates
- [ ] Regular retraining (weekly/monthly)
- [ ] Version control for models
- [ ] Comply with financial regulations
- [ ] Document assumptions and limitations
- [ ] Add disclaimer about prediction uncertainty

---

## Important Reminders

⚠️ **This tool should be used as an analytical aid, not for automated trading**
⚠️ **Always use stop losses and risk management**
⚠️ **Market conditions change; models need regular retraining**
⚠️ **Past performance doesn't guarantee future results**
⚠️ **Consult financial advisors before making trading decisions**

---

## Resources

- **TensorFlow/Keras**: https://www.tensorflow.org/
- **XGBoost**: https://xgboost.readthedocs.io/
- **Statsmodels**: https://www.statsmodels.org/
- **TA-Lib**: https://github.com/mrjbq7/ta-lib
- **yfinance**: https://github.com/ranaroussi/yfinance
- **Quantopian**: https://learn.quantopian.com/ (Educational)

