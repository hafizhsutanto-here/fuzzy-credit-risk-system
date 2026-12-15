"""
=============================================================================
PROGRAM UTAMA (CLI) - SISTEM FUZZY RISIKO KREDIT BANK (KASUS 1)
=============================================================================
Menggabungkan modul dari 3 peran:
- Orang 1 (Seno)   : orang_1/orang1_data_fuzzification.py
- Orang 2 (Fahmi)  : orang_2/orang2_inferensi.py
- Orang 3 (Hafizh) : orang_3/orang3_defuzzification_output.py
=============================================================================
"""

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from orang_1.orang1_data_fuzzification import baca_data, fuzzification  # noqa: E402
from orang_2.orang2_inferensi import inferensi  # noqa: E402
from orang_3.orang3_defuzzification_output import (  # noqa: E402
    defuzzification,
    plot_kurva_output,
    plot_peta_2d,
    simpan_output,
    urutkan_kandidat,
)


def main():
    input_path = SRC_DIR / "risiko_kredit.xlsx"
    output_path = SRC_DIR / "peringkat.xlsx"

    # 1. Membaca data dari file (Orang 1)
    data_pengaju = baca_data(str(input_path))

    # 2-4. Fuzzification (Orang 1) -> Inferensi (Orang 2) -> Defuzzification (Orang 3)
    semua_hasil = []
    for row in data_pengaju:
        fuzzy_in = fuzzification(row["gaji"], row["cicilan"])
        kekuatan_output, rule_aktif = inferensi(fuzzy_in)
        skor = defuzzification(kekuatan_output)

        semua_hasil.append(
            {
                "ID": row["ID"],
                "gaji": row["gaji"],
                "cicilan": row["cicilan"],
                "skor": skor,
                "fuzzy_in": fuzzy_in,
                "kekuatan_output": kekuatan_output,
                "rule_aktif": rule_aktif,
            }
        )

    # 5. Mengurutkan 10 kandidat terbaik (+ tie-breaker) dan menyimpan ke peringkat.xlsx
    top_10 = urutkan_kandidat(semua_hasil, top_n=10)
    simpan_output(top_10, str(output_path))

    # Hasilkan grafik kurva output & peta keputusan 2D untuk laporan/presentasi
    plot_kurva_output()
    top_10_ids = {item["ID"] for item in top_10}
    plot_peta_2d(semua_hasil, top_10_ids, fuzzification, inferensi)

    # Tampilkan hasil ringkas & explainability trace di terminal
    print("=" * 76)
    print(f"{'TOP 10 PENGAJU PINJAMAN TERBAIK (RISIKO KREDIT TERKECIL)':^76}")
    print("=" * 76)
    print(
        f"{'Rank':<5} {'ID':<5} {'Gaji (jt)':>10} {'Cicilan (%)':>13} "
        f"{'Skor Risiko':>14}   {'Rule Utama'}"
    )
    print("-" * 76)

    for rank, item in enumerate(top_10, start=1):
        rule_utama = max(item["rule_aktif"], key=lambda r: r["alpha"])
        info_rule = f"{rule_utama['id']}->{rule_utama['risiko']} ({rule_utama['alpha']:.2f})"
        print(
            f"{rank:<5} {item['ID']:<5} {item['gaji']:>10.1f} {item['cicilan']:>13.0f} "
            f"{item['skor']:>14.4f}   {info_rule}"
        )

    # Cek apakah ada skor kembar di Top-10
    skor_unik = len({item["skor"] for item in top_10})
    if skor_unik < len(top_10):
        print("-" * 76)
        print("Catatan: Terdapat skor yang sama; diurutkan dengan tie-breaker")
        print("         (1. Persentase cicilan lebih kecil, 2. Gaji lebih besar).")

    print("-" * 76)
    print(f"File output berhasil disimpan ke: {output_path.name}")
    print("=" * 76)


if __name__ == "__main__":
    main()
