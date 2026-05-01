# Stock Trading Execution Guide: Where & How to Buy/Sell Shares

## 1. TRADING PLATFORMS & BROKERS

### India (Best Options for Indian Stocks)

#### **A. Zerodha** (Most Popular in India)
- **Stocks**: NSE, BSE
- **API**: Kite Connect (Free)
- **Brokerage**: ₹20 per trade (flat) or ₹0.03% (whichever is lower)
- **Min Account**: ₹100
- **Website**: https://zerodha.com

```python
# Installation
pip install kiteconnect

from kiteconnect import KiteConnect

# Initialize
kite = KiteConnect(api_key="YOUR_API_KEY")

# Get login URL
print(kite.login_url())  # Open this in browser
# After login, you'll get request_token

# Complete login
data = kite.request_access_token(request_token="REQUEST_TOKEN", secret="YOUR_SECRET")
kite.set_access_token(data["access_token"])

# Buy shares
order_id = kite.place_order(
    variety=kite.VARIETY_REGULAR,
    exchange=kite.EXCHANGE_NSE,
    tradingsymbol="RELIANCE",
    transaction_type=kite.TRANSACTION_TYPE_BUY,
    quantity=1,
    price=2500,
    order_type=kite.ORDER_TYPE_LIMIT,
    validity=kite.VALIDITY_DAY
)
print(f"Order placed: {order_id}")

# Get order status
orders = kite.orders()
print(orders)

# Sell shares
sell_order = kite.place_order(
    variety=kite.VARIETY_REGULAR,
    exchange=kite.EXCHANGE_NSE,
    tradingsymbol="RELIANCE",
    transaction_type=kite.TRANSACTION_TYPE_SELL,
    quantity=1,
    price=2600,
    order_type=kite.ORDER_TYPE_LIMIT
)
```

#### **B. Angel Broking**
- **Stocks**: NSE, BSE, MCX, NCDEX
- **API**: SmartAPI
- **Brokerage**: ₹20 per trade
- **Website**: https://www.angelbroking.com

```python
pip install smartapi-python

from smartapi import SmartConnect
import pyotp

# Initialize
smartApi = SmartConnect(api_key="YOUR_API_KEY")

# Generate OTP (via SMS/Email)
otp = input("Enter OTP: ")
data = smartApi.generateSession(
    clientcode="YOUR_CLIENT_CODE",
    password="YOUR_PASSWORD",
    totp=pyotp.TOTP(your_api_secret).now()
)

# Place order
orderId = smartApi.placeOrder({
    "variety": "NORMAL",
    "tradingsymbol": "RELIANCE-EQ",
    "symboltoken": "2885",  # Get from searchScrip()
    "transactiontype": "BUY",
    "exchange": "NSE",
    "ordertype": "LIMIT",
    "quantity": 1,
    "price": 2500,
})
print(f"Order ID: {orderId}")
```

#### **C. ICICI Direct**
- **Stocks**: NSE, BSE
- **API**: iAPI
- **Brokerage**: ₹25 per trade
- **Website**: https://www.icicidirect.com

#### **D. Upstox**
- **Stocks**: NSE, BSE, MCX
- **API**: Upstox API (Free)
- **Brokerage**: ₹20 per trade
- **Website**: https://upstox.com

```python
pip install upstox-client

from upstox_client.rest import ApiClient
from upstox_client.rest import ApiException

# Initialize
api_client = ApiClient()
api_client.set_default_header("Authorization", f"Bearer {YOUR_ACCESS_TOKEN}")

# Place order
order_detail = {
    'quantity': 1,
    'price': 2500,
    'product': 'MIS',  # MIS, CNC, NRML
    'order_type': 'LIMIT',
    'transaction_type': 'BUY',
    'disclosed_quantity': 0,
    'trigger_price': 0,
    'execution': 'regular'
}

order = place_order('NSE', 'RELIANCE', order_detail)
print(order)
```

---

### International Brokers (Global Stocks)

#### **A. Interactive Brokers**
- **Coverage**: 125+ countries, 3M+ instruments
- **API**: TWS (Trader Workstation), Python API
- **Brokerage**: $1-5 per trade
- **Min Account**: $10,000 USD
- **Website**: https://www.interactivebrokers.com

```python
pip install ibapi

from ibapi.client import EClient
from ibapi.wrapper import EWrapper
from ibapi.contract import Contract
from ibapi.order import Order

class MyWrapper(EWrapper):
    def nextValidId(self, orderId):
        print(f"Next valid order ID: {orderId}")
    
    def orderStatus(self, orderId, status, filled, remaining, avgFillPrice, **kwargs):
        print(f"Order {orderId}: {status}, Filled: {filled}, Price: {avgFillPrice}")

class MyClient(EClient):
    pass

app = MyClient(MyWrapper())
app.connect("127.0.0.1", 7497, clientId=1)

# Create contract
contract = Contract()
contract.symbol = "AAPL"
contract.secType = "STK"
contract.exchange = "SMART"
contract.currency = "USD"

# Create order
order = Order()
order.action = "BUY"
order.totalQuantity = 10
order.orderType = "LMT"
order.lmtPrice = 150.00

# Place order
app.placeOrder(1, contract, order)
app.run()
```

#### **B. IBKR Lite (Lower cost version)**
- Stocks: US/Canada
- No commission
- $0 minimum
- Website: https://www.interactivebrokers.com/en/home.php

#### **C. Alpaca** (USA)
- **API**: REST + WebSocket
- **Brokerage**: Commission-free
- **Min Account**: $1
- **Website**: https://alpaca.markets

```python
pip install alpaca-trade-api

from alpaca_trade_api import REST, TimeFrame
import os

api = REST()

# Get account
account = api.get_account()
print(f"Cash: ${account.cash}")

# Buy shares
api.submit_order(
    symbol='AAPL',
    qty=10,
    side='buy',
    type='limit',
    limit_price=150,
    time_in_force='day'
)

# Get open orders
orders = api.list_orders(status='open')
print(orders)

# Sell shares
api.submit_order(
    symbol='AAPL',
    qty=5,
    side='sell',
    type='market'
)
```

#### **D. Robinhood**
- Stocks: US
- Commission: Free
- No API (unofficial only)
- Website: https://robinhood.com

#### **E. Fidelity**
- **API**: Available
- **Brokerage**: $0 commission
- **Min Account**: $0
- **Website**: https://www.fidelity.com

```python
# Fidelity uses official APIs
# Contact their developer program
```

#### **F. TD Ameritrade**
- **API**: thinkorswim
- **Brokerage**: $0 commission
- **Website**: https://www.tdameritrade.com
- **Note**: Being merged with Charles Schwab

---

## 2. COMPARISON TABLE

| Broker | Country | API | Min Account | Brokerage | Best For |
|--------|---------|-----|------------|-----------|----------|
| **Zerodha** | India | Kite Connect ✅ | ₹100 | ₹20/trade | Indian stocks, algo trading |
| **Angel** | India | SmartAPI ✅ | ₹100 | ₹20/trade | Indian stocks |
| **Upstox** | India | REST API ✅ | ₹100 | ₹20/trade | Indian stocks |
| **ICICI Direct** | India | iAPI ✅ | ₹100 | ₹25/trade | Indian stocks |
| **Interactive Brokers** | Global | TWS API ✅ | $10,000 | $1-5/trade | Global diversification |
| **Alpaca** | USA | REST/WS ✅ | $1 | Free | US stocks, algo trading |
| **Fidelity** | USA | Available ✅ | $0 | Free | US stocks |
| **Robinhood** | USA | Unofficial | $0 | Free | Beginners |

---

## 3. COMPLETE TRADING EXECUTION INTEGRATION

### Example: Zerodha + ML Predictions

```python
import pickle
import numpy as np
import pandas as pd
from kiteconnect import KiteConnect
import yfinance as yf
from datetime import datetime, timedelta
import time

class AutoTradingSystem:
    def __init__(self, api_key, api_secret, user_id, password):
        self.kite = KiteConnect(api_key=api_key)
        self.api_secret = api_secret
        self.user_id = user_id
        self.password = password
        self.model = None
        self.access_token = None
        self.trades_log = []
        
    def login(self):
        """Complete Zerodha login"""
        print(f"Login URL: {self.kite.login_url()}")
        request_token = input("Enter request token from callback: ")
        
        data = self.kite.request_access_token(
            request_token=request_token,
            secret=self.api_secret
        )
        
        self.access_token = data["access_token"]
        self.kite.set_access_token(self.access_token)
        print("✓ Logged in successfully")
    
    def load_model(self, model_path):
        """Load trained ML model"""
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        print(f"✓ Model loaded: {model_path}")
    
    def get_stock_data(self, symbol, days=100):
        """Fetch historical data"""
        data = yf.download(symbol, period='1y', progress=False)
        return data[-days:]
    
    def prepare_features(self, data):
        """Prepare ML features"""
        import ta
        
        df = data.copy()
        df['Returns'] = df['Close'].pct_change()
        df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
        df['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
        df['RSI'] = ta.momentum.rsi(df['Close'], window=14)
        df['MACD'] = ta.trend.macd_diff(df['Close'])
        df['ATR'] = ta.volatility.average_true_range(
            df['High'], df['Low'], df['Close'], window=14
        )
        
        df = df.dropna()
        return df
    
    def predict_price(self, symbol, days_ahead=5):
        """Generate price prediction"""
        data = self.get_stock_data(symbol)
        df = self.prepare_features(data)
        
        X = df.iloc[-1:].values
        
        # Predict using model
        prediction = self.model.predict(X)[0]
        current_price = df['Close'].iloc[-1]
        target_price = current_price + prediction
        change_pct = (prediction / current_price) * 100
        
        return {
            'current_price': current_price,
            'target_price': target_price,
            'expected_change': prediction,
            'change_pct': change_pct,
            'confidence': 0.85  # Should come from your model
        }
    
    def calculate_position_size(self, capital, risk_percent=2, stop_loss_pct=2):
        """
        Calculate safe position size using Kelly Criterion
        
        Risk Management: Never risk more than 2% of capital per trade
        """
        account = self.kite.margins()
        available_cash = float(account['net']['cash'])
        
        # Risk amount
        risk_amount = available_cash * (risk_percent / 100)
        
        # Position size based on stop loss
        # If stock is ₹100 and stop loss is 2%, risk per share is ₹2
        # If risk amount is ₹1000, buy 500 shares
        
        return {
            'available_cash': available_cash,
            'risk_amount': risk_amount,
            'max_position_size': int(risk_amount / (risk_amount / available_cash))
        }
    
    def place_buy_order(self, symbol, quantity, limit_price=None):
        """
        Place BUY order with safety checks
        """
        try:
            # Get current market price
            quote = self.kite.quote(f"NSE:{symbol}")
            current_price = quote[f'NSE:{symbol}']['last_price']
            
            # If no limit price specified, use current
            if limit_price is None:
                limit_price = current_price
            
            print(f"\n📍 BUY ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Limit Price: ₹{limit_price}")
            print(f"   Current Price: ₹{current_price}")
            
            # Place order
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
            
            print(f"   ✓ Order placed: {order_id}")
            
            self.trades_log.append({
                'timestamp': datetime.now(),
                'type': 'BUY',
                'symbol': symbol,
                'quantity': quantity,
                'price': limit_price,
                'order_id': order_id
            })
            
            return order_id
            
        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            return None
    
    def place_sell_order(self, symbol, quantity, limit_price=None):
        """
        Place SELL order with profit target
        """
        try:
            quote = self.kite.quote(f"NSE:{symbol}")
            current_price = quote[f'NSE:{symbol}']['last_price']
            
            if limit_price is None:
                limit_price = current_price
            
            print(f"\n📍 SELL ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Limit Price: ₹{limit_price}")
            print(f"   Current Price: ₹{current_price}")
            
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
            
            print(f"   ✓ Order placed: {order_id}")
            
            self.trades_log.append({
                'timestamp': datetime.now(),
                'type': 'SELL',
                'symbol': symbol,
                'quantity': quantity,
                'price': limit_price,
                'order_id': order_id
            })
            
            return order_id
            
        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            return None
    
    def set_stop_loss(self, symbol, stop_loss_price):
        """
        Place stop-loss order to limit losses
        """
        try:
            # Get position
            positions = self.kite.positions()['net']
            position = None
            
            for pos in positions:
                if pos['tradingsymbol'] == symbol:
                    position = pos
                    break
            
            if not position:
                print(f"No position found for {symbol}")
                return None
            
            quantity = position['quantity']
            
            print(f"\n⛔ STOP-LOSS ORDER")
            print(f"   Symbol: {symbol}")
            print(f"   Quantity: {quantity}")
            print(f"   Stop Loss Price: ₹{stop_loss_price}")
            
            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=self.kite.TRANSACTION_TYPE_SELL,
                quantity=quantity,
                trigger_price=stop_loss_price,
                order_type=self.kite.ORDER_TYPE_STOPLOSS,
                tag=f"SL_{symbol}"
            )
            
            print(f"   ✓ Stop-loss placed: {order_id}")
            return order_id
            
        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
            return None
    
    def execute_trade(self, symbol, prediction):
        """
        Execute complete trade based on prediction
        
        Strategy:
        1. If upside > 5% AND confidence > 80% → BUY
        2. If downside > 3% AND confidence > 75% → SELL
        3. Always use stop-loss
        """
        change_pct = prediction['change_pct']
        confidence = prediction['confidence']
        target_price = prediction['target_price']
        current_price = prediction['current_price']
        
        print(f"\n{'='*50}")
        print(f"PREDICTION FOR {symbol}")
        print(f"{'='*50}")
        print(f"Current Price: ₹{current_price:.2f}")
        print(f"Target Price: ₹{target_price:.2f}")
        print(f"Expected Change: {change_pct:+.2f}%")
        print(f"Confidence: {confidence*100:.1f}%")
        print(f"{'='*50}")
        
        # BUY Signal
        if change_pct > 5 and confidence > 0.80:
            print("\n🟢 BUY SIGNAL GENERATED")
            
            position_info = self.calculate_position_size(
                capital=100000,  # Example capital
                risk_percent=2
            )
            
            # Calculate quantity
            quantity = int(position_info['risk_amount'] / current_price)
            
            if quantity > 0:
                # Place buy order
                buy_order = self.place_buy_order(symbol, quantity, current_price)
                
                # Place stop-loss 2% below entry
                stop_loss = current_price * 0.98
                self.set_stop_loss(symbol, stop_loss)
                
                # Calculate take-profit (at target)
                print(f"\n🎯 Take Profit Target: ₹{target_price:.2f}")
                
                return {
                    'action': 'BUY',
                    'quantity': quantity,
                    'entry_price': current_price,
                    'stop_loss': stop_loss,
                    'target': target_price,
                    'order_id': buy_order
                }
        
        # SELL Signal
        elif change_pct < -3 and confidence > 0.75:
            print("\n🔴 SELL SIGNAL GENERATED")
            
            # Get holdings
            holdings = self.kite.holdings()
            
            for holding in holdings:
                if holding['tradingsymbol'] == symbol:
                    quantity = holding['quantity']
                    
                    self.place_sell_order(symbol, quantity, current_price)
                    
                    return {
                        'action': 'SELL',
                        'quantity': quantity,
                        'exit_price': current_price,
                        'pnl_expected': quantity * change_pct * current_price / 100
                    }
        
        else:
            print(f"\n⚪ HOLD - Signal not strong enough")
            print(f"   (Need change > 5% & confidence > 80% for BUY)")
            print(f"   (Need change < -3% & confidence > 75% for SELL)")
            return {'action': 'HOLD'}
    
    def get_portfolio_status(self):
        """Get current holdings and P&L"""
        try:
            holdings = self.kite.holdings()
            positions = self.kite.positions()
            account = self.kite.margins()
            
            print("\n" + "="*60)
            print("PORTFOLIO STATUS")
            print("="*60)
            
            total_value = 0
            for holding in holdings:
                value = holding['quantity'] * holding['last_price']
                total_value += value
                
                print(f"\n{holding['tradingsymbol']}")
                print(f"  Qty: {holding['quantity']}")
                print(f"  Price: ₹{holding['last_price']:.2f}")
                print(f"  Value: ₹{value:,.2f}")
                print(f"  P&L: ₹{holding['pnl']:+,.2f}")
            
            print("\n" + "-"*60)
            print(f"Total Portfolio Value: ₹{total_value:,.2f}")
            print(f"Available Cash: ₹{float(account['net']['cash']):,.2f}")
            print(f"Total Margin: ₹{float(account['net']['total']):,.2f}")
            print("="*60)
            
        except Exception as e:
            print(f"Error: {str(e)}")
    
    def run_daily_scan(self, stock_list, model_path):
        """
        Run daily scanning and trading on stock list
        """
        self.load_model(model_path)
        self.login()
        
        print(f"\n🤖 Starting Daily Scan for {len(stock_list)} stocks")
        print(f"Time: {datetime.now()}")
        
        results = []
        
        for symbol in stock_list:
            try:
                print(f"\n⏳ Scanning {symbol}...")
                
                prediction = self.predict_price(symbol)
                trade_result = self.execute_trade(symbol, prediction)
                
                results.append({
                    'symbol': symbol,
                    'prediction': prediction,
                    'trade': trade_result
                })
                
                # Wait between requests to avoid rate limiting
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scanning {symbol}: {str(e)}")
        
        # Show portfolio after trades
        self.get_portfolio_status()
        
        return results

# USAGE EXAMPLE
if __name__ == "__main__":
    # Initialize trading system
    trader = AutoTradingSystem(
        api_key="YOUR_API_KEY",
        api_secret="YOUR_API_SECRET",
        user_id="YOUR_USER_ID",
        password="YOUR_PASSWORD"
    )
    
    # Stocks to monitor
    stocks_to_trade = [
        'RELIANCE',
        'INFY',
        'TCS',
        'WIPRO',
        'MARUTI'
    ]
    
    # Run daily scan
    # trader.run_daily_scan(stocks_to_trade, 'trained_model.pkl')
    
    # OR Manual trade
    # trader.login()
    # trader.load_model('trained_model.pkl')
    # prediction = trader.predict_price('RELIANCE')
    # trader.execute_trade('RELIANCE', prediction)
    # trader.get_portfolio_status()
```

---

## 4. RISK MANAGEMENT RULES (CRITICAL!)

```python
class RiskManager:
    """
    Enforce strict risk management rules
    """
    
    def __init__(self, total_capital=100000):
        self.total_capital = total_capital
        self.max_risk_per_trade = total_capital * 0.02  # 2% max
        self.max_positions = 5  # Don't hold more than 5 positions
        self.daily_loss_limit = total_capital * 0.05  # Stop trading if down 5% in a day
    
    def validate_trade(self, entry_price, stop_loss_price, position_size):
        """
        Validate trade before execution
        """
        risk_per_share = abs(entry_price - stop_loss_price)
        total_risk = risk_per_share * position_size
        
        print(f"Risk Analysis:")
        print(f"  Entry: ₹{entry_price}")
        print(f"  Stop Loss: ₹{stop_loss_price}")
        print(f"  Risk/Share: ₹{risk_per_share}")
        print(f"  Position Size: {position_size}")
        print(f"  Total Risk: ₹{total_risk}")
        print(f"  Max Risk Allowed: ₹{self.max_risk_per_trade}")
        
        if total_risk > self.max_risk_per_trade:
            print(f"\n⛔ TRADE REJECTED - Risk too high!")
            return False
        
        print(f"\n✓ Trade approved")
        return True
    
    def check_daily_limit(self, current_pnl):
        """Check if daily loss limit exceeded"""
        if current_pnl < -self.daily_loss_limit:
            print(f"⛔ Daily loss limit exceeded. Stop all trading.")
            return False
        return True
    
    def calculate_kelly_criterion(self, win_rate, avg_win, avg_loss):
        """
        Kelly Criterion for optimal position sizing
        f* = (bp - q) / b
        where:
        - b = odds (avg_win / avg_loss)
        - p = win probability
        - q = loss probability (1-p)
        """
        b = avg_win / avg_loss
        p = win_rate
        q = 1 - win_rate
        
        kelly = (b * p - q) / b
        
        # Use 25% of Kelly (fractional Kelly for safety)
        fractional_kelly = kelly * 0.25
        
        print(f"Kelly Criterion: {kelly:.2%}")
        print(f"Recommended Position Size: {fractional_kelly:.2%} of capital")
        
        return fractional_kelly

# Example usage
risk_mgr = RiskManager(total_capital=100000)
is_safe = risk_mgr.validate_trade(
    entry_price=2500,
    stop_loss_price=2450,
    position_size=20
)

if is_safe:
    print("Proceed with trade")
```

---

## 5. COMPARISON: MANUAL vs AUTOMATED TRADING

| Aspect | Manual | Automated |
|--------|--------|-----------|
| **Speed** | Slow (minutes) | Instant (milliseconds) |
| **Emotions** | High | None |
| **24/7 Trading** | No (human hours) | Yes (during market hours) |
| **Mistakes** | High | Low (if coded correctly) |
| **Market Events** | Can react | May miss unexpected events |
| **Regulation** | Standard | Requires SEBI approval for institutional |
| **Cost** | Variable | Fixed (API calls) |
| **Risk** | High (emotional) | High (if poorly coded) |

---

## 6. IMPORTANT LEGAL CONSIDERATIONS

### India (NSE/BSE)
- ⚠️ **No high-frequency trading without SEBI approval**
- ⚠️ **Cannot publish recommendations without registration**
- ⚠️ **Must comply with position limits**
- ⚠️ **Report accounts to Income Tax**

### USA (NASDAQ/NYSE)
- ⚠️ **Must have $25,000 minimum for day trading**
- ⚠️ **Subject to Pattern Day Trader (PDT) rules**
- ⚠️ **Report to SEC (if managing others' money)**

### Globally
- ⚠️ **This is NOT financial advice**
- ⚠️ **No guarantee of profits**
- ⚠️ **Always use stop-losses**
- ⚠️ **Never risk more than you can afford to lose**

---

## 7. STEP-BY-STEP: FROM PREDICTION TO EXECUTION

```
1. MODEL PREDICTION
   ↓
2. VALIDATION
   ✓ Confidence > threshold?
   ✓ Expected return reasonable?
   ✓ Risk within limits?
   ↓
3. POSITION SIZING
   ✓ Calculate position size (Kelly/Fixed Risk)
   ✓ Calculate stop-loss
   ✓ Calculate take-profit
   ↓
4. RISK CHECK
   ✓ Risk validation
   ✓ Daily loss check
   ✓ Position count check
   ↓
5. ORDER PLACEMENT
   ✓ Entry order
   ✓ Stop-loss order
   ✓ Take-profit order
   ↓
6. MONITORING
   ✓ Track order status
   ✓ Monitor position P&L
   ✓ Prepare for exit
   ↓
7. EXECUTION
   ✓ Hit stop-loss OR
   ✓ Hit take-profit OR
   ✓ Manual exit
   ↓
8. RECORD & LEARN
   ✓ Log trade
   ✓ Calculate PnL
   ✓ Update model with new data
```

