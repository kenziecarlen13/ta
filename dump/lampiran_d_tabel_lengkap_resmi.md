# LAMPIRAN D
## TABEL HASIL LENGKAP PENGUJIAN KONFIGURASI PARAMETER OPT_SHORT_ONLY DAN OPT_COMBINED

Lampiran ini menyajikan tabel hasil evaluasi kinerja secara komprehensif untuk dua konfigurasi parameter hasil optimasi *Grid Search* lainnya, yaitu **`OPT_SHORT_ONLY`** dan **`OPT_COMBINED`**, di seluruh instrumen pengujian (*In-Sample*: S&P 500/SPY, NASDAQ 100/QQQ, dan Dow Jones/DJI periode 2018–2024; serta *Out-of-Sample*: Apple Inc./AAPL periode 2024–2026). Format penyajian tabel disusun secara konsisten dan terstandarisasi mengikuti struktur Tabel 4.2 hingga Tabel 4.5 pada Bab IV, guna memfasilitasi perbandingan *apple-to-apple* terhadap strategi tolok ukur *Buy and Hold*.

---

### D.1 Hasil Pengujian Konfigurasi Parameter OPT_SHORT_ONLY

Konfigurasi parameter `OPT_SHORT_ONLY` merupakan konfigurasi terbaik yang dihasilkan oleh algoritma *Grid Search* ketika proses optimasi difokuskan secara khusus pada mode penjualan (*Short-Only*). Konfigurasi ini memiliki nilai parameter sebagai berikut:
* Ambang histeresis makro harian ($\delta$) = 0,007 (0,7%)
* Periode *Exponential Moving Average* mikro 1H ($N_{\text{EMA}}$) = 30 bar
* Periode *Average True Range* ($P_{\text{ATR}}$) = 7 bar
* Pengali volatilitas *ATR Trailing Stop* ($k$) = 4,0
* Periode jeda transaksi (*Cooldown*) ($C$) = 15 bar
* Syarat keuntungan minimum (*Min Profit*) ($p_{\min}$) = 0,011 (1,1%)

#### Tabel D.1 Pengujian In-Sample Konfigurasi OPT_SHORT_ONLY pada Indeks S&P 500 (SPY)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 91,68 | -6,34 | 6,81 | 0,04 |
| *CAGR (%)* | 11,03 | -1,05 | 1,06 | 0,01 |
| *Max Drawdown (%)* | -34,67 | -26,88 | -16,27 | -27,76 |
| Calmar Ratio | 0,32 | -0,04 | 0,06 | 0,00 |
| Sharpe Ratio | 0,66 | -0,11 | 0,17 | 0,05 |
| Sortino Ratio | 0,91 | -0,14 | 0,27 | 0,08 |
| *Win Rate (%)* | - | 51,16 | 26,67 | 44,83 |
| *Profit Factor* | - | 0,92 | 1,25 | 1,04 |
| *Total Trades* | 1 | 86 | 30 | 116 |
| *Exposure Time (%)* | 100,00 | 28,17 | 8,85 | 37,03 |

#### Tabel D.2 Pengujian In-Sample Konfigurasi OPT_SHORT_ONLY pada Indeks NASDAQ 100 (QQQ)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 167,51 | 44,80 | 5,87 | 53,33 |
| *CAGR (%)* | 17,14 | 6,13 | 0,92 | 7,11 |
| *Max Drawdown (%)* | -37,25 | -22,27 | -22,90 | -24,57 |
| Calmar Ratio | 0,46 | 0,27 | 0,04 | 0,28 |
| Sharpe Ratio | 0,80 | 0,65 | 0,14 | 0,53 |
| Sortino Ratio | 1,14 | 0,91 | 0,21 | 0,78 |
| *Win Rate (%)* | - | 56,18 | 42,11 | 51,97 |
| *Profit Factor* | - | 1,57 | 1,15 | 1,38 |
| *Total Trades* | 1 | 89 | 38 | 127 |
| *Exposure Time (%)* | 100,00 | 33,28 | 12,31 | 45,59 |

#### Tabel D.3 Pengujian In-Sample Konfigurasi OPT_SHORT_ONLY pada Indeks Dow Jones Industrial Average (DJI)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 56,42 | -13,11 | -6,55 | -18,81 |
| *CAGR (%)* | 7,46 | -2,23 | -1,08 | -3,29 |
| *Max Drawdown (%)* | -37,63 | -21,01 | -23,45 | -32,08 |
| Calmar Ratio | 0,20 | -0,10 | -0,05 | -0,10 |
| Sharpe Ratio | 0,48 | -0,32 | -0,09 | -0,27 |
| Sortino Ratio | 0,67 | -0,43 | -0,14 | -0,39 |
| *Win Rate (%)* | - | 39,68 | 27,59 | 35,87 |
| *Profit Factor* | - | 0,74 | 0,89 | 0,81 |
| *Total Trades* | 1 | 63 | 29 | 92 |
| *Exposure Time (%)* | 100,00 | 22,09 | 8,93 | 31,01 |

#### Tabel D.4 Pengujian Validasi Out-of-Sample Konfigurasi OPT_SHORT_ONLY pada Saham Apple Inc. (AAPL)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 46,22 | 6,42 | -12,43 | -6,24 |
| *CAGR (%)* | 21,12 | 3,19 | -6,48 | -3,20 |
| *Max Drawdown (%)* | -33,32 | -14,47 | -26,88 | -21,46 |
| Calmar Ratio | 0,63 | 0,22 | -0,24 | -0,15 |
| Sharpe Ratio | 0,80 | 0,32 | -0,40 | -0,08 |
| Sortino Ratio | 1,19 | 0,49 | -0,58 | -0,12 |
| *Win Rate (%)* | - | 43,48 | 38,46 | 41,67 |
| *Profit Factor* | - | 1,32 | 0,58 | 0,94 |
| *Total Trades* | 1 | 23 | 13 | 36 |
| *Exposure Time (%)* | 100,00 | 33,33 | 11,92 | 45,22 |

---

### D.2 Hasil Pengujian Konfigurasi Parameter OPT_COMBINED

Konfigurasi parameter `OPT_COMBINED` merupakan konfigurasi terbaik yang dihasilkan oleh algoritma *Grid Search* ketika proses optimasi dievaluasi pada mode gabungan posisi beli dan jual (*Combined*). Konfigurasi ini memiliki nilai parameter sebagai berikut:
* Ambang histeresis makro harian ($\delta$) = 0,002 (0,2%)
* Periode *Exponential Moving Average* mikro 1H ($N_{\text{EMA}}$) = 46 bar
* Periode *Average True Range* ($P_{\text{ATR}}$) = 23 bar
* Pengali volatilitas *ATR Trailing Stop* ($k$) = 5,2
* Periode jeda transaksi (*Cooldown*) ($C$) = 3 bar
* Syarat keuntungan minimum (*Min Profit*) ($p_{\min}$) = 0,023 (2,3%)

#### Tabel D.5 Pengujian In-Sample Konfigurasi OPT_COMBINED pada Indeks S&P 500 (SPY)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 91,68 | 41,45 | -3,31 | 36,77 |
| *CAGR (%)* | 11,03 | 5,73 | -0,54 | 5,16 |
| *Max Drawdown (%)* | -34,67 | -14,46 | -27,56 | -20,73 |
| Calmar Ratio | 0,32 | 0,39 | -0,02 | 0,24 |
| Sharpe Ratio | 0,66 | 0,66 | -0,00 | 0,43 |
| Sortino Ratio | 0,91 | 0,92 | -0,00 | 0,63 |
| *Win Rate (%)* | - | 53,03 | 38,89 | 48,04 |
| *Profit Factor* | - | 1,65 | 1,00 | 1,33 |
| *Total Trades* | 1 | 66 | 36 | 102 |
| *Exposure Time (%)* | 100,00 | 49,55 | 17,38 | 66,93 |

#### Tabel D.6 Pengujian In-Sample Konfigurasi OPT_COMBINED pada Indeks NASDAQ 100 (QQQ)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 167,51 | 89,82 | -10,57 | 69,75 |
| *CAGR (%)* | 17,14 | 10,85 | -1,78 | 8,88 |
| *Max Drawdown (%)* | -37,25 | -12,07 | -29,84 | -25,63 |
| Calmar Ratio | 0,46 | 0,88 | -0,06 | 0,34 |
| Sharpe Ratio | 0,80 | 0,91 | -0,05 | 0,55 |
| Sortino Ratio | 1,14 | 1,32 | -0,07 | 0,76 |
| *Win Rate (%)* | - | 60,53 | 41,67 | 54,46 |
| *Profit Factor* | - | 2,03 | 0,93 | 1,43 |
| *Total Trades* | 1 | 76 | 36 | 112 |
| *Exposure Time (%)* | 100,00 | 49,18 | 18,18 | 67,36 |

#### Tabel D.7 Pengujian In-Sample Konfigurasi OPT_COMBINED pada Indeks Dow Jones Industrial Average (DJI)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 56,42 | 19,32 | -19,05 | -3,48 |
| *CAGR (%)* | 7,46 | 2,88 | -3,34 | -0,57 |
| *Max Drawdown (%)* | -37,63 | -20,52 | -35,27 | -36,44 |
| Calmar Ratio | 0,20 | 0,14 | -0,09 | -0,02 |
| Sharpe Ratio | 0,48 | 0,36 | -0,27 | 0,03 |
| Sortino Ratio | 0,67 | 0,49 | -0,40 | 0,04 |
| *Win Rate (%)* | - | 49,18 | 34,88 | 43,27 |
| *Profit Factor* | - | 1,34 | 0,76 | 1,02 |
| *Total Trades* | 1 | 61 | 43 | 104 |
| *Exposure Time (%)* | 100,00 | 47,45 | 19,10 | 66,54 |

#### Tabel D.8 Pengujian Validasi Out-of-Sample Konfigurasi OPT_COMBINED pada Saham Apple Inc. (AAPL)
| Metrik Evaluasi | Buy & Hold | Long-Only | Short-Only | Combined |
| :--- | :---: | :---: | :---: | :---: |
| *Total Return (%)* | 46,22 | 3,17 | -19,86 | -17,33 |
| *CAGR (%)* | 21,12 | 1,58 | -10,57 | -9,15 |
| *Max Drawdown (%)* | -33,32 | -18,91 | -33,61 | -30,74 |
| Calmar Ratio | 0,63 | 0,08 | -0,32 | -0,30 |
| Sharpe Ratio | 0,80 | 0,18 | -0,59 | -0,32 |
| Sortino Ratio | 1,19 | 0,25 | -0,82 | -0,45 |
| *Win Rate (%)* | - | 57,14 | 28,57 | 42,86 |
| *Profit Factor* | - | 1,19 | 0,30 | 0,74 |
| *Total Trades* | 1 | 14 | 14 | 28 |
| *Exposure Time (%)* | 100,00 | 39,88 | 20,26 | 60,14 |
