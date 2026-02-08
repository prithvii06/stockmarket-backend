from flask import Flask, request, jsonify
import requests
import time

CACHE = None
LAST_FETCH = 0
CACHE_DURATION = 60  # seconds


app = Flask(__name__)

COMPANIES = {
    "TCS": "Tata Consultancy Services",
    "INFY": "Infosys Limited",
    "RELIANCE": "Reliance Industries",
    "HDFCBANK": "HDFC Bank"
}

WATCHLIST = list(COMPANIES.keys())


def fetch_yahoo_quote(symbol):
    yahoo_symbol = f"{symbol}.NS"
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}"

    headers = {"User-Agent": "Mozilla/5.0"}

    r = requests.get(url, headers=headers)
    data = r.json()

    result = data["chart"]["result"][0]
    meta = result["meta"]

    price = meta["regularMarketPrice"]
    previous = meta["chartPreviousClose"]

    change = price - previous
    percent = (change / previous) * 100

    return {
        "symbol": symbol,
        "companyName": COMPANIES.get(symbol, symbol),
        "price": round(price, 2),
        "change": round(change, 2),
        "percent": round(percent, 2),
        "high": meta["regularMarketDayHigh"],
        "low": meta["regularMarketDayLow"]
    }




@app.route("/stocks")
def stocks():
    global CACHE, LAST_FETCH

    now = time.time()

    # Serve cached data if still valid
    if CACHE and (now - LAST_FETCH < CACHE_DURATION):
        print("Serving from cache...")
        return jsonify(CACHE)

    market_data = []

    for symbol in WATCHLIST:
        try:
            market_data.append(fetch_yahoo_quote(symbol))
        except:
            if CACHE:
                cached_stock = next(
                    (s for s in CACHE if s["symbol"] == symbol),
                    None
                )

                if cached_stock:
                    import random

                    simulated_price = cached_stock["price"] * (1 + random.uniform(-0.002, 0.002))
                    change = simulated_price - cached_stock["price"]
                    percent = (change / cached_stock["price"]) * 100

                    market_data.append({
                        "symbol": symbol,
                        "companyName": cached_stock["companyName"],
                        "price": round(simulated_price, 2),
                        "change": round(change, 2),
                        "percent": round(percent, 2),
                        "high": cached_stock["high"],
                        "low": cached_stock["low"]
                    })
                else:
                    market_data.append({"symbol": symbol, "error": "unavailable"})


    CACHE = market_data
    LAST_FETCH = now

    return jsonify(market_data)



import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)



