
import logging
import schedule
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/main.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

from config import *
from data_manager import DataManager
from predictor import StockPredictor
from scanner import TradingSignalScanner
from trade_executor import TradeExecutor

class StockTradingSystem:

    def __init__(self):
        self.data_manager = DataManager()
        self.predictor = StockPredictor()
        self.scanner = TradingSignalScanner()
        self.trader = TradeExecutor(BROKER_API_KEY, BROKER_SECRET, BROKER_USER_ID)

        logger.info("Stock Trading System initialized")

    def full_pipeline(self):

        print(f"\n{'='*70}")
        print(f"FULL TRADING PIPELINE")
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}\n")

        logger.info("Step 1: Updating stock data...")
        print("📥 STEP 1: Updating stock data...")
        for stock in STOCK_LIST:
            self.data_manager.calculate_features(stock)
            time.sleep(0.5)

        logger.info("Step 2: Training models and making predictions...")
        print("\n🤖 STEP 2: Training models...")
        self.predictor.train_model('RELIANCE', days_ahead=5)

        logger.info("Step 3: Scanning for trading signals...")
        print("\n📊 STEP 3: Scanning for signals...")
        signals = self.scanner.scan_all_stocks(STOCK_LIST, strategy='momentum')

        logger.info("Step 4: Connecting to broker...")
        print("\n🔗 STEP 4: Connecting to broker...")
        if BROKER_API_KEY and self.trader.login():
            self.trader.get_account_info()

            logger.info("Step 5: Executing trades...")
            print("\n💰 STEP 5: Executing trades...")
            for signal in signals[:3]:
                if signal['score'] >= 0.85:
                    self.trader.execute_trade_signal(signal)

            self.trader.save_trades_log()
        else:
            print("⚠️  Broker not connected (check API credentials)")

        logger.info("Pipeline complete")

        print(f"\n{'='*70}")
        print(f"PIPELINE COMPLETE")
        print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}\n")

    def schedule_daily_scan(self, hour=16, minute=0):

        schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(self.full_pipeline)

        logger.info(f"Daily scan scheduled at {hour:02d}:{minute:02d}")
        print(f"✓ Daily scan scheduled at {hour:02d}:{minute:02d}")

        while True:
            schedule.run_pending()
            time.sleep(60)

if __name__ == "__main__":
    system = StockTradingSystem()

    system.full_pipeline()

