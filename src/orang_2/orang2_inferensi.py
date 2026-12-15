LABEL = ("Rendah", "Sedang", "Tinggi")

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
    """Inferensi Mamdani: kekuatan aturan (min), agregasi per label risiko (max)."""
    kekuatan_output = {label: 0.0 for label in LABEL}
    rule_aktif = []

    for aturan in RULE_BASE:
        mu_gaji = mu_input["gaji"][aturan["gaji"]]
        mu_cicilan = mu_input["cicilan"][aturan["cicilan"]]
        alpha = min(mu_gaji, mu_cicilan)

        if alpha > 0:
            rule_aktif.append({**aturan, "alpha": alpha})
            kekuatan_output[aturan["risiko"]] = max(
                kekuatan_output[aturan["risiko"]], alpha)

    return kekuatan_output, rule_aktif


if __name__ == "__main__":
    contoh = {"gaji": {"Rendah": 0.4138, "Sedang": 0.5862, "Tinggi": 0.0},
              "cicilan": {"Rendah": 0.0, "Sedang": 0.0, "Tinggi": 1.0}}
    kekuatan, aktif = inferensi(contoh)
    print("Kekuatan output:", kekuatan)
    for r in aktif:
        print(f"  {r['id']}: gaji={r['gaji']}, cicilan={r['cicilan']} "
              f"-> {r['risiko']}  alpha={r['alpha']}")
