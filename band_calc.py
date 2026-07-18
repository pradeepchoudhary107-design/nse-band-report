"""
Replicates the Pine Script indicator's "blue band" (U1/L1) width calculation,
expressed as a % of price, for a fixed set of chunk durations:
1W, 2W, 1M, 3M, 6M, 12M, 3Y.

Pine logic being mirrored:
  band_offset   = stdev * 0.22   (min-clamped)
  midline_step  = stdev * 2.2    (min-clamped)
  U1_top        = close + midline_step + band_offset
  L1_bot        = close - midline_step - band_offset
  width         = U1_top - L1_bot = 2*(midline_step + band_offset)
  width_pct     = width / close * 100

Stats (stdev, close) are taken from the LAST FULLY COMPLETED chunk,
same as the indicator does (hist_close / hist_stdev).
"""
import numpy as np
import pandas as pd

FIXED_BAND_THICKNESS_MULT = 0.22
FIXED_MIDLINE_STEP_MULT = 2.2

# Approximate tick-size fallback (Pine uses syminfo.mintick; we don't have
# per-symbol tick size here, so a small constant is used only as a floor
# for the rare case of zero volatility).
APPROX_MINTICK = 0.05

PERIOD_LABELS = ["1W", "2W", "1M", "3M", "6M", "12M", "3Y"]


def _band_width_pct(stdev: float, center: float) -> float:
    if center is None or center == 0 or pd.isna(center) or pd.isna(stdev):
        return np.nan

    band_offset = stdev * FIXED_BAND_THICKNESS_MULT
    if band_offset == 0 or band_offset < APPROX_MINTICK:
        band_offset = max(center * 0.0005, APPROX_MINTICK)

    midline_step = stdev * FIXED_MIDLINE_STEP_MULT
    midline_step = max(midline_step, APPROX_MINTICK * 2)

    width = 2 * (band_offset + midline_step)
    return (width / center) * 100.0


def _last_completed_group(df: pd.DataFrame, group_cols):
    """
    Groups df by group_cols and returns the SECOND-TO-LAST group
    (the last group is assumed to still be "in progress" / not yet closed,
    mirroring the Pine indicator which only finalizes stats when a NEW
    chunk boundary starts).
    """
    pairs = list(df.groupby(group_cols, sort=True))
    if len(pairs) < 2:
        return None
    # pairs is already sorted by key because sort=True; take second-to-last
    _, second_to_last_group = pairs[-2]
    return second_to_last_group


def _stats_for(df: pd.DataFrame, group_cols):
    g = _last_completed_group(df, group_cols)
    if g is None or len(g) < 2:
        return np.nan, np.nan
    stdev = g["Close"].std(ddof=0)  # population stdev, matches array.stdev default
    center = g["Close"].iloc[-1]
    return stdev, center


def compute_all_bands(close_series: pd.Series) -> dict:
    """
    close_series: pandas Series of daily close prices with a DatetimeIndex
                  (ascending order). Returns a dict {period_label: width_pct}.
    """
    df = close_series.rename("Close").to_frame().dropna()
    if df.empty or len(df) < 10:
        return {label: np.nan for label in PERIOD_LABELS}

    idx = df.index
    df["year"] = idx.year
    df["week"] = idx.isocalendar().week.values
    df["month"] = idx.month
    df["week2_grp"] = df["week"] // 2
    df["quarter_grp"] = (df["month"] - 1) // 3
    df["half_grp"] = (df["month"] - 1) // 6
    df["y3_grp"] = df["year"] // 3

    period_group_cols = {
        "1W": ["year", "week"],
        "2W": ["year", "week2_grp"],
        "1M": ["year", "month"],
        "3M": ["year", "quarter_grp"],
        "6M": ["year", "half_grp"],
        "12M": ["year"],
        "3Y": ["y3_grp"],
    }

    results = {}
    for label, cols in period_group_cols.items():
        stdev, center = _stats_for(df, cols)
        results[label] = _band_width_pct(stdev, center)
    return results
