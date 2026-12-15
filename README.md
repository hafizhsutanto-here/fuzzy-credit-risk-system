# Sistem Fuzzy Logic — Penilaian Risiko Kredit Bank

Tugas Besar SubCLO-2 (Reasoning): **Fuzzy Systems** (Semester Ganjil 2026/2027) — S1 Data Science.

Sistem ini mengimplementasikan **Logika Fuzzy Mamdani (100% Pure Python)** tanpa library fuzzy eksternal (`scikit-fuzzy` / `simpful`) untuk mengevaluasi 50 pengajuan pinjaman pada `src/risiko_kredit.xlsx` dan memilih **10 pengaju terbaik** dengan skor risiko terkecil.

---

## Struktur Proyek & Pembagian Peran

| Peran | Anggota | Lokasi File | Tanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Orang 1** | **Seno** | `src/orang_1/orang1_data_fuzzification.py` | Baca data `risiko_kredit.xlsx`, desain kurva input, & `fuzzification()` |
| **Orang 2** | **Fahmi** | `src/orang_2/orang2_inferensi.py` | Penyusunan `RULE_BASE` (9 aturan IF–THEN) & `inferensi()` Mamdani |
| **Orang 3** | **Hafizh** | `src/orang_3/orang3_defuzzification_output.py` | `defuzzification()` (**Centroid**), *tie-breaker*, grafik output/2D, & `simpan_output()` |
| **Integrasi CLI** | **Tim** | `src/main.py` & `src/Readme.txt` | Menjalankan 5 tahap sistem fuzzy dan menghasilkan `src/peringkat.xlsx` |
| **Bonus Demo** | **Tim** | `src/app.py` | Simulator interaktif Streamlit (*What-If Slider* & Peta Keputusan 2D) |

---

## Cara Menjalankan

Masuk ke folder `src/`:
```bash
cd src
```

### 1. Program Utama (CLI) — Menghasilkan `peringkat.xlsx`
```bash
python main.py
```

### 2. Bonus Demo Interaktif (Streamlit)
```bash
streamlit run app.py
```

---

## Aturan Peringkat (Kasus 1)
1. Diurutkan berdasarkan **Skor Risiko (Centroid) terkecil**.
2. Jika skor sama (*tie-breaker*), diutamakan:
   - **Persentase cicilan lebih kecil**, lalu
   - **Gaji lebih besar**.
