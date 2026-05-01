import yfinance as yf

# Note: Indian markets are closed today (May 1st, Labour Day), so we'll test with AAPL (Apple)
symbol = "AAPL"
print(f"Connecting to Yahoo Finance for {symbol}...")
ticker = yf.Ticker(symbol)

# Get 1-day period with 1-minute interval for real-time data
hist = ticker.history(period="1d", interval="1m")

if not hist.empty:
    current_price = float(hist['Close'].iloc[-1])
    print(f"Successfully fetched Real-Time Data!")
    print(f"Current Live Price: ${current_price:.2f}")
    print(f"Last updated at: {hist.index[-1]}")
    
    info = ticker.info
    print(f"Market Cap: ${info.get('marketCap')}")
    print(f"P/E Ratio: {info.get('trailingPE')}")
else:
    print("Market might be closed or data unavailable at this moment.")
