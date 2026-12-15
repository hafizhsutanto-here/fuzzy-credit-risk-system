=============================================================================
TUGAS BESAR SUBCLO-2 (REASONING): FUZZY SYSTEMS
Kasus 1 - Risiko Kredit Bank
=============================================================================

1. STRUKTUR FOLDER & PEMBAGIAN PERAN
   - orang_1/orang1_data_fuzzification.py   : [Orang 1 - Seno] Baca data & Fuzzification
   - orang_2/orang2_inferensi.py            : [Orang 2 - Fahmi] Rule Base IF-THEN & Inferensi Mamdani
   - orang_3/orang3_defuzzification_output.py : [Orang 3 - Hafizh] Defuzzification Centroid, Tie-Breaker & Output
   - main.py                                : Program utama CLI menghasilkan peringkat.xlsx
   - app.py                                 : Bonus demo interaktif (What-If Simulator) berbasis Streamlit

2. PRASYARAT LIBRARY
   - pandas
   - openpyxl
   - matplotlib (untuk menghasilkan grafik kurva & peta keputusan)
   - streamlit  (hanya diperlukan jika menjalankan bonus demo app.py)
   *Catatan: Seluruh proses fuzzification, inferensi, dan defuzzification ditulis
    100% secara mandiri (pure Python) tanpa library fuzzy eksternal.*

3. CARA MENJALANKAN PROGRAM UTAMA (CLI)
   Buka terminal pada folder `src`, lalu jalankan:
       python main.py
   Program akan membaca `risiko_kredit.xlsx`, menampilkan 10 pengaju terbaik
   di terminal, menyimpan hasilnya ke `peringkat.xlsx`, serta memperbarui grafik
   di folder `orang_3/`.

4. CARA MENJALANKAN BONUS DEMO PRESENTASI (STREAMLIT)
   Buka terminal pada folder `src`, lalu jalankan:
       streamlit run app.py
=============================================================================
