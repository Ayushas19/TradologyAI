

function formatLargeNumber(num, curr = window.currentCurrency || '$') {
    if (num === 'N/A' || num === undefined || isNaN(num)) return 'N/A';
    if (num >= 1e12) return curr + (num / 1e12).toFixed(2) + 'T';
    if (num >= 1e9) return curr + (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return curr + (num / 1e6).toFixed(2) + 'M';
    return curr + Number(num).toLocaleString();
}
document.addEventListener('DOMContentLoaded', () => {
    initChart();
});

function initChart() {
    const ctx = document.getElementById('stockChart').getContext('2d');

    const labels = [];
    const historicalData = [];
    let price = 175;
    for (let i = 30; i > 0; i--) {
        labels.push(`Day -${i}`);
        price = price + (Math.random() * 4 - 1.5);
        historicalData.push(price);
    }

    const futureData = new Array(30).fill(null);
    futureData[29] = historicalData[29];
    let futurePrice = historicalData[29];
    for (let i = 1; i <= 14; i++) {
        labels.push(`Day +${i}`);
        futurePrice = futurePrice + (Math.random() * 3 + 0.5);
        futureData.push(futurePrice);
    }

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Historical Price',
                    data: historicalData,
                    borderColor: '#F3F4F6',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                },
                {
                    label: 'AI Projected Path',
                    data: futureData,
                    borderColor: '#3B82F6',
                    borderDash: [5, 5],
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: {
                    display: true,
                    labels: { color: '#9CA3AF' }
                },
                tooltip: {
                    backgroundColor: '#1F1F1F',
                    titleColor: '#F3F4F6',
                    bodyColor: '#9CA3AF',
                    borderColor: '#2D2D2D',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    grid: {
                        color: '#2D2D2D',
                        drawBorder: false,
                    },
                    ticks: {
                        color: '#6B7280',
                        callback: function(value) { return (window.currentCurrency || '$') + value; }
                    }
                }
            }
        }
    });
}

window.triggerPrediction = function() {
    const overlay = document.getElementById('animation-overlay');
    const fill = document.getElementById('progress-fill');
    const stepText = document.getElementById('scanning-step');

    overlay.classList.remove('hidden');

    let progress = 0;
    const steps = [
        "Analyzing Technicals (MACD, RSI)...",
        "Scanning Institutional Order Flow...",
        "Evaluating Options Chain Gamma...",
        "Synthesizing Machine Learning Weights...",
        "Generating Actionable Output..."
    ];
    let currentStep = 0;

    const interval = setInterval(() => {
        progress += Math.random() * 5;
        if (progress > 100) progress = 100;

        fill.style.width = `${progress}%`;

        if (progress > (currentStep + 1) * 20 && currentStep < steps.length - 1) {
            currentStep++;
            stepText.innerText = steps[currentStep];
        }

        if (progress === 100) {
            clearInterval(interval);
            setTimeout(() => {
                overlay.classList.add('hidden');
                document.getElementById('prediction-modal').classList.remove('hidden');

                setTimeout(() => {
                    fill.style.width = '0%';
                    stepText.innerText = steps[0];
                }, 500);
            }, 500);
        }
    }, 50);
};

window.closePrediction = function() {
    document.getElementById('prediction-modal').classList.add('hidden');
};

window.executeTrade = function() {
    const symbol = window.currentStockSymbol || '';

    if (symbol.endsWith('.BO')) {
        const cleanSymbol = symbol.replace('.BO', '');
        window.open(`https:
    } else {

        const cleanSymbol = symbol.replace('.NS', '');
        window.open(`https:
    }
};

async function fetchRealStockData(symbol) {
    window.currentStockSymbol = symbol;
    const loading = document.getElementById('loading');
    const container = document.querySelector('.dashboard-scroll');

    try {
        const response = await fetch(`http:
        if (!response.ok) throw new Error("API failed");

        const data = await response.json();

        const isIndian = data.symbol.endsWith('.NS') || data.symbol.endsWith('.BO') || ['NSE', 'BOM', 'NSI', 'BSE'].includes(data.exchange);
        const curr = isIndian ? '₹' : '$';
        window.currentCurrency = curr;

        const aiSummary = document.getElementById('ai-summary');
        const rec = data.analysis.recommendation;
        const target = data.analysis.target_price;
        const count = data.analysis.analyst_count;

        let sentimentText = "";
        if (rec.includes("BUY")) {
            sentimentText = `strong bullish consensus based on ${count} top Wall Street analysts. The consensus target price is ${curr}${target}, indicating significant upside potential.`;
        } else if (rec.includes("SELL")) {
            sentimentText = `bearish consensus based on ${count} top Wall Street analysts. The consensus target price is ${curr}${target}, suggesting caution and potential downside risk.`;
        } else {
            sentimentText = `neutral stance based on ${count} top Wall Street analysts. The consensus target price is ${curr}${target}, indicating expected consolidation.`;
        }

        aiSummary.innerHTML = `<strong>Wall Street Consensus:</strong> ${data.name} currently holds a <strong>${rec}</strong> rating. Analysis shows a ${sentimentText}`;

        const verdictTitle = document.querySelector('.verdict-title');
        const verdictConfidence = document.querySelector('.verdict-confidence');
        verdictTitle.innerText = rec;

        const verdictBanner = document.querySelector('.verdict-banner');
        verdictBanner.className = 'verdict-banner';
        if(rec.includes("BUY")) verdictBanner.classList.add('buy-banner');
        else if(rec.includes("SELL")) verdictBanner.classList.add('sell-banner');
        else verdictBanner.classList.add('hold-banner');

        const confidence = Math.min(99, 50 + (count));
        verdictConfidence.innerText = `${confidence}% Confidence`;

        document.getElementById('stock-name').innerText = data.name;
        document.getElementById('stock-ticker').innerText = `${data.symbol} · ${data.exchange}`;
        document.getElementById('current-price').innerText = `${curr}${data.current_price}`;

        const priceChangeEl = document.getElementById('price-change');
        if (data.price_change >= 0) {
            priceChangeEl.innerText = `+${data.price_change} (${data.change_pct}%)`;
            priceChangeEl.className = 'price-change positive';
        } else {
            priceChangeEl.innerText = `${data.price_change} (${data.change_pct}%)`;
            priceChangeEl.className = 'price-change negative';
        }

        document.querySelector('.stat-value:nth-child(2)').innerText = formatLargeNumber(data.stats.market_cap, curr);
        document.querySelectorAll('.stat-value')[1].innerText = data.stats.pe_ratio !== 'N/A' ? Number(data.stats.pe_ratio).toFixed(2) : 'N/A';
        document.querySelectorAll('.stat-value')[2].innerText = data.stats.high_52w !== 'N/A' ? `${curr}${Number(data.stats.high_52w).toFixed(2)}` : 'N/A';
        document.querySelectorAll('.stat-value')[3].innerText = data.stats.low_52w !== 'N/A' ? `${curr}${Number(data.stats.low_52w).toFixed(2)}` : 'N/A';

        renderRealChart(data.dates, data.historical_prices, data.prediction_path);

        const newsContainer = document.getElementById('news-container');
        newsContainer.innerHTML = '';
        if (data.news && data.news.length > 0) {
            data.news.forEach(article => {
                const card = document.createElement('div');
                card.className = 'news-card';
                card.innerHTML = `
                    <a href="${article.link}" target="_blank">
                        <h4>${article.title}</h4>
                        <div class="news-meta">
                            <span>${article.publisher}</span>
                            <span>Just now</span>
                        </div>
                    </a>
                `;
                newsContainer.appendChild(card);
            });
        } else {
            newsContainer.innerHTML = '<p style="color: var(--text-tertiary); grid-column: 1 / -1;">No recent news found for this ticker.</p>';
        }

    } catch (error) {
        console.error("Failed to fetch stock data:", error);
    }
}

let stockChartInstance = null;

function renderRealChart(dates, historicalPrices, predictionPath) {
    const ctx = document.getElementById('stockChart').getContext('2d');

    const futureLabels = Array.from({length: 14}, (_, i) => `Day +${i+1}`);
    const allLabels = [...dates, ...futureLabels];

    const paddedPrediction = new Array(historicalPrices.length).fill(null);
    paddedPrediction[historicalPrices.length - 1] = historicalPrices[historicalPrices.length - 1];
    paddedPrediction.push(...predictionPath.slice(1));

    if (stockChartInstance) {
        stockChartInstance.destroy();
    }

    stockChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: allLabels,
            datasets: [
                {
                    label: 'Historical Price',
                    data: historicalPrices,
                    borderColor: '#F3F4F6',
                    borderWidth: 2,
                    tension: 0.1,
                    pointRadius: 0
                },
                {
                    label: 'AI Projected Path',
                    data: paddedPrediction,
                    borderColor: '#3B82F6',
                    borderDash: [5, 5],
                    borderWidth: 2,
                    tension: 0.1,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: { display: true, labels: { color: '#9CA3AF' } }
            },
            scales: {
                x: { display: false },
                y: {
                    grid: { color: '#2D2D2D' },
                    ticks: {
                        color: '#6B7280',
                        callback: function(value) { return (window.currentCurrency || '$') + value; }
                    }
                }
            }
        }
    });
}

const searchInput = document.getElementById('search-input');
const suggestionsBox = document.getElementById('search-suggestions');
const chipsContainer = document.getElementById('stock-chips');

const stockDatabase = [
    { symbol: "AAPL", name: "Apple Inc." },
    { symbol: "MSFT", name: "Microsoft Corporation" },
    { symbol: "TSLA", name: "Tesla Inc." },
    { symbol: "AMZN", name: "Amazon.com Inc." },
    { symbol: "GOOGL", name: "Alphabet Inc." },
    { symbol: "META", name: "Meta Platforms Inc." },
    { symbol: "NVDA", name: "NVIDIA Corporation" },
    { symbol: "IBM", name: "International Business Machines" },
    { symbol: "RELIANCE", name: "Reliance Industries" },
    { symbol: "TCS", name: "Tata Consultancy Services" },
    { symbol: "INFY", name: "Infosys Limited" },
    { symbol: "HDFCBANK", name: "HDFC Bank Limited" },
    { symbol: "MARUTI", name: "Maruti Suzuki India" },
    { symbol: "SBIN", name: "State Bank of India" }
];

searchInput.addEventListener('input', async function (e) {
    const val = this.value;
    suggestionsBox.innerHTML = '';

    if (!val) {
        suggestionsBox.classList.add('hidden');
        return;
    }

    try {
        const response = await fetch(`http:
        if (!response.ok) throw new Error("Search API failed");

        const matches = await response.json();

        if (matches.length > 0) {
            suggestionsBox.classList.remove('hidden');
            matches.slice(0, 6).forEach(match => {
                const div = document.createElement('div');
                div.className = 'suggestion-item';
                div.innerHTML = `
                    <span class="suggestion-symbol">${match.symbol}</span>
                    <span class="suggestion-name">${match.name}</span>
                    <span style="font-size: 11px; color: #6b7280; float: right;">${match.exchange}</span>
                `;
                div.onclick = () => {
                    searchInput.value = match.symbol;
                    suggestionsBox.classList.add('hidden');
                    fetchRealStockData(match.symbol);
                };
                suggestionsBox.appendChild(div);
            });
        } else {
            suggestionsBox.classList.add('hidden');
        }
    } catch (err) {
        console.error("Search error:", err);
        suggestionsBox.classList.add('hidden');
    }
});

searchInput.addEventListener('keypress', async function (e) {
    if (e.key === 'Enter') {
        const val = this.value;
        suggestionsBox.classList.add('hidden');

        try {

            const response = await fetch(`http:
            const matches = await response.json();

            if (matches && matches.length > 0) {
                const bestMatch = matches[0].symbol;
                this.value = bestMatch;
                fetchRealStockData(bestMatch);
            } else {
                fetchRealStockData(val.toUpperCase());
            }
        } catch (err) {
            fetchRealStockData(val.toUpperCase());
        }
    }
});

document.addEventListener('click', (e) => {
    if (!e.target.closest('.search-wrapper')) {
        suggestionsBox.classList.add('hidden');
    }
});

async function loadWatchlist() {
    try {
        const res = await fetch('http://localhost:8000/api/stocks');
        if (res.ok) {
            const stocks = await res.json();
            chipsContainer.innerHTML = '';

            stocks.slice(0, 15).forEach(sym => {
                const chip = document.createElement('div');
                chip.className = 'chip';
                chip.innerText = sym;
                chip.onclick = () => {
                    searchInput.value = sym;
                    fetchRealStockData(sym);

                    document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
                    chip.classList.add('active');
                };
                chipsContainer.appendChild(chip);
            });
        }
    } catch (e) {
        console.error("Could not load watchlist", e);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    fetchRealStockData('AAPL');
    loadWatchlist();
});
