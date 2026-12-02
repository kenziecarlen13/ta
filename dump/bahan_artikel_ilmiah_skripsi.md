# IMPLEMENTASI STRATEGI TRADING BERBASIS ATURAN SIMETRIS MULTI-TIMEFRAME PADA MULTI-INDEKS SAHAM AMERIKA SERIKAT

**Putu Gde Kenzie Carlen Mataram, Yuan Lukito, Nugroho Agus Haryono**  
*Program Studi Informatika, Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana, Yogyakarta*  
*Email: kenzie.mataram@students.ukdw.ac.id, yuan@staff.ukdw.ac.id, nugroho@staff.ukdw.ac.id*

---

### ABSTRAK

Pengamatan pasar modal secara manual pada berbagai instrumen dan kerangka waktu (*timeframe*) secara bersamaan menimbulkan tantangan kognitif yang besar, memicu keterlambatan eksekusi, serta bias emosional dalam pengambilan keputusan transaksi. Di sisi lain, strategi investasi pasif *Buy and Hold* mengekspos modal investor pada risiko penurunan nilai ekuitas yang sangat dalam (*Maximum Drawdown*) saat terjadi krisis pasar sistemik. Penelitian ini merancang, mengoptimasi, dan mengevaluasi sistem perdagangan algoritmik berbasis aturan (*rule-based*) simetris menggunakan analisis *multi-timeframe* yang memadukan grafik harian (1D) sebagai penyaring tren makro dan grafik per jam (1H) sebagai pemicu entri mikro saat terjadi koreksi harga (*pullback*), dipadukan dengan manajemen risiko dinamis *Average True Range* (ATR) *Trailing Stop*. Perhitungan indikator harian digeser mundur satu periode (`.shift(1)`) untuk menjamin keterbebasan dari kebocoran data masa depan (*zero lookahead bias*). Optimasi parameter dilakukan melalui algoritma *Grid Search* berskala 15.000 kombinasi per mode secara serentak pada tiga indeks acuan pasar saham Amerika Serikat (S&P 500/SPY, NASDAQ 100/QQQ, dan Dow Jones/DJI) periode 2018 hingga 2024, kemudian divalidasi di luar sampel (*out-of-sample*) pada saham Apple Inc. (AAPL) periode 2024 hingga 2026 tanpa kalibrasi ulang. Hasil evaluasi empiris membuktikan bahwa konfigurasi *Long-Only* secara konsisten mengungguli strategi pasif *Buy and Hold* dalam aspek perlindungan modal, dengan mereduksi *Maximum Drawdown* hingga 67,60% pada NASDAQ 100 (-12,07% berbanding -37,25%), 58,29% pada S&P 500 (-14,46% berbanding -34,67%), 38,05% pada Dow Jones (-23,31% berbanding -37,63%), dan 43,25% pada saham Apple (-18,91% berbanding -33,32%). Selain itu, sistem berada dalam posisi kas (*cash*) lebih dari 50% waktu pengujian (*exposure time* < 50%), membuktikan efektivitas sistem sebagai mekanisme perdagangan aktif yang defensif, objektif, dan tangguh dalam memitigasi risiko pasar ekstrem.

**Kata Kunci:** *Perdagangan Algoritmik, Multi-Timeframe, Zero Lookahead Bias, ATR Trailing Stop, Grid Search, Maximum Drawdown.*

---

### ABSTRACT

*Manual financial market monitoring across multiple instruments and timeframes simultaneously poses significant cognitive challenges, resulting in execution latency and emotionally biased trading decisions. Conversely, passive Buy and Hold strategies expose investors to severe capital drawdown during systemic market downturns. This study designs, optimizes, and evaluates a symmetric rule-based algorithmic trading system utilizing a multi-timeframe approach (daily 1D macro trend filter and hourly 1H micro entry trigger) combined with dynamic Average True Range (ATR) Trailing Stop risk management. Daily timeframe indicator calculations are temporally shifted by one bar (.shift(1)) to strictly enforce zero lookahead bias. Parameter calibration is conducted using an exhaustive Grid Search algorithm (15,000 combinations per mode) aggregated across three major U.S. stock indices (S&P 500, NASDAQ 100, and DJIA) from 2018 to 2024, followed by an out-of-sample validation on Apple Inc. (AAPL) stock data from 2024 to 2026 without recalibration. The empirical results demonstrate that the optimal Long-Only configuration consistently outperforms Buy and Hold in risk reduction, cutting Maximum Drawdown by up to 67.60% on NASDAQ 100 (-12.07% vs -37.25%), 58.29% on S&P 500 (-14.46% vs -34.67%), 38.05% on DJIA (-23.31% vs -37.63%), and 43.25% on AAPL (-18.91% vs -33.32%). Furthermore, the system remains in cash for over 50% of the evaluation period, providing a highly defensive and resilient capital protection mechanism during market turbulence.*

**Keywords:** *Algorithmic Trading, Multi-Timeframe, Zero Lookahead Bias, ATR Trailing Stop, Grid Search, Maximum Drawdown.*

---

## 1. PENDAHULUAN

Pasar modal Amerika Serikat merepresentasikan pusat likuiditas finansial global dengan volume transaksi harian yang masif [1], [2]. Tiga indeks pasar utama yang menjadi acuan utama pergerakan ekonomi dunia adalah Standard & Poor's 500 (SPY), NASDAQ 100 (QQQ), dan Dow Jones Industrial Average (DJI) [2]. Indeks SPY mencakup 500 perusahaan berkapitalisasi pasar besar lintas sektor ekonomi, QQQ didominasi oleh 100 perusahaan teknologi terkemuka dengan karakteristik volatilitas tinggi, sedangkan DJI mewakili 30 perusahaan industri mapan (*blue-chip*) [2], [6]. Selain indeks pasar, saham tunggal Apple Inc. (AAPL) memiliki kapitalisasi pasar terbesar di dunia, namun memiliki karakteristik mikrostruktur yang berbeda di mana saham individual sangat sensitif terhadap rilis laporan keuangan korporasi dan berita internal perusahaan [4], [13].

Dalam praktiknya, pemantauan fluktuasi harga secara manual pada banyak instrumen dan kerangka waktu (*timeframe*) secara bersamaan menimbulkan beban kognitif yang berat bagi pelaku pasar [14], [16]. Keputusan perdagangan diskresioner manusia sering kali dipengaruhi oleh bias emosional, seperti keserakahan (*greed*) saat harga reli dan kepanikan (*fear*) saat pasar terkoreksi tajam, yang mengakibatkan ketidakkonsistenan eksekusi [6], [14]. Di sisi lain, strategi investasi pasif *Buy and Hold* (beli dan simpan), meskipun mampu membukukan imbal hasil positif dalam jangka panjang akibat tren kenaikan struktural ekonomi (*long-term upward drift*) [1], [17], menghadapkan investor pada risiko penurunan nilai modal terburuk (*Maximum Drawdown*) yang sangat dalam saat terjadi krisis pasar sistemik [5], [11], seperti krisis pandemi COVID-19 tahun 2020 dan *bear market* tahun 2022. Penurunan modal sebesar 35% menuntut imbal hasil pemulihan lebih dari 53% hanya untuk mengembalikan saldo modal ke titik awal.

Sistem perdagangan algoritmik berbasis aturan (*rule-based algorithmic trading*) menjadi solusi komputasional yang efektif untuk menghilangkan bias psikologis manusia dengan mengeksekusi instruksi beli dan jual secara otomatis, objektif, dan deterministik berdasarkan aturan matematis yang pasti [6], [14], [16]. Untuk menyaring derau (*noise*) pasar intraday, analisis kerangka waktu ganda (*multi-timeframe*) diterapkan dengan memisahkan fungsi pembacaan tren besar pada kerangka waktu harian (1D) dan penentuan titik masuk presisi pada kerangka waktu per jam (1H) [9], [20]. Pendekatan ini memungkinkan investor untuk hanya membuka posisi yang searah dengan tren makro pasar saat harga sedang mengalami koreksi sementara (*pullback*) [8], [9].

Namun demikian, perancangan sistem perdagangan komputasional kerap terjebak dalam jebakan metodologis berupa kebocoran data masa depan (*lookahead bias*) [5]. Apabila indikator harian dihitung menggunakan harga penutupan hari berjalan untuk memicu transaksi pada data per jam di hari yang sama, sistem secara keliru memanfaatkan informasi harga masa depan yang belum terbentuk di dunia nyata (*Class I Lookahead Bias*) [5]. Selain itu, sistem persilangan rata-rata bergerak sederhana sering memicu sinyal palsu berulang (*whipsaw*) pada kondisi pasar mendatar (*sideways*) [3], [18]. Untuk mengatasi kelemahan tersebut, penelitian ini merancang sistem perdagangan simetris *multi-timeframe* yang memadukan *Exponential Moving Average* (EMA) harian bebas bias kausal via pergeseran temporal `.shift(1)` [5], EMA mikro 1 jam [9], [10], koridor histeresis ambang batas $\delta$ [3], [17], serta manajemen risiko dinamis *Average True Range* (ATR) *Trailing Stop* [5], [11], [12]. Optimasi parameter dilakukan secara komprehensif menggunakan algoritma *Grid Search* 15.000 kombinasi per mode pada tiga indeks pasar acuan periode 2018–2024 (*in-sample*) [13], yang kemudian divalidasi secara *out-of-sample* pada saham Apple Inc. periode 2024–2026 tanpa kalibrasi ulang [4], [13].

---

## 2. METODE PENELITIAN

Tahapan penelitian dilaksanakan secara kuantitatif-eksperimental melalui lima fase: sanitasi data historis bebas bias, formulasi aturan strategi simetris *multi-timeframe*, perancangan rem searah (*ratcheting*) ATR *Trailing Stop*, kalibrasi parameter melalui *Grid Search* agregat, dan evaluasi kinerja portofolio komparatif.

```
[ ========================================================================================= ]
[ DIAGRAM 1: ALUR METODOLOGI PENELITIAN SISTEM TRADING MULTI-TIMEFRAME                      ]
[ Bagan Alir: Akuisisi Data Mentah (SPY, QQQ, DJI, AAPL) -> Filter Jam Reguler Bursa        ]
[ (RTH 09:00–16:00 EST) -> Resampling Data 1D & 1H -> Perhitungan Indikator Bebas Bias      ]
[ (Penerapan .shift(1) pada 1D) -> Optimasi Grid Search 15.000 Iterasi Agregat -> Eksekusi  ]
[ Backtesting Engine -> Ekstraksi Metrik Portofolio Makro & Log Transaksi Mikro Bebas Bias  ]
[ ========================================================================================= ]
```

### 2.1 Spesifikasi dan Prapemrosesan Data Historis
Data historis harga saham dalam format *Open, High, Low, Close, Volume* (OHLCV) diperoleh dari Kaggle untuk indeks SPY, QQQ, dan DJI pada periode 19 Februari 2018 hingga 10 Mei 2024 (rentang 6,22 tahun sebagai dataset *in-sample*). Data saham Apple Inc. (AAPL) diunduh melalui API `yfinance` pada periode 26 November 2024 hingga 20 November 2026 (rentang 1,98 tahun sebagai dataset validasi *out-of-sample*) [4], [13]. 

Prapemrosesan data dilakukan dengan menerapkan filter Jam Perdagangan Reguler (*Regular Trading Hours* / RTH) New York (pukul 09:00–16:00 EST) serta menghapus hari libur bursa dan akhir pekan [5]. Filter RTH krusial untuk mengeliminasi distorsi harga bervolume rendah pada sesi pra-pasar dan pasca-pasar yang dapat mengacaukan pembacaan indikator volatilitas teknikal [5].

```
[ ========================================================================================= ]
[ TABEL 1: STATISTIK PRAPEMROSESAN DATA HISTORIS REGULAR TRADING HOURS (RTH)                ]
[ Kolom: Simbol | Aset Acuan | Periode Data | Baris Mentah 1H | Baris Tereliminasi | Bersih 1H]
[ Baris 1: SPY  | S&P 500    | 2018–2024    | 36.732          | 23.903             | 12.829   ]
[ Baris 2: QQQ  | NASDAQ 100 | 2018–2024    | 36.455          | 23.686             | 12.769   ]
[ Baris 3: DJI  | Dow Jones  | 2018–2024    | 35.142          | 22.292             | 12.850   ]
[ Baris 4: AAPL | Apple OOS  | 2024–2026    | -               | -                  | 3.465    ]
[ ========================================================================================= ]
```

### 2.2 Perancangan Logika Strategi Simetris Multi-Timeframe Bebas Bias
Sistem mengintegrasikan dua hierarki kerangka waktu sebagai berikut:
1. **Penyaring Tren Makro Harian (1D):**  
   Dihitung menggunakan dua garis *Exponential Moving Average* (EMA) harian, yaitu EMA cepat 12 hari ($\text{EMA}_{12}$) dan EMA lambat 26 hari ($\text{EMA}_{26}$) [1], [9]. Bobot eksponensial dihitung melalui $\alpha = 2 / (N + 1)$ [1], [10]. Guna mencegah *whipsaw*, diterapkan koridor histeresis dengan ambang batas jarak relatif $\delta$ [3], [17]:
   $$\text{Tren Makro}_t = \begin{cases} 
   \text{Bullish}, & \text{jika } \text{EMA}_{12, t-1} > \text{EMA}_{26, t-1} \times (1 + \delta) \\
   \text{Bearish}, & \text{jika } \text{EMA}_{12, t-1} < \text{EMA}_{26, t-1} \times (1 - \delta) \\
   \text{Netral}, & \text{lainnya}
   \end{cases}$$
   *Jaminan Kausalitas:* Penggunaan indeks $t-1$ melalui operasi `.shift(1)` menjamin bahwa keputusan entri intraday pada grafik 1H hari ini hanya membaca status penutupan harian kemarin, sehingga secara mutlak meniadakan *Class I Lookahead Bias* [5].

2. **Pemicu Entri Mikro Per Jam (1H):**  
   Pada grafik per jam, dihitung garis $\text{EMA}_{N_{\text{EMA}}}$ sebagai nilai wajar harga jangka pendek [9], [10]:
   * **Sinyal Beli (*Long Entry*):** Tren makro 1D berstatus *Bullish*, harga terendah bar sebelumnya menembus ke bawah garis EMA mikro ($\text{Low}_{t-1} < \text{EMA}_t$), dan harga penutupan bar berjalan kembali ditutup di atas garis EMA mikro ($\text{Close}_t > \text{EMA}_t$) [8], [9].
   * **Sinyal Jual (*Short Entry*):** Dirancang simetris penuh. Tren makro 1D berstatus *Bearish*, harga tertinggi bar sebelumnya menembus ke atas garis EMA mikro ($\text{High}_{t-1} > \text{EMA}_t$), dan harga penutupan bar berjalan kembali ditutup di bawah garis EMA mikro ($\text{Close}_t < \text{EMA}_t$) [8], [9].

```
[ ========================================================================================= ]
[ DIAGRAM 2: LOGIKA PERSILANGAN PULLBACK MULTI-TIMEFRAME                                    ]
[ Ilustrasi interaksi grafik: Tren Makro Harian 1D (Bullish/Bearish) memfilter arah tren    ]
[ besar, sedangkan osilasi harga 1H mendeteksi koreksi harga sesaat (pullback) terhadap     ]
[ garis EMA mikro sebagai titik masuk presisi berisiko rendah.                             ]
[ ========================================================================================= ]
```

### 2.3 Manajemen Risiko Dinamis ATR Trailing Stop
Volatilitas pasar intraday diukur menggunakan *Average True Range* (ATR) periode $N_{\text{ATR}}$ pada grafik 1 jam [12]:
$$\text{TR}_t = \max(H_t - L_t, \, |H_t - C_{t-1}|, \, |L_t - C_{t-1}|)$$
$$\text{ATR}_t = \text{EMA}(\text{TR}_t, N_{\text{ATR}})$$

Batas penghenti rugi dinamis (*Trailing Stop* / TS) ditentukan menggunakan pengali volatilitas $k$ [5], [11]. Garis pengaman ini mematuhi sifat rem searah (*ratcheting property*), di mana batas harga pengaman hanya dapat bergerak searah dengan keuntungan posisi dan tidak pernah melonggarkan batas risiko [5]:
$$\text{TS}_{\text{Long}, t} = \max(\text{TS}_{t-1}, \, C_t - k \times \text{ATR}_t)$$
$$\text{TS}_{\text{Short}, t} = \min(\text{TS}_{t-1}, \, C_t + k \times \text{ATR}_t)$$

Pergeseran garis pengaman aktif setelah keuntungan mengambang mencapai ambang batas minimum $p_{\min}$ [18]. Sistem juga menerapkan aturan jeda transaksi (*Cooldown Bars* / $C$) pasca penutupan posisi guna mencegah *overtrading* [5].

```
[ ========================================================================================= ]
[ DIAGRAM 3: MEKANISME KERJA RATCHETING PROPERTY ATR TRAILING STOP                          ]
[ Visualisasi pergerakan harga saham, titik masuk posisi, garis batas awal stop loss, dan   ]
[ tangga trailing stop yang bergerak naik secara searah mengunci laba berjalan saat reli.   ]
[ ========================================================================================= ]
```

### 2.4 Optimasi Parameter Grid Search Agregat
Ruang pencarian parameter dibentuk dari kombinasi Kartesius 6 parameter teknikal: $\delta \in [0{,}001; 0{,}010]$, $N_{\text{EMA}} \in [10; 50]$, $N_{\text{ATR}} \in [5; 30]$, $k \in [2{,}0; 6{,}0]$, $C \in [1; 15]$, dan $p_{\min} \in [0{,}5\%; 3{,}0\%]$ [13]. Sebanyak 15.000 kombinasi diuji secara serentak per mode eksekusi (*Long-Only*, *Short-Only*, dan *Combined*) [13]. Konfigurasi optimal dipilih berdasarkan fungsi objektif rata-rata majemuk lintas tiga indeks pasar *in-sample* untuk menjamin ketahanan model terhadap *overfitting* [13]:
$$\bar{R}(\theta) = \frac{R_{\text{SPY}}(\theta) + R_{\text{QQQ}}(\theta) + R_{\text{DJI}}(\theta)}{3}$$
$$\bar{\text{MDD}}(\theta) = \frac{\text{MDD}_{\text{SPY}}(\theta) + \text{MDD}_{\text{QQQ}}(\theta) + \text{MDD}_{\text{DJI}}(\theta)}{3}$$

```
[ ========================================================================================= ]
[ TABEL 2: RUANG PENCARIAN PARAMETER GRID SEARCH DAN HASIL OPTIMASI UNIVERSAL               ]
[ Kolom: Parameter | Simbol | Rentang Nilai | OPT_LONG_ONLY | OPT_SHORT_ONLY | OPT_COMBINED ]
[ Baris 1: Ambang Makro      | delta   | 0,001–0,010   | 0,002         | 0,007          | 0,002        ]
[ Baris 2: Periode EMA Mikro | N_EMA   | 10–50 bar     | 46 bar        | 30 bar         | 46 bar       ]
[ Baris 3: Periode Volatilitas| N_ATR   | 5–30 bar      | 23 bar        | 7 bar          | 23 bar       ]
[ Baris 4: Pengali ATR       | k       | 2,0–6,0x      | 5,2x          | 4,0x           | 5,2x         ]
[ Baris 5: Jeda Bar Keluar   | C       | 1–15 bar      | 6 bar         | 15 bar         | 3 bar        ]
[ Baris 6: Minimum Laba Kunci| p_min   | 0,5%–3,0%     | 2,3%          | 1,1%           | 2,3%         ]
[ Baris 7: Rata-rata Return  | Mean_R  | -             | +50,30%       | +2,04%         | +34,34%      ]
[ Baris 8: Rata-rata MaxDD   | Mean_MDD| -             | -16,61%       | -20,87%        | -27,60%      ]
[ ========================================================================================= ]
```

### 2.5 Metrik Kinerja Portofolio dan Analisis Mikro Transaksi
Evaluasi portofolio mencakup 10 metrik finansial: *Total Return* (TR), *Compound Annual Growth Rate* (CAGR), *Maximum Drawdown* (MDD) [19], *Calmar Ratio* ($\text{CAGR} / |\text{MDD}|$) [1], *Sharpe Ratio* (diresampel harian dan disetahunkan dengan faktor $\sqrt{252}$) [19], *Sortino Ratio* [15], *Win Rate* [4], *Profit Factor*, *Total Trades*, dan *Exposure Time* [5]. 

Analisis mikro transaksi mengevaluasi durasi penahanan posisi, rasio *Payoff*, serta fluktuasi harga mengambang *Maximum Adverse Excursion* (MAE) dan *Maximum Favorable Excursion* (MFE) yang diisolasi mulai satu bar setelah entri hingga bar keluar (`entry_bar + 1` s.d. `exit_bar`) guna mengeliminasi bias eksekusi *Class III* [5].

---

## 3. HASIL DAN PEMBAHASAN

### 3.1 Evaluasi Kinerja Portofolio Makro Lintas Instrumen
Hasil komparasi kinerja sistem perdagangan algoritmik terhadap strategi pasif *Buy and Hold* disajikan pada Tabel 3.

```
[ ========================================================================================= ]
[ TABEL 3: PERBANDINGAN METRIK KINERJA PORTOFOLIO LINTAS INSTRUMEN                          ]
[ Kolom: Metrik Finansial | Buy & Hold | Long-Only (Usulan) | Short-Only | Combined         ]
[ Sub-bagian SPY (S&P 500 In-Sample 2018–2024):                                             ]
[   * Total Return (%)   | 91,68%     | 42,44%             | -3,31%     | 37,73%           ]
[   * CAGR (%)           | 11,03%     | 5,70%              | -0,53%     | 5,15%            ]
[   * Max Drawdown (%)   | -34,67%    | -14,46%            | -27,56%    | -20,61%          ]
[   * Calmar Ratio       | 0,32       | 0,39               | -0,02      | 0,25             ]
[   * Sharpe Ratio       | 0,66       | 0,67               | -0,00      | 0,44             ]
[   * Sortino Ratio      | 0,91       | 0,95               | -0,00      | 0,64             ]
[   * Win Rate (%)       | -          | 53,03%             | 38,89%     | 48,04%           ]
[   * Profit Factor      | -          | 1,68               | 1,00       | 1,34             ]
[   * Total Trades       | 1          | 66                 | 36         | 102              ]
[   * Exposure Time (%)  | 100,00%    | 49,16%             | 17,38%     | 66,23%           ]
[ Sub-bagian QQQ (NASDAQ 100 In-Sample 2018–2024):                                          ]
[   * Total Return (%)   | 167,51%    | 90,78%             | -15,29%    | 61,63%           ]
[   * CAGR (%)           | 17,14%     | 10,72%             | -2,58%     | 7,87%            ]
[   * Max Drawdown (%)   | -37,25%    | -12,07%            | -30,21%    | -25,62%          ]
[   * Calmar Ratio       | 0,46       | 0,89               | -0,09      | 0,31             ]
[   * Sharpe Ratio       | 0,80       | 0,92               | -0,11      | 0,50             ]
[   * Sortino Ratio      | 1,14       | 1,33               | -0,15      | 0,70             ]
[   * Win Rate (%)       | -          | 61,33%             | 40,54%     | 54,46%           ]
[   * Profit Factor      | -          | 2,04               | 0,87       | 1,38             ]
[   * Total Trades       | 1          | 75                 | 37         | 112              ]
[   * Exposure Time (%)  | 100,00%    | 47,88%             | 18,04%     | 65,37%           ]
[ Sub-bagian DJI (Dow Jones In-Sample 2018–2024):                                           ]
[   * Total Return (%)   | 56,42%     | 17,69%             | -19,21%    | -4,95%           ]
[   * CAGR (%)           | 7,46%      | 2,59%              | -3,29%     | -0,79%           ]
[   * Max Drawdown (%)   | -37,63%    | -23,31%            | -35,41%    | -39,38%          ]
[   * Calmar Ratio       | 0,20       | 0,11               | -0,09      | -0,02            ]
[   * Sharpe Ratio       | 0,48       | 0,34               | -0,28      | 0,01             ]
[   * Sortino Ratio      | 0,67       | 0,46               | -0,40      | 0,01             ]
[   * Win Rate (%)       | -          | 49,15%             | 34,88%     | 43,14%           ]
[   * Profit Factor      | -          | 1,32               | 0,75       | 1,01             ]
[   * Total Trades       | 1          | 59                 | 43         | 102              ]
[   * Exposure Time (%)  | 100,00%    | 46,12%             | 19,06%     | 64,81%           ]
[ Sub-bagian AAPL (Apple Out-of-Sample 2024–2026):                                          ]
[   * Total Return (%)   | 46,22%     | 3,41%              | -19,86%    | -17,13%          ]
[   * CAGR (%)           | 21,12%     | 1,71%              | -10,62%    | -9,09%           ]
[   * Max Drawdown (%)   | -33,32%    | -18,91%            | -33,61%    | -30,74%          ]
[   * Calmar Ratio       | 0,63       | 0,09               | -0,32      | -0,30            ]
[   * Sharpe Ratio       | 0,80       | 0,19               | -0,59      | -0,32            ]
[   * Sortino Ratio      | 1,19       | 0,26               | -0,82      | -0,44            ]
[   * Win Rate (%)       | -          | 57,14%             | 28,57%     | 42,86%           ]
[   * Profit Factor      | -          | 1,20               | 0,30       | 0,74             ]
[   * Total Trades       | 1          | 14                 | 14         | 28               ]
[   * Exposure Time (%)  | 100,00%    | 39,86%             | 20,26%     | 59,96%           ]
[ ========================================================================================= ]
```

Berdasarkan data empiris pada Tabel 3, keunggulan paling signifikan dari mode `OPT_LONG_ONLY` terletak pada efektivitas mitigasi risiko penurunan modal ekstrem (*downside risk reduction*) [5], [11]. Pada indeks teknologi NASDAQ 100 (QQQ), sistem berhasil mereduksi *Maximum Drawdown* hingga 67,60%, yakni dari -37,25% pada *Buy and Hold* menjadi hanya -12,07%. Reduksi risiko yang konsisten juga dibukukan pada S&P 500 (mereduksi MDD sebesar 58,29% dari -34,67% menjadi -14,46%), Dow Jones (mereduksi MDD sebesar 38,05% dari -37,63% menjadi -23,31%), serta pada saham Apple Inc. (mereduksi MDD sebesar 43,25% dari -33,32% menjadi -18,91%).

```
[ ========================================================================================= ]
[ GAMBAR 1: PERBANDINGAN MAXIMUM DRAWDOWN LINTAS INSTRUMEN DAN MODE STRATEGI                ]
[ Grafik batang yang membandingkan nilai persentase Max Drawdown antara Buy & Hold,         ]
[ Long-Only, Short-Only, dan Combined pada SPY, QQQ, DJI, dan AAPL. Menunjukkan keunggulan  ]
[ proteksi modal yang sangat kontras pada mode Long-Only.                                   ]
[ ========================================================================================= ]
```

Meskipun strategi pasif *Buy and Hold* menghasilkan persentase *Total Return* akhir yang lebih besar pada instrumen dengan tren naik persisten (seperti QQQ +167,51% dan SPY +91,68%), strategi usulan unggul dalam metrik imbal hasil berbasis risiko (*risk-adjusted return*) [15]. Pada indeks QQQ, *Calmar Ratio* strategi usulan melonjak menjadi 0,89 (hampir dua kali lipat dari *Buy and Hold* sebesar 0,46), dan *Sharpe Ratio* meningkat menjadi 0,92 (dibandingkan 0,80 pada *Buy and Hold*). Keunggulan ini dicapai dengan waktu paparan modal (*exposure time*) yang terkendali di bawah 50% (39,86% hingga 49,16%), yang berarti modal investor berada dalam bentuk uang kas aman selama lebih dari separuh durasi pengujian [5].

```
[ ========================================================================================= ]
[ GAMBAR 2: PERBANDINGAN TOTAL RETURN LINTAS INSTRUMEN DAN MODE STRATEGI                    ]
[ Grafik batang perbandingan akumulasi imbal hasil modal (%) antara strategi aktif Long-Only,]
[ Short-Only, Combined, dan Buy & Hold lintas seluruh instrumen uji.                        ]
[ ========================================================================================= ]
```

### 3.2 Analisis Karakteristik Transaksi Individual Mikro
Evaluasi log transaksi 18 kolom mengungkap perilaku mikro internal yang mendorong kinerja portofolio tersebut, sebagaimana dirangkum pada Tabel 4.

```
[ ========================================================================================= ]
[ TABEL 4: STATISTIK KARAKTERISTIK TRANSAKSI INDIVIDUAL MIKRO (MODE LONG-ONLY)              ]
[ Kolom: Simbol | Rata-rata Durasi | Durasi Maksimal | Win Rate | Payoff | MAE (%) | MFE (%)| Trailing Stop Hit ]
[ Baris 1: SPY  | 16 hari 19 jam   | 46 hari 02 jam  | 53,03%   | 1,49   | -1,42%  | +3,85% | 66 (100,00%)      ]
[ Baris 2: QQQ  | 14 hari 15 jam   | 47 hari 01 jam  | 61,33%   | 1,29   | -1,44%  | +5,20% | 74 (98,67%)       ]
[ Baris 3: DJI  | 17 hari 19 jam   | 52 hari 23 jam  | 49,15%   | 1,37   | -1,24%  | +3,75% | 56 (94,92%)       ]
[ Baris 4: AAPL | 20 hari 07 jam   | 49 hari 00 jam  | 57,14%   | 0,90   | -2,10%  | +5,03% | 13 (92,86%)       ]
[ ========================================================================================= ]
```

Tabel 4 membuktikan bahwa sistem berfungsi sebagai strategi penemu tren jangka menengah (*medium-term trend following*) dengan rata-rata durasi penahanan 14–20 hari dan durasi terlama 46–52 hari [9]. Rasio *Payoff* pada tiga indeks acuan berada pada rentang sehat (1,29 hingga 1,49), yang berarti rata-rata keuntungan transaksi menang (+2,65% s.d. +2,90%) jauh lebih besar daripada rata-rata kerugian (-1,78% s.d. -1,95%) [4]. Rata-rata MAE tercatat sangat dangkal (-1,24% s.d. -1,44%), membuktikan presisi waktu entri dari filter *multi-timeframe* [5]. 

Selain itu, mekanisme *ATR Trailing Stop* terbukti memegang peran paling dominan dengan mengeksekusi 97,67% (336 dari 344 transaksi) dari total penutupan posisi, sedangkan alasan pembalikan tren makro (*Macro Trend Reversal*) hanya menyumbang 2,03% (7 transaksi) dan akhir data (*End of Data*) sebesar 0,29% (1 transaksi). Temuan ini membuktikan kepatuhan sistem terhadap kontrol risiko otomatis yang disiplin [5], [11].

### 3.3 Analisis Penyebab Kegagalan Short-Only dan Degradasi Imbal Hasil Saham AAPL
Hasil pengujian mengungkap fenomena asimetri pasar yang tajam: meskipun aturan logika dirancang simetris cermin antara posisi beli dan jual, mode `OPT_SHORT_ONLY` mengalami kegagalan sistematis di seluruh instrumen (-3,31% pada SPY, -15,29% pada QQQ, -19,21% pada DJI, dan -19,86% pada AAPL). Kegagalan ini disebabkan oleh sifat struktural pasar saham Amerika Serikat yang memiliki bias kenaikan jangka panjang (*long-term upward drift*) akibat pertumbuhan ekonomi dan ekspansi laba korporasi [1], [17]. Tren penurunan pasar berlangsung sangat singkat dan diiringi volatilitas tinggi, sehingga pengali *trailing stop* $k = 5{,}2$ yang longgar kerap terpicu *whipsaw* saat harga mengalami reli pembalikan tajam (*short squeeze*) [18].

Sementara itu, validasi *out-of-sample* pada saham tunggal Apple (AAPL) periode 2024–2026 tanpa kalibrasi ulang mengungkap keterbatasan transferabilitas parameter indeks terhadap aset tunggal [4], [13]. Imbal hasil AAPL tercatat terbatas sebesar +3,41% akibat penurunan *Payoff Ratio* menjadi 0,90 (rata-rata laba +4,45% vs rata-rata rugi -4,96%). Penurunan efisiensi ini dipicu oleh tingginya risiko lonjakan harga pembukaan sesi (*price gap*) akibat rilis berita korporasi, di mana celah harga pembukaan sering melompati batas *trailing stop* dan mengeksekusi penutupan posisi pada harga yang jauh lebih buruk daripada toleransi model [5].

---

## 4. SIMPULAN

Sistem perdagangan otomatis berbasis aturan berhasil dibangun menggunakan kombinasi dua kerangka waktu, yaitu timeframe harian untuk membaca arah tren besar pasar dan timeframe per jam untuk mencari waktu masuk posisi saat harga sedang terkoreksi turun sesaat. Sistem ini terbukti objektif dan bebas dari kebocoran data masa depan (*look-ahead bias*) karena indikator harian digeser mundur satu periode (`.shift(1)`), sehingga keputusan jual-beli pada timeframe per jam hanya membaca data harga hari kemarin yang sudah resmi selesai ditutup [5]. Dalam praktiknya, batas pengaman dinamis *ATR Trailing Stop* menjadi pengendali risiko paling utama yang menutup 97,67% transaksi secara otomatis untuk memotong kerugian sejak dini [5], [11]. Meskipun aturan beli dan jual dibuat setara, posisi jual (*Short-Only*) mengalami kerugian di seluruh aset karena bursa saham Amerika Serikat memiliki sifat alami yang cenderung terus naik dari tahun ke tahun (*upward drift*) [1], [17].

Proses pencarian parameter terbaik (*Grid Search*) dengan menguji 15.000 kombinasi secara serentak pada tiga indeks utama (S&P 500, NASDAQ 100, dan Dow Jones) berhasil menemukan aturan baku terbaik yang tidak terjebak kecocokan berlebih (*overfitting*) [13]. Namun, ketika aturan indeks ini diuji langsung pada saham tunggal Apple (AAPL) periode 2024–2026 tanpa penyetelan ulang, sistem memperlihatkan batas kemampuannya. Keuntungan pada saham Apple tercatat kecil, yaitu hanya +3,41%, karena saham tunggal sangat dipengaruhi oleh berita internal perusahaan yang sering memicu lonjakan harga mendadak saat jam bursa baru dibuka (*price gap*), sehingga menembus batas penahan rugi lebih dalam [4], [5].

Keunggulan utama strategi usulan pada mode pembelian (*Long-Only*) terletak pada kemampuannya melindungi modal investor dari risiko penurunan terburuk (*Maximum Drawdown*) secara konsisten jika dibandingkan strategi pasif *Buy and Hold* [5], [11]. Sistem berhasil memangkas kedalaman penurunan modal hingga 67,60% pada NASDAQ 100 (-12,07% berbanding -37,25%), 58,29% pada S&P 500 (-14,46% berbanding -34,67%), 38,05% pada Dow Jones (-23,31% berbanding -37,63%), dan 43,25% pada saham Apple (-18,91% berbanding -33,32%). Meskipun strategi pasif menghasilkan persentase laba akhir yang lebih besar saat pasar saham sedang dalam tren naik bertahun-tahun, sistem yang dirancang jauh lebih aman karena memegang uang kas lebih dari 50% waktu pengujian, sehingga modal investor tetap terlindungi ketika terjadi krisis atau pembalikan arah pasar [5].

Penelitian selanjutnya disarankan untuk meningkatkan kemampuan adaptasi strategi terhadap karakteristik instrumen yang berbeda dengan menerapkan skema ukuran posisi dinamis (*dynamic position sizing*) berbasis volatilitas nyata, seperti metode penargetan volatilitas (*volatility targeting*) atau pembobotan risiko berimbang (*risk-parity*) sebagaimana dikaji oleh Guo dan Ryan (2023) [21]. Langkah ini bertujuan agar porsi alokasi modal pada setiap transaksi dapat disesuaikan secara proporsional dengan lebar jarak batas pemotong kerugian awal (*initial stop-loss*) yang terbentuk, menggantikan skema penggunaan modal tetap yang diterapkan saat ini. Selain itu, pengembangan sistem dapat diarahkan pada integrasi modul klasifikasi kondisi pasar adaptif menggunakan algoritma seperti *Hidden Markov Models* (HMM) atau *Statistical Jump Models* (JM) merujuk pada metodologi pemilahan kondisi pasar oleh Shu et al. (2024) [17]. Integrasi ini bertujuan agar sistem mampu mengenali transisi kondisi pasar dari fase tren ke fase fluktuasi mendatar (*sideways*) serta membedakan karakteristik indeks komposit dari saham individual secara otomatis. Penelitian lanjutan juga disarankan menerapkan kalibrasi parameter berjalan (*walk-forward optimization*) secara berkala guna menyesuaikan nilai pengali volatilitas ATR terhadap risiko lonjakan harga pembukaan sesi (*price gap*), serta memperluas pengujian strategi simetris ini pada kelas aset dengan likuiditas tinggi lainnya seperti valuta asing (*forex*) (Kharisma et al., 2023) [10].

---

## 5. UCAPAN TERIMA KASIH

Penulis menyampaikan ucapan terima kasih yang tulus kepada Fakultas Teknologi Informasi dan Program Studi Informatika Universitas Kristen Duta Wacana (UKDW) atas fasilitas komputasi yang disediakan, serta penghargaan yang mendalam kepada Bapak Yuan Lukito, S.Kom., M.Cs. selaku Dosen Pembimbing I dan Bapak Nugroho Agus Haryono, S.Si., M.Si. selaku Dosen Pembimbing II atas bimbingan teknis, kesabaran, telaah kritis, dan arahan berharga yang senantiasa diberikan selama penyusunan penelitian tugas akhir ini.

---

## 6. DAFTAR PUSTAKA

[1] J. Grudniewicz and R. Ślepaczuk, “Application of machine learning in algorithmic investment strategies on global stock markets,” *Research in International Business and Finance*, vol. 66, p. 102052, 2023, doi: 10.1016/j.ribaf.2023.102052.  
[2] A. Deep, “An empirical evaluation of algorithmic trading strategies across US stock indices,” *Quantitative Finance and Economics*, vol. 8, no. 1, pp. 115–134, 2024, doi: 10.3934/QFE.2024011.  
[3] O. Salman, T. Melissourgos, and M. Kampouridis, “A genetic algorithm for the optimization of multi-threshold trading strategies in the directional changes paradigm,” *Artificial Intelligence Review*, vol. 59, no. 1, p. 11419, 2026, doi: 10.1007/s10462-025-11419-z.  
[4] S. Saravanan and K. Devi, “Analyzing the effectiveness of moving average and Bollinger bands in trading strategies,” *International Advanced Research Journal in Science, Engineering and Technology (IARJSET)*, vol. 12, no. 4, p. 12472, 2025.  
[5] X. Fonseca, “Point-in-Time backtesting of momentum-trend equity strategies: A formal bias taxonomy, ATR trailing stop analysis, and investor-experience metrics,” *Mathematics*, vol. 14, no. 12, p. 2182, 2026, doi: 10.3390/math14122182.  
[6] F. Kabbani and E. Duman, “Deep reinforcement learning approach for trading automation in the stock market,” *IEEE Access*, vol. 10, pp. 112340–112352, 2022, doi: 10.1109/ACCESS.2022.3216503.  
[7] K. Fu, Y. Yu, and B. Li, “Multi-feature supervised reinforcement learning for stock trading,” *IEEE Access*, vol. 11, pp. 77840–77855, 2023, doi: 10.1109/ACCESS.2023.3298642.  
[8] J. M. T. Wu, Y. C. Cheng, S. C. Luo, J. F. Yen, and M. E. Wu, “A study on signal filtering techniques in trend-following strategies with LSTM integration,” *Expert Systems with Applications*, vol. 295, p. 128785, 2026, doi: 10.1016/j.eswa.2025.128785.  
[9] I. N. Lyukevich, I. I. Gorbatenko, and D. G. Rodionov, “Generating a multi-timeframe trading strategy based on three exponential moving averages and a stochastic oscillator,” *International Journal of Technology*, vol. 11, no. 6, pp. 1233–1243, 2020, doi: 10.14716/ijtech.v11i6.4445.  
[10] F. R. Kharisma, Khoirudin, and D. A. Diartono, “Automated forex trading using exponential moving average method,” in *Proc. 1st Int. Conf. Technol., Eng., Comput. Appl. (ICTECA 2023)*, 2023, pp. 10490520, doi: 10.1109/ICTECA60133.2023.10490520.  
[11] B. Dai, B. R. Marshall, N. H. Nguyen, and N. Visaltanachoti, “Risk reduction using trailing stop-loss rules,” *International Review of Finance*, vol. 21, no. 4, pp. 1334–1352, 2021, doi: 10.1111/irfi.12328.  
[12] J. W. Wilder, *New Concepts in Technical Trading Systems*. Greensboro, NC: Trend Research, 1978.  
[13] N. Sukma and C. S. Namahoot, “Enhancing trading strategies: A multi-indicator analysis for profitable algorithmic trading,” *Computational Economics*, vol. 65, no. 6, pp. 3807–3840, 2025, doi: 10.1007/s10614-024-10669-3.  
[14] S. Chanda, S. Chib, S. S. Bose, S. R. Lakshmi, B. I. Zabiullah, and A. Samal, “Algorithmic trading: Financial markets using artificial intelligence,” in *Proc. Int. Conf. Commun., Comput. Sci. Eng. (IC3SE 2024)*, 2024, pp. 806–809, doi: 10.1109/IC3SE62002.2024.10593357.  
[15] Y. F. Chen, W. Y. Shih, H. C. Lai, H. C. Chang, and J. L. Huang, “Pairs trading strategy optimization using proximal policy optimization algorithms,” in *Proc. IEEE Int. Conf. Big Data Smart Comput. (BigComp 2023)*, 2023, pp. 40–47, doi: 10.1109/BigComp57234.2023.00015.  
[16] B. H. A. Khattak et al., “A systematic survey of AI models in financial market forecasting for profitability analysis,” *IEEE Access*, vol. 11, pp. 125359–125380, 2023, doi: 10.1109/ACCESS.2023.3330156.  
[17] Y. Shu, C. Yu, and J. M. Mulvey, “Downside risk reduction using regime-switching signals: A statistical jump model approach,” *Journal of Asset Management*, vol. 25, no. 5, pp. 493–507, 2024, doi: 10.1057/s41260-024-00361-9.  
[18] Y. H. Song, M. Park, and J. Kim, “Improving the machine learning stock trading system: An N-period volatility labeling and instance selection technique,” *Complexity*, vol. 2024, p. 5036389, 2024, doi: 10.1155/2024/5036389.  
[19] B. Kaur, M. Kumar, and R. Singh, “A hybrid deep reinforcement learning approach for algorithmic trading in commodity futures market,” *Applied Computational Intelligence and Soft Computing*, vol. 2026, p. 5993683, 2026, doi: 10.1155/acis/5993683.  
[20] M. C. Lee, J. W. Chang, S. C. Yeh, T. L. Chia, J. S. Liao, and X. M. Chen, “Applying attention-based BiLSTM and technical indicators in the design and performance analysis of stock trading strategies,” *Neural Computing and Applications*, vol. 34, no. 16, pp. 13267–13279, 2022, doi: 10.1007/s00521-022-07138-0.  
[21] X. Guo and S. M. Ryan, “Portfolio rebalancing based on time series momentum and downside risk,” *IMA Journal of Management Mathematics*, vol. 34, no. 2, pp. 355–381, 2023, doi: 10.1093/imaman/dpab037.
