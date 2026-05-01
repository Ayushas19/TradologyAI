
import sqlite3
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import pickle
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from config import *
from data_manager import DataManager

class StockPredictor:

    def __init__(self):
        self.model = None
        self.scaler = None
        self.data_manager = DataManager()
        self.feature_columns = [
            'sma_20', 'sma_50', 'sma_200', 'ema_20', 'rsi', 'macd',
            'bb_high', 'bb_low', 'atr', 'volume_ratio'
        ]

    def train_model(self, symbol, days_ahead=5):

        print(f"\n🤖 Training model for {symbol}...")
        print(f"   Prediction horizon: {days_ahead} days ahead")

        df = self.data_manager.get_stock_data(symbol, days=500)

        conn = sqlite3.connect(DB_NAME)
        features_df = pd.read_sql_query(
            f'SELECT * FROM features WHERE symbol = "{symbol}" ORDER BY date',
            conn
        )
        conn.close()

        df = df.merge(features_df[['date', 'sma_20', 'sma_50', 'sma_200',
                                     'ema_20', 'rsi', 'macd', 'bb_high',
                                     'bb_low', 'atr', 'volume_ratio']],
                     on='date', how='inner')

        df['future_close'] = df['close'].shift(-days_ahead)
        df['target'] = df['future_close'] - df['close']

        df = df.dropna()

        X = df[self.feature_columns].values
        y = df['target'].values

        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        train_size = int(len(X_scaled) * 0.8)
        X_train = X_scaled[:train_size]
        y_train = y[:train_size]
        X_test = X_scaled[train_size:]
        y_test = y[train_size:]

        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            random_state=42
        )

        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"   MSE: {mse:.2f}")
        print(f"   R² Score: {r2:.4f}")

        return self.model, self.scaler

    def predict_next_price(self, symbol, days_ahead=5):

        conn = sqlite3.connect(DB_NAME)

        query =

        latest = pd.read_sql_query(query, conn, params=(symbol,))
        conn.close()

        if latest.empty:
            return None

        features = latest[self.feature_columns].values
        features_scaled = self.scaler.transform(features)

        prediction = self.model.predict(features_scaled)[0]

        current_price = latest['close'].iloc[0]
        target_price = current_price + prediction
        change_pct = (prediction / current_price) * 100

        return {
            'symbol': symbol,
            'current_price': round(current_price, 2),
            'predicted_change': round(prediction, 2),
            'target_price': round(target_price, 2),
            'change_pct': round(change_pct, 2),
            'days_ahead': days_ahead,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def save_model(self, filepath=MODEL_PATH):

        with open(filepath, 'wb') as f:
            pickle.dump({'model': self.model, 'scaler': self.scaler}, f)
        logger.info(f"Model saved to {filepath}")

    def load_model(self, filepath=MODEL_PATH):

        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.scaler = data['scaler']
        logger.info(f"Model loaded from {filepath}")

if __name__ == "__main__":
    predictor = StockPredictor()

    predictor.train_model('RELIANCE', days_ahead=5)

    result = predictor.predict_next_price('RELIANCE')
    print("\n" + "="*70)
    print("PREDICTION RESULT")
    print("="*70)
    print(f"Stock: {result['symbol']}")
    print(f"Current Price: ₹{result['current_price']}")
    print(f"Target Price: ₹{result['target_price']}")
    print(f"Expected Change: {result['change_pct']:+.2f}%")
    print(f"Days Ahead: {result['days_ahead']}")
    print("="*70)
