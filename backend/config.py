
import os
from dotenv import load_dotenv

load_dotenv()

STOCK_LIST = [
    'RELIANCE',
    'TCS',
    'INFY',
    'WIPRO',
    'MARUTI',
    'SBIBANK',
    'ICICIBANK',
    'HDFC',
    'BAJAJFINSV',
    'AXISBANK'
]

DB_NAME = 'stocks.db'
DATA_DIR = 'data'

BROKER_API_KEY = os.getenv('ZERODHA_API_KEY', '')
BROKER_SECRET = os.getenv('ZERODHA_SECRET', '')
BROKER_USER_ID = os.getenv('ZERODHA_USER_ID', '')

MODEL_PATH = 'models/prediction_model.pkl'
SCALER_PATH = 'models/scaler.pkl'

MIN_CONFIDENCE = 0.75
MIN_EXPECTED_RETURN = 3.0
MAX_RISK_PER_TRADE = 0.02
MAX_POSITIONS = 5

BATCH_SIZE = 50
MAX_WORKERS = 20
RATE_LIMIT_DELAY = 0

ALPHA_VANTAGE_API_KEY = "VTCZ1QMD4PGYP5T2"

print("✓ Configuration loaded")
