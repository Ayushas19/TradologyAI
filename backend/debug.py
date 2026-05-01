print("Debug Start")
try:
    from config import STOCK_LIST
    print("Config imported")
    from data_manager import DataManager
    print("DataManager imported")
    from predictor import StockPredictor
    print("StockPredictor imported")
    from scanner import TradingSignalScanner
    print("TradingSignalScanner imported")
    import app
    print("App imported")
except Exception as e:
    print(f"Error: {e}")
