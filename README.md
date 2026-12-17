<div align="center">

# 🏦 Fuzzy Credit Risk System

### Sistem Pendukung Keputusan Penilaian Risiko Kredit Bank dengan Logika Fuzzy Mamdani & Defuzzification Centroid

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Method](https://img.shields.io/badge/Fuzzy%20Method-Mamdani%20%2B%20Centroid-0F766E)
![Implementation](https://img.shields.io/badge/Fuzzy%20Engine-100%25%20Pure%20Python-B45309)
![Dataset](https://img.shields.io/badge/Dataset-50%20Pengaju%20Pinjaman-1D4ED8)
![Output](https://img.shields.io/badge/Output-Top%2010%20Peringkat%20Terbaik-16A34A)

Sistem penalaran berbasis **Logika Fuzzy Mamdani** yang dibangun **100% mandiri (Pure Python)** tanpa pustaka fuzzy eksternal (`scikit-fuzzy` / `simpful`) untuk mengevaluasi 50 pengajuan pinjaman dan memilih 10 kandidat dengan risiko kredit terkecil secara konsisten dan dapat dijelaskan.

</div>

---

## 📑 Daftar Isi

- [📖 Ringkasan & Masalah](#-ringkasan--masalah)
- [⚙️ Arsitektur 5 Tahap](#️-arsitektur-5-tahap)
- [📊 Desain Fungsi Keanggotaan & Rule Base](#-desain-fungsi-keanggotaan--rule-base)
- [🏆 Hasil Seleksi Top-10 & Analisis Tie-Breaker](#-hasil-seleksi-top-10--analisis-tie-breaker)
- [📁 Struktur Repositori](#-struktur-repositori)
- [🚀 Cara Menjalankan](#-cara-menjalankan)
- [👥 Tim Pengembang](#-tim-pengembang)

---

## 📖 Ringkasan & Masalah

Sebuah bank menerima **50 pengajuan pinjaman** (`P01`–`P50`) pada `src/risiko_kredit.xlsx`, tetapi dana hanya cukup untuk **10 pengaju terbaik**. Penilaian kredit dilakukan berdasarkan dua atribut:

| Atribut Input | Rentang Data | Kuartil (Q1 / Median / Q3) | Metode Batas Kurva |
| :--- | :---: | :---: | :--- |
| **Gaji** (juta rupiah/bulan) | `3,5 – 27,7` | `6,55` / `8,65` / `16,275` | *Equal-Frequency* (persentil 0–100) |
| **Persentase Cicilan** (%) | `5 – 63` | `17` / `39` / `51` | *Equal-Width* (selaras DSR bank 30–40%) |

> Mengapa Fuzzy? Batas tegas (*if-else* kaku) memicu lonjakan kategori di area perbatasan (misal gaji `9,9 jt` vs `10,0 jt`). Logika fuzzy memungkinkan satu nilai masuk ke beberapa kategori dengan derajat keanggotaan $\mu \in [0, 1]$ sehingga menghasilkan skor risiko kontinu yang halus.

---

## ⚙️ Arsitektur 5 Tahap

```text
risiko_kredit.xlsx
   │
   ▼  [1] baca_data()                    ──▶ Orang 1 (orang1_data_fuzzification.py)
   ▼  [2] fuzzification()                ──▶ Kurva trapesium 6 titik potong (Σμ = 1)
   ▼  [3] inferensi()                    ──▶ Orang 2 (orang2_inferensi.py): 9 aturan Mamdani (min/max)
   ▼  [4] defuzzification()              ──▶ Orang 3 (orang3_defuzzification_output.py): Centroid 200 titik
   ▼  [5] urutkan_kandidat() + simpan    ──▶ peringkat.xlsx (Top-10 + 2 lapis tie-breaker)
```

---

## 📊 Desain Fungsi Keanggotaan & Rule Base

### 1. Kurva Input & Output
- **Pola 6 Titik Potong (Input):** Memastikan kurva bertetangga selalu tumpang-tindih tanpa celah dan memenuhi *partition of unity* ($\sum \mu = 1$).
- **Kurva Output Risiko (`0–100`):** `Rendah (0, 0, 20, 40)`, `Sedang (25, 45, 55, 75)`, dan `Tinggi (60, 80, 100, 100)` menggunakan metode **Centroid** diskrit (`Δz = 0,5`).

<p align="center">
  <img src="src/orang_1/kurva_gaji.png" width="48%" alt="Kurva Gaji" />
  <img src="src/orang_1/kurva_cicilan.png" width="48%" alt="Kurva Cicilan" />
</p>
<p align="center">
  <img src="src/orang_3/kurva_output.png" width="48%" alt="Kurva Output" />
  <img src="src/orang_3/peta_keputusan_2d.png" width="48%" alt="Peta Keputusan 2D" />
</p>

### 2. Matriks Rule Base (`R1`–`R9`)

| Gaji \ Cicilan | Rendah | Sedang | Tinggi |
| :--- | :---: | :---: | :---: |
| **Rendah** | `R1` → Sedang | `R2` → Tinggi | `R3` → Tinggi |
| **Sedang** | `R4` → Rendah | `R5` → Sedang | `R6` → Tinggi |
| **Tinggi** | `R7` → Rendah | `R8` → Rendah | `R9` → Sedang |

---

## 🏆 Hasil Seleksi Top-10 & Analisis Tie-Breaker

Dari seluruh 50 data (rentang skor `15,4256` – `84,5744`), **9 kandidat teratas** sama-sama memicu label `Risiko = Rendah` penuh ($\alpha = 1{,}00$) sehingga memperoleh skor identik **`15,4256`**. Untuk mengurutkannya, sistem menerapkan **2 lapis *tie-breaker***:
1. **Prioritas 1:** Persentase cicilan lebih kecil (`5%` → `35%`).
2. **Prioritas 2:** Gaji lebih besar (terbukti pada **#3 `P48` vs #4 `P33`** yang sama-sama bercicilan `8%`, di mana `P48` bergaji `27,1 jt` unggul atas `P33` yang bergaji `8,3 jt`).

| Peringkat | ID | Gaji (jt/bulan) | Cicilan (%) | Skor Risiko | Aturan Utama |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `P40` | 25,5 | 5% | `15,4256` | `R7 → Rendah (1,00)` |
| 2 | `P30` | 8,7 | 7% | `15,4256` | `R4 → Rendah (1,00)` |
| **3** | **`P48`** | **27,1** | **8%** | **`15,4256`** | **`R7 → Rendah (1,00)`** *(menang tie-breaker lapis 2)* |
| **4** | **`P33`** | **8,3** | **8%** | **`15,4256`** | **`R4 → Rendah (1,00)`** |
| 5 | `P39` | 27,7 | 10% | `15,4256` | `R7 → Rendah (1,00)` |
| 6 | `P23` | 27,2 | 11% | `15,4256` | `R7 → Rendah (1,00)` |
| 7 | `P44` | 8,4 | 12% | `15,4256` | `R4 → Rendah (1,00)` |
| 8 | `P02` | 9,9 | 15% | `15,4256` | `R4 → Rendah (1,00)` |
| 9 | `P09` | 23,3 | 35% | `15,4256` | `R8 → Rendah (1,00)` |
| 10 | `P49` | 17,2 | 14% | `15,7415` | `R7 → Rendah (0,92)` |

---

## 📁 Struktur Repositori

```text
fuzzy-credit-risk-system/
├── README.md
├── requirements.txt
├── .gitignore
└── src/
    ├── main.py                                  # Program utama CLI (menghasilkan peringkat.xlsx)
    ├── Fuzzy_Risiko_Kredit_Kelompok4.ipynb      # Versi Jupyter Notebook terintegrasi (dengan output)
    ├── Readme.txt                               # Panduan eksekusi program
    ├── risiko_kredit.xlsx                       # Dataset 50 pengaju pinjaman
    ├── peringkat.xlsx                           # Output Top-10 kandidat terbaik
    ├── orang_1/
    │   ├── orang1_data_fuzzification.py
    │   ├── kurva_gaji.png
    │   └── kurva_cicilan.png
    ├── orang_2/
    │   └── orang2_inferensi.py
    └── orang_3/
        ├── orang3_defuzzification_output.py
        ├── kurva_output.png
        └── peta_keputusan_2d.png
```

---

## 🚀 Cara Menjalankan

```bash
# 1. Install dependensi I/O & visualisasi (engine fuzzy 100% pure Python)
pip install -r requirements.txt

# 2. Jalankan program utama CLI
cd src
python main.py
```

Atau buka `src/Fuzzy_Risiko_Kredit_Kelompok4.ipynb` di Jupyter Notebook / VS Code dan klik **Run All**.

---

## 👥 Tim Pengembang

**Kelompok 4 — Kelas DS-05-02 (S1 Sains Data, Telkom University Surabaya)**  
Dosen Pengampu: *Amalia Nur Alifah, S.Si., M.Si.*

| Peran | Nama | NIM | GitHub |
| :--- | :--- | :---: | :--- |
| **Orang 1** — Data & Fuzzification | Haryo Seno Raihan Maulana Luqman | `108102500025` | [@xenoo-droid](https://github.com/xenoo-droid) |
| **Orang 2** — Rule Base & Inferensi | Fahmi Dzulqarnaini | `108102500026` | [@Archants](https://github.com/Archants) |
| **Orang 3** — Defuzzification & Output | Muhammad Hafizh Basita Sutanto | `108102500022` | [@hafizhsutanto-here](https://github.com/hafizhsutanto-here) |
