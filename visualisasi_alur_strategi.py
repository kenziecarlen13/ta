# =============================================================================
# MODUL: visualisasi_alur_strategi.py
# DESKRIPSI: Visualisasi Step-by-Step Alur Transaksi Nyata QQQ (1D Makro,
#            1H Entry EMA, & 1H Exit ATR Trailing Stop + Cooldown)
# SUMBER LOGIKA: 100% Identik dengan ta.ipynb (SymmetricMTFStrategy,
#                trade_on_close=True, .shift(1), Preset OPT_LONG_ONLY)
# =============================================================================

import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

warnings.filterwarnings("ignore")
pd.DataFrame.iteritems = pd.DataFrame.items

from backtesting import Strategy
from backtesting.lib import FractionalBacktest


# =============================================================================
# 1. KONFIGURASI GLOBAL (IDENTIK DENGAN ta.ipynb PRESET OPT_LONG_ONLY)
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_index"
if not DATA_DIR.exists():
    DATA_DIR = BASE_DIR.parent / "TugasAkhir" / "data_index"

GLOBAL_PARAMS = {
    "initial_capital": 1000.0,
    "fee": 0.0003,
    "ema_macro_fast": 12,
    "ema_macro_slow": 26,
    "macro_spread_threshold": 0.002,
    "ema_micro": 46,
    "atr_period": 23,
    "atr_mult": 5.2,
    "cooldown_bars": 6,
    "min_profit_pct": 0.023,
}


# =============================================================================
# 2. FUNGSI INDIKATOR & PRA-PEMROSESAN DATA (IDENTIK ta.ipynb CELL 3)
# =============================================================================
def calc_ema_series(series, span):
    return pd.Series(series).ewm(span=span, adjust=False).mean().values


def calc_atr_series(high, low, close, period=14):
    high_s = pd.Series(high)
    low_s = pd.Series(low)
    close_s = pd.Series(close)
    close_prev = close_s.shift(1)
    tr = pd.concat(
        [high_s - low_s, (high_s - close_prev).abs(), (low_s - close_prev).abs()],
        axis=1,
    ).max(axis=1)
    return pd.Series(tr).ewm(span=period, adjust=False).mean().values


def load_clean_data(file_path, is_1h=False):
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Berkas data tidak ditemukan: {p}")

    with open(p, "r", encoding="utf-8") as f:
        sep = "\t" if "\t" in f.readline() else ","
    df = pd.read_csv(p, sep=sep)
    df.columns = [c.lower() for c in df.columns]

    if "datetime" in df.columns:
        df["datetime"] = pd.to_datetime(df["datetime"])
    elif "date" in df.columns:
        df["datetime"] = pd.to_datetime(df["date"])
        df.drop(columns=["date"], inplace=True, errors="ignore")
    elif "time" in df.columns:
        df["datetime"] = pd.to_datetime(df["time"])

    df.sort_values("datetime", inplace=True)
    df.set_index("datetime", inplace=True)
    df = df[df.index.dayofweek < 5]
    if is_1h:
        df = df[(df.index.hour >= 9) & (df.index.hour <= 16)]
    df["date"] = df.index.date
    return df


def preprocess_qqq():
    d1_path = DATA_DIR / "Nasdaq100_1d_data.csv"
    h1_path = DATA_DIR / "Nasdaq100_1h_data.csv"

    d1 = load_clean_data(d1_path, is_1h=False)
    h1 = load_clean_data(h1_path, is_1h=True)

    # Indikator 1D mentah (sejajar tanggal penutupan asli) dan versi .shift(1)
    d1["ema_fast_raw"] = calc_ema_series(d1["close"], GLOBAL_PARAMS["ema_macro_fast"])
    d1["ema_slow_raw"] = calc_ema_series(d1["close"], GLOBAL_PARAMS["ema_macro_slow"])
    d1["ema_fast"] = pd.Series(d1["ema_fast_raw"], index=d1.index).shift(1)
    d1["ema_slow"] = pd.Series(d1["ema_slow_raw"], index=d1.index).shift(1)

    thresh = GLOBAL_PARAMS["macro_spread_threshold"]
    d1["macro_bullish"] = d1["ema_fast"] > (d1["ema_slow"] * (1.0 + thresh))
    d1["macro_bearish"] = d1["ema_fast"] < (d1["ema_slow"] * (1.0 - thresh))
    d1["macro_bull_alive"] = d1["ema_fast"] >= d1["ema_slow"]
    d1["macro_bear_alive"] = d1["ema_fast"] <= d1["ema_slow"]

    h1 = h1[(h1.index >= pd.to_datetime("2018-02-19")) & (h1.index <= pd.to_datetime("2024-05-10 23:59:59"))]
    d1_sub = d1[["date", "macro_bullish", "macro_bearish", "macro_bull_alive", "macro_bear_alive"]]
    df = pd.merge(h1.reset_index(), d1_sub, on="date", how="left")
    df.ffill(inplace=True)
    df.set_index("datetime", inplace=True)

    df.rename(
        columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"},
        inplace=True,
    )
    df["EMA_micro"] = calc_ema_series(df["Close"], GLOBAL_PARAMS["ema_micro"])
    df["ATR"] = calc_atr_series(df["High"], df["Low"], df["Close"], GLOBAL_PARAMS["atr_period"])
    df.dropna(inplace=True)
    return df, d1


# =============================================================================
# 3. STRATEGI & REKONSILIASI (IDENTIK ta.ipynb CELL 4 & CELL 5)
# =============================================================================
class SymmetricMTFStrategy(Strategy):
    mode = "combined"
    atr_mult = GLOBAL_PARAMS["atr_mult"]
    cooldown_bars = GLOBAL_PARAMS["cooldown_bars"]
    min_profit_pct = GLOBAL_PARAMS["min_profit_pct"]

    def init(self):
        self.ema_micro = self.I(calc_ema_series, self.data.Close, GLOBAL_PARAMS["ema_micro"], overlay=True)
        self.atr = self.I(calc_atr_series, self.data.High, self.data.Low, self.data.Close, GLOBAL_PARAMS["atr_period"], overlay=False)
        self.macro_bullish = self.I(lambda: self.data.df["macro_bullish"].values, overlay=False)
        self.macro_bearish = self.I(lambda: self.data.df["macro_bearish"].values, overlay=False)
        self.macro_bull_alive = self.I(lambda: self.data.df["macro_bull_alive"].values, overlay=False)
        self.macro_bear_alive = self.I(lambda: self.data.df["macro_bear_alive"].values, overlay=False)

        self.bars_since_exit = 999
        self.trailing_sl = 0.0
        self.entry_price = 0.0
        self.trade_records = []
        self.active_record = None

    def next(self):
        if len(self.data) < GLOBAL_PARAMS["ema_micro"]:
            return

        if not self.position:
            self.bars_since_exit += 1
            if self.bars_since_exit >= self.cooldown_bars:
                long_allowed = self.mode in ["long_only", "combined"]
                short_allowed = self.mode in ["short_only", "combined"]

                long_trigger = (
                    long_allowed
                    and self.macro_bullish[-1]
                    and (self.data.Low[-2] <= self.ema_micro[-2])
                    and (self.data.Close[-1] > self.ema_micro[-1])
                    and (self.ema_micro[-1] >= self.ema_micro[-2])
                )
                short_trigger = (
                    short_allowed
                    and self.macro_bearish[-1]
                    and (self.data.High[-2] >= self.ema_micro[-2])
                    and (self.data.Close[-1] < self.ema_micro[-1])
                    and (self.ema_micro[-1] <= self.ema_micro[-2])
                )

                if long_trigger:
                    self.buy(size=0.9999)
                    self.entry_price = self.data.Close[-1]
                    self.trailing_sl = self.entry_price - (self.atr_mult * self.atr[-1])
                    self.active_record = {
                        "EntryBar": len(self.data) - 1,
                        "EntryTime": self.data.index[-1],
                        "Position_Type": "LONG",
                        "ATR_At_Entry": self.atr[-1],
                        "Trailing_SL_Final": self.trailing_sl,
                        "Exit_Reason": None,
                    }
                    return
                elif short_trigger:
                    self.sell(size=0.9999)
                    self.entry_price = self.data.Close[-1]
                    self.trailing_sl = self.entry_price + (self.atr_mult * self.atr[-1])
                    self.active_record = {
                        "EntryBar": len(self.data) - 1,
                        "EntryTime": self.data.index[-1],
                        "Position_Type": "SHORT",
                        "ATR_At_Entry": self.atr[-1],
                        "Trailing_SL_Final": self.trailing_sl,
                        "Exit_Reason": None,
                    }
                    return
        else:
            if self.position.is_long:
                is_in_profit = self.data.Close[-1] >= (self.entry_price * (1.0 + self.min_profit_pct))
                if is_in_profit:
                    new_sl = self.data.Close[-1] - (self.atr_mult * self.atr[-1])
                    self.trailing_sl = max(self.trailing_sl, new_sl)
                if self.active_record:
                    self.active_record["Trailing_SL_Final"] = self.trailing_sl

                if self.data.Close[-1] <= self.trailing_sl:
                    if self.active_record:
                        self.active_record["Exit_Reason"] = "Trailing Stop Hit"
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return
                if not self.macro_bull_alive[-1]:
                    if self.active_record:
                        self.active_record["Exit_Reason"] = "Macro Trend Reversal"
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return

            elif self.position.is_short:
                is_in_profit = self.data.Close[-1] <= (self.entry_price * (1.0 - self.min_profit_pct))
                if is_in_profit:
                    new_sl = self.data.Close[-1] + (self.atr_mult * self.atr[-1])
                    self.trailing_sl = min(self.trailing_sl, new_sl)
                if self.active_record:
                    self.active_record["Trailing_SL_Final"] = self.trailing_sl

                if self.data.Close[-1] >= self.trailing_sl:
                    if self.active_record:
                        self.active_record["Exit_Reason"] = "Trailing Stop Hit"
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return
                if not self.macro_bear_alive[-1]:
                    if self.active_record:
                        self.active_record["Exit_Reason"] = "Macro Trend Reversal"
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return


def run_backtest_qqq(df, mode):
    fractional_unit = 1e-4
    bt = FractionalBacktest(
        df,
        SymmetricMTFStrategy,
        cash=GLOBAL_PARAMS["initial_capital"],
        commission=GLOBAL_PARAMS["fee"],
        trade_on_close=True,
        finalize_trades=True,
        fractional_unit=fractional_unit,
    )
    stats = bt.run(mode=mode)
    trades = stats["_trades"].copy()
    records = list(stats["_strategy"].trade_records)
    if stats["_strategy"].active_record is not None and len(records) < len(trades):
        rc = stats["_strategy"].active_record.copy()
        rc["Exit_Reason"] = "End of Data"
        records.append(rc)

    rows = []
    for i in range(len(trades)):
        tr = trades.iloc[i]
        rec = records[i]
        eb, xb = int(tr["EntryBar"]), int(tr["ExitBar"])
        sl_final = float(rec["Trailing_SL_Final"]) / fractional_unit
        atr_entry = float(rec["ATR_At_Entry"]) / fractional_unit
        rows.append(
            {
                "Mode_Trade_Idx": i + 1,
                "Position_Type": "LONG" if tr["Size"] > 0 else "SHORT",
                "EntryBar": eb,
                "ExitBar": xb,
                "EntryTime": df.index[eb],
                "ExitTime": df.index[xb],
                "Bars_Held": xb - eb,
                "EntryPrice": float(tr["EntryPrice"]),
                "ExitPrice": float(tr["ExitPrice"]),
                "Return_Pct": float(tr["ReturnPct"]) * 100.0,
                "Trailing_SL_Final": sl_final,
                "ATR_At_Entry": atr_entry,
                "Exit_Reason": rec["Exit_Reason"],
            }
        )
    return pd.DataFrame(rows)


def compute_exact_sl_trajectory(df_1h, trade_row):
    """Merekam nilai Trailing Stop & titik aktivasi p_min bar-demi-bar persis seperti SymmetricMTFStrategy."""
    eb = int(trade_row["EntryBar"])
    xb = int(trade_row["ExitBar"])
    is_long = trade_row["Position_Type"] == "LONG"
    ep = float(df_1h["Close"].iloc[eb])
    k = GLOBAL_PARAMS["atr_mult"]
    pmin = GLOBAL_PARAMS["min_profit_pct"]

    sl = ep - k * df_1h["ATR"].iloc[eb] if is_long else ep + k * df_1h["ATR"].iloc[eb]
    sl_vals = [sl]
    first_pmin_bar = None
    ratchet_bars = []

    for b in range(eb + 1, xb + 1):
        c = float(df_1h["Close"].iloc[b])
        atr_b = float(df_1h["ATR"].iloc[b])
        if is_long:
            if c >= ep * (1.0 + pmin):
                if first_pmin_bar is None:
                    first_pmin_bar = b
                new_sl = c - k * atr_b
                if new_sl > sl:
                    sl = new_sl
                    ratchet_bars.append(b)
        else:
            if c <= ep * (1.0 - pmin):
                if first_pmin_bar is None:
                    first_pmin_bar = b
                new_sl = c + k * atr_b
                if new_sl < sl:
                    sl = new_sl
                    ratchet_bars.append(b)
        sl_vals.append(sl)

    assert abs(sl_vals[-1] - trade_row["Trailing_SL_Final"]) < 0.05, (
        f"SL mismatch! simulated={sl_vals[-1]:.4f} vs backtest={trade_row['Trailing_SL_Final']:.4f}"
    )
    return sl_vals, first_pmin_bar, ratchet_bars


# =============================================================================
# 4. HELPER GAMBAR CANDLESTICK & ESTETIKA MINIMALIS 16:9 PPT (300 DPI)
# =============================================================================
COL_UP_FILL = "#74C69D"
COL_UP_EDGE = "#2D6A4F"
COL_DN_FILL = "#D98880"
COL_DN_EDGE = "#78281F"
COL_EMA_FAST = "#1B365D"
COL_EMA_SLOW = "#5C677D"
COL_THRESH = "#D97706"
COL_TS = "#C0392B"
COL_TEXT = "#1E1E1E"
BBOX_STYLE = dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#CCCCCC", alpha=0.92, linewidth=0.9)


def fmt_id(val, decimals=1, signed=False):
    """Memformat angka ke standar Indonesia: titik ribuan, koma desimal."""
    fmt_str = f"{{:{'+' if signed else ''},.{decimals}f}}"
    s = fmt_str.format(float(val))
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def style_axes(ax):
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#888888")
    ax.spines["bottom"].set_color("#888888")
    ax.grid(True, linestyle=":", color="#D9D9D9", alpha=0.8, zorder=0)
    ax.tick_params(axis="both", labelsize=10.5, colors=COL_TEXT)


def draw_candlesticks(ax, df_slice, body_width=0.58, edge_lw=0.85, wick_lw=1.1):
    opens = df_slice["Open"].values if "Open" in df_slice.columns else df_slice["open"].values
    highs = df_slice["High"].values if "High" in df_slice.columns else df_slice["high"].values
    lows = df_slice["Low"].values if "Low" in df_slice.columns else df_slice["low"].values
    closes = df_slice["Close"].values if "Close" in df_slice.columns else df_slice["close"].values

    for i in range(len(df_slice)):
        o, h, l, c = float(opens[i]), float(highs[i]), float(lows[i]), float(closes[i])
        is_up = c >= o
        fc = COL_UP_FILL if is_up else COL_DN_FILL
        ec = COL_UP_EDGE if is_up else COL_DN_EDGE

        # Sumbu High-Low (Wick)
        ax.plot([i, i], [l, h], color=ec, linewidth=wick_lw, zorder=2)

        # Badan Candle
        bottom = min(o, c)
        height = max(abs(c - o), (highs.max() - lows.min()) * 0.0025)
        rect = Rectangle((i - body_width / 2.0, bottom), body_width, height, facecolor=fc, edgecolor=ec, linewidth=edge_lw, zorder=3)
        ax.add_patch(rect)


# =============================================================================
# 5. GENERATOR 3 GAMBAR STEP-BY-STEP PER ARAH (LONG / SHORT)
# =============================================================================
def plot_gambar_1_makro(d1, trade_row, side, out_path):
    ent_date = trade_row["EntryTime"].date()
    d1_dates = list(d1["date"])
    idx_t = d1_dates.index(ent_date)
    idx_tm1 = idx_t - 1

    start_i = max(0, idx_t - 18)
    end_i = min(len(d1), idx_t + 8)
    sub = d1.iloc[start_i:end_i].copy()
    rel_tm1 = idx_tm1 - start_i
    rel_t = idx_t - start_i

    is_long = side == "LONG"
    delta = GLOBAL_PARAMS["macro_spread_threshold"]
    thr_series = sub["ema_slow_raw"] * (1.0 + delta if is_long else 1.0 - delta)
    delta_str = fmt_id(delta, decimals=3)
    thr_label = f"Ambang Batas EMA 26 × (1 + {delta_str})" if is_long else f"Ambang Batas EMA 26 × (1 - {delta_str})"

    fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=300, facecolor="#FFFFFF")
    style_axes(ax)

    draw_candlesticks(ax, sub, body_width=0.56, edge_lw=0.9, wick_lw=1.15)
    x = np.arange(len(sub))
    ax.plot(x, sub["ema_fast_raw"], color=COL_EMA_FAST, linewidth=2.4, label="EMA 12 (1D)", zorder=4)
    ax.plot(x, sub["ema_slow_raw"], color=COL_EMA_SLOW, linewidth=2.2, label="EMA 26 (1D)", zorder=4)
    ax.plot(x, thr_series, color=COL_THRESH, linestyle="--", linewidth=2.0, label=thr_label, zorder=4)

    # Sorot ringan bar t-1 dan t
    ax.axvspan(rel_tm1 - 0.42, rel_tm1 + 0.42, color="#EBF3FA", alpha=0.8, zorder=1)
    ax.axvspan(rel_t - 0.42, rel_t + 0.42, color="#EAFAF1" if is_long else "#FDEDEC", alpha=0.8, zorder=1)

    ymin = min(sub["low"].min(), sub["ema_slow_raw"].min(), thr_series.min())
    ymax = max(sub["high"].max(), sub["ema_fast_raw"].max(), thr_series.max())
    yr = ymax - ymin
    ax.set_ylim(ymin - 0.16 * yr, ymax + 0.22 * yr)
    ax.set_xlim(-0.8, len(sub) - 0.2)

    # Kotak 1: Tren Makro Valid (t-1)
    c_tm1_high = float(sub["high"].iloc[rel_tm1])
    c_tm1_low = float(sub["low"].iloc[rel_tm1])
    ema12_tm1 = float(sub["ema_fast_raw"].iloc[rel_tm1])
    thr_tm1 = float(thr_series.iloc[rel_tm1])

    lbl_tm1 = (
        f"1. Tren Makro Valid (t-1)\n"
        f"EMA 12 ({fmt_id(ema12_tm1, 1)}) {'>' if is_long else '<'} Ambang ({fmt_id(thr_tm1, 1)})"
    )
    ax.annotate(
        lbl_tm1,
        xy=(rel_tm1, c_tm1_high if is_long else c_tm1_low),
        xytext=(rel_tm1 - 4.8, (ymax + 0.08 * yr) if is_long else (ymin - 0.09 * yr)),
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color=COL_TEXT,
        bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color=COL_EMA_FAST, lw=2.0, shrinkA=2, shrinkB=4),
        zorder=6,
    )

    # Kotak 2: Hari Eksekusi (t) dengan Geser 1 hari (.shift(1))
    c_t_low = float(sub["low"].iloc[rel_t])
    c_t_high = float(sub["high"].iloc[rel_t])
    ax.annotate(
        "2. Hari Eksekusi (t)\nGeser 1 hari (.shift(1)) — bebas lookahead",
        xy=(rel_t, c_t_low if is_long else c_t_high),
        xytext=(rel_t + 2.8, (ymin - 0.08 * yr) if is_long else (ymax + 0.09 * yr)),
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color=COL_TEXT,
        bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color=COL_TS, lw=2.0, shrinkA=2, shrinkB=4),
        zorder=6,
    )

    # Panah penghubung tegas antara candle t-1 dan t agar terlihat jelas di proyektor
    ax.annotate(
        "",
        xy=(rel_t - 0.12, float(sub["open"].iloc[rel_t])),
        xytext=(rel_tm1 + 0.12, float(sub["close"].iloc[rel_tm1])),
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.45,head_length=0.55",
            color="#1B365D",
            lw=2.6,
            connectionstyle="arc3,rad=-0.28",
        ),
        zorder=7,
    )

    step = max(1, len(sub) // 7)
    ticks = np.arange(0, len(sub), step)
    ax.set_xticks(ticks)
    ax.set_xticklabels([pd.Timestamp(sub["date"].iloc[i]).strftime("%d %b\n%Y") for i in ticks], fontsize=10.5)

    dir_lbl = "BULLISH (LONG)" if is_long else "BEARISH (SHORT)"
    ax.set_title(
        f"Tahap 1 — Filter Tren Makro 1D QQQ [{dir_lbl}] | Persiapan Eksekusi {ent_date}",
        fontsize=16, fontweight="bold", color=COL_TEXT, pad=14,
    )
    ax.set_ylabel("Harga Indeks QQQ (Poin)", fontsize=12, fontweight="bold", color=COL_TEXT)
    ax.set_xlabel("Tanggal Perdagangan Harian (1D)", fontsize=12, fontweight="bold", color=COL_TEXT)
    ax.legend(loc="upper left" if is_long else "lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CCCCCC", fontsize=11)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_gambar_2_entry_ema(df_1h, trade_row, side, out_path):
    eb = int(trade_row["EntryBar"])
    pre_bars = 12
    post_bars = 4
    start_i = max(0, eb - pre_bars)
    end_i = min(len(df_1h), eb + post_bars + 1)

    sub = df_1h.iloc[start_i:end_i].copy()
    rel_tm1 = (eb - 1) - start_i
    rel_t = eb - start_i
    is_long = side == "LONG"

    fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=300, facecolor="#FFFFFF")
    style_axes(ax)

    draw_candlesticks(ax, sub, body_width=0.58, edge_lw=0.9, wick_lw=1.2)
    x = np.arange(len(sub))
    ax.plot(x, sub["EMA_micro"], color=COL_EMA_FAST, linewidth=2.6, label="EMA Mikro (46 Bar, 1H)", zorder=4)

    ymin = min(sub["Low"].min(), sub["EMA_micro"].min())
    ymax = max(sub["High"].max(), sub["EMA_micro"].max())
    yr = ymax - ymin
    ax.set_ylim(ymin - 0.16 * yr, ymax + 0.18 * yr)
    ax.set_xlim(-0.8, len(sub) - 0.2)

    # Marker titik Entry tepat di Close[t]
    entry_lbl_side = "Entry Long" if is_long else "Entry Short"
    open_px = float(sub["Close"].iloc[rel_t])
    ax.scatter([rel_t], [open_px], s=110, color=COL_TS, edgecolor="#FFFFFF", linewidth=1.6, zorder=7, label=f"Titik {entry_lbl_side} (Bar t)")

    # (1) Menunggu: 3-5 bar sebelum pullback
    w_idx = max(1, rel_tm1 - 4)
    if is_long:
        w_y = float(sub["Low"].iloc[w_idx])
        w_txt = (w_idx - 1.5, min(ymax + 0.08 * yr, float(sub["High"].iloc[w_idx]) + 0.13 * yr))
        p_y = float(sub["Low"].iloc[rel_tm1])
        p_txt = (rel_tm1 - 1.5, ymin - 0.09 * yr)
        o_txt = (rel_t + 2.0, open_px + 0.14 * yr if open_px + 0.14 * yr < ymax + 0.12 * yr else ymin - 0.08 * yr)
        s_x0, s_x1 = rel_tm1 - 2, rel_t
        s_y0, s_y1 = float(sub["EMA_micro"].iloc[s_x0]) - 0.05 * yr, float(sub["EMA_micro"].iloc[s_x1]) - 0.05 * yr
        s_lbl_xy = (s_x0 - 0.4, s_y0 - 0.075 * yr)
    else:
        w_y = float(sub["High"].iloc[w_idx])
        w_txt = (w_idx - 1.2, max(ymin - 0.06 * yr, float(sub["Low"].iloc[w_idx]) - 0.16 * yr))
        p_y = float(sub["High"].iloc[rel_tm1])
        p_txt = (rel_tm1 + 1.5, ymax + 0.10 * yr)
        o_txt = (rel_t + 2.2, max(ymin - 0.08 * yr, open_px - 0.12 * yr))
        s_x0, s_x1 = rel_tm1 - 4, rel_tm1 - 1
        s_y0, s_y1 = float(sub["EMA_micro"].iloc[s_x0]) + 0.045 * yr, float(sub["EMA_micro"].iloc[s_x1]) + 0.045 * yr
        s_lbl_xy = (s_x0 + 0.6, ymax + 0.08 * yr)

    # Anotasi 1: Menunggu
    ax.annotate(
        "1. Menunggu\nHarga masih di " + ("atas" if is_long else "bawah") + " EMA 46",
        xy=(w_idx, w_y),
        xytext=w_txt,
        ha="center", va="center", fontsize=11, fontweight="bold", color=COL_TEXT, bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.8, shrinkA=2, shrinkB=4),
        zorder=8,
    )

    # Anotasi 2: Pullback (Bar t-1) tepat di Low[t-1] / High[t-1]
    pb_lbl = f"2. Pullback (Bar t-1)\nLow {fmt_id(p_y, 1)} ≤ EMA 46" if is_long else f"2. Pullback (Bar t-1)\nHigh {fmt_id(p_y, 1)} ≥ EMA 46"
    ax.annotate(
        pb_lbl,
        xy=(rel_tm1, p_y),
        xytext=p_txt,
        ha="center", va="center", fontsize=11, fontweight="bold", color=COL_TEXT, bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color=COL_EMA_FAST, lw=2.0, shrinkA=2, shrinkB=3),
        zorder=8,
    )

    # Anotasi 3: Kemiringan EMA antara t-1 ke t
    ax.annotate(
        "",
        xy=(s_x1, s_y1),
        xytext=(s_x0, s_y0),
        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.45", color="#0B5345" if is_long else "#78281F", lw=2.4),
        zorder=8,
    )
    ax.annotate(
        "3. Kemiringan EMA\n" + ("EMA 46 menanjak" if is_long else "EMA 46 menurun"),
        xy=((s_x0 + s_x1) / 2.0, (s_y0 + s_y1) / 2.0),
        xytext=s_lbl_xy,
        ha="center", va="center", fontsize=11, fontweight="bold", color="#0B5345" if is_long else "#78281F", bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-", color="#0B5345" if is_long else "#78281F", lw=1.2, ls=":"),
        zorder=8,
    )

    # Anotasi 4: Entry Long/Short (Bar t)
    ax.annotate(
        f"4. {entry_lbl_side} (Bar t)\nClose {fmt_id(open_px, 1)} {'>' if is_long else '<'} EMA 46",
        xy=(rel_t, open_px),
        xytext=o_txt,
        ha="center", va="center", fontsize=11.5, fontweight="bold", color=COL_TS,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFF5F5", edgecolor=COL_TS, alpha=0.95, linewidth=1.3),
        arrowprops=dict(arrowstyle="-|>", color=COL_TS, lw=2.2, shrinkA=2, shrinkB=6),
        zorder=9,
    )

    step = 2
    ticks = np.arange(0, len(sub), step)
    ax.set_xticks(ticks)
    ax.set_xticklabels([sub.index[i].strftime("%d/%m\n%H:%M") for i in ticks], fontsize=10.5)

    ax.set_title(
        f"Tahap 2 — Pemicu Entry Mikro 1H QQQ (Fokus EMA 46) | {entry_lbl_side} @ {trade_row['EntryTime'].strftime('%Y-%m-%d %H:%M')}",
        fontsize=15.5, fontweight="bold", color=COL_TEXT, pad=14,
    )
    ax.set_ylabel("Harga Indeks QQQ (Poin)", fontsize=12, fontweight="bold", color=COL_TEXT)
    ax.set_xlabel("Waktu Perdagangan 1H RTH (EST)", fontsize=12, fontweight="bold", color=COL_TEXT)
    ax.legend(loc="upper left" if not is_long else "lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#CCCCCC", fontsize=11)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_gambar_3_exit_atr(df_1h, trade_row, sl_vals, first_pmin_bar, ratchet_bars, side, out_path):
    eb = int(trade_row["EntryBar"])
    xb = int(trade_row["ExitBar"])
    is_long = side == "LONG"
    cooldown = GLOBAL_PARAMS["cooldown_bars"]
    pmin = GLOBAL_PARAMS["min_profit_pct"]

    start_i = max(0, eb - 3)
    end_i = min(len(df_1h), xb + 9)
    sub = df_1h.iloc[start_i:end_i].copy()

    rel_ent = eb - start_i
    rel_ext = xb - start_i
    rel_pmin = first_pmin_bar - start_i
    ent_px = float(trade_row["EntryPrice"])
    ext_px = float(trade_row["ExitPrice"])
    pmin_level = ent_px * (1.0 + pmin) if is_long else ent_px * (1.0 - pmin)

    fig = plt.figure(figsize=(13.33, 7.5), dpi=300, facecolor="#FFFFFF")
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.12)
    ax_p = fig.add_subplot(gs[0])
    ax_a = fig.add_subplot(gs[1], sharex=ax_p)

    style_axes(ax_p)
    style_axes(ax_a)
    plt.setp(ax_p.get_xticklabels(), visible=False)

    # Untuk Long (~50 bar) vs Short (~121 bar), sesuaikan ketebalan candle
    n_bars = len(sub)
    bw = 0.60 if n_bars <= 70 else 0.55
    elw = 0.85 if n_bars <= 70 else 0.55
    wlw = 1.15 if n_bars <= 70 else 0.75

    draw_candlesticks(ax_p, sub, body_width=bw, edge_lw=elw, wick_lw=wlw)

    x_all = np.arange(n_bars)
    # EMA 46 tipis redup sebagai konteks visual
    ax_p.plot(x_all, sub["EMA_micro"], color=COL_EMA_FAST, linewidth=1.4, alpha=0.28, label="EMA 46 (Konteks)", zorder=2)

    # Garis horizontal ambang profit 2,3% sepanjang durasi transaksi (entry -> exit)
    ax_p.hlines(
        pmin_level, xmin=rel_ent, xmax=rel_ext,
        colors="#2E86C1", linestyles="--", linewidth=1.9,
        label=f"Ambang Profit (2,3% @ {fmt_id(pmin_level, 1)})", zorder=4,
    )

    # Pisahkan gaya Stop Loss Awal (sebelum bar aktivasi) vs Trailing Stop Aktif
    idx_split = first_pmin_bar - eb
    x_sl_init = np.arange(rel_ent, rel_pmin + 1)
    sl_init = sl_vals[: idx_split + 1]
    ax_p.plot(
        x_sl_init, sl_init, color=COL_TS, linestyle="--", drawstyle="steps-post",
        linewidth=1.7, alpha=0.85,
        label=f"Stop Loss Awal (5,2× ATR @ {fmt_id(sl_vals[0], 1)})", zorder=5,
    )

    x_sl_act = np.arange(rel_pmin, rel_ext + 1)
    sl_act = sl_vals[idx_split:]
    ax_p.plot(
        x_sl_act, sl_act, color=COL_TS, linestyle="-", drawstyle="steps-post",
        linewidth=2.6,
        label="Trailing Stop Aktif (5,2× ATR)", zorder=6,
    )

    # Marker Entry & Exit
    ax_p.scatter([rel_ent], [ent_px], s=100, color=COL_EMA_FAST, edgecolor="#FFFFFF", linewidth=1.5, zorder=7)
    ax_p.scatter([rel_ext], [ext_px], s=105, color=COL_TS, edgecolor="#FFFFFF", linewidth=1.5, zorder=7)

    # Blok arsiran vertikal Cooldown (6 bar setelah bar exit)
    cd_start = rel_ext + 0.5
    cd_end = min(n_bars - 0.5, rel_ext + cooldown + 0.5)
    ax_p.axvspan(cd_start, cd_end, color="#EAECEE", alpha=0.85, zorder=1)
    ax_a.axvspan(cd_start, cd_end, color="#EAECEE", alpha=0.85, zorder=1)

    ymin = min(sub["Low"].min(), min(sl_vals), pmin_level)
    ymax = max(sub["High"].max(), max(sl_vals), pmin_level)
    yr = ymax - ymin
    ax_p.set_ylim(ymin - 0.17 * yr, ymax + 0.25 * yr)
    ax_p.set_xlim(-0.8, n_bars - 0.2)

    entry_lbl_side = "Entry Long" if is_long else "Entry Short"
    move_verb = "mulai naik" if is_long else "mulai turun"
    follow_dir = "Hanya bergerak naik" if is_long else "Hanya bergerak turun"
    cmp_sym = "≤" if is_long else "≥"

    # --- 5 Kotak Anotasi Bernomor di Panel Atas ---
    # 1. Entry Long / Entry Short
    ax_p.annotate(
        f"1. {entry_lbl_side}\nHarga {fmt_id(ent_px, 1)}",
        xy=(rel_ent, ent_px),
        xytext=(rel_ent + (3.2 if n_bars <= 70 else 9.0), ymin - 0.09 * yr if is_long else ymax + 0.11 * yr),
        ha="center", va="center", fontsize=11, fontweight="bold", color=COL_EMA_FAST, bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color=COL_EMA_FAST, lw=1.8, shrinkA=2, shrinkB=5), zorder=8,
    )

    # 2. Ambang Profit ≥ 2,3%
    pmin_close = float(sub["Close"].iloc[rel_pmin])
    ax_p.annotate(
        f"2. Ambang Profit ≥ 2,3% (Bar +{first_pmin_bar - eb})\nTrailing Stop {move_verb}",
        xy=(rel_pmin, pmin_close),
        xytext=(rel_pmin + (17.0 if n_bars <= 70 else 18.0), ymax + 0.12 * yr if is_long else ymin + 0.31 * yr),
        ha="center", va="center", fontsize=11, fontweight="bold", color="#1B4F72", bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color="#2E86C1", lw=1.8, shrinkA=2, shrinkB=5), zorder=8,
    )

    # 3. Trailing Stop Mengikuti Tren
    r_mid_abs = ratchet_bars[len(ratchet_bars) // 2]
    r_mid_rel = r_mid_abs - start_i
    r_mid_sl = sl_vals[r_mid_abs - eb]
    ax_p.annotate(
        f"3. Trailing Stop Mengikuti Tren\n{follow_dir} (5,2× ATR)",
        xy=(r_mid_rel, r_mid_sl),
        xytext=(r_mid_rel - (4.5 if n_bars <= 70 else 0.0), r_mid_sl - 0.22 * yr if is_long else r_mid_sl + 0.24 * yr),
        ha="center", va="center", fontsize=11, fontweight="bold", color=COL_TS, bbox=BBOX_STYLE,
        arrowprops=dict(arrowstyle="-|>", color=COL_TS, lw=1.8, shrinkA=2, shrinkB=4), zorder=8,
    )

    # 4. Exit: Trailing Stop Tersentuh
    ax_p.annotate(
        f"4. Exit: Trailing Stop Tersentuh\nClose {fmt_id(ext_px, 1)} {cmp_sym} Batas {fmt_id(trade_row['Trailing_SL_Final'], 1)}",
        xy=(rel_ext, ext_px),
        xytext=(rel_ext - (10.0 if n_bars <= 70 else 30.0), ymin - 0.09 * yr if is_long else ymax + 0.11 * yr),
        ha="center", va="center", fontsize=11, fontweight="bold", color=COL_TS,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF5F5", edgecolor=COL_TS, alpha=0.95, linewidth=1.2),
        arrowprops=dict(arrowstyle="-|>", color=COL_TS, lw=2.0, shrinkA=2, shrinkB=5), zorder=9,
    )

    # 5. Jeda Cooldown (6 bar)
    cd_mid = (cd_start + cd_end) / 2.0
    ax_p.text(
        cd_mid, ymax + 0.11 * yr,
        "5. Jeda Cooldown\n(6 bar)",
        ha="center", va="center", fontsize=11, fontweight="bold", color="#424949",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8F9F9", edgecolor="#808B96", alpha=0.95),
        zorder=8,
    )

    # Panel Bawah: Kurva ATR 23 (1H)
    ax_a.plot(x_all, sub["ATR"], color="#7D3C98", linewidth=2.0, label="ATR 23 (1H)", zorder=4)
    ax_a.fill_between(x_all, sub["ATR"], color="#7D3C98", alpha=0.14, zorder=2)
    atr_max = float(sub["ATR"].max())
    ax_a.set_ylim(0, atr_max * 1.32)

    step = max(5, n_bars // 8)
    ticks = np.arange(0, n_bars, step)
    ax_a.set_xticks(ticks)
    ax_a.set_xticklabels([sub.index[i].strftime("%d/%m\n%H:%M") for i in ticks], fontsize=10.5)

    ret_id = fmt_id(trade_row["Return_Pct"], decimals=2, signed=True)
    ax_p.set_title(
        f"Tahap 3 — Manajemen Risiko ATR, Exit & Cooldown [{side}] | QQQ ({trade_row['Bars_Held']} Bar, Return {ret_id}%)",
        fontsize=15.5, fontweight="bold", color=COL_TEXT, pad=14,
    )
    ax_p.set_ylabel("Harga Indeks QQQ (Poin)", fontsize=12, fontweight="bold", color=COL_TEXT)
    ax_a.set_ylabel("ATR (23)", fontsize=11.5, fontweight="bold", color=COL_TEXT)
    ax_a.set_xlabel("Waktu Perdagangan 1H RTH (EST)", fontsize=12, fontweight="bold", color=COL_TEXT)

    ax_p.legend(loc="upper left" if is_long else "lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CCCCCC", fontsize=10.5)
    ax_a.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#CCCCCC", fontsize=10.5)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# =============================================================================
# 6. EKSEKUSI OTOMATIS & AUDIT NUMERIK
# =============================================================================
def main():
    df_1h, d1_full = preprocess_qqq()
    trades_long = run_backtest_qqq(df_1h, "long_only")
    trades_short = run_backtest_qqq(df_1h, "short_only")

    # Pilih Trade_ID 22 (Long) dan Trade_ID 93 (Short) berdasarkan timestamp & kriteria terprogram
    tr_long = trades_long[trades_long["Mode_Trade_Idx"] == 22].iloc[0]
    tr_short = trades_short[trades_short["EntryTime"] == pd.Timestamp("2022-01-12 10:00:00")].iloc[0]

    out_long_dir = BASE_DIR / "gambar" / "ilustrasi_entry" / "long"
    out_short_dir = BASE_DIR / "gambar" / "ilustrasi_entry" / "short"
    os.makedirs(out_long_dir, exist_ok=True)
    os.makedirs(out_short_dir, exist_ok=True)

    # --- LONG ---
    sl_long, pmin_bar_long, ratchet_long = compute_exact_sl_trajectory(df_1h, tr_long)
    plot_gambar_1_makro(d1_full, tr_long, "LONG", out_long_dir / "01_makro_1D_long.png")
    plot_gambar_2_entry_ema(df_1h, tr_long, "LONG", out_long_dir / "02_entry_ema_1H_long.png")
    plot_gambar_3_exit_atr(df_1h, tr_long, sl_long, pmin_bar_long, ratchet_long, "LONG", out_long_dir / "03_exit_atr_cooldown_1H_long.png")

    # --- SHORT ---
    sl_short, pmin_bar_short, ratchet_short = compute_exact_sl_trajectory(df_1h, tr_short)
    plot_gambar_1_makro(d1_full, tr_short, "SHORT", out_short_dir / "01_makro_1D_short.png")
    plot_gambar_2_entry_ema(df_1h, tr_short, "SHORT", out_short_dir / "02_entry_ema_1H_short.png")
    plot_gambar_3_exit_atr(df_1h, tr_short, sl_short, pmin_bar_short, ratchet_short, "SHORT", out_short_dir / "03_exit_atr_cooldown_1H_short.png")

    # --- CETAK AUDIT NUMERIK LENGKAP KE TERMINAL ---
    print("\n" + "=" * 90)
    print("RINGKASAN AUDIT NUMERIK TRANSAKSI TERPILIH QQQ (OPT_LONG_ONLY)")
    print("=" * 90)
    for title, tr, pmin_b, rat_b, sl_hist in [
        ("LONG  (Trade_ID = 22 di Detail_Trades_Semua_Instrumen_long.xlsx)", tr_long, pmin_bar_long, ratchet_long, sl_long),
        ("SHORT (Trade_ID = 93 di Detail_Trades_Semua_Instrumen_long.xlsx)", tr_short, pmin_bar_short, ratchet_short, sl_short),
    ]:
        eb, xb = int(tr["EntryBar"]), int(tr["ExitBar"])
        ent_date = tr["EntryTime"].date()
        d1_idx = list(d1_full["date"]).index(ent_date)
        d1_tm1 = d1_full.iloc[d1_idx - 1]
        is_long = tr["Position_Type"] == "LONG"
        thr_val = d1_tm1["ema_slow_raw"] * (1.002 if is_long else 0.998)

        print(f"\n>>> {title}")
        print(f"  EntryTime / ExitTime   : {tr['EntryTime']} -> {tr['ExitTime']} ({tr['Bars_Held']} bar 1H)")
        print(f"  EntryPrice / ExitPrice : {tr['EntryPrice']:.2f} -> {tr['ExitPrice']:.2f} | Return: {tr['Return_Pct']:+.2f}% | Exit_Reason: {tr['Exit_Reason']}")
        print(f"  [1D t-1: {d1_tm1['date']}] EMA 12 = {d1_tm1['ema_fast_raw']:.4f} | EMA 26 = {d1_tm1['ema_slow_raw']:.4f} | Ambang = {thr_val:.4f}")
        print(f"  [1H t-1: {df_1h.index[eb - 1]}] Low = {df_1h['Low'].iloc[eb - 1]:.2f} | High = {df_1h['High'].iloc[eb - 1]:.2f} | EMA 46 = {df_1h['EMA_micro'].iloc[eb - 1]:.4f}")
        print(f"  [1H t  : {df_1h.index[eb]}] Close = {df_1h['Close'].iloc[eb]:.2f} | EMA 46 = {df_1h['EMA_micro'].iloc[eb]:.4f} | ATR 23 = {df_1h['ATR'].iloc[eb]:.4f}")
        print(f"  [Aktivasi p_min >= 2,3%] Bar ke-{pmin_b - eb} ({df_1h.index[pmin_b]}), Close = {df_1h['Close'].iloc[pmin_b]:.2f}")
        print(f"  [ATR Trailing Stop]      SL Awal = {sl_hist[0]:.2f} -> Ratchet {len(rat_b)}x -> SL Final = {sl_hist[-1]:.2f} (Excel: {tr['Trailing_SL_Final']:.2f})")

    print("\n6 Berkas PNG berhasil dibuat di gambar/ilustrasi_entry/{long,short}/.")


if __name__ == "__main__":
    main()
