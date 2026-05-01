
import sqlite3
import pandas as pd
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from config import *
from predictor import StockPredictor

class TradingSignalScanner:

    def __init__(self):
        self.predictor = StockPredictor()
        self.db_name = DB_NAME

    def scan_all_stocks(self, stock_list, strategy='momentum'):

        print(f"\n{'='*70}")
        print(f"SCANNING {len(stock_list)} STOCKS FOR SIGNALS")
        print(f"Strategy: {strategy}")
        print(f"Min Confidence: {MIN_CONFIDENCE*100:.0f}%")
        print(f"{'='*70}\n")

        signals = []

        for i, symbol in enumerate(stock_list, 1):
            try:
                print(f"[{i:2d}/{len(stock_list)}] Scanning {symbol:15s} ",
                      end='', flush=True)

                signal = self.generate_signal(symbol, strategy)

                if signal:
                    signals.append(signal)

                    if signal['signal'] == 'BUY':
                        print(f"🟢 BUY (Score: {signal['score']:.2f})")
                    elif signal['signal'] == 'SELL':
                        print(f"🔴 SELL (Score: {signal['score']:.2f})")
                    else:
                        print(f"🟡 HOLD (Score: {signal['score']:.2f})")
                else:
                    print("⚪ No signal")

            except Exception as e:
                print(f"✗ Error: {str(e)}")

        strong_signals = [s for s in signals if s['score'] >= MIN_CONFIDENCE]

        strong_signals = sorted(strong_signals,
                               key=lambda x: x['score'],
                               reverse=True)

        print(f"\n{'='*70}")
        print(f"TOP SIGNALS ({len(strong_signals)} found)")
        print(f"{'='*70}\n")

        for i, signal in enumerate(strong_signals[:10], 1):
            print(f"{i}. {signal['symbol']:15s} {signal['signal']:5s} "
                  f"(Score: {signal['score']:.2f})")
            print(f"   Current: ₹{signal['current_price']:>10.2f} "
                  f"| Target: ₹{signal['target_price']:>10.2f} "
                  f"({signal['change_pct']:+.2f}%)")
            print()

        return strong_signals

    def generate_signal(self, symbol, strategy='momentum'):

        conn = sqlite3.connect(DB_NAME)

        query =

        latest = pd.read_sql_query(query, conn, params=(symbol,))
        conn.close()

        if len(latest) < 2:
            return None

        curr = latest.iloc[0]
        prev = latest.iloc[1]

        if strategy == 'momentum':

            buy_signals = 0
            sell_signals = 0

            if curr['sma_20'] > curr['sma_50'] and prev['sma_20'] <= prev['sma_50']:
                buy_signals += 1
            if curr['sma_20'] < curr['sma_50'] and prev['sma_20'] >= prev['sma_50']:
                sell_signals += 1

            if curr['rsi'] > 60:
                buy_signals += 1
            elif curr['rsi'] < 40:
                sell_signals += 1

            if curr['macd'] > 0:
                buy_signals += 1
            elif curr['macd'] < 0:
                sell_signals += 1

            if curr['close'] > curr['sma_20']:
                buy_signals += 1
            else:
                sell_signals += 1

            if buy_signals > sell_signals:
                score = min(buy_signals / 4, 1.0)
                signal = 'BUY'
            elif sell_signals > buy_signals:
                score = min(sell_signals / 4, 1.0)
                signal = 'SELL'
            else:
                score = 0.5
                signal = 'HOLD'

            prediction = self.predictor.predict_next_price(symbol)

            if prediction is None:
                return None

            return {
                'symbol': symbol,
                'signal': signal,
                'score': score,
                'current_price': curr['close'],
                'target_price': prediction['target_price'],
                'change_pct': prediction['change_pct'],
                'sma_20': curr['sma_20'],
                'sma_50': curr['sma_50'],
                'rsi': curr['rsi'],
                'macd': curr['macd'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        return None

if __name__ == "__main__":
    scanner = TradingSignalScanner()
    signals = scanner.scan_all_stocks(STOCK_LIST, strategy='momentum')
