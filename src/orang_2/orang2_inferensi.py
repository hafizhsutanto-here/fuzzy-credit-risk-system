"""
Tugas Besar Kecerdasan Buatan - Fuzzy Systems
Kasus 1: Risiko Kredit Bank
Modul Orang 2: Rule Base dan Inferensi Mamdani
"""

LABEL = ("Rendah", "Sedang", "Tinggi")

# Rule base: (label gaji, label cicilan) -> label risiko
# Baris = gaji, kolom = cicilan.
RULE_BASE = [
    {"id": "R1", "gaji": "Rendah", "cicilan": "Rendah", "risiko": "Sedang"},
    {"id": "R2", "gaji": "Rendah", "cicilan": "Sedang", "risiko": "Tinggi"},
    {"id": "R3", "gaji": "Rendah", "cicilan": "Tinggi", "risiko": "Tinggi"},
    {"id": "R4", "gaji": "Sedang", "cicilan": "Rendah", "risiko": "Rendah"},
    {"id": "R5", "gaji": "Sedang", "cicilan": "Sedang", "risiko": "Sedang"},
    {"id": "R6", "gaji": "Sedang", "cicilan": "Tinggi", "risiko": "Tinggi"},
    {"id": "R7", "gaji": "Tinggi", "cicilan": "Rendah", "risiko": "Rendah"},
    {"id": "R8", "gaji": "Tinggi", "cicilan": "Sedang", "risiko": "Rendah"},
    {"id": "R9", "gaji": "Tinggi", "cicilan": "Tinggi", "risiko": "Sedang"},
]


def inferensi(mu_input):
    """
    Inferensi Mamdani.

    mu_input : keluaran fuzzification(), yaitu
               {"gaji": {"Rendah": .., "Sedang": .., "Tinggi": ..},
                "cicilan": {...}}

    Mengembalikan (kekuatan_output, rule_aktif):
      kekuatan_output : {"Rendah": .., "Sedang": .., "Tinggi": ..}
                        derajat potong kurva output (implikasi min,
                        agregasi max antar-aturan dengan konsekuen sama)
      rule_aktif      : list {"id", "gaji", "cicilan", "risiko", "alpha"}
                        untuk aturan dengan alpha > 0
    """
    kekuatan_output = {label: 0.0 for label in LABEL}
    rule_aktif = []

    for aturan in RULE_BASE:
        mu_gaji = mu_input["gaji"][aturan["gaji"]]
        mu_cicilan = mu_input["cicilan"][aturan["cicilan"]]
        alpha = min(mu_gaji, mu_cicilan)          # operator AND = min

        if alpha > 0:
            rule_aktif.append({**aturan, "alpha": alpha})
            kekuatan_output[aturan["risiko"]] = max(
                kekuatan_output[aturan["risiko"]], alpha)   # agregasi = max

    return kekuatan_output, rule_aktif


if __name__ == "__main__":
    contoh = {"gaji": {"Rendah": 0.4138, "Sedang": 0.5862, "Tinggi": 0.0},
              "cicilan": {"Rendah": 0.0, "Sedang": 0.0, "Tinggi": 1.0}}   # P01
    kekuatan, aktif = inferensi(contoh)
    print("Kekuatan output:", kekuatan)
    for r in aktif:
        print(f"  {r['id']}: gaji={r['gaji']}, cicilan={r['cicilan']} "
              f"-> {r['risiko']}  alpha={r['alpha']}")
