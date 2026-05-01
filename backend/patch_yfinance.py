import yfinance as yf

# Just a test to see if yfinance works
stock = yf.Ticker("AAPL")
hist = stock.history(period="1mo")
print(hist.tail())
