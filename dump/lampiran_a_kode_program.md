# LAMPIRAN A: KODE SUMBER PROGRAM (SOURCE CODE)

Lampiran ini memuat kode program utama yang diimplementasikan dalam penelitian skripsi ini. Untuk menjaga kerapian, keterbacaan, dan fokus pada keaslian kontribusi komputasi ilmiah, kode program dikelompokkan ke dalam modul-modul fungsional terstruktur (bukan dalam format sel *notebook* mentah):

* **Lampiran A.1:** Inisialisasi Pustaka dan Konfigurasi Parameter Global
* **Lampiran A.2:** Modul Prapemrosesan Data dan Pembentukan Fitur Multi-Timeframe (Bebas *Lookahead Bias*)
* **Lampiran A.3:** Kelas Strategi Perdagangan Simetris Penuh (*SymmetricMTFStrategy*)
* **Lampiran A.4:** Modul Algoritma Optimasi Grid Search Multi-Proses (15.000 Kombinasi)
* **Lampiran A.5:** Modul Rekonsiliasi Transaksi Bebas Bias dan Ekstraksi Metrik Kinerja Portofolio

---

## Lampiran A.1 Inisialisasi Pustaka dan Konfigurasi Parameter Global

Modul ini memuat impor pustaka komputasi numerik, konfigurasi kompatibilitas Pandas terhadap *framework Backtesting.py*, serta penetapan kamus parameter global (*GLOBAL_PARAMS*) dan konfigurasi parameter hasil optimasi (*OPT_LONG_ONLY*, *OPT_SHORT_ONLY*, dan *OPT_COMBINED*).

```python
# =============================================================================
# CELL 1: IMPORTS & ENVIRONMENT SETUP
# =============================================================================
import os
import sys
import warnings
from pathlib import Path

# Mengabaikan peringatan internal numerik & pandas
warnings.filterwarnings('ignore')

# Pustaka manipulasi data & array
import pandas as pd
import numpy as np

# Monkey-patch untuk kompatibilitas Pandas 2.x/3.x dengan pustaka eksternal
pd.DataFrame.iteritems = pd.DataFrame.items

# Pustaka teknikal & framework backtesting standar industri
import pandas_ta as ta
from backtesting import Backtest, Strategy
from backtesting.lib import FractionalBacktest

# Pustaka ekspor & penataan gaya Excel
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Konfigurasi format tampilan angka desimal pada Pandas (2 desimal)
pd.set_option('display.float_format', lambda x: f'{x:.2f}')
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

print("pustaka berhasil dimuat.")

# =============================================================================
# CELL 2: GLOBAL CONFIGURATION & TARGET PATHS
# =============================================================================
# Konfigurasi parameter kuantitatif simetris penuh (Identik antara Long dan Short)
GLOBAL_PARAMS = {
    'initial_capital': 1000.0,
    'fee': 0.0003,
    'ema_macro_fast': 12,              # Periode EMA makro cepat harian (12 hari) untuk mendeteksi tren secara responsif.
    'ema_macro_slow': 26,              # Periode EMA makro lambat harian (26 hari) sebagai acuan rezim tren utama.
}

# --- SET 1: OPTIMAL LONG ONLY (Peringkat 1 Grid Search Long-Only) ---
# ACTIVE_PARAM_SET = "OPT_LONG_ONLY"
OPT_PARAMS = {
    "macro_spread_threshold": 0.002,
    "ema_micro": 46,
    "atr_period": 23,
    "atr_mult": 5.2,
    "cooldown_bars": 6,
    "min_profit_pct": 0.023,
}

# --- SET 2: OPTIMAL SHORT ONLY (Peringkat 1 Grid Search Short-Only) ---
# ACTIVE_PARAM_SET = "OPT_SHORT_ONLY"
# OPT_PARAMS = {
#     "macro_spread_threshold": 0.007,
#     "ema_micro": 30,
#     "atr_period": 7,
#     "atr_mult": 4.0,
#     "cooldown_bars": 15,
#     "min_profit_pct": 0.011,
# }

# --- SET 3: OPTIMAL COMBINED (Peringkat 1 Grid Search Combined) ---
# ACTIVE_PARAM_SET = "OPT_COMBINED"
# OPT_PARAMS = {
#     "macro_spread_threshold": 0.002,
#     "ema_micro": 46,
#     "atr_period": 23,
#     "atr_mult": 5.2,
#     "cooldown_bars": 3,
#     "min_profit_pct": 0.023,
# }

GLOBAL_PARAMS.update(OPT_PARAMS)

# Daftar instrumen acuan yang diuji secara batch
ASSETS = ['SPY', 'QQQ', 'DJI', 'AAPL']

# Jalur direktori kerja dan berkas output target (E:/kultivasi_4_tahun/ta/)
BASE_DIR = Path("E:/kultivasi_4_tahun/ta")
if not BASE_DIR.exists():
    BASE_DIR = Path.cwd()

# Jalur pencarian data mentah adaptif
DATA_DIR = BASE_DIR / "data_index"
if not DATA_DIR.exists():
    DATA_DIR = BASE_DIR.parent / "TugasAkhir" / "data_index"

# Berkas target luaran Excel & Log Lengkap ta.txt
FILE_RINGKASAN = BASE_DIR / "Ringkasan_Kinerja_Semua_Instrumen.xlsx"
FILE_TRADES = BASE_DIR / "Detail_Trades_Semua_Instrumen.xlsx"
FILE_TA_TXT = BASE_DIR / "ta.txt"

# Flag untuk menuliskan (append) hasil evaluasi rinci ke ta.txt
APPEND_TO_TXT = False

print(f"Konfigurasi Parameter Global [{ACTIVE_PARAM_SET}]:")
for k, v in GLOBAL_PARAMS.items():
    print(f"  * {k:<25}: {v}")
print(f"\nDirektori Target : {BASE_DIR}")
print(f"Berkas Ringkasan : {FILE_RINGKASAN}")
print(f"Berkas Trades    : {FILE_TRADES}")
print(f"Berkas Log TXT   : {FILE_TA_TXT} (APPEND_TO_TXT={APPEND_TO_TXT})")
```

---

## Lampiran A.2 Modul Prapemrosesan Data dan Pembentukan Fitur Multi-Timeframe

Modul ini bertanggung jawab untuk membaca data historis, memfilter jam perdagangan reguler (*Regular Trading Hours* 09:00–16:00 EST), menghitung indikator teknikal (EMA dan ATR), serta menyelaraskan kerangka waktu harian (1D) dan per jam (1H) dengan menerapkan pergeseran temporal satu hari (`.shift(1)`) guna menjamin peniadaan kebocoran data masa depan (*zero lookahead bias*).

```python
# =============================================================================
# CELL 3: DATA PREPROCESSING ENGINE
# =============================================================================
def calc_ema_series(series, span):
    """Menghitung Exponential Moving Average (EMA) berbasis span."""
    return pd.Series(series).ewm(span=span, adjust=False).mean().values

def calc_atr_series(high, low, close, period=14):
    """Menghitung Average True Range (ATR) berbasis True Range Wilder/EMA."""
    high_s = pd.Series(high)
    low_s = pd.Series(low)
    close_s = pd.Series(close)
    close_prev = close_s.shift(1)
    tr = pd.concat([
        high_s - low_s,
        (high_s - close_prev).abs(),
        (low_s - close_prev).abs()
    ], axis=1).max(axis=1)
    return pd.Series(tr).ewm(span=period, adjust=False).mean().values

def load_clean_data(file_path, is_1h=False):
    """Membaca data CSV/Parquet, sanitasi jam RTH 09:00-16:00, dan eliminasi akhir pekan."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Berkas data tidak ditemukan pada path: {p}")
        
    if p.suffix.lower() == '.parquet':
        df = pd.read_parquet(p)
    else:
        with open(p, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            sep = '\t' if '\t' in first_line else ','
        df = pd.read_csv(p, sep=sep)
        
    df.columns = [c.lower() for c in df.columns]
    
    # Standarisasi kolom waktu
    if 'datetime' in df.columns:
        df['datetime'] = pd.to_datetime(df['datetime'])
    elif 'date' in df.columns:
        df['datetime'] = pd.to_datetime(df['date'])
        df.drop(columns=['date'], inplace=True, errors='ignore')
    elif 'time' in df.columns:
        df['datetime'] = pd.to_datetime(df['time'])
        
    df.sort_values('datetime', inplace=True)
    df.set_index('datetime', inplace=True)
    
    # Eliminasi akhir pekan (Sabtu=5, Minggu=6)
    df = df[df.index.dayofweek < 5]
    
    # Filter jam bursa reguler (Regular Trading Hours 09:00 - 16:00 EST)
    if is_1h:
        df = df[(df.index.hour >= 9) & (df.index.hour <= 16)]
        
    df['date'] = df.index.date
    return df

def get_asset_file_paths(asset):
    """Pemetaan adaptif berkas data 1D dan 1H per instrumen."""
    search_dirs = [DATA_DIR, BASE_DIR / "data_index", BASE_DIR.parent / "TugasAkhir" / "data_index"]
    for d in search_dirs:
        mapping = {
            'SPY': {'1d': d / 'spy_US500_D1.parquet', '1h': d / 'spy_US500_H1.parquet'},
            'QQQ': {'1d': d / 'Nasdaq100_1d_data.csv', '1h': d / 'Nasdaq100_1h_data.csv'},
            'DJI': {'1d': d / 'Dow_Jones_1d_data.csv', '1h': d / 'Dow_Jones_1h_data.csv'},
            'AAPL': {'1d': d / 'validasi-aapl' / 'aapl_1d.csv', '1h': d / 'validasi-aapl' / 'aapl_1h.csv'}
        }
        if mapping[asset]['1d'].exists() and mapping[asset]['1h'].exists():
            return mapping[asset]
            
    raise FileNotFoundError(f"Tidak dapat menemukan berkas data lengkap untuk instrumen: {asset}")

def preprocess_asset_data(asset, start_dt=None, end_dt=None):
    """
    Pipeline Feature Engineering Multi-Timeframe:
    1. Menghitung indikator 1D secara utuh pada data penuh (Full Period) dengan pergeseran 1 bar (.shift(1))
       guna mencegah kebocoran data masa depan (Zero Lookahead Bias).
    2. Menyaring data 1H pada rentang evaluasi seragam (2018-2024 untuk indeks, rentang penuh untuk AAPL).
    3. Menggabungkan indikator 1D ke 1H berbasis tanggal.
    4. Menghitung EMA Mikro 46 dan ATR 23 pada 1H.
    """
    paths = get_asset_file_paths(asset)
    d1 = load_clean_data(paths['1d'], is_1h=False)
    h1 = load_clean_data(paths['1h'], is_1h=True)
    
    # 1. Feature Engineering Dimensi Makro 1D (Shift 1 bar untuk kausalitas)
    d1['ema_fast'] = pd.Series(calc_ema_series(d1['close'], GLOBAL_PARAMS['ema_macro_fast']), index=d1.index).shift(1)
    d1['ema_slow'] = pd.Series(calc_ema_series(d1['close'], GLOBAL_PARAMS['ema_macro_slow']), index=d1.index).shift(1)
    thresh = GLOBAL_PARAMS['macro_spread_threshold']
    
    # Aturan Makro Simetris:
    d1['macro_bullish'] = d1['ema_fast'] > (d1['ema_slow'] * (1.0 + thresh))
    d1['macro_bearish'] = d1['ema_fast'] < (d1['ema_slow'] * (1.0 - thresh))
    d1['macro_bull_alive'] = d1['ema_fast'] >= d1['ema_slow']
    d1['macro_bear_alive'] = d1['ema_fast'] <= d1['ema_slow']
    
    # 2. Sinkronisasi rentang waktu evaluasi bersama (indeks: 2018-2024, AAPL: rentang penuh)
    if asset != 'AAPL':
        start_dt = start_dt or '2018-02-19'
        end_dt = end_dt or '2024-05-10 23:59:59'
    if start_dt is not None:
        h1 = h1[h1.index >= pd.to_datetime(start_dt)]
    if end_dt is not None:
        h1 = h1[h1.index <= pd.to_datetime(end_dt)]
    
    # 3. Penyelarasan MTF 1D ke 1H berbasis tanggal
    d1_sub = d1[['date', 'macro_bullish', 'macro_bearish', 'macro_bull_alive', 'macro_bear_alive']]
    df = pd.merge(h1.reset_index(), d1_sub, on='date', how='left')
    df.ffill(inplace=True)
    df.set_index('datetime', inplace=True)
    
    # 4. Standardisasi format kolom kapital sesuai spesifikasi Backtesting.py
    col_rename = {'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume'}
    df.rename(columns=col_rename, inplace=True)
    
    # 5. Feature Engineering Dimensi Mikro 1H
    df['EMA_micro'] = calc_ema_series(df['Close'], GLOBAL_PARAMS['ema_micro'])
    df['ATR'] = calc_atr_series(df['High'], df['Low'], df['Close'], GLOBAL_PARAMS['atr_period'])
    df.dropna(inplace=True)
    
    return df

print("Data Preprocessing Engine berhasil didefinisikan.")
```

---

## Lampiran A.3 Kelas Strategi Perdagangan Simetris Penuh (SymmetricMTFStrategy)

Kelas strategi ini merupakan inti logika perdagangan yang diturunkan dari kelas `Strategy` pustaka *Backtesting.py*. Kelas ini mengeksekusi logika entri berbasis *pullback* mikro yang searah dengan tren makro, menghitung batas dinamis *ATR Trailing Stop* searah (*ratcheting*), menangani kondisi keluar pembalikan tren makro (*Macro Trend Reversal*), serta menerapkan periode jeda (*cooldown period*) setelah transaksi ditutup.

```python
# =============================================================================
# CELL 4: UNIFIED STRATEGY CLASS (SymmetricMTFStrategy)
# =============================================================================
class SymmetricMTFStrategy(Strategy):
    """
    Strategi Kuantitatif Multi-Timeframe Simetris Penuh.
    Mendukung mode 'long_only', 'short_only', dan 'combined'.
    """
    mode = 'combined' # 'long_only', 'short_only', atau 'combined'
    atr_mult = GLOBAL_PARAMS['atr_mult']
    cooldown_bars = GLOBAL_PARAMS['cooldown_bars']
    min_profit_pct = GLOBAL_PARAMS['min_profit_pct']

    def init(self):
        # Indikator teknikal
        self.ema_micro = self.I(calc_ema_series, self.data.Close, GLOBAL_PARAMS['ema_micro'], overlay=True)
        self.atr = self.I(calc_atr_series, self.data.High, self.data.Low, self.data.Close, GLOBAL_PARAMS['atr_period'], overlay=False)
        self.macro_bullish = self.I(lambda: self.data.df['macro_bullish'].values, overlay=False)
        self.macro_bearish = self.I(lambda: self.data.df['macro_bearish'].values, overlay=False)
        self.macro_bull_alive = self.I(lambda: self.data.df['macro_bull_alive'].values, overlay=False)
        self.macro_bear_alive = self.I(lambda: self.data.df['macro_bear_alive'].values, overlay=False)

        # Variabel pelacak internal
        self.bars_since_exit = 999
        self.trailing_sl = 0.0
        self.entry_price = 0.0
        self.trade_records = []
        self.active_record = None

    def next(self):
        # Tahap 0: Validasi Warm-up Period
        if len(self.data) < GLOBAL_PARAMS['ema_micro']:
            return

        # Tahap 1: Evaluasi Entry jika Portofolio Kosong
        if not self.position:
            self.bars_since_exit += 1
            if self.bars_since_exit >= self.cooldown_bars:
                long_allowed = (self.mode in ['long_only', 'combined'])
                short_allowed = (self.mode in ['short_only', 'combined'])

                long_trigger = (
                    long_allowed and
                    self.macro_bullish[-1] and
                    (self.data.Low[-2] <= self.ema_micro[-2]) and
                    (self.data.Close[-1] > self.ema_micro[-1]) and
                    (self.ema_micro[-1] >= self.ema_micro[-2])
                )

                short_trigger = (
                    short_allowed and
                    self.macro_bearish[-1] and
                    (self.data.High[-2] >= self.ema_micro[-2]) and
                    (self.data.Close[-1] < self.ema_micro[-1]) and
                    (self.ema_micro[-1] <= self.ema_micro[-2])
                )

                if long_trigger:
                    self.buy(size=0.9999)
                    self.entry_price = self.data.Close[-1]
                    self.trailing_sl = self.entry_price - (self.atr_mult * self.atr[-1])
                    self.active_record = {
                        'EntryBar': len(self.data) - 1,
                        'EntryTime': self.data.index[-1],
                        'Mode': self.mode,
                        'Position_Type': 'LONG',
                        'ATR_At_Entry': self.atr[-1],
                        'Trailing_SL_Final': self.trailing_sl,
                        'Exit_Reason': None
                    }
                    return

                elif short_trigger:
                    self.sell(size=0.9999)
                    self.entry_price = self.data.Close[-1]
                    self.trailing_sl = self.entry_price + (self.atr_mult * self.atr[-1])
                    self.active_record = {
                        'EntryBar': len(self.data) - 1,
                        'EntryTime': self.data.index[-1],
                        'Mode': self.mode,
                        'Position_Type': 'SHORT',
                        'ATR_At_Entry': self.atr[-1],
                        'Trailing_SL_Final': self.trailing_sl,
                        'Exit_Reason': None
                    }
                    return

        # Tahap 2 & 3: Manajemen Posisi Berjalan (Ratchet SL & Exit Rules)
        else:
            if self.position.is_long:
                # Ratchet Trailing Stop
                is_in_profit = self.data.Close[-1] >= (self.entry_price * (1.0 + self.min_profit_pct))
                if is_in_profit:
                    new_sl = self.data.Close[-1] - (self.atr_mult * self.atr[-1])
                    self.trailing_sl = max(self.trailing_sl, new_sl)
                if self.active_record:
                    self.active_record['Trailing_SL_Final'] = self.trailing_sl

                # Exit 1: Trailing Stop Hit
                if self.data.Close[-1] <= self.trailing_sl:
                    if self.active_record:
                        self.active_record['Exit_Reason'] = 'Trailing Stop Hit'
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return

                # Exit 2: Macro Trend Reversal
                if not self.macro_bull_alive[-1]:
                    if self.active_record:
                        self.active_record['Exit_Reason'] = 'Macro Trend Reversal'
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return

            elif self.position.is_short:
                # Ratchet Trailing Stop
                is_in_profit = self.data.Close[-1] <= (self.entry_price * (1.0 - self.min_profit_pct))
                if is_in_profit:
                    new_sl = self.data.Close[-1] + (self.atr_mult * self.atr[-1])
                    self.trailing_sl = min(self.trailing_sl, new_sl)
                if self.active_record:
                    self.active_record['Trailing_SL_Final'] = self.trailing_sl

                # Exit 1: Trailing Stop Hit
                if self.data.Close[-1] >= self.trailing_sl:
                    if self.active_record:
                        self.active_record['Exit_Reason'] = 'Trailing Stop Hit'
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return

                # Exit 2: Macro Trend Reversal
                if not self.macro_bear_alive[-1]:
                    if self.active_record:
                        self.active_record['Exit_Reason'] = 'Macro Trend Reversal'
                        self.trade_records.append(self.active_record.copy())
                        self.active_record = None
                    self.position.close()
                    self.bars_since_exit = 0
                    return

print("Unified Strategy Class (SymmetricMTFStrategy) berhasil didefinisikan.")
```

---

## Lampiran A.4 Modul Algoritma Optimasi Grid Search Multi-Proses

Modul ini mendefinisikan ruang pencarian parameter kasar (*Coarse Grid*) sebanyak 15.000 kombinasi parameter per mode secara agregat pada tiga indeks pasar (S&P 500, NASDAQ 100, dan DJIA). Evaluasi kombinasi dijalankan secara paralel memanfaatkan seluruh inti prosesor (`ProcessPoolExecutor`) dengan memori data bersama (*pre-loaded memory*) untuk efisiensi komputasi.

```python

```

---

## Lampiran A.5 Modul Rekonsiliasi Transaksi Bebas Bias dan Ekstraksi Metrik Kinerja

Modul ini mengaudit log transaksi mentah dari mesin simulasi untuk memverifikasi alasan keluar (*Exit Reason*) secara deterministik, menghitung pergerakan harga terburuk dan terbaik (*Maximum Adverse Excursion* / MAE dan *Maximum Favorable Excursion* / MFE) bebas *look-behind bias*, serta mengekstraksi metrik profitabilitas dan ketahanan risiko standar industri (*Total Return*, *CAGR*, *Maximum Drawdown*, *Calmar Ratio*, *Sharpe Ratio*, *Sortino Ratio*, *Win Rate*, dan *Exposure Time*).

```python
# =============================================================================
# 1. FUNGSI REKONSILIASI TRANSAKSI INDIVIDUAL BEBAS LOOK-BEHIND BIAS
# =============================================================================
# =============================================================================
# CELL 5: TRADE RECONCILIATION & CLEANING FUNCTION
# =============================================================================
def reconcile_trades(stats, ohlc_df, mode_label, fractional_unit=1e-4):

    trades = stats['_trades'].copy()
    if len(trades) == 0:
        return pd.DataFrame(columns=[
            'Trade_ID', 'Mode', 'Position_Type', 'Size', 'EntryTime', 'ExitTime',
            'Duration', 'Bars_Held', 'EntryPrice', 'ExitPrice', 'Trailing_SL_Final',
            'ATR_At_Entry', 'PnL_USD', 'Return_Pct', 'MAE_Pct', 'MFE_Pct',
            'Profit_Giveback_Pct', 'Exit_Reason'
        ])
    
    strat = stats['_strategy']
    records = list(strat.trade_records)
    
    # Tangani transaksi yang ditutup otomatis pada akhir rentang data oleh engine
    if strat.active_record is not None and len(records) < len(trades):
        rec_copy = strat.active_record.copy()
        rec_copy['Exit_Reason'] = 'End of Data'
        records.append(rec_copy)
        
    trade_rows = []
    
    for i in range(len(trades)):
        tr = trades.iloc[i]
        entry_bar = int(tr['EntryBar'])
        exit_bar = int(tr['ExitBar'])
        pos_size = float(tr['Size'])
        is_long = pos_size > 0
        pos_type = 'LONG' if is_long else 'SHORT'
        
        entry_px = float(tr['EntryPrice'])
        exit_px = float(tr['ExitPrice'])
        pnl = float(tr['PnL'])
        ret_pct = float(tr['ReturnPct']) * 100.0
        
        bars_held = exit_bar - entry_bar
        
        # Eliminasi Look-Behind Bias: Evaluasi MAE/MFE murni pada bar setelah entri Close
        if exit_bar > entry_bar:
            trade_slice = ohlc_df.iloc[entry_bar + 1 : exit_bar + 1]
        else:
            trade_slice = ohlc_df.iloc[entry_bar : entry_bar + 1]
        
        if is_long:
            lowest_price = float(trade_slice['Low'].min())
            mae_usd = min(0.0, lowest_price - entry_px)
            mae_pct = (mae_usd / entry_px) * 100.0
            
            highest_price = float(trade_slice['High'].max())
            mfe_usd = max(0.0, highest_price - entry_px)
            mfe_pct = (mfe_usd / entry_px) * 100.0
            
            if highest_price > entry_px:
                profit_giveback_pct = ((exit_px - highest_price) / highest_price) * 100.0
            else:
                profit_giveback_pct = 0.0
        else:
            highest_price = float(trade_slice['High'].max())
            mae_usd = min(0.0, entry_px - highest_price)
            mae_pct = (mae_usd / entry_px) * 100.0
            
            lowest_price = float(trade_slice['Low'].min())
            mfe_usd = max(0.0, entry_px - lowest_price)
            mfe_pct = (mfe_usd / entry_px) * 100.0
            
            if lowest_price < entry_px:
                profit_giveback_pct = ((lowest_price - exit_px) / lowest_price) * 100.0
            else:
                profit_giveback_pct = 0.0
                
        # Rekonsiliasi variabel internal pelacak
        if i < len(records):
            r = records[i]
            sl_final = r['Trailing_SL_Final'] / fractional_unit if fractional_unit > 0 else r['Trailing_SL_Final']
            atr_entry = r['ATR_At_Entry'] / fractional_unit if fractional_unit > 0 else r['ATR_At_Entry']
            exit_reason = r['Exit_Reason'] or ('End of Data' if exit_bar >= len(ohlc_df) - 1 else 'Trailing Stop Hit')
        else:
            sl_final = entry_px
            atr_entry = float(ohlc_df['ATR'].iloc[entry_bar])
            exit_reason = 'End of Data' if exit_bar >= len(ohlc_df) - 1 else 'Trailing Stop Hit'
            
        trade_rows.append({
            'Trade_ID': i + 1,
            'Mode': mode_label,
            'Position_Type': pos_type,
            'Size': round(pos_size, 4),
            'EntryTime': pd.to_datetime(tr['EntryTime']).strftime('%Y-%m-%d %H:%M'),
            'ExitTime': pd.to_datetime(tr['ExitTime']).strftime('%Y-%m-%d %H:%M'),
            'Duration': str(tr['Duration']),
            'Bars_Held': bars_held,
            'EntryPrice': round(entry_px, 2),
            'ExitPrice': round(exit_px, 2),
            'Trailing_SL_Final': round(sl_final, 2),
            'ATR_At_Entry': round(atr_entry, 4),
            'PnL_USD': round(pnl, 2),
            'Return_Pct': round(ret_pct, 2),
            'MAE_Pct': round(mae_pct, 2),
            'MFE_Pct': round(mfe_pct, 2),
            'Profit_Giveback_Pct': round(profit_giveback_pct, 2),
            'Exit_Reason': exit_reason
        })
        
    return pd.DataFrame(trade_rows)

print("Fungsi Rekonsiliasi Transaksi (reconcile_trades) berhasil didefinisikan.")

# =============================================================================
# 2. FUNGSI EKSTRAKSI METRIK KINERJA STANDAR INDUSTRI
# =============================================================================
# =============================================================================
# CELL 6: METRIC EXTRACTION & BUY & HOLD BENCHMARK
# =============================================================================
def extract_metrics(stats, df, is_bnh=False):
    """
    Ekstraksi metrik kuantitatif terstandarisasi dan apple-to-apple:
      - Total Return (%)
      - CAGR (%)
      - Max Drawdown (%)
      - Calmar Ratio
      - Sharpe Ratio
      - Sortino Ratio
      - Win Rate (%)
      - Profit Factor
      - Total Trades
      - Exposure Time (%)
    """
    dur_years = (df.index[-1] - df.index[0]).total_seconds() / (365.25 * 86400)

    if is_bnh:
        tot_ret = float(stats['Buy & Hold Return [%]'])
        cagr = ((1.0 + tot_ret / 100.0) ** (1.0 / dur_years) - 1.0) * 100.0 if tot_ret > -100.0 else -100.0

        equity_series = df['Close'] / df['Close'].iloc[0]
        mdd = float(((equity_series - equity_series.cummax()) / equity_series.cummax()).min() * 100.0)

        daily_ret = df['Close'].resample('D').last().dropna().pct_change().dropna()
        wr = np.nan
        pf = np.nan
        n_trades = 1
        exposure = 100.0
    else:
        tot_ret = float(stats['Return [%]'])
        cagr = float(stats['Return (Ann.) [%]'])
        mdd = float(stats['Max. Drawdown [%]'])

        # Gunakan kurva ekuitas riil strategi untuk resampling harian yang identik dengan BnH
        eq_curve = stats['_equity_curve']['Equity']
        daily_ret = eq_curve.resample('D').last().dropna().pct_change().dropna()

        wr = float(stats['Win Rate [%]']) if not pd.isna(stats['Win Rate [%]']) else 0.0
        pf = float(stats['Profit Factor']) if not pd.isna(stats['Profit Factor']) else 0.0
        n_trades = int(stats['# Trades'])
        exposure = float(stats['Exposure Time [%]']) if not pd.isna(stats['Exposure Time [%]']) else 0.0

    # Perhitungan Sharpe, Sortino (Target Downside Deviation = 0), dan Calmar yang seragam
    if len(daily_ret) > 1 and daily_ret.std() > 0:
        sharpe = float((daily_ret.mean() / daily_ret.std()) * np.sqrt(252))
    else:
        sharpe = 0.0

    downside_diff = np.minimum(0.0, daily_ret)
    downside_std = np.sqrt(np.mean(downside_diff ** 2))
    if len(daily_ret) > 1 and downside_std > 0:
        sortino = float((daily_ret.mean() / downside_std) * np.sqrt(252))
    else:
        sortino = 0.0

    calmar = float(cagr / abs(mdd)) if abs(mdd) > 0 else 0.0

    return pd.Series({
        'Total Return (%)': tot_ret,
        'CAGR (%)': cagr,
        'Max Drawdown (%)': mdd,
        'Calmar Ratio': calmar,
        'Sharpe Ratio': sharpe,
        'Sortino Ratio': sortino,
        'Win Rate (%)': wr,
        'Profit Factor': pf,
        'Total Trades': n_trades,
        'Exposure Time (%)': exposure
    })

print("Fungsi Ekstraksi Metrik Kuantitatif (extract_metrics) berhasil didefinisikan.")
```
