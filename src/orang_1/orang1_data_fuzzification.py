"""
Tugas Besar Kecerdasan Buatan - Fuzzy Systems
Kasus 1: Risiko Kredit Bank
Modul Orang 1: Baca Data dan Fuzzification
"""

import os

import pandas as pd


# ---------------------------------------------------------------------------
# 1. KONFIGURASI FILE DAN NAMA KOLOM
# ---------------------------------------------------------------------------

FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.normpath(
    os.path.join(FOLDER_PROGRAM, "..", "risiko_kredit.xlsx"))

KOLOM_ID = "ID"
KOLOM_GAJI = "Gaji (juta rupiah/bulan)"
KOLOM_CICILAN = "Persentase cicilan terhadap gaji (%)"

LABEL = ("Rendah", "Sedang", "Tinggi")


# ---------------------------------------------------------------------------
# 2. BATAS FUNGSI KEANGGOTAAN INPUT
# ---------------------------------------------------------------------------

BATAS_GAJI = {
    "Rendah": (3.5, 3.5, 5.4, 8.3),
    "Sedang": (5.4, 8.3, 10.6, 17.8),
    "Tinggi": (10.6, 17.8, 27.7, 27.7),
}

BATAS_CICILAN = {
    "Rendah": (5, 5, 17, 28),
    "Sedang": (17, 28, 40, 51),
    "Tinggi": (40, 51, 63, 63),
}


# ---------------------------------------------------------------------------
# 3. MEMBACA DATA
# ---------------------------------------------------------------------------

def baca_data(path=FILE_DATA):
    """Membaca data pengaju dari file Excel."""
    df = pd.read_excel(path)

    kolom_wajib = [KOLOM_ID, KOLOM_GAJI, KOLOM_CICILAN]
    kolom_hilang = [k for k in kolom_wajib if k not in df.columns]
    if kolom_hilang:
        raise ValueError(f"Kolom tidak ditemukan di {path}: {kolom_hilang}")

    if df[kolom_wajib].isnull().any().any():
        raise ValueError("Data berisi nilai kosong, periksa file Excel.")

    data = []
    for _, baris in df.iterrows():
        data.append({
            "ID": str(baris[KOLOM_ID]),
            "gaji": float(baris[KOLOM_GAJI]),
            "cicilan": float(baris[KOLOM_CICILAN]),
        })
    return data


# ---------------------------------------------------------------------------
# 4. STATISTIK DATA INPUT
# ---------------------------------------------------------------------------

def hitung_statistik(data):
    """Menghitung statistik deskriptif data input."""
    df = pd.DataFrame(data)
    statistik = {}
    for atribut in ("gaji", "cicilan"):
        kolom = df[atribut]
        statistik[atribut] = {
            "min": round(float(kolom.min()), 3),
            "Q1": round(float(kolom.quantile(0.25)), 3),
            "median": round(float(kolom.median()), 3),
            "Q3": round(float(kolom.quantile(0.75)), 3),
            "max": round(float(kolom.max()), 3),
            "rata-rata": round(float(kolom.mean()), 3),
        }
    return statistik


# ---------------------------------------------------------------------------
# 5. FUNGSI KEANGGOTAAN TRAPESIUM
# ---------------------------------------------------------------------------

def keanggotaan_trapesium(x, a, b, c, d):
    """Fungsi keanggotaan trapesium (a, b, c, d)."""
    if a == b and x <= c:
        return 1.0
    if c == d and x >= b:
        return 1.0

    if x <= a or x >= d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


# ---------------------------------------------------------------------------
# 6. FUZZIFICATION
# ---------------------------------------------------------------------------

def fuzzifikasi_variabel(x, batas):
    """Fuzzification satu variabel input."""
    return {label: round(keanggotaan_trapesium(x, *batas[label]), 4)
            for label in LABEL}


def fuzzification(gaji, cicilan):
    """Fuzzification gaji dan cicilan."""
    return {
        "gaji": fuzzifikasi_variabel(gaji, BATAS_GAJI),
        "cicilan": fuzzifikasi_variabel(cicilan, BATAS_CICILAN),
    }


# ---------------------------------------------------------------------------
# 7. GRAFIK KURVA INPUT
# ---------------------------------------------------------------------------

def plot_kurva_input(folder_simpan=FOLDER_PROGRAM):
    """Menyimpan grafik kurva input gaji dan cicilan."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    warna = {"Rendah": "#2a9d8f", "Sedang": "#e9c46a", "Tinggi": "#e76f51"}
    pengaturan = [
        ("gaji", BATAS_GAJI, "Gaji (juta rupiah/bulan)", "kurva_gaji.png"),
        ("cicilan", BATAS_CICILAN, "Persentase cicilan terhadap gaji (%)",
         "kurva_cicilan.png"),
    ]

    lokasi_file = []
    for nama, batas, judul_x, nama_file in pengaturan:
        x_min = min(t[0] for t in batas.values())
        x_max = max(t[3] for t in batas.values())
        titik_x = [x_min + (x_max - x_min) * i / 500 for i in range(501)]

        fig, ax = plt.subplots(figsize=(8, 3.5))
        for label in LABEL:
            mu = [keanggotaan_trapesium(x, *batas[label]) for x in titik_x]
            ax.plot(titik_x, mu, color=warna[label], linewidth=2,
                    label=f"{label} {batas[label]}")

        titik_potong = sorted({t for nilai in batas.values() for t in nilai})
        for t in titik_potong:
            ax.axvline(t, color="grey", linewidth=0.6, linestyle=":")
        ax.set_xticks(titik_potong)

        ax.set_xlabel(judul_x)
        ax.set_ylabel("Derajat keanggotaan (μ)")
        ax.set_ylim(-0.05, 1.1)
        ax.set_title(f"Fungsi keanggotaan input: {nama}")
        ax.legend(loc="center right", fontsize=8)
        fig.tight_layout()

        path = os.path.join(folder_simpan, nama_file)
        fig.savefig(path, dpi=150)
        plt.close(fig)
        lokasi_file.append(path)
    return lokasi_file


# ---------------------------------------------------------------------------
# 8. UJI MANDIRI MODUL
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    data = baca_data()
    print(f"Jumlah data terbaca: {len(data)}\n")

    print("Statistik data input:")
    for atribut, nilai in hitung_statistik(data).items():
        print(f"  {atribut:8s} {nilai}")

    print("\nContoh hasil fuzzification:")
    for d in data[:3]:
        print(f"  {d['ID']} gaji={d['gaji']} cicilan={d['cicilan']}")
        print(f"     {fuzzification(d['gaji'], d['cicilan'])}")

    for d in data:
        hasil = fuzzification(d["gaji"], d["cicilan"])
        for variabel, mu in hasil.items():
            assert all(0 <= m <= 1 for m in mu.values()), d["ID"]
            assert max(mu.values()) > 0, f"{d['ID']} tidak masuk label {variabel}"
    print("\nPengecekan mu: semua data lolos.")

    for path in plot_kurva_input():
        print(f"Grafik disimpan: {path}")
