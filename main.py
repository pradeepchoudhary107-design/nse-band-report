"""
Fetches daily price history for the full NSE universe, computes the
Pine-indicator-equivalent band width (%) for 1W/2W/1M/3M/6M/12M/3Y,
and writes an Excel workbook with one sheet per period (thinnest bands first).
"""
import time
from datetime import datetime

import pandas as pd
import yfinance as yf

from nse_universe import get_nse_stock_list
from band_calc import compute_all_bands, PERIOD_LABELS

BATCH_SIZE = 50          # tickers per yfinance batch call
HISTORY_PERIOD = "10y"   # enough history for 3Y chunking
SLEEP_BETWEEN_BATCHES = 2.0  # seconds, be gentle with Yahoo Finance


def chunked(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i : i + n]


def fetch_batch(tickers):
    return yf.download(
        tickers=tickers,
        period=HISTORY_PERIOD,
        interval="1d",
        group_by="ticker",
        threads=True,
        progress=False,
        auto_adjust=False,
    )


def get_market_cap(ticker_symbol):
    """
    Fetches market cap for a single ticker using yfinance's lightweight
    fast_info (much quicker than the full .info call, but still one
    network request per stock, so this is the slowest part of the run).
    """
    try:
        fast = yf.Ticker(ticker_symbol).fast_info
        mcap = fast.get("marketCap") if hasattr(fast, "get") else None
        if mcap is None:
            mcap = getattr(fast, "market_cap", None)
        return mcap
    except Exception:
        return None


def main():
    tickers = get_nse_stock_list()
    print(f"Total tickers to process: {len(tickers)}")

    all_rows = []
    total_batches = (len(tickers) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_num, batch in enumerate(chunked(tickers, BATCH_SIZE), start=1):
        print(f"Batch {batch_num}/{total_batches} ({len(batch)} tickers)...")
        try:
            data = fetch_batch(batch)
        except Exception as e:
            print(f"  Batch download failed: {e}")
            time.sleep(SLEEP_BETWEEN_BATCHES)
            continue

        for t in batch:
            try:
                if len(batch) == 1:
                    close = data["Close"].dropna()
                else:
                    if t not in data.columns.get_level_values(0):
                        continue
                    close = data[t]["Close"].dropna()

                if close.empty:
                    continue

                symbol = t.replace(".NS", "")
                widths = compute_all_bands(close)
                price = float(close.iloc[-1])
                mcap = get_market_cap(t)
                time.sleep(0.15)  # small pause per-ticker market-cap call, avoids hammering Yahoo
                row = {"Symbol": symbol, "Price": price, "MarketCap": mcap}
                row.update(widths)
                all_rows.append(row)
            except Exception as e:
                print(f"  Error processing {t}: {e}")

        time.sleep(SLEEP_BETWEEN_BATCHES)

    if not all_rows:
        print("No data fetched at all — aborting.")
        return None

    df = pd.DataFrame(all_rows)
    out_path = f"NSE_Band_Report_{datetime.now().strftime('%Y-%m-%d')}.xlsx"

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for period in PERIOD_LABELS:
            sub = df[["Symbol", "Price", "MarketCap", period]].dropna(subset=[period])
            sub = sub.sort_values(period, ascending=True)  # thinnest first
            sub = sub.rename(columns={period: f"{period}_BandWidth_%"})
            sub.reset_index(drop=True, inplace=True)
            sheet_name = period  # e.g. "1W", "2W", "1M", ...
            sub.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"Report saved: {out_path}  ({len(df)} stocks processed)")
    return out_path


if __name__ == "__main__":
    main()
