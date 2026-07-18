"""
Fetches the full list of NSE-listed equity symbols.
Source: NSE's public archived equity list CSV.
"""
import pandas as pd
import requests

NSE_EQUITY_LIST_URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
CACHE_PATH = "nse_equity_list.csv"

# A small fallback list used only if NSE download fails on first-ever run
# (keeps the pipeline from crashing completely; replace/extend as needed)
FALLBACK_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "SBIN",
    "HINDUNILVR", "ITC", "BHARTIARTL", "LT",
]


def get_nse_stock_list(cache_path: str = CACHE_PATH):
    """
    Returns a list of Yahoo-Finance-style tickers, e.g. ['RELIANCE.NS', 'TCS.NS', ...]
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    try:
        r = requests.get(NSE_EQUITY_LIST_URL, headers=headers, timeout=20)
        r.raise_for_status()
        with open(cache_path, "wb") as f:
            f.write(r.content)
        print("Downloaded fresh NSE equity list.")
    except Exception as e:
        print(f"Warning: could not download fresh NSE list ({e}).")

    try:
        df = pd.read_csv(cache_path)
        symbols = df["SYMBOL"].astype(str).str.strip().tolist()
    except Exception as e:
        print(f"Warning: could not read cached list ({e}). Using fallback list.")
        symbols = FALLBACK_SYMBOLS

    tickers = [f"{s}.NS" for s in symbols if s]
    return tickers


if __name__ == "__main__":
    tickers = get_nse_stock_list()
    print(f"Total tickers found: {len(tickers)}")
    print(tickers[:10])
