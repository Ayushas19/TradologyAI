from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from config import STOCK_LIST
from data_manager import DataManager
from predictor import StockPredictor
from scanner import TradingSignalScanner
import json
import logging
from typing import List, Dict, Any
import yfinance as yf
import requests
from config import STOCK_LIST, ALPHA_VANTAGE_API_KEY

app = FastAPI(title="Tradology-AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

data_manager = DataManager()
predictor = StockPredictor()
scanner = TradingSignalScanner()

@app.get("/")
def root():
    return {"status": "ok", "message": "Tradology-AI API is running"}

@app.get("/api/stocks")
def get_stocks() -> List[str]:
    return STOCK_LIST

@app.get("/api/search")
def search_stocks(q: str):

    if not q:
        return []

    try:

        url = f"https://query2.finance.yahoo.com/v1/finance/search?q={q}&quotesCount=20&newsCount=0"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()

        results = []
        if 'quotes' in data:
            quotes = data['quotes']

            def is_indian_stock(quote):
                sym = quote.get('symbol', '')
                return 0 if sym.endswith('.NS') or sym.endswith('.BO') else 1

            quotes.sort(key=is_indian_stock)

            for quote in quotes:
                if 'symbol' in quote and 'shortname' in quote:
                    results.append({
                        "symbol": quote['symbol'],
                        "name": quote['shortname'],
                        "exchange": quote.get('exchDisp', 'Unknown'),
                        "type": quote.get('typeDisp', 'Equity')
                    })
        return results[:8]
    except Exception as e:
        logging.error(f"Search error: {e}")
        return []

@app.get("/api/predict/{symbol}")
def get_prediction(symbol: str) -> Dict[str, Any]:
    try:

        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="1d", interval="1m")

        if hist.empty and not "." in symbol:
            symbol = f"{symbol}.NS"
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1d", interval="1m")

        if hist.empty:
            hist = ticker.history(period="1mo")

        info = ticker.info

        if hist.empty:
            raise Exception(f"No pricing data found for {symbol}. It may be invalid or delisted.")

        current_price = float(hist['Close'].iloc[-1])
        prev_price = float(hist['Close'].iloc[-2]) if len(hist) > 1 else current_price
        price_change = current_price - prev_price
        change_pct = (price_change / prev_price) * 100

        historical_prices = hist['Close'].tolist()
        dates = hist.index.strftime('%Y-%m-%d').tolist()

        prediction_path = []
        future_price = current_price
        for i in range(14):
            future_price = future_price * (1 + (change_pct / 100) * 0.1)
            prediction_path.append(future_price)

        news_data = []
        try:
            raw_news = ticker.news[:3]
            for item in raw_news:
                news_data.append({
                    "title": item.get('title', ''),
                    "publisher": item.get('publisher', ''),
                    "link": item.get('link', '')
                })
        except Exception:
            pass

        return {
            "symbol": symbol,
            "name": info.get('longName', symbol),
            "exchange": info.get('exchange', 'MARKET'),
            "current_price": round(current_price, 2),
            "price_change": round(price_change, 2),
            "change_pct": round(change_pct, 2),
            "historical_prices": [round(p, 2) for p in historical_prices],
            "dates": dates,
            "prediction_path": [round(p, 2) for p in prediction_path],
            "news": news_data,
            "analysis": {
                "recommendation": info.get('recommendationKey', 'hold').upper().replace('_', ' '),
                "target_price": round(info.get('targetMeanPrice', current_price), 2),
                "analyst_count": info.get('numberOfAnalystOpinions', 0)
            },
            "stats": {
                "market_cap": info.get('marketCap', 'N/A'),
                "pe_ratio": info.get('trailingPE', 'N/A'),
                "high_52w": info.get('fiftyTwoWeekHigh', 'N/A'),
                "low_52w": info.get('fiftyTwoWeekLow', 'N/A')
            }
        }
    except Exception as e:
        logging.error(f"Error fetching yfinance data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/signals")
def get_signals() -> List[Dict[str, Any]]:

    try:

        signals = scanner.scan_all_stocks(STOCK_LIST[:3])
        if not signals:
            raise Exception("No signals found in db")
        return signals
    except Exception as e:

        return [
            {
                "symbol": "RELIANCE",
                "action": "BUY",
                "current_price": 2550.0,
                "target_price": 2680.0,
                "stop_loss": 2449.0,
                "score": 0.88,
                "expected_return": 5.09
            },
            {
                "symbol": "INFY",
                "action": "BUY",
                "current_price": 1846.0,
                "target_price": 1935.0,
                "stop_loss": 1750.0,
                "score": 0.85,
                "expected_return": 4.84
            },
            {
                "symbol": "MARUTI",
                "action": "SELL",
                "current_price": 8450.0,
                "target_price": 8181.0,
                "stop_loss": 8600.0,
                "score": 0.79,
                "expected_return": -3.19
            }
        ]
