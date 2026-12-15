"""
Tugas Besar Kecerdasan Buatan - Fuzzy Systems
Kasus 1: Risiko Kredit Bank
Modul Orang 3 (Hafizh): Defuzzification (Centroid), Ranking & Output Excel
"""

import os
import sys

import pandas as pd

FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.normpath(os.path.join(FOLDER_PROGRAM, ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from orang_1.orang1_data_fuzzification import keanggotaan_trapesium  # noqa: E402


# ---------------------------------------------------------------------------
# 1. FUNGSI KEANGGOTAAN OUTPUT (SKOR RISIKO 0 - 100)
# ---------------------------------------------------------------------------

LABEL = ("Rendah", "Sedang", "Tinggi")

# Semakin kecil skor, semakin aman (risiko kredit terkecil).
BATAS_RISIKO = {
    "Rendah": (0.0, 0.0, 20.0, 40.0),
    "Sedang": (25.0, 45.0, 55.0, 75.0),
    "Tinggi": (60.0, 80.0, 100.0, 100.0),
}


# ---------------------------------------------------------------------------
# 2. AGREGASI OUTPUT & DEFUZZIFICATION (CENTROID PURE PYTHON)
# ---------------------------------------------------------------------------

def kurva_agregasi_output(z: float, kekuatan_output: dict[str, float]) -> float:
    """
    Menghitung nilai keanggotaan gabungan pada titik z (0..100):
    - Memotong (clipping) setiap kurva risiko setinggi kekuatan alpha (min).
    - Menggabungkan ketiga kurva terpotong (max).
    """
    mu_maks = 0.0
    for label in LABEL:
        alpha = kekuatan_output.get(label, 0.0)
        if alpha > 0.0:
            mu_kurva = keanggotaan_trapesium(z, *BATAS_RISIKO[label])
            mu_terpotong = min(alpha, mu_kurva)
            if mu_terpotong > mu_maks:
                mu_maks = mu_terpotong
    return mu_maks


def defuzzification(kekuatan_output: dict[str, float], jumlah_titik: int = 200) -> float:
    """
    Menghitung skor risiko akhir menggunakan metode Centroid (Center of Gravity)
    secara diskrit (pure Python):
        z* = sum(z_i * mu(z_i)) / sum(mu(z_i))
    """
    pembilang = 0.0
    penyebut = 0.0

    langkah = 100.0 / jumlah_titik
    for i in range(jumlah_titik + 1):
        z = i * langkah
        mu_z = kurva_agregasi_output(z, kekuatan_output)
        pembilang += z * mu_z
        penyebut += mu_z

    if penyebut == 0.0:
        return 50.0  # Fallback netral jika tidak ada aturan yang aktif
    return round(pembilang / penyebut, 4)


# ---------------------------------------------------------------------------
# 3. PENGURUTAN KANDIDAT (+ TIE-BREAKER) & PENYIMPANAN EXCEL
# ---------------------------------------------------------------------------

def urutkan_kandidat(daftar_hasil: list[dict], top_n: int = 10) -> list[dict]:
    """
    Mengurutkan kandidat dari skor risiko terkecil.
    Aturan tie-breaker Kasus 1 (jika skor sama):
    1. Persentase cicilan lebih kecil
    2. Gaji lebih besar (-gaji saat sort ascending)
    """
    terurut = sorted(
        daftar_hasil,
        key=lambda item: (item["skor"], item["cicilan"], -item["gaji"]),
    )
    return terurut[:top_n]


def simpan_output(top_kandidat: list[dict], filepath: str) -> None:
    """Menyimpan 10 kandidat terbaik ke file peringkat.xlsx sesuai format PDF."""
    baris_excel = []
    for peringkat, item in enumerate(top_kandidat, start=1):
        baris_excel.append(
            {
                "Peringkat": peringkat,
                "ID": item["ID"],
                "Gaji (juta rupiah/bulan)": item["gaji"],
                "Persentase cicilan terhadap gaji (%)": item["cicilan"],
                "Skor (hasil defuzzification)": item["skor"],
            }
        )

    df_out = pd.DataFrame(baris_excel)
    df_out.to_excel(filepath, index=False)


# ---------------------------------------------------------------------------
# 4. GRAFIK KURVA OUTPUT & PETA KEPUTUSAN 2D (UNTUK LAPORAN)
# ---------------------------------------------------------------------------

def plot_kurva_output(folder_simpan: str = FOLDER_PROGRAM) -> str:
    """Menyimpan grafik fungsi keanggotaan output Risiko Kredit (0-100)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    warna = {"Rendah": "#2a9d8f", "Sedang": "#e9c46a", "Tinggi": "#e76f51"}
    titik_z = [100.0 * i / 500 for i in range(501)]

    fig, ax = plt.subplots(figsize=(8, 3.5))
    for label in LABEL:
        mu = [keanggotaan_trapesium(z, *BATAS_RISIKO[label]) for z in titik_z]
        ax.plot(titik_z, mu, color=warna[label], linewidth=2,
                label=f"{label} {BATAS_RISIKO[label]}")
        ax.fill_between(titik_z, 0, mu, color=warna[label], alpha=0.10)

    titik_potong = sorted({t for nilai in BATAS_RISIKO.values() for t in nilai})
    for t in titik_potong:
        ax.axvline(t, color="grey", linewidth=0.6, linestyle=":")
    ax.set_xticks(titik_potong)

    ax.set_xlabel("Skor Risiko Kredit (0 - 100)")
    ax.set_ylabel("Derajat keanggotaan (μ)")
    ax.set_ylim(-0.05, 1.1)
    ax.set_title("Fungsi Keanggotaan Output: Skor Risiko Kredit (Centroid)")
    ax.legend(loc="center right", fontsize=8)
    fig.tight_layout()

    path = os.path.join(folder_simpan, "kurva_output.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_peta_2d(
    semua_hasil: list[dict],
    top_10_ids: set[str],
    fuzzification_fn,
    inferensi_fn,
    folder_simpan: str = FOLDER_PROGRAM,
) -> str:
    """Menyimpan peta keputusan 2D (Decision Surface) beserta sebaran 50 pengaju."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    gaji_grid = np.linspace(3.5, 27.7, 50)
    cicilan_grid = np.linspace(5.0, 63.0, 50)
    Z = np.zeros((len(cicilan_grid), len(gaji_grid)))

    for i, c in enumerate(cicilan_grid):
        for j, g in enumerate(gaji_grid):
            f_in = fuzzification_fn(float(g), float(c))
            kekuatan_out, _ = inferensi_fn(f_in)
            Z[i, j] = defuzzification(kekuatan_out, jumlah_titik=100)

    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    contour = ax.contourf(gaji_grid, cicilan_grid, Z, levels=20, cmap="RdYlGn_r", alpha=0.85)
    cbar = plt.colorbar(contour, ax=ax)
    cbar.set_label("Skor Risiko Kredit (Makin Kecil = Makin Aman)")

    non_top = [h for h in semua_hasil if h["ID"] not in top_10_ids]
    ax.scatter(
        [h["gaji"] for h in non_top],
        [h["cicilan"] for h in non_top],
        c="white",
        edgecolors="#2c3e50",
        s=45,
        alpha=0.85,
        label="Kandidat Lain (40)",
    )

    top_only = [h for h in semua_hasil if h["ID"] in top_10_ids]
    ax.scatter(
        [h["gaji"] for h in top_only],
        [h["cicilan"] for h in top_only],
        c="#f1c40f",
        edgecolors="black",
        marker="*",
        s=200,
        zorder=5,
        label="Top 10 Terpilih",
    )
    for h in top_only:
        ax.annotate(
            h["ID"],
            (h["gaji"], h["cicilan"]),
            xytext=(4, 4),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
        )

    ax.set_title("Peta Keputusan 2D Sistem Fuzzy (50 Pengaju & Top 10)")
    ax.set_xlabel("Gaji (juta rupiah/bulan)")
    ax.set_ylabel("Persentase Cicilan terhadap Gaji (%)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.2)
    fig.tight_layout()

    path = os.path.join(folder_simpan, "peta_keputusan_2d.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 5. UJI MANDIRI MODUL
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Contoh 1: P03 dari draft Orang 2 (Fahmi)
    contoh_p03 = {"Rendah": 0.0972, "Sedang": 0.9028, "Tinggi": 0.0909}
    skor_p03 = defuzzification(contoh_p03)

    # Contoh 2: Risiko Rendah penuh (menyebabkan kandidat teratas mendapat skor sama)
    contoh_rendah = {"Rendah": 1.0, "Sedang": 0.0, "Tinggi": 0.0}
    skor_rendah = defuzzification(contoh_rendah)

    assert 0.0 <= skor_p03 <= 100.0
    assert 0.0 <= skor_rendah <= 100.0

    print(f"Skor defuzzification P03 (contoh Orang 2) : {skor_p03:.4f}")
    print(f"Skor defuzzification Rendah penuh (1.0)   : {skor_rendah:.4f}")

    path_kurva = plot_kurva_output()
    print(f"Grafik kurva output disimpan ke           : {path_kurva}")
