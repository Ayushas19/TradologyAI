
import yfinance as yf
import sqlite3
import pandas as pd
import logging
from datetime import datetime, timedelta
import time
from concurrent.futures import ThreadPoolExecutor
import ta

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/data_manager.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

from config import *

class DataManager:

    def __init__(self):
        self.create_database()
        self.db_name = DB_NAME

    def create_database(self):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute()

        cursor.execute()

        cursor.execute()

        conn.commit()
        conn.close()
        logger.info("Database initialized")

    def download_stock_data(self, symbol, period='2y', retry=3):

        for attempt in range(retry):
            try:
                ticker = f"{symbol}.NS"
                logger.info(f"Downloading {symbol}... (attempt {attempt+1})")

                data = yf.download(
                    ticker,
                    period=period,
                    progress=False,
                    timeout=10
                )

                if data.empty:
                    logger.warning(f"No data for {symbol}")
                    return None

                logger.info(f"Downloaded {len(data)} records for {symbol}")
                return data

            except Exception as e:
                logger.warning(f"Error downloading {symbol}: {str(e)}")
                if attempt < retry - 1:
                    time.sleep(2)
                else:
                    return None

    def save_prices_to_db(self, symbol, data):

        if data is None or data.empty:
            return False

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        try:
            for date, row in data.iterrows():
                cursor.execute(, (
                    symbol,
                    date.strftime('%Y-%m-%d'),
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    int(row['Volume'])
                ))

            cursor.execute(, (symbol, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

            conn.commit()
            logger.info(f"Saved {len(data)} records for {symbol}")
            return True

        except Exception as e:
            logger.error(f"Error saving {symbol}: {str(e)}")
            return False
        finally:
            conn.close()

    def batch_download(self, stock_list, period='2y'):

        print(f"\n{'='*70}")
        print(f"BULK DOWNLOAD: {len(stock_list)} Stocks")
        print(f"Period: {period} | Threads: {MAX_WORKERS}")
        print(f"{'='*70}\n")

        successful = 0
        failed = 0

        def process_stock(symbol):
            data = self.download_stock_data(symbol, period)
            if self.save_prices_to_db(symbol, data):
                return True
            return False

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(process_stock, stock_list))

            successful = sum(1 for r in results if r)
            failed = len(results) - successful

        print(f"\n{'='*70}")
        print(f"Download Complete: {successful} OK, {failed} failed")
        print(f"{'='*70}\n")

    def get_stock_data(self, symbol, days=100):

        conn = sqlite3.connect(DB_NAME)

        query =

        df = pd.read_sql_query(query, conn, params=(symbol, days))
        conn.close()

        if df.empty:
            return None

        df['date'] = pd.to_datetime(df['date'])
        return df.sort_values('date')

    def calculate_features(self, symbol):

        df = self.get_stock_data(symbol, days=300)

        if df is None or len(df) < 50:
            logger.warning(f"Not enough data for {symbol}")
            return False

        try:

            df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
            df['sma_50'] = ta.trend.sma_indicator(df['close'], window=50)
            df['sma_200'] = ta.trend.sma_indicator(df['close'], window=200)
            df['ema_20'] = ta.trend.ema_indicator(df['close'], window=20)
            df['rsi'] = ta.momentum.rsi(df['close'], window=14)
            df['macd'] = ta.trend.macd_diff(df['close'])

            bb = ta.volatility.BollingerBands(df['close'], window=20, window_dev=2)
            df['bb_high'] = bb.bollinger_hband()
            df['bb_low'] = bb.bollinger_lband()

            df['atr'] = ta.volatility.average_true_range(
                df['high'], df['low'], df['close'], window=14
            )

            df['volume_ratio'] = df['volume'] / df['volume'].rolling(window=20).mean()

            df = df.dropna()

            self.save_features_to_db(symbol, df)

            logger.info(f"Features calculated for {symbol}")
            return True

        except Exception as e:
            logger.error(f"Error calculating features for {symbol}: {str(e)}")
            return False

    def save_features_to_db(self, symbol, df):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        for _, row in df.iterrows():
            cursor.execute(, (
                symbol,
                row['date'].strftime('%Y-%m-%d'),
                row['sma_20'],
                row['sma_50'],
                row['sma_200'],
                row['ema_20'],
                row['rsi'],
                row['macd'],
                row['bb_high'],
                row['bb_low'],
                row['atr'],
                row['volume_ratio']
            ))

        conn.commit()
        conn.close()

if __name__ == "__main__":
    manager = DataManager()
    manager.batch_download(STOCK_LIST, period='2y')

    for stock in STOCK_LIST:
        manager.calculate_features(stock)
