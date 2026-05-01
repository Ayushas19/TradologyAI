with open("app.py", "r") as f:
    content = f.read()

old_block = """    try:
        # Try a quick scan of 3 stocks to prevent timeout
        signals = scanner.scan_all_stocks(STOCK_LIST[:3])
        return signals
    except Exception as e:"""

new_block = """    try:
        # Try a quick scan of 3 stocks to prevent timeout
        signals = scanner.scan_all_stocks(STOCK_LIST[:3])
        if not signals:
            raise Exception("No signals found in db")
        return signals
    except Exception as e:"""

content = content.replace(old_block, new_block)

with open("app.py", "w") as f:
    f.write(content)
