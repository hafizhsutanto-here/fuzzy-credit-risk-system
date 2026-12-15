# Draft laporan Orang 3: defuzzification, ranking, dan analisis hasil

Dec 15, 2026 @hafizh

## 1. Peran Bagian Ini dalam Sistem

Sistem terdiri dari lima tahap: membaca data, fuzzification, inferensi, defuzzification, dan penyimpanan 10 peringkat terbaik ke `peringkat.xlsx`. Bagian ini membahas tahap keempat dan kelima, yaitu **defuzzification metode Centroid**, pengurutan beserta aturan pemutus skor sama (*tie-breaker*), serta analisis hasil akhir pada 50 pengaju.

Tahap defuzzification menerima kekuatan tiga label risiko (`Rendah`, `Sedang`, `Tinggi`) dari tahap inferensi Mamdani (modul Orang 2), lalu mengubahnya menjadi satu skor risiko kontinu pada rentang **0 sampai 100** (semakin kecil skor, semakin aman/layak dipilih).

---

## 2. Fungsi Keanggotaan Output

Variabel output **Skor Risiko Kredit** memiliki semesta pembicaraan `0` sampai `100` dengan tiga nilai linguistik (`Rendah`, `Sedang`, `Tinggi`) berbentuk kurva trapesium:

| Label Risiko | `(a, b, c, d)` | Bentuk | Makna |
| --- | --- | --- | --- |
| Rendah | `(0, 0, 20, 40)` | Trapesium bahu kiri | Pengaju sangat aman dan diprioritaskan |
| Sedang | `(25, 45, 55, 75)` | Trapesium | Pengaju berada di area pertimbangan menengah |
| Tinggi | `(60, 80, 100, 100)` | Trapesium bahu kanan | Pengaju berisiko tinggi dan ditolak |

Bentuk kurva bahu dipilih pada `Rendah` dan `Tinggi` agar skor ekstrem tetap terwakili secara penuh, sementara tumpang tindih (`25–40` dan `60–75`) menjaga transisi skor tetap halus saat lebih dari satu label risiko aktif secara bersamaan.

Grafik fungsi keanggotaan output tersimpan pada `src/orang_3/kurva_output.png`.

---

## 3. Metode Defuzzification (Centroid) dan Alasannya

Sistem menggunakan metode **Centroid** (*Center of Gravity*) secara diskrit (*pure Python* dengan 200 titik potong, jarak langkah $\Delta z = 0{,}5$ dari `0` hingga `100`):

1. **Pemotongan (*Clipping*):** Setiap kurva output (`Rendah`, `Sedang`, `Tinggi`) dipotong tingginya sesuai kekuatan $\alpha$ dari tahap inferensi: $\mu_{\text{clip}}(z) = \min(\alpha, \mu_{\text{kurva}}(z))$.
2. **Gabungan (*Union*):** Ketiga kurva terpotong digabung dengan mengambil nilai maksimum di tiap titik $z$: $\mu_{\text{agg}}(z) = \max(\mu_{\text{Rendah}}(z), \mu_{\text{Sedang}}(z), \mu_{\text{Tinggi}}(z))$.
3. **Titik Pusat Massa:**

$$z^* = \frac{\sum_{i=0}^{200} z_i \cdot \mu_{\text{agg}}(z_i)}{\sum_{i=0}^{200} \mu_{\text{agg}}(z_i)}$$

### Alasan Pemilihan Metode Centroid
- **Halus dan sensitif terhadap perubahan input:** Seluruh area aktif ikut berkontribusi sehingga pergeseran kecil pada kekuatan aturan langsung menggeser skor akhir secara bertahap (tidak melompat ekstrem seperti metode *Mean of Maximum*).
- **Konsisten untuk pemeringkatan:** Menghasilkan skor kontinu yang membedakan pengaju di area perbatasan (*overlapping*).
- **Standar industri pada Mamdani:** Mudah dijelaskan secara geometris sebagai titik keseimbangan bidang arsiran output.

---

## 4. Contoh Perhitungan Hasil Program

Mengacu pada contoh pengaju dari bagian Orang 2:

1. **Pengaju P03** (`Gaji = 11,3 jt`, `Cicilan = 41%`):
   - Keluaran inferensi: `Rendah = 0,0972`, `Sedang = 0,9028`, `Tinggi = 0,0909`.
   - Karena label `Sedang` paling dominan dengan sedikit tarikan seimbang dari `Rendah` dan `Tinggi`, titik keseimbangan berada tepat di tengah: **`49,8149`**.
2. **Pengaju P01** (`Gaji = 7,1 jt`, `Cicilan = 58%`):
   - Keluaran inferensi: `Rendah = 0`, `Sedang = 0`, `Tinggi = 0,5862`.
   - Hanya label `Tinggi` yang aktif sehingga pusat massa berada di area risiko tinggi: **`82,8906`**.
3. **Pengaju dengan `Rendah = 1,0` penuh** (misalnya `P40`: `Gaji = 25,5 jt`, `Cicilan = 5%`):
   - Keluaran inferensi: `Rendah = 1,0`, `Sedang = 0`, `Tinggi = 0`.
   - Kurva gabungan berbentuk trapesium penuh `(0, 0, 20, 40)`, dengan pusat massa diskrit tepat di **`15,4256`**.

---

## 5. Output Program (`peringkat.xlsx`) dan Analisis Hasil

Dari 50 pengaju (`P01`–`P50`), rentang skor risiko yang dihasilkan sistem berada pada **`15,4256` hingga `84,5744`**. Berikut **10 pengaju terbaik** (skor risiko terkecil) yang tersimpan di `src/peringkat.xlsx`:

| Peringkat | ID | Gaji (juta rupiah/bulan) | Persentase cicilan terhadap gaji (%) | Skor (hasil defuzzification) | Aturan Utama |
| :---: | :---: | :---: | :---: | :---: | --- |
| 1 | P40 | 25,5 | 5 | 15,4256 | R7 → Rendah (1,00) |
| 2 | P30 | 8,7 | 7 | 15,4256 | R4 → Rendah (1,00) |
| 3 | P48 | 27,1 | 8 | 15,4256 | R7 → Rendah (1,00) |
| 4 | P33 | 8,3 | 8 | 15,4256 | R4 → Rendah (1,00) |
| 5 | P39 | 27,7 | 10 | 15,4256 | R7 → Rendah (1,00) |
| 6 | P23 | 27,2 | 11 | 15,4256 | R7 → Rendah (1,00) |
| 7 | P44 | 8,4 | 12 | 15,4256 | R4 → Rendah (1,00) |
| 8 | P02 | 9,9 | 15 | 15,4256 | R4 → Rendah (1,00) |
| 9 | P09 | 23,3 | 35 | 15,4256 | R8 → Rendah (1,00) |
| 10 | P49 | 17,2 | 14 | 15,7415 | R7 → Rendah (0,92) |

### 5.1 Analisis Peta Keputusan 2D
Visualisasi sebaran seluruh 50 kandidat beserta posisi Top-10 tersimpan pada `src/orang_3/peta_keputusan_2d.png`. Terlihat bahwa kandidat di zona aman (pojok kanan bawah: gaji sedang–tinggi dengan persentase cicilan rendah) mendominasi peringkat atas, sedangkan pengaju dengan cicilan > 40% tersaring ke skor tinggi meskipun gajinya cukup besar.

### 5.2 Analisis Kasus Skor Sama (*Tie-Breaker*)
Sebanyak **9 pengaju teratas** (`P40, P30, P48, P33, P39, P23, P44, P02, P09`) memperoleh skor defuzzification yang persis sama, yaitu **`15,4256`**.

- **Penyebab matematis:** Kesembilan pengaju tersebut sama-sama memicu satu label konsekuen `Risiko = Rendah` dengan kekuatan penuh $\alpha = 1{,}00$ (melalui `R4`, `R7`, atau `R8`) dan derajat `0` pada label lainnya. Akibatnya, kurva gabungan output yang terbentuk identik (trapesium `(0, 0, 20, 40)`), sehingga titik Centroid-nya juga identik (`15,4256`).
- **Cara kerja aturan *tie-breaker* Kasus 1:**
  1. **Prioritas 1 — Persentase cicilan lebih kecil:** Mengurutkan `P40` (`5%`), `P30` (`7%`), `P48` & `P33` (`8%`), `P39` (`10%`), `P23` (`11%`), `P44` (`12%`), `P02` (`15%`), hingga `P09` (`35%`).
  2. **Prioritas 2 — Gaji lebih besar:** Terlihat langsung pada **Peringkat 3 (`P48`) vs Peringkat 4 (`P33`)** yang memiliki skor sama (`15,4256`) **dan** persentase cicilan sama (`8%`). Karena gaji `P48` (`27,1 jt`) lebih besar daripada `P33` (`8,3 jt`), sistem menempatkan `P48` di atas `P33`.

---

## 6. Implementasi di Kode

Tahap ini ditulis di `src/orang_3/orang3_defuzzification_output.py` (logika Centroid & ranking 100% *pure Python*, memanfaatkan `keanggotaan_trapesium` dari `orang_1` dan `pandas` hanya untuk menulis Excel):

| Fungsi / Konstanta | Tugas |
| --- | --- |
| `BATAS_RISIKO` | Batas trapesium output `Rendah`, `Sedang`, `Tinggi` pada skala `0–100` |
| `kurva_agregasi_output(z, kekuatan_output)` | Memotong (`min`) dan menggabung (`max`) kurva output pada titik `z` |
| `defuzzification(kekuatan_output, jumlah_titik=200)` | Menghitung skor Centroid diskrit `0..100` |
| `urutkan_kandidat(daftar_hasil, top_n=10)` | Mengurutkan berdasarkan `(skor, cicilan, -gaji)` dan mengambil 10 teratas |
| `simpan_output(top_kandidat, filepath)` | Menyimpan 10 kandidat terbaik ke `peringkat.xlsx` sesuai format PDF |
| `plot_kurva_output()` & `plot_peta_2d()` | Menghasilkan gambar grafik untuk laporan |

Integrasi end-to-end dijalankan melalui `src/main.py` dan aplikasi demo interaktif tersedia pada `src/app.py`.

---

## 7. Bahan Lampiran AI-4 (Bagian Orang 3)

Bagian Orang 3 dibantu menggunakan AI (Gemini) untuk menyusun modul, integrasi, dan visualisasi. **Hafizh wajib meninjau dan melengkapi kolom evaluasi kritis dengan penilaian pribadi sebelum pengumpulan:**

| No | Prompt (ringkas) | Output AI | Evaluasi kritis |
| --- | --- | --- | --- |
| 1 | Merancang modul Orang 3 (`defuzzification`, *tie-breaker*, `simpan_output`) agar kompatibel dengan Orang 1 & Orang 2 | Kode `orang3_defuzzification_output.py` menggunakan metode Centroid diskrit 200 titik | Diperiksa kesesuaian *return value* `inferensi()` Orang 2 yang berupa tuple `(kekuatan_output, rule_aktif)` sehingga tidak terjadi error tipe data. [Diisi Hafizh: verifikasi rumus Centroid dan pemilihan jumlah titik = 200] |
| 2 | Mengintegrasikan modul 3 peran ke `main.py` dan membuat simulator demo `app.py` | Kode `main.py`, `Readme.txt`, dan `app.py` (Streamlit *What-If Simulator*) | Diuji langsung pada 50 data `risiko_kredit.xlsx`, menghasilkan `peringkat.xlsx` ukuran `(10, 5)` tanpa library fuzzy eksternal. [Diisi Hafizh: hasil uji coba slider/inspeksi di Streamlit] |
| 3 | Menyusun grafik output dan analisis kasus skor kembar (*tie-breaker*) | `kurva_output.png`, `peta_keputusan_2d.png`, dan draft analisis ini | Dikonfirmasi secara matematis bahwa 9 kandidat mendapat skor `15,4256` dan kedua lapis *tie-breaker* bekerja (termasuk kasus `P48` vs `P33` di cicilan `8%`). [Diisi Hafizh: catatan koreksi atau penyesuaian redaksi] |
