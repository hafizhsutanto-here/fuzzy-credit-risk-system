# Draft laporan Orang 2: rule base dan inferensi

Dec 15, 2026

## 1. Peran Bagian Ini dalam Sistem

Sistem terdiri dari lima tahap: membaca data, fuzzification, inferensi, defuzzification, dan penyimpanan 10 peringkat terbaik ke `peringkat.xlsx`. Bagian ini membahas tahap ketiga, yaitu **rule base IF–THEN dan inferensi Mamdani**.

Tahap inferensi menerima derajat keanggotaan gaji dan cicilan dari tahap fuzzification, menerapkannya pada sembilan aturan, dan menghasilkan seberapa kuat tiap label risiko (Rendah, Sedang, Tinggi) terpenuhi. Hasil ini menjadi masukan tahap defuzzification yang menghitung skor risiko akhir 0 sampai 100.

## 2. Rule Base

Karena gaji dan cicilan masing-masing punya tiga label, semua kombinasi menghasilkan 3 × 3 = 9 aturan. Seluruh kombinasi dituliskan agar setiap pengaju selalu memicu minimal satu aturan.

| Aturan | IF Gaji | AND Cicilan | THEN Risiko |
| --- | --- | --- | --- |
| R1 | Rendah | Rendah | Sedang |
| R2 | Rendah | Sedang | Tinggi |
| R3 | Rendah | Tinggi | Tinggi |
| R4 | Sedang | Rendah | Rendah |
| R5 | Sedang | Sedang | Sedang |
| R6 | Sedang | Tinggi | Tinggi |
| R7 | Tinggi | Rendah | Rendah |
| R8 | Tinggi | Sedang | Rendah |
| R9 | Tinggi | Tinggi | Sedang |

Ringkasan dalam bentuk matriks (baris = gaji, kolom = cicilan):

| Gaji \ Cicilan | Rendah | Sedang | Tinggi |
| --- | --- | --- | --- |
| Rendah | Sedang | Tinggi | Tinggi |
| Sedang | Rendah | Sedang | Tinggi |
| Tinggi | Rendah | Rendah | Sedang |

### 2.1 Alasan penentuan aturan

- **Cicilan tinggi dengan gaji rendah atau sedang (R3, R6) berisiko tinggi.** Sebagian besar penghasilan sudah terpakai untuk cicilan, sehingga sisa uang untuk kebutuhan lain sedikit.
- **Gaji rendah dengan cicilan sedang (R2) juga berisiko tinggi.** Cicilan 30 sampai 40% dari gaji yang kecil meninggalkan sisa yang sangat tipis.
- **Gaji rendah dengan cicilan rendah (R1) berisiko sedang.** Beban cicilan ringan, tetapi penghasilan kecil membuat pengaju mudah goyah bila ada pengeluaran mendadak.
- **Gaji sedang atau tinggi dengan cicilan rendah (R4, R7) berisiko rendah.** Beban ringan dan penghasilan memadai.
- **Gaji tinggi dengan cicilan sedang (R8) berisiko rendah.** Cicilan sedang dari gaji besar nilainya tetap kecil dibanding penghasilan.
- **Gaji tinggi dengan cicilan tinggi (R9) berisiko sedang, bukan tinggi.** Gaji besar memberi ruang bernapas walaupun persentase cicilannya tinggi.
- **Gaji sedang dengan cicilan sedang (R5) berisiko sedang** sebagai titik tengah.

Aturan ini adalah pilihan desain kelompok berdasarkan logika penilaian kredit, bukan hasil perhitungan dari data, karena data tidak memuat nilai risiko.

## 3. Proses Inferensi Mamdani

Inferensi Mamdani dikerjakan dalam tiga langkah untuk setiap pengaju.

**Langkah 1: kekuatan aturan (operator AND = min).** Untuk aturan "IF gaji adalah G AND cicilan adalah C", kekuatannya dihitung

α = min( μ_gaji(G), μ_cicilan(C) )

Operator min dipakai untuk AND karena sebuah aturan hanya sekuat bagian terlemah dari syaratnya. Aturan dengan α = 0 dianggap tidak aktif.

**Langkah 2: implikasi (min).** Kurva label risiko pada konsekuen dipotong setinggi α. Pada program, bentuk kurva belum dibutuhkan di tahap ini: cukup menyimpan nilai α untuk label konsekuen, dan pemotongan kurvanya dilakukan di tahap defuzzification.

**Langkah 3: agregasi (max).** Beberapa aturan dapat memiliki label risiko yang sama. Kekuatan label itu diambil dari α terbesar di antara aturan-aturan tersebut:

kekuatan(label risiko) = max( α semua aturan yang konsekuennya label itu )

Hasil akhir inferensi adalah kekuatan tiga label risiko beserta daftar aturan yang aktif (α > 0), sehingga keputusan tiap pengaju dapat ditelusuri aturan mana yang berperan.

## 4. Contoh Perhitungan Manual

**Pengaju P03: gaji 11,3 juta, cicilan 41%**

Hasil fuzzification (dari bagian Orang 1):

| Variabel | Rendah | Sedang | Tinggi |
| --- | --- | --- | --- |
| Gaji | 0 | 0,9028 | 0,0972 |
| Cicilan | 0 | 0,9091 | 0,0909 |

Langkah 1: kekuatan aturan yang aktif (α > 0). Aturan lain bernilai 0 karena salah satu syaratnya berderajat 0.

| Aturan | Syarat | Perhitungan α | α | Konsekuen |
| --- | --- | --- | --- | --- |
| R5 | Gaji Sedang, Cicilan Sedang | min(0,9028; 0,9091) | 0,9028 | Sedang |
| R6 | Gaji Sedang, Cicilan Tinggi | min(0,9028; 0,0909) | 0,0909 | Tinggi |
| R8 | Gaji Tinggi, Cicilan Sedang | min(0,0972; 0,9091) | 0,0972 | Rendah |
| R9 | Gaji Tinggi, Cicilan Tinggi | min(0,0972; 0,0909) | 0,0909 | Sedang |

Langkah 3: agregasi per label risiko.

| Label risiko | Aturan yang menuju label ini | Kekuatan (max) |
| --- | --- | --- |
| Rendah | R8 (0,0972) | 0,0972 |
| Sedang | R5 (0,9028) dan R9 (0,0909) | max(0,9028; 0,0909) = **0,9028** |
| Tinggi | R6 (0,0909) | 0,0909 |

P03 paling kuat tergolong risiko Sedang (0,9028), dengan sedikit kecenderungan ke Rendah dan Tinggi. Pada label Sedang ada dua aturan (R5 dan R9) dan yang dipakai hanya yang terbesar, inilah fungsi agregasi max.

**Pengaju P01: gaji 7,1 juta, cicilan 58%**

Fuzzification: gaji Rendah 0,4138 dan Sedang 0,5862; cicilan Tinggi 1.

| Aturan | Perhitungan α | α | Konsekuen |
| --- | --- | --- | --- |
| R3 | min(0,4138; 1) | 0,4138 | Tinggi |
| R6 | min(0,5862; 1) | 0,5862 | Tinggi |

Kedua aturan menuju label Tinggi, sehingga kekuatan Risiko Tinggi = max(0,4138; 0,5862) = **0,5862**, sedangkan Rendah dan Sedang bernilai 0.

Hasil hitung manual kedua pengaju sama dengan keluaran program.

## 5. Implementasi di Kode

Tahap ini ditulis di `orang2_inferensi.py` tanpa library apa pun.

| Fungsi / konstanta | Tugas |
| --- | --- |
| `LABEL` | Tiga label yang dipakai pada keluaran: Rendah, Sedang, Tinggi |
| `RULE_BASE` | List sembilan aturan, tiap aturan berupa dict dengan kunci `id`, `gaji`, `cicilan`, `risiko` |
| `inferensi(mu_input)` | Menerima keluaran `fuzzification()`, menghitung α tiap aturan dengan `min`, mengagregasi dengan `max`, dan mengembalikan `(kekuatan_output, rule_aktif)` |

Format masukan (dari `fuzzification()`):

```python
{"gaji":    {"Rendah": 0.0, "Sedang": 0.9028, "Tinggi": 0.0972},
 "cicilan": {"Rendah": 0.0, "Sedang": 0.9091, "Tinggi": 0.0909}}
```

Format keluaran untuk P03:

```python
({"Rendah": 0.0972, "Sedang": 0.9028, "Tinggi": 0.0909},
 [{"id": "R5", "gaji": "Sedang", "cicilan": "Sedang", "risiko": "Sedang", "alpha": 0.9028},
  {"id": "R6", ...}, {"id": "R8", ...}, {"id": "R9", ...}])
```

Elemen pertama dikirim ke tahap defuzzification, dan elemen kedua (`rule_aktif`) dipakai untuk menjelaskan keputusan tiap pengaju.

### 5.1 Pemeriksaan pada 50 data

Inferensi dijalankan pada seluruh 50 pengaju memakai `fuzzification()` dari modul Orang 1. Hasilnya:

- Setiap pengaju memicu minimal satu aturan (tidak ada yang tanpa aturan aktif).
- 24 pengaju memicu 1 aturan, 20 pengaju memicu 2 aturan, dan 6 pengaju memicu 4 aturan.

Pengaju yang hanya memicu satu aturan dengan kekuatan penuh akan menghasilkan keluaran inferensi yang sama persis. Hal ini menjadi penyebab skor akhir kembar yang dibahas pada bagian analisis tahap defuzzification.

## 6. Bahan Lampiran AI-4 (Bagian Orang 2)

Bagian Orang 2 dikerjakan dengan bantuan Claude (Anthropic). Tabel berikut adalah bahan Lampiran AI-4. Kolom evaluasi berisi catatan awal dan **wajib dicek serta dilengkapi dengan penilaian Fahmi sendiri**.

| No | Prompt (ringkas) | Output AI | Evaluasi kritis |
| --- | --- | --- | --- |
| 1 | Membaca folder, data, dan file `.md`, lalu menjelaskan rencana pengerjaan | Statistik data, usulan kurva input, output, dan rule base 3×3 | Usulan batas kurva akhirnya tidak dipakai karena Orang 1 menetapkan batasnya sendiri dengan dasar persentil dan lebar sama. Rule base usulan diterima. \[Diisi Fahmi: apakah alasan tiap aturan di bagian 2.1 sudah kamu setujui?\] |
| 2 | Apakah bagian Orang 2 harus menunggu Orang 1 | Tidak perlu, cukup sepakati format dictionary dan uji dengan derajat buatan | Terbukti benar: draf inferensi diuji dengan dictionary buatan lalu dengan fungsi Orang 1 dan hasilnya sama. |
| 3 | Menyusun `orang2_inferensi.py` | Kode `RULE_BASE` dan `inferensi()` | Diverifikasi dengan hitung manual P01 dan P03 dan dijalankan pada 50 data. Operator `min` dan `max` sesuai materi. \[Diisi Fahmi: bagian yang kamu ubah atau pahami ulang\] |
| 4 | Memeriksa kode Orang 1 | Menemukan bug path `FILE_DATA` yang menunjuk ke folder yang salah, lalu memperbaikinya | Bug dikonfirmasi dengan menjalankan program (error file tidak ditemukan) dan perbaikan dikonfirmasi dengan menjalankan ulang. |
| 5 | Menulis draft laporan bagian ini | Dokumen ini | \[Diisi Fahmi: bagian yang diubah atau dikoreksi sebelum masuk laporan\] |

Catatan kritis yang bisa dikembangkan: pada percobaan awal, AI sempat memakai kurva output sementara yang menghasilkan banyak skor kembar. Keterbatasan ini muncul karena banyak pengaju hanya memicu satu aturan penuh, bukan karena kesalahan kode, dan inilah alasan perlunya aturan pemutus skor sama (tie-breaker).

Prompt lengkap dan output lengkap dapat disalin dari riwayat percakapan jika dosen meminta lampiran verbatim.
