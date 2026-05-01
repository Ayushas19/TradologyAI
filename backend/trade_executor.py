
import logging
from datetime import datetime
from kiteconnect import KiteConnect
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from config import *

class TradeExecutor:

    def __init__(self, api_key, api_secret, user_id):
        self.api_key = api_key
        self.api_secret = api_secret
        self.user_id = user_id
        self.kite = KiteConnect(api_key=api_key)
        self.access_token = None
        self.trades_log = []

    def login(self):

        try:
            login_url = self.kite.login_url()
            print(f"\n🔐 LOGIN REQUIRED")
            print(f"URL: {login_url}")
            print(f"\n1. Open the URL above in your browser")
            print(f"2. Login with your credentials")
            print(f"3. Copy the request_token from URL")

            request_token = input("\nEnter request_token: ")

            data = self.kite.request_access_token(
                request_token=request_token,
                secret=self.api_secret
            )

            self.access_token = data['access_token']
            self.kite.set_access_token(self.access_token)

            print(f"✓ Logged in successfully!")
            logger.info("Zerodha login successful")
            return True

        except Exception as e:
            print(f"✗ Login failed: {str(e)}")
            logger.error(f"Login error: {str(e)}")
            return False

    def get_account_info(self):

        try:
            account = self.kite.margins()
            cash = float(account['net']['cash'])
            total = float(account['net']['total'])

            print(f"\n{'='*70}")
            print(f"ACCOUNT INFORMATION")
            print(f"{'='*70}")
            print(f"Available Cash:  ₹{cash:>15,.2f}")
            print(f"Total Margin:    ₹{total:>15,.2f}")
            print(f"{'='*70}\n")

            return {'cash': cash, 'total': total}

        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return None

    def place_buy_order(self, symbol, quantity, limit_price):

        try:
            print(f"\n🟢 BUY ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Limit Price: ₹{limit_price}")

            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=self.kite.TRANSACTION_TYPE_BUY,
                quantity=quantity,
                price=limit_price,
                order_type=self.kite.ORDER_TYPE_LIMIT,
                validity=self.kite.VALIDITY_DAY,
                tag=f"ML_BUY_{symbol}"
            )

            print(f"   ✓ Order Placed: {order_id}")

            self.trades_log.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'type': 'BUY',
                'symbol': symbol,
                'quantity': quantity,
                'price': limit_price,
                'order_id': order_id
            })

            logger.info(f"Buy order placed: {symbol} x {quantity} @ ₹{limit_price}")
            return order_id

        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            logger.error(f"Buy order error: {str(e)}")
            return None

    def place_sell_order(self, symbol, quantity, limit_price):

        try:
            print(f"\n🔴 SELL ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Limit Price: ₹{limit_price}")

            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=self.kite.TRANSACTION_TYPE_SELL,
                quantity=quantity,
                price=limit_price,
                order_type=self.kite.ORDER_TYPE_LIMIT,
                validity=self.kite.VALIDITY_DAY,
                tag=f"ML_SELL_{symbol}"
            )

            print(f"   ✓ Order Placed: {order_id}")

            self.trades_log.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'type': 'SELL',
                'symbol': symbol,
                'quantity': quantity,
                'price': limit_price,
                'order_id': order_id
            })

            logger.info(f"Sell order placed: {symbol} x {quantity} @ ₹{limit_price}")
            return order_id

        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            logger.error(f"Sell order error: {str(e)}")
            return None

    def place_stop_loss(self, symbol, quantity, stop_price):

        try:
            print(f"\n⛔ STOP-LOSS ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Stop Price: ₹{stop_price}")

            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=self.kite.TRANSACTION_TYPE_SELL,
                quantity=quantity,
                trigger_price=stop_price,
                order_type=self.kite.ORDER_TYPE_STOPLOSS,
                tag=f"SL_{symbol}"
            )

            print(f"   ✓ Stop-loss placed: {order_id}")
            logger.info(f"Stop-loss placed: {symbol} @ ₹{stop_price}")
            return order_id

        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            return None

    def execute_trade_signal(self, signal, capital=100000):

        symbol = signal['symbol']
        action = signal['signal']
        score = signal['score']

        if score < MIN_CONFIDENCE:
            print(f"\n⚪ SIGNAL TOO WEAK FOR {symbol}")
            print(f"   Score: {score:.2f} (Need: {MIN_CONFIDENCE:.2f})")
            return None

        current_price = signal['current_price']
        risk_amount = capital * MAX_RISK_PER_TRADE
        quantity = int(risk_amount / current_price)

        if quantity == 0:
            print(f"✗ Quantity too small (capital: ₹{capital})")
            return None

        print(f"\n{'='*70}")
        print(f"EXECUTING SIGNAL: {action}")
        print(f"{'='*70}")
        print(f"Stock: {symbol}")
        print(f"Current Price: ₹{current_price:.2f}")
        print(f"Target Price: ₹{signal['target_price']:.2f}")
        print(f"Expected Change: {signal['change_pct']:+.2f}%")
        print(f"Quantity: {quantity}")
        print(f"{'='*70}\n")

        if action == 'BUY':

            order_id = self.place_buy_order(symbol, quantity, current_price)

            if order_id:

                stop_price = current_price * 0.98
                self.place_stop_loss(symbol, quantity, stop_price)

                return {
                    'action': 'BUY',
                    'order_id': order_id,
                    'symbol': symbol,
                    'quantity': quantity,
                    'entry_price': current_price,
                    'target': signal['target_price'],
                    'stop_loss': stop_price
                }

        elif action == 'SELL':

            order_id = self.place_sell_order(symbol, quantity, current_price)

            if order_id:
                return {
                    'action': 'SELL',
                    'order_id': order_id,
                    'symbol': symbol,
                    'quantity': quantity,
                    'exit_price': current_price
                }

        return None

    def save_trades_log(self, filename='trades.json'):

        with open(filename, 'w') as f:
            json.dump(self.trades_log, f, indent=2)
        logger.info(f"Trades log saved to {filename}")

if __name__ == "__main__":
    executor = TradeExecutor(BROKER_API_KEY, BROKER_SECRET, BROKER_USER_ID)

    if executor.login():
        executor.get_account_info()
        executor.save_trades_log()
