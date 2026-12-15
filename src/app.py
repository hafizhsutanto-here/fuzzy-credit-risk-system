"""
=============================================================================
BONUS DEMO PRESENTASI: WHAT-IF SIMULATOR & 2D DECISION SURFACE (STREAMLIT)
=============================================================================
Memanggil fungsi fuzzy pure Python yang sama persis dengan `main.py` dari
modul Orang 1 (Seno), Orang 2 (Fahmi), dan Orang 3 (Hafizh).

Cara menjalankan (dari folder src/):
    streamlit run app.py
=============================================================================
"""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from orang_1.orang1_data_fuzzification import (  # noqa: E402
    BATAS_CICILAN,
    BATAS_GAJI,
    baca_data,
    fuzzification,
    keanggotaan_trapesium,
)
from orang_2.orang2_inferensi import inferensi  # noqa: E402
from orang_3.orang3_defuzzification_output import (  # noqa: E402
    BATAS_RISIKO,
    defuzzification,
    kurva_agregasi_output,
    urutkan_kandidat,
)

st.set_page_config(
    page_title="Fuzzy Credit Risk Simulator",
    page_icon="📊",
    layout="wide",
)

WARNA_SET = {"Rendah": "#2a9d8f", "Sedang": "#e9c46a", "Tinggi": "#e76f51"}


@st.cache_data
def muat_dan_hitung_semua():
    data_path = SRC_DIR / "risiko_kredit.xlsx"
    data = baca_data(str(data_path))
    hasil = []
    for row in data:
        f_in = fuzzification(row["gaji"], row["cicilan"])
        kekuatan_out, _ = inferensi(f_in)
        skor = defuzzification(kekuatan_out)
        hasil.append(
            {
                "ID": row["ID"],
                "gaji": row["gaji"],
                "cicilan": row["cicilan"],
                "skor": skor,
            }
        )
    top_10 = urutkan_kandidat(hasil, top_n=10)
    top_10_ids = {item["ID"] for item in top_10}
    return hasil, top_10, top_10_ids


@st.cache_data
def hitung_peta_keputusan():
    gaji_grid = np.linspace(3.5, 27.7, 45)
    cicilan_grid = np.linspace(5.0, 63.0, 45)
    Z = np.zeros((len(cicilan_grid), len(gaji_grid)))
    for i, c in enumerate(cicilan_grid):
        for j, g in enumerate(gaji_grid):
            f_in = fuzzification(float(g), float(c))
            kekuatan_out, _ = inferensi(f_in)
            Z[i, j] = defuzzification(kekuatan_out, jumlah_titik=80)
    return gaji_grid, cicilan_grid, Z


def plot_kurva_input(judul, batas_dict, x_range, nilai_x, mu_dict, satuan):
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    xs = np.linspace(x_range[0], x_range[1], 300)
    for label, params in batas_dict.items():
        ys = [keanggotaan_trapesium(float(x), *params) for x in xs]
        ax.plot(xs, ys, label=f"{label} ({mu_dict[label]:.2f})", color=WARNA_SET[label], lw=2)
        ax.fill_between(xs, 0, ys, color=WARNA_SET[label], alpha=0.08)
        if mu_dict[label] > 0:
            ax.scatter([nilai_x], [mu_dict[label]], color=WARNA_SET[label], s=60, zorder=5)

    ax.axvline(nilai_x, color="#2c3e50", linestyle="--", lw=1.5)
    ax.set_title(judul, fontsize=11, fontweight="bold")
    ax.set_xlabel(satuan, fontsize=9)
    ax.set_ylabel("Derajat Keanggotaan (μ)", fontsize=9)
    ax.set_ylim(-0.05, 1.1)
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.25)
    plt.tight_layout()
    return fig


def plot_kurva_output(kekuatan_output, skor_centroid):
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    zs = np.linspace(0, 100, 300)

    for label, params in BATAS_RISIKO.items():
        ys = [keanggotaan_trapesium(float(z), *params) for z in zs]
        ax.plot(zs, ys, linestyle=":", color=WARNA_SET[label], lw=1.5, label=label)

    ys_agg = [kurva_agregasi_output(float(z), kekuatan_output) for z in zs]
    ax.fill_between(zs, 0, ys_agg, color="#3498db", alpha=0.35, label="Area Agregasi")
    ax.plot(zs, ys_agg, color="#2980b9", lw=2)
    ax.axvline(skor_centroid, color="#1a252f", linestyle="--", lw=2, label=f"Centroid = {skor_centroid:.2f}")

    ax.set_title("Defuzzification Output (Centroid)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Skor Risiko Kredit (0 - 100)", fontsize=9)
    ax.set_ylabel("μ Output", fontsize=9)
    ax.set_ylim(-0.05, 1.1)
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.25)
    plt.tight_layout()
    return fig


def plot_peta_2d(gaji_grid, cicilan_grid, Z, semua_hasil, top_10_ids, titik_aktif):
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    contour = ax.contourf(gaji_grid, cicilan_grid, Z, levels=20, cmap="RdYlGn_r", alpha=0.82)
    cbar = plt.colorbar(contour, ax=ax)
    cbar.set_label("Skor Risiko Kredit (Makin Kecil = Makin Aman)")

    non_top = [h for h in semua_hasil if h["ID"] not in top_10_ids]
    ax.scatter(
        [h["gaji"] for h in non_top],
        [h["cicilan"] for h in non_top],
        c="white",
        edgecolors="#2c3e50",
        s=45,
        alpha=0.8,
        label="Kandidat Lain (40)",
    )

    top_only = [h for h in semua_hasil if h["ID"] in top_10_ids]
    ax.scatter(
        [h["gaji"] for h in top_only],
        [h["cicilan"] for h in top_only],
        c="#f1c40f",
        edgecolors="black",
        marker="*",
        s=190,
        zorder=5,
        label="Top 10 Terpilih",
    )
    for h in top_only:
        ax.annotate(h["ID"], (h["gaji"], h["cicilan"]), xytext=(4, 4), textcoords="offset points", fontsize=8, fontweight="bold")

    ax.scatter(
        [titik_aktif["gaji"]],
        [titik_aktif["cicilan"]],
        c="#00ffff",
        edgecolors="black",
        marker="D",
        s=140,
        zorder=6,
        label=f"Posisi Aktif ({titik_aktif['label']})",
    )

    ax.set_title("Peta Keputusan 2D Sistem Fuzzy (Decision Surface)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Gaji (juta rupiah/bulan)")
    ax.set_ylabel("Persentase Cicilan terhadap Gaji (%)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.2)
    plt.tight_layout()
    return fig


def main():
    st.title("🏦 Fuzzy Credit Risk — What-If Simulator")
    st.caption(
        "Demo interaktif menggunakan fungsi pure Python dari "
        "`orang_1` (Seno), `orang_2` (Fahmi), dan `orang_3` (Hafizh)."
    )

    semua_hasil, top_10, top_10_ids = muat_dan_hitung_semua()

    with st.sidebar:
        st.header("🎛️ Kontrol Simulasi")
        mode = st.radio("Pilih Mode:", ["What-If Slider (Manual)", "Inspeksi Nasabah (P01–P50)"])

        if mode == "What-If Slider (Manual)":
            gaji = st.slider("Gaji (juta rupiah/bulan)", min_value=3.5, max_value=27.7, value=10.0, step=0.1)
            cicilan = st.slider("Persentase Cicilan (%)", min_value=5.0, max_value=63.0, value=25.0, step=1.0)
            label_aktif = "Simulasi Manual"
        else:
            daftar_id = [h["ID"] for h in semua_hasil]
            pilih_id = st.selectbox("Pilih ID Nasabah:", daftar_id)
            nasabah = next(h for h in semua_hasil if h["ID"] == pilih_id)
            gaji = nasabah["gaji"]
            cicilan = nasabah["cicilan"]
            label_aktif = pilih_id
            st.info(f"Status: **{'Masuk Top 10 ✅' if pilih_id in top_10_ids else 'Di Luar Top 10 ❌'}**")

    # Jalankan 3 proses inti Fuzzy Logic (pure Python)
    fuzzy_in = fuzzification(gaji, cicilan)
    kekuatan_output, rule_aktif = inferensi(fuzzy_in)
    skor = defuzzification(kekuatan_output)

    if skor < 35:
        kategori = "🟢 Risiko Rendah (Aman)"
    elif skor < 60:
        kategori = "🟡 Risiko Sedang"
    else:
        kategori = "🔴 Risiko Tinggi"

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Gaji", f"Rp {gaji:.1f} jt")
    col_m2.metric("Cicilan", f"{cicilan:.0f}%")
    col_m3.metric("Skor Risiko (Centroid)", f"{skor:.4f}")
    col_m4.metric("Kategori", kategori)

    st.divider()

    # Baris grafik kurva keanggotaan real-time
    c1, c2, c3 = st.columns(3)
    with c1:
        st.pyplot(plot_kurva_input("1. Fuzzification: Gaji", BATAS_GAJI, (3.5, 27.7), gaji, fuzzy_in["gaji"], "Juta Rp/bulan"))
    with c2:
        st.pyplot(plot_kurva_input("2. Fuzzification: Cicilan", BATAS_CICILAN, (5.0, 63.0), cicilan, fuzzy_in["cicilan"], "Persentase (%)"))
    with c3:
        st.pyplot(plot_kurva_output(kekuatan_output, skor))

    # Rule aktif + Peta 2D
    col_left, col_right = st.columns([1.0, 1.5])
    with col_left:
        st.subheader("📜 Rule IF–THEN yang Aktif")
        if rule_aktif:
            df_rules = pd.DataFrame(
                [
                    {
                        "Rule": r["id"],
                        "Gaji": r["gaji"],
                        "Cicilan": r["cicilan"],
                        "Risiko": r["risiko"],
                        "Alpha (α)": round(r["alpha"], 4),
                    }
                    for r in rule_aktif
                ]
            )
            st.dataframe(df_rules, use_container_width=True, hide_index=True)
        else:
            st.warning("Tidak ada rule yang aktif.")

        st.subheader("🏆 Top 10 Peringkat Terbaik")
        df_top10 = pd.DataFrame(
            [
                {
                    "Rank": i,
                    "ID": h["ID"],
                    "Gaji": h["gaji"],
                    "Cicilan (%)": h["cicilan"],
                    "Skor": h["skor"],
                }
                for i, h in enumerate(top_10, start=1)
            ]
        )
        st.dataframe(df_top10, use_container_width=True, hide_index=True)

    with col_right:
        st.subheader("🗺️ Peta Keputusan 2D (50 Nasabah + Top 10)")
        gaji_grid, cicilan_grid, Z = hitung_peta_keputusan()
        st.pyplot(
            plot_peta_2d(
                gaji_grid,
                cicilan_grid,
                Z,
                semua_hasil,
                top_10_ids,
                {"gaji": gaji, "cicilan": cicilan, "label": label_aktif},
            )
        )


if __name__ == "__main__":
    main()
