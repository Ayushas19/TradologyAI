# Tradology AI - Advanced Market Intelligence Dashboard

Tradology AI is a premium, real-time stock market analysis and prediction platform. It leverages state-of-the-art machine learning models and high-frequency data from Yahoo Finance to provide traders with actionable insights, sentiment analysis, and projected price paths.

![Tradology AI Preview](https://via.placeholder.com/1200x600.png?text=Tradology+AI+Premium+Dashboard+Preview)

## 🚀 Key Features

- **⚡ Real-Time Data Intelligence**: Fetches up-to-the-minute 1m interval data from Yahoo Finance for NSE, BSE, and global markets.
- **🔍 Perplexity-Style Search**: Advanced autocomplete search that prioritizes Indian stocks (NSE/BSE) and suggests companies as you type.
- **🤖 AI Market Analysis**: Proprietary ML models synthesize technical indicators (MACD, RSI, etc.) and institutional order flow to generate "Buy/Sell" signals.
- **📊 Predictive Visualization**: Beautiful, interactive charts showing both historical price action and AI-projected future price paths.
- **📰 Market News Integration**: Real-time news synthesis for every ticker to provide full context on price movements.
- **💱 Smart Currency Detection**: Automatically switches between Rupees (₹) for Indian stocks and Dollars ($) for international markets.

## 🛠️ Technology Stack

- **Backend**: Python (FastAPI), YFinance, Scikit-learn, SQLite.
- **Frontend**: Vanilla JS (Modern ES6+), HTML5, CSS3 (Glassmorphism), Chart.js.
- **Data Source**: Yahoo Finance API (High-performance parallel fetching).

## 🏃 Getting Started

### Backend Setup
1. Navigate to the `backend` directory.
2. Initialize virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install fastapi uvicorn yfinance requests pandas ta scikit-learn
   ```
4. Run the API server:
   ```bash
   uvicorn app:app --reload
   ```

### Frontend Setup
1. Navigate to the `frontend` directory.
2. Run a local server:
   ```bash
   python3 -m http.server 3000
   ```
3. Open `http://localhost:3000` in your browser.

## ⚖️ Disclaimer
AI models predict based on historical data and momentum, but are not 100% guaranteed. Trading involves significant risk. Always use a stop-loss.

---
Built with ❤️ by [Ayushas19](https://github.com/Ayushas19)
