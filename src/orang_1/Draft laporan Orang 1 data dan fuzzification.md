# Draft laporan Orang 1: data dan fuzzification

Dec 15, 2026 @rafa

## 1. Deskripsi Masalah

Sebuah bank menerima 50 pengajuan pinjaman, tetapi dananya hanya cukup untuk 10 pengaju. Bank perlu memilih 10 pengaju dengan risiko kredit terkecil secara konsisten dan dapat dijelaskan.

Setiap pengaju dinilai dari dua atribut: gaji bulanan (juta rupiah) dan persentase cicilan terhadap gaji (%). Data tidak memuat nilai risiko. Sistem fuzzy yang kami rancang menghasilkan skor risiko 0 sampai 100 untuk setiap pengaju, lalu memilih 10 skor terkecil.

Penilaian risiko kredit cocok dimodelkan dengan logika fuzzy karena bank menilainya dengan bahasa yang tidak hitam-putih, seperti "gajinya cukup besar" atau "cicilannya agak berat". Dengan batas tegas, gaji 9,9 juta dan 10 juta bisa jatuh ke kategori berbeda walaupun selisihnya hanya 100 ribu rupiah. Logika fuzzy mengizinkan satu nilai menjadi anggota beberapa kategori sekaligus dengan derajat keanggotaan antara 0 dan 1.

Sistem terdiri dari lima tahap: membaca data, fuzzification, inferensi Mamdani, defuzzification metode Centroid, dan penyimpanan 10 peringkat terbaik ke `peringkat.xlsx`. Bagian ini membahas dua tahap pertama.

## 2. Data Input dan Statistik

File `risiko_kredit.xlsx` berisi 50 pengaju (P01 sampai P50) dengan kolom ID, gaji, dan persentase cicilan. Data lengkap, tanpa nilai kosong.

| Statistik | Gaji (juta rupiah/bulan) | Cicilan (% terhadap gaji) |
| --- | --- | --- |
| Minimum | 3,5 | 5 |
| Q1 (persentil 25) | 6,55 | 17 |
| Median | 8,65 | 39 |
| Q3 (persentil 75) | 16,275 | 51 |
| Maksimum | 27,7 | 63 |
| Rata-rata | 11,746 | 35,42 |
| Simpangan baku | 7,349 | 18,314 |

Sebaran gaji timpang ke bawah. Separuh pengaju bergaji di bawah 8,65 juta, sedangkan rata-ratanya 11,75 juta karena tertarik oleh sedikit pengaju bergaji 21 sampai 27,7 juta. Sebaran cicilan lebih merata di rentang 5 sampai 63%, dan 24 dari 50 pengaju memiliki cicilan di atas 40%.

## 3. Variabel Linguistik

Sistem memakai dua variabel input, masing-masing dengan tiga nilai linguistik. Tiga label per variabel menghasilkan 3 × 3 = 9 aturan pada rule base, cukup untuk membedakan pengaju tanpa membuat aturan sulit dijelaskan.

| Variabel input | Semesta pembicaraan | Nilai linguistik |
| --- | --- | --- |
| Gaji (juta rupiah/bulan) | 3,5 sampai 27,7 | Rendah, Sedang, Tinggi |
| Cicilan (% terhadap gaji) | 5 sampai 63 | Rendah, Sedang, Tinggi |

Semesta pembicaraan mengikuti nilai minimum dan maksimum data. Nilai di luar rentang ini tetap tertangani karena kurva Rendah dan Tinggi berbentuk bahu (lihat bagian 4).

## 4. Fungsi Keanggotaan Input

Setiap nilai linguistik memakai fungsi keanggotaan trapesium dengan empat titik (a, b, c, d). Derajat keanggotaan μ naik dari 0 ke 1 pada a sampai b, bernilai 1 pada b sampai c, dan turun ke 0 pada c sampai d.

```latex
\mu(x) = \begin{cases} 0 & x \le a \text{ atau } x \ge d \\ \dfrac{x - a}{b - a} & a < x < b \\ 1 & b \le x \le c \\ \dfrac{d - x}{d - c} & c < x < d \end{cases}
```

Rumus sisi naik dan sisi turun berasal dari persamaan garis lurus yang melewati titik (a, 0) dan (b, 1), serta (c, 1) dan (d, 0). Label Rendah memakai bahu kiri (a = b) dan label Tinggi memakai bahu kanan (c = d), sehingga nilai di bawah minimum atau di atas maksimum data tetap mendapat μ = 1.

### 4.1 Pola enam titik potong

Ketiga kurva setiap variabel disusun dari enam titik potong p0 sampai p5:

| Label | (a, b, c, d) | Bentuk |
| --- | --- | --- |
| Rendah | (p0, p0, p1, p2) | Trapesium bahu kiri |
| Sedang | (p1, p2, p3, p4) | Trapesium |
| Tinggi | (p3, p4, p5, p5) | Trapesium bahu kanan |

Pola ini menjamin tiga hal. Kurva yang bertetangga selalu tumpang-tindih, seluruh semesta pembicaraan tertutup tanpa celah, dan jumlah μ ketiga label pada setiap nilai x selalu 1. Desainer cukup menentukan enam angka per variabel.

### 4.2 Batas kurva gaji (equal-frequency)

Titik p0 sampai p5 diambil dari persentil 0, 20, 40, 60, 80, dan 100 data gaji, yaitu 3,5; 5,4; 8,26; 10,64; 17,8; dan 27,7, lalu dibulatkan satu desimal.

| Label | a | b | c | d |
| --- | --- | --- | --- | --- |
| Rendah | 3,5 | 3,5 | 5,4 | 8,3 |
| Sedang | 5,4 | 8,3 | 10,6 | 17,8 |
| Tinggi | 10,6 | 17,8 | 27,7 | 27,7 |

Alasan: sebaran gaji timpang ke bawah. Jika rentang 3,5 sampai 27,7 dibagi sama lebar, 30 dari 50 pengaju masuk dominan Rendah dan hanya 9 masuk Tinggi. Dengan persentil, setiap segmen berisi sekitar 10 pengaju, sehingga pembagiannya seimbang: 14 pengaju dominan Rendah, 21 Sedang, dan 15 Tinggi.

&#91;image: Grafik fungsi keanggotaan input gaji\]

Gambar 1. Fungsi keanggotaan input gaji.

### 4.3 Batas kurva cicilan (equal-width)

Titik p0 sampai p5 diambil dengan membagi rentang 5 sampai 63% menjadi lima bagian sama lebar, yaitu 5; 16,6; 28,2; 39,8; 51,4; dan 63, lalu dibulatkan ke bilangan bulat.

| Label | a | b | c | d |
| --- | --- | --- | --- | --- |
| Rendah | 5 | 5 | 17 | 28 |
| Sedang | 17 | 28 | 40 | 51 |
| Tinggi | 40 | 51 | 63 | 63 |

Alasan: sebaran cicilan cukup merata, sehingga pembagian sama lebar sudah menghasilkan kelompok seimbang (17 pengaju dominan Rendah, 14 Sedang, 19 Tinggi). Batas ini juga sejalan dengan dua acuan lain:

- Puncak label Sedang (28 sampai 40%) hampir sama dengan batas wajar rasio cicilan perbankan, yaitu 30 sampai 40% dari penghasilan ([Bisnis.com](https://finansial.bisnis.com/read/20250626/55/1888474/perhatian-slik-tak-jadi-satu-satunya-faktor-penilaian-kpr-bank); [OCBC](https://www.ocbc.id/zh/article/2022/01/12/dsr-adalah)).
- Titik 17 dan 51 sama dengan Q1 dan Q3 data cicilan.

&#91;image: Grafik fungsi keanggotaan input cicilan\]

Gambar 2. Fungsi keanggotaan input cicilan.

## 5. Contoh Perhitungan Fuzzification

Langkah pertama selalu menentukan posisi x pada setiap kurva (di luar kaki, sisi naik, puncak, atau sisi turun), lalu memakai rumus yang sesuai.

**Pengaju P01: gaji 7,1 juta, cicilan 58%**

| Kurva | (a, b, c, d) | Posisi x | Perhitungan | μ |
| --- | --- | --- | --- | --- |
| Gaji Rendah | (3,5; 3,5; 5,4; 8,3) | Sisi turun | (8,3 − 7,1) / (8,3 − 5,4) = 1,2 / 2,9 | 0,4138 |
| Gaji Sedang | (5,4; 8,3; 10,6; 17,8) | Sisi naik | (7,1 − 5,4) / (8,3 − 5,4) = 1,7 / 2,9 | 0,5862 |
| Gaji Tinggi | (10,6; 17,8; 27,7; 27,7) | Di bawah a | – | 0 |
| Cicilan Rendah | (5; 5; 17; 28) | Di atas d | – | 0 |
| Cicilan Sedang | (17; 28; 40; 51) | Di atas d | – | 0 |
| Cicilan Tinggi | (40; 51; 63; 63) | Bahu kanan, x ≥ b | – | 1 |

Hasilnya, gaji P01 sebagian Rendah dan sebagian Sedang, sedangkan cicilannya Tinggi penuh. Jumlah μ gaji 0,4138 + 0,5862 = 1, sesuai pola enam titik potong.

**Pengaju P03: gaji 11,3 juta, cicilan 41%**

| Kurva | Posisi x | Perhitungan | μ |
| --- | --- | --- | --- |
| Gaji Sedang | Sisi turun | (17,8 − 11,3) / (17,8 − 10,6) = 6,5 / 7,2 | 0,9028 |
| Gaji Tinggi | Sisi naik | (11,3 − 10,6) / (17,8 − 10,6) = 0,7 / 7,2 | 0,0972 |
| Cicilan Sedang | Sisi turun | (51 − 41) / (51 − 40) = 10 / 11 | 0,9091 |
| Cicilan Tinggi | Sisi naik | (41 − 40) / (51 − 40) = 1 / 11 | 0,0909 |

Label lain pada P03 bernilai 0. Hasil hitung manual kedua pengaju sama dengan keluaran program.

## 6. Implementasi di Kode

Tahap baca data dan fuzzification ditulis di `orang1_data_fuzzification.py` tanpa library fuzzy. Library pandas hanya dipakai untuk membaca Excel dan menghitung statistik.

| Fungsi / konstanta | Tugas |
| --- | --- |
| `baca_data()` | Membaca `risiko_kredit.xlsx`, memeriksa kolom dan nilai kosong, lalu mengembalikan list dict `{"ID", "gaji", "cicilan"}` |
| `hitung_statistik()` | Menghitung min, Q1, median, Q3, max, dan rata-rata untuk tabel bagian 2 |
| `BATAS_GAJI`, `BATAS_CICILAN` | Menyimpan titik (a, b, c, d) setiap label, sesuai tabel bagian 4 |
| `keanggotaan_trapesium()` | Menghitung μ dengan rumus trapesium, termasuk kasus bahu kiri dan bahu kanan |
| `fuzzification()` | Mengembalikan μ ketiga label untuk gaji dan cicilan, dalam format yang dipakai tahap inferensi |
| `plot_kurva_input()` | Menyimpan grafik `kurva_gaji.png` dan `kurva_cicilan.png` |

Keluaran `fuzzification()` untuk P01:

```python
{"gaji":    {"Rendah": 0.4138, "Sedang": 0.5862, "Tinggi": 0.0},
 "cicilan": {"Rendah": 0.0,    "Sedang": 0.0,    "Tinggi": 1.0}}
```

Program juga memeriksa seluruh 50 pengaju. Semua μ berada di rentang 0 sampai 1, setiap pengaju masuk minimal satu label pada kedua variabel, dan jumlah μ per variabel selalu 1.

## 7. Bahan Lampiran AI-4 (Bagian Orang 1)

Bagian Orang 1 dikerjakan dengan bantuan Claude (Anthropic). Tabel berikut adalah bahan untuk Lampiran AI-4; kolom evaluasi perlu dilengkapi dengan penilaian Seno sendiri.

| No | Prompt (ringkas) | Output AI | Evaluasi kritis |
| --- | --- | --- | --- |
| 1 | Menjelaskan konsep fuzzification dan asal rumus trapesium | Penjelasan rumus dari persamaan garis lewat dua titik, contoh hitung P01 | Contoh awal memakai batas ilustrasi, bukan batas final. Hasil dicek ulang setelah batas ditetapkan. |
| 2 | Menjelaskan cara menentukan batas kurva | Tiga cara: kuartil, pengetahuan domain, bagi rata | Diterima sebagai dasar diskusi. |
| 3 | Usulan batas konkret | Gaji berbasis kuartil dengan batas 0 sampai 30; cicilan berbasis domain dengan batas 0 sampai 100 | Ditolak. Batas bawah dan atas tidak mengikuti rentang data dan kurva Rendah/Tinggi terlalu sempit. Seno meminta opsi lain. |
| 4 | Opsi batas lain yang efisien dan tidak mencekik batas bawah dan atas | Pola enam titik potong; uji equal-width dan equal-frequency pada 50 data | Dipilih: gaji equal-frequency, cicilan equal-width, berdasarkan sebaran label yang seimbang. |
| 5 | Mencari acuan rasio cicilan | Batas wajar bank 30 sampai 40%; aturan OJK 30% | Aturan OJK 30% berlaku untuk pinjaman daring, bukan bank, sehingga hanya acuan 30 sampai 40% yang dipakai. |
| 6 | Menulis `orang1_data_fuzzification.py` | Kode baca data, statistik, trapesium, fuzzification, grafik | Diverifikasi dengan hitung manual P01 dan P03; hasil sama dengan program. Komentar kode dipangkas sesuai kebutuhan kelompok. |
| 7 | Menyusun draft laporan bagian Orang 1 | Draft bagian 1 sampai 6 dokumen ini | \[Diisi Seno: bagian yang diubah atau dikoreksi sebelum masuk laporan\] |

Prompt lengkap dan output lengkap dapat disalin dari riwayat percakapan jika dosen meminta lampiran verbatim.
