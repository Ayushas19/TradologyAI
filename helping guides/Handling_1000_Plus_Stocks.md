# Handling 1000+ Stocks: Complete Optimization Guide

## Problem Statement
- 1000+ stocks need daily price data
- API rate limits (yfinance: 2000 requests/hour)
- Memory constraints (storing all data in RAM)
- Processing time (scanning 1000 stocks = hours)
- Need to update efficiently without redundant calls

## Solution Architecture

```
1000+ Stocks
    ↓
├─ Batch Processing (100-200 at a time)
├─ Local Database (PostgreSQL/SQLite)
├─ Caching Layer (Redis)
├─ Parallel Processing (Multi-threading)
└─ Scheduled Updates (Daily @ 4 PM)
```

---

## 1. EFFICIENT DATA RETRIEVAL FOR 1000+ STOCKS

### Strategy A: Batch Download with Caching

```python
import yfinance as yf
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BulkStockDataManager:
    """
    Efficiently manage data for 1000+ stocks
    """
    
    def __init__(self, db_path='stocks.db', cache_hours=24):
        self.db_path = db_path
        self.cache_hours = cache_hours
        self.create_database()
    
    def create_database(self):
        """Create SQLite database for storing stock data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Prices table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prices (
                id INTEGER PRIMARY KEY,
                symbol TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                UNIQUE(symbol, date)
            )
        ''')
        
        # Metadata table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metadata (
                symbol TEXT PRIMARY KEY,
                last_updated TEXT,
                company_name TEXT,
                sector TEXT,
                market_cap REAL
            )
        ''')
        
        # Cache table (for quick lookups)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS features (
                id INTEGER PRIMARY KEY,
                symbol TEXT NOT NULL,
                date TEXT NOT NULL,
                sma_20 REAL,
                sma_50 REAL,
                rsi REAL,
                macd REAL,
                atr REAL,
                UNIQUE(symbol, date)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        logger.info("Database initialized")
    
    def get_stock_list(self, source='nifty500'):
        """
        Get list of stocks to track
        
        Options:
        - 'nifty500' - NSE Nifty 500 stocks
        - 'nifty50' - Top 50 stocks
        - 'sensex' - BSE top 30
        - 'custom' - Your own list
        """
        
        if source == 'nifty500':
            # Get Nifty 500 list from NSE
            url = 'https://www.nseindia.com/api/equity-stockIndices?index=NIFTY500'
            # Or use this static list (update periodically)
            nifty500 = [
                'RELIANCE', 'TCS', 'INFY', 'WIPRO', 'MARUTI',
                'HDFC', 'ICICIBANK', 'AXISBANK', 'KOTAK', 'SBIBANK',
                'BAJAJFINSV', 'BAJAJ-AUTO', 'HEROMOTOCORP', 'TATAMOTORS', 'EICHERMOT',
                # ... add all 500 stocks
                'STOCK1', 'STOCK2', 'STOCK3'  # etc
            ]
            return nifty500
        
        elif source == 'nifty50':
            nifty50 = [
                'RELIANCE', 'TCS', 'INFY', 'WIPRO', 'MARUTI',
                'HDFC', 'ICICIBANK', 'AXISBANK', 'KOTAK', 'SBIBANK',
                # ... 40 more
            ]
            return nifty50
        
        elif source == 'custom':
            # Load from CSV
            df = pd.read_csv('my_stocks.csv')
            return df['symbol'].tolist()
    
    def is_cache_valid(self, symbol):
        """Check if cached data is still valid"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT last_updated FROM metadata WHERE symbol = ?',
            (symbol,)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return False
        
        last_updated = datetime.strptime(result[0], '%Y-%m-%d %H:%M:%S')
        age_hours = (datetime.now() - last_updated).total_seconds() / 3600
        
        return age_hours < self.cache_hours
    
    def download_single_stock(self, symbol, period='1y', retry=3):
        """
        Download data for single stock with retry logic
        """
        for attempt in range(retry):
            try:
                # Add .NS for NSE stocks
                ticker_symbol = f"{symbol}.NS" if not symbol.endswith(('.NS', '.BO')) else symbol
                
                logger.info(f"Downloading {symbol} (attempt {attempt+1}/{retry})")
                
                data = yf.download(
                    ticker_symbol,
                    period=period,
                    progress=False,
                    timeout=10
                )
                
                if data.empty:
                    logger.warning(f"No data for {symbol}")
                    return None
                
                return data
                
            except Exception as e:
                logger.warning(f"Error downloading {symbol}: {str(e)}")
                if attempt < retry - 1:
                    time.sleep(2)  # Wait before retry
                else:
                    logger.error(f"Failed to download {symbol} after {retry} attempts")
                    return None
    
    def save_to_database(self, symbol, data):
        """Save downloaded data to SQLite"""
        if data is None or data.empty:
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            for date, row in data.iterrows():
                cursor.execute('''
                    INSERT OR REPLACE INTO prices 
                    (symbol, date, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    symbol,
                    date.strftime('%Y-%m-%d'),
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    int(row['Volume'])
                ))
            
            # Update metadata
            cursor.execute('''
                INSERT OR REPLACE INTO metadata
                (symbol, last_updated)
                VALUES (?, ?)
            ''', (symbol, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            
            conn.commit()
            logger.info(f"Saved {len(data)} records for {symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving {symbol}: {str(e)}")
            return False
        
        finally:
            conn.close()
    
    def batch_download(self, stock_list, batch_size=50, max_workers=5, period='1y'):
        """
        Download multiple stocks in parallel batches
        
        Strategy:
        - Process in batches of 50 to avoid overwhelming server
        - Use parallel processing within each batch
        - Respect API rate limits
        """
        
        logger.info(f"Starting batch download for {len(stock_list)} stocks")
        print(f"\n{'='*60}")
        print(f"BULK DOWNLOAD: {len(stock_list)} Stocks")
        print(f"Batch Size: {batch_size} | Workers: {max_workers}")
        print(f"{'='*60}\n")
        
        successful = 0
        failed = 0
        skipped = 0
        
        # Process in batches
        for batch_start in range(0, len(stock_list), batch_size):
            batch_end = min(batch_start + batch_size, len(stock_list))
            batch = stock_list[batch_start:batch_end]
            
            print(f"\n⏱️  Processing batch {batch_start//batch_size + 1}: "
                  f"{batch_start+1}-{batch_end} ({len(batch)} stocks)")
            print(f"{'─'*60}")
            
            # Parallel processing within batch
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {}
                
                for symbol in batch:
                    # Skip if cache is valid
                    if self.is_cache_valid(symbol):
                        print(f"  ⏭️  SKIP {symbol} (cached)")
                        skipped += 1
                        continue
                    
                    future = executor.submit(self.download_single_stock, symbol, period)
                    futures[future] = symbol
                
                # Process completed downloads
                for future in as_completed(futures):
                    symbol = futures[future]
                    try:
                        data = future.result()
                        if data is not None:
                            if self.save_to_database(symbol, data):
                                successful += 1
                                print(f"  ✓ {symbol}")
                            else:
                                failed += 1
                                print(f"  ✗ {symbol} (save failed)")
                        else:
                            failed += 1
                            print(f"  ✗ {symbol} (no data)")
                    except Exception as e:
                        failed += 1
                        logger.error(f"Exception for {symbol}: {str(e)}")
                        print(f"  ✗ {symbol} (error)")
            
            # Rate limiting: wait between batches
            if batch_end < len(stock_list):
                wait_time = 5
                print(f"\n⏳ Waiting {wait_time}s before next batch...")
                time.sleep(wait_time)
        
        # Summary
        print(f"\n{'='*60}")
        print(f"DOWNLOAD COMPLETE")
        print(f"{'='*60}")
        print(f"✓ Successful: {successful}")
        print(f"✗ Failed: {failed}")
        print(f"⏭️  Skipped (cached): {skipped}")
        print(f"Total: {successful + failed + skipped}/{len(stock_list)}")
        print(f"{'='*60}\n")
        
        return {
            'successful': successful,
            'failed': failed,
            'skipped': skipped
        }
    
    def get_latest_data(self, symbol, days=60):
        """Retrieve latest data from database"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT date, open, high, low, close, volume
            FROM prices
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=(symbol, days))
        conn.close()
        
        df['date'] = pd.to_datetime(df['date'])
        return df.sort_values('date')
    
    def get_all_latest_prices(self):
        """Get latest price for all stocks (for portfolio view)"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT symbol, date, close
            FROM prices
            WHERE (symbol, date) IN (
                SELECT symbol, MAX(date)
                FROM prices
                GROUP BY symbol
            )
            ORDER BY symbol
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def export_to_csv(self, symbol=None):
        """Export data to CSV"""
        conn = sqlite3.connect(self.db_path)
        
        if symbol:
            query = f'SELECT * FROM prices WHERE symbol = "{symbol}"'
            filename = f'{symbol}_data.csv'
        else:
            query = 'SELECT * FROM prices'
            filename = 'all_stocks_data.csv'
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        df.to_csv(filename, index=False)
        logger.info(f"Exported to {filename}")


# USAGE
if __name__ == "__main__":
    manager = BulkStockDataManager()
    
    # Get stock list
    stocks = manager.get_stock_list('nifty50')
    print(f"Stocks to download: {stocks}")
    
    # Download all stocks
    result = manager.batch_download(
        stocks,
        batch_size=50,
        max_workers=5,
        period='1y'
    )
    
    # Retrieve data
    data = manager.get_latest_data('RELIANCE', days=60)
    print(data.head())
    
    # Export
    manager.export_to_csv('RELIANCE')
```

---

## 2. SCHEDULED UPDATES (Only New Data)

```python
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

class ScheduledUpdater:
    """
    Update stock data on a schedule
    Only downloads data that's missing (incremental updates)
    """
    
    def __init__(self, db_manager):
        self.manager = db_manager
        self.scheduler = BackgroundScheduler()
        
    def get_missing_dates(self, symbol, start_date=None):
        """
        Find which dates are missing for a stock
        Only download those dates
        """
        conn = sqlite3.connect(self.manager.db_path)
        cursor = conn.cursor()
        
        # Get latest date in database
        cursor.execute(
            'SELECT MAX(date) FROM prices WHERE symbol = ?',
            (symbol,)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result[0] is None:
            # No data yet, download full year
            return None
        
        latest_date = datetime.strptime(result[0], '%Y-%m-%d')
        days_missing = (datetime.now() - latest_date).days
        
        if days_missing > 0:
            # Download only missing days
            return f'{days_missing}d'
        
        return None
    
    def update_single_stock(self, symbol):
        """Update single stock with only new data"""
        days_needed = self.get_missing_dates(symbol)
        
        if days_needed is None:
            logger.info(f"{symbol}: No update needed")
            return True
        
        logger.info(f"{symbol}: Updating {days_needed}")
        
        data = self.manager.download_single_stock(symbol, period=days_needed)
        if data is not None:
            self.manager.save_to_database(symbol, data)
            return True
        
        return False
    
    def daily_update(self, stock_list):
        """
        Run daily update at 4 PM (after market close)
        Only update with missing data
        """
        logger.info(f"Starting daily update at {datetime.now()}")
        
        successful = 0
        failed = 0
        
        for symbol in stock_list:
            if self.update_single_stock(symbol):
                successful += 1
            else:
                failed += 1
            
            time.sleep(0.5)  # Throttle requests
        
        logger.info(f"Daily update complete: {successful} OK, {failed} failed")
    
    def schedule_daily_update(self, stock_list, hour=16, minute=0):
        """
        Schedule daily update at specific time
        Default: 4 PM (16:00)
        """
        self.scheduler.add_job(
            self.daily_update,
            'cron',
            hour=hour,
            minute=minute,
            args=[stock_list],
            id='daily_stock_update'
        )
        
        self.scheduler.start()
        logger.info(f"Scheduled daily update at {hour:02d}:{minute:02d}")
        
        # Ensure scheduler stops on exit
        atexit.register(lambda: self.scheduler.shutdown())

# USAGE
# updater = ScheduledUpdater(manager)
# stocks = manager.get_stock_list('nifty50')
# updater.schedule_daily_update(stocks, hour=16, minute=0)  # 4 PM daily
```

---

## 3. PARALLEL FEATURE CALCULATION FOR 1000+ STOCKS

```python
import ta
import numpy as np
from multiprocessing import Pool, cpu_count

class FeatureCalculator:
    """
    Calculate technical indicators for all stocks in parallel
    """
    
    def __init__(self, db_manager):
        self.manager = db_manager
    
    @staticmethod
    def calculate_features(symbol, manager):
        """Calculate features for single stock"""
        try:
            df = manager.get_latest_data(symbol, days=100)
            
            if len(df) < 20:
                return None
            
            # Technical indicators
            df['SMA_20'] = ta.trend.sma_indicator(df['close'], window=20)
            df['SMA_50'] = ta.trend.sma_indicator(df['close'], window=50)
            df['RSI'] = ta.momentum.rsi(df['close'], window=14)
            df['MACD'] = ta.trend.macd_diff(df['close'])
            df['ATR'] = ta.volatility.average_true_range(
                df['high'], df['low'], df['close'], window=14
            )
            
            # Save to database
            latest = df.iloc[-1]
            conn = sqlite3.connect(manager.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO features
                (symbol, date, sma_20, sma_50, rsi, macd, atr)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol,
                latest['date'].strftime('%Y-%m-%d'),
                latest['SMA_20'],
                latest['SMA_50'],
                latest['RSI'],
                latest['MACD'],
                latest['ATR']
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Error calculating features for {symbol}: {str(e)}")
            return False
    
    def calculate_all_stocks_parallel(self, stock_list):
        """
        Calculate features for all stocks using multiprocessing
        Uses all available CPU cores
        """
        print(f"\n{'='*60}")
        print(f"CALCULATING FEATURES: {len(stock_list)} Stocks")
        print(f"CPU Cores: {cpu_count()}")
        print(f"{'='*60}\n")
        
        successful = 0
        failed = 0
        
        # Use multiprocessing for CPU-bound task
        with Pool(processes=cpu_count()) as pool:
            results = []
            
            for symbol in stock_list:
                result = pool.apply_async(
                    self.calculate_features,
                    (symbol, self.manager)
                )
                results.append((symbol, result))
            
            # Collect results
            for symbol, result in results:
                try:
                    if result.get(timeout=30):
                        successful += 1
                        print(f"✓ {symbol}")
                    else:
                        failed += 1
                        print(f"✗ {symbol}")
                except Exception as e:
                    failed += 1
                    print(f"✗ {symbol}: {str(e)}")
        
        print(f"\n{'='*60}")
        print(f"Features Calculated: {successful} OK, {failed} failed")
        print(f"{'='*60}\n")
```

---

## 4. SCANNING 1000+ STOCKS FOR SIGNALS

```python
class BulkScanner:
    """
    Scan 1000+ stocks for trading signals efficiently
    """
    
    def __init__(self, db_manager, feature_calculator):
        self.manager = db_manager
        self.features = feature_calculator
    
    def scan_all_stocks(self, stock_list, strategy='momentum'):
        """
        Scan all stocks for signals
        Returns top candidates for trading
        """
        print(f"\n{'='*60}")
        print(f"SCANNING {len(stock_list)} STOCKS FOR SIGNALS")
        print(f"Strategy: {strategy}")
        print(f"{'='*60}\n")
        
        candidates = []
        
        for i, symbol in enumerate(stock_list, 1):
            try:
                signal = self.evaluate_signal(symbol, strategy)
                
                if signal and signal['score'] > 0.7:  # Strong signal
                    candidates.append(signal)
                    print(f"[{i}/{len(stock_list)}] 🟢 {symbol}: {signal['score']:.2f}")
                elif signal:
                    print(f"[{i}/{len(stock_list)}] 🟡 {symbol}: {signal['score']:.2f}")
                else:
                    print(f"[{i}/{len(stock_list)}] ⚪ {symbol}: No signal")
                
            except Exception as e:
                print(f"[{i}/{len(stock_list)}] ✗ {symbol}: Error")
                logger.error(f"Error scanning {symbol}: {str(e)}")
            
            # Throttle
            if i % 100 == 0:
                print(f"\n   Processed {i}/{len(stock_list)} stocks...\n")
        
        # Sort by score
        candidates = sorted(candidates, key=lambda x: x['score'], reverse=True)
        
        print(f"\n{'='*60}")
        print(f"TOP CANDIDATES ({len(candidates)} found)")
        print(f"{'='*60}\n")
        
        for i, signal in enumerate(candidates[:20], 1):
            print(f"{i}. {signal['symbol']}: {signal['score']:.2f}")
            print(f"   Current: ₹{signal['current_price']:.2f}")
            print(f"   Target: ₹{signal['target_price']:.2f} ({signal['change_pct']:+.1f}%)")
            print()
        
        return candidates
    
    def evaluate_signal(self, symbol, strategy):
        """Evaluate signal for a single stock"""
        conn = sqlite3.connect(self.manager.db_path)
        
        # Get latest features
        query = '''
            SELECT sma_20, sma_50, rsi, macd, atr
            FROM features
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT 1
        '''
        
        cursor = conn.cursor()
        cursor.execute(query, (symbol,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return None
        
        sma_20, sma_50, rsi, macd, atr = result
        
        if strategy == 'momentum':
            # Strong uptrend: SMA20 > SMA50 + RSI > 50
            if sma_20 > sma_50 and rsi > 50 and macd > 0:
                score = (rsi / 100) * 0.5 + 0.3
                target_change = 5  # Expected 5% upside
                
                # Get current price
                df = self.manager.get_latest_data(symbol, days=1)
                current_price = df['close'].iloc[-1]
                target_price = current_price * (1 + target_change/100)
                
                return {
                    'symbol': symbol,
                    'score': min(score, 1.0),
                    'signal': 'BUY',
                    'current_price': current_price,
                    'target_price': target_price,
                    'change_pct': target_change,
                    'reason': f'SMA20>{sma_50:.0f}, RSI={rsi:.0f}, MACD positive'
                }
        
        return None

# USAGE
manager = BulkStockDataManager()
calc = FeatureCalculator(manager)
scanner = BulkScanner(manager, calc)

stocks = manager.get_stock_list('nifty50')

# 1. Download all data
manager.batch_download(stocks, batch_size=50, max_workers=5)

# 2. Calculate features
calc.calculate_all_stocks_parallel(stocks)

# 3. Scan for signals
candidates = scanner.scan_all_stocks(stocks, strategy='momentum')
```

---

## 5. PERFORMANCE COMPARISON

### Without Optimization (Sequential)
```
1000 stocks × 2 seconds per download = 2000 seconds = 33 minutes
Plus feature calculation: 30 minutes
Total: ~63 minutes
```

### With Optimization (Batch + Parallel)
```
1000 stocks / 50 batch_size × 5 workers = 200 seconds = 3.3 minutes
Plus parallel feature calculation: 3-5 minutes
Total: ~10 minutes
```

**6-7x faster! ⚡**

---

## 6. MEMORY OPTIMIZATION FOR 1000+ STOCKS

```python
class MemoryOptimizedManager(BulkStockDataManager):
    """
    Store data efficiently to minimize RAM usage
    """
    
    def get_data_in_chunks(self, symbol, chunk_size=30):
        """Retrieve data in chunks instead of all at once"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT date, open, high, low, close, volume
            FROM prices
            WHERE symbol = ?
            ORDER BY date
        '''
        
        # Use iterator for memory efficiency
        chunks = pd.read_sql_query(
            query,
            conn,
            params=(symbol,),
            chunksize=chunk_size
        )
        
        for chunk in chunks:
            yield chunk
        
        conn.close()
    
    def process_stocks_efficiently(self, stock_list, process_func):
        """
        Process stocks one at a time to avoid memory buildup
        """
        results = []
        
        for symbol in stock_list:
            # Process one stock at a time
            for chunk in self.get_data_in_chunks(symbol, chunk_size=100):
                result = process_func(symbol, chunk)
                results.append(result)
            
            # Clear any temporary variables
            del chunk
        
        return results
```

---

## 7. SETUP FOR 1000+ STOCKS - COMPLETE WORKFLOW

```python
# setup_bulk_system.py

def setup_and_run():
    """Complete setup for trading 1000+ stocks"""
    
    print("🚀 SETTING UP BULK STOCK TRADING SYSTEM")
    print("="*60)
    
    # 1. Initialize
    manager = BulkStockDataManager('stocks_1000.db')
    updater = ScheduledUpdater(manager)
    calc = FeatureCalculator(manager)
    scanner = BulkScanner(manager, calc)
    
    # 2. Get stock list
    print("\n1️⃣  LOADING STOCK LIST...")
    stocks = manager.get_stock_list('nifty500')
    print(f"   Loaded {len(stocks)} stocks")
    
    # 3. Initial bulk download (First time only!)
    print("\n2️⃣  INITIAL DATA DOWNLOAD...")
    print("   (This will take 15-20 minutes on first run)")
    result = manager.batch_download(
        stocks,
        batch_size=100,
        max_workers=10,
        period='2y'
    )
    
    # 4. Calculate features
    print("\n3️⃣  CALCULATING TECHNICAL INDICATORS...")
    calc.calculate_all_stocks_parallel(stocks)
    
    # 5. Initial scan
    print("\n4️⃣  SCANNING FOR SIGNALS...")
    candidates = scanner.scan_all_stocks(stocks, strategy='momentum')
    
    # 6. Schedule daily updates
    print("\n5️⃣  SCHEDULING DAILY UPDATES...")
    updater.schedule_daily_update(stocks, hour=16, minute=0)
    print("   Updates scheduled for 4 PM daily")
    
    print("\n" + "="*60)
    print("✓ SETUP COMPLETE")
    print("="*60)
    
    return manager, updater, calc, scanner

if __name__ == "__main__":
    manager, updater, calc, scanner = setup_and_run()
    
    # Keep running to allow scheduled updates
    try:
        print("\n🔄 System running... (Press Ctrl+C to stop)")
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
```

---

## 8. TIME & RESOURCE ESTIMATES

| Task | Stocks | Time | Frequency |
|------|--------|------|-----------|
| **Initial Download** | 1000 | 20 min | 1x |
| **Daily Update** | 1000 | 3 min | Daily |
| **Feature Calc** | 1000 | 5 min | Daily |
| **Scanning** | 1000 | 5 min | Daily |
| **Total Daily** | 1000 | 13 min | Daily |

---

## 9. COST COMPARISON

| Approach | Cost | Speed | Maintenance |
|----------|------|-------|-------------|
| **yfinance (Free)** | $0 | 10-15 min | High |
| **Alpha Vantage** | $30-60/mo | 5-10 min | Medium |
| **Professional API** | $100-500+/mo | 1-5 min | Low |

---

## 10. DATABASE QUERY EXAMPLES

```python
# Find stocks with strongest momentum
def get_top_momentum_stocks(manager, limit=10):
    conn = sqlite3.connect(manager.db_path)
    
    query = '''
    SELECT f.symbol, f.rsi, p.close, 
           ((p.close - LAG(p.close, 5) OVER (PARTITION BY p.symbol ORDER BY p.date)) / 
            LAG(p.close, 5) OVER (PARTITION BY p.symbol ORDER BY p.date)) * 100 AS return_5d
    FROM features f
    JOIN prices p ON f.symbol = p.symbol AND f.date = p.date
    WHERE f.date = (SELECT MAX(date) FROM features)
    AND f.rsi > 60
    ORDER BY return_5d DESC
    LIMIT ?
    '''
    
    result = pd.read_sql_query(query, conn, params=(limit,))
    conn.close()
    return result

# Find stocks with breakout (price above SMA50)
def get_breakout_stocks(manager):
    conn = sqlite3.connect(manager.db_path)
    
    query = '''
    SELECT symbol, close, sma_50,
           ((close - sma_50) / sma_50) * 100 AS breakout_pct
    FROM features
    WHERE date = (SELECT MAX(date) FROM features)
    AND close > sma_50 * 1.02
    ORDER BY breakout_pct DESC
    '''
    
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result
```

---

## 11. TROUBLESHOOTING COMMON ISSUES

### Issue: "Too many API requests"
**Solution**: Reduce batch_size, increase wait time between batches
```python
manager.batch_download(stocks, batch_size=25, max_workers=3)
time.sleep(10)  # Wait 10 seconds between batches
```

### Issue: "Out of memory"
**Solution**: Process in smaller batches
```python
for batch in chunks(stock_list, 100):
    manager.batch_download(batch)
    gc.collect()  # Force garbage collection
```

### Issue: "Database locked"
**Solution**: Use connection pooling or increase timeout
```python
import sqlite3
conn = sqlite3.connect(db_path, timeout=10)
```

### Issue: "Some stocks have no data"
**Solution**: Use try-catch and skip invalid symbols
```python
try:
    data = manager.download_single_stock(symbol)
except:
    logger.warning(f"Skipping {symbol}")
    continue
```

