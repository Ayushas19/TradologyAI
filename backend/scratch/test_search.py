import requests
url = "https://query2.finance.yahoo.com/v1/finance/search?q=Reliance&quotesCount=10&newsCount=0"
headers = {'User-Agent': 'Mozilla/5.0'}
response = requests.get(url, headers=headers)
print(response.json())
