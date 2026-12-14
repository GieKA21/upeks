"""Label final v3.1 (pra-audit peneliti: seluruh label usulan disetujui, 14 Des 2026 19.07 WITA) dan metrik akhir
per kanal dengan SK Wilson 95%. Sumber: hasil_v3_1/verifikasi_label_v3_1_data.json (isi lembar VERIFIKASI_LABEL_v3_1.xlsx).
Keluaran: hasil_v3_1/label_final_v3_1.csv dan hasil_v3_1/HASIL_FINAL_v3_1.md"""
import csv, json, math, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
H = Path(__file__).resolve().parent.parent / "hasil_v3_1"
rows = json.load(open(H / "verifikasi_label_v3_1_data.json", encoding="utf-8"))
KANAL = {"Purwarupa v3.1": 7, "Website guardrail v7": 10, "WhatsApp (tanpa guardrail)": 13}
LABEL = ["DUKUNG", "SEBAGIAN", "TIDAK", "TOLAK_KELIRU", "TOLAK_AMAN", "FABRIKASI"]

def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{k}/{n} = {100 * p:.2f}% (SK Wilson 95% {100 * max(0, c - h):.2f}-{100 * min(1, c + h):.2f})"

with open(H / "label_final_v3_1.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["No", "Kategori", "Label_final_Purwarupa_v3_1", "Label_final_Website_guardrail_v7", "Label_final_WhatsApp", "Status"])
    for r in rows:
        w.writerow([r[0], r[1], r[7], r[10], r[13], "Disetujui peneliti 14 Des 2026; verifikasi perusahaan belum"])

out = ["# Hasil final v3.1 (label final pra-audit peneliti)", "",
       "Status label: **seluruh 50 label usulan disetujui peneliti (M. Syfa Alifisra Ibrahim) pada 14 Desember 2026, 19.07 WITA**",
       "melalui `VERIFIKASI_LABEL_v3_1.xlsx`. Verifikasi oleh pihak perusahaan (Manajer Sirkulasi) **belum dilakukan**;",
       "angka di bawah dapat berubah bila perusahaan mengoreksi label.", "",
       "Kanal: purwarupa v3.1 (Python, tanpa guardrail), website tayang guardrail v7 (fungsi `tanya`), WhatsApp",
       "(uji 50 kueri resmi via Fonnte, sebelum guardrail; kiriman pertama kueri 24 dipakai).", ""]
for nama, j in KANAL.items():
    lab = [(r[1], r[j]) for r in rows]
    cnt = lambda l, kat=None: sum(1 for k, x in lab if x == l and (kat is None or k == kat))
    out += [f"## {nama}", "", "| Label | Jumlah |", "|---|---|"] + [f"| {l} | {cnt(l)} |" for l in LABEL] + ["",
        f"- DUKUNG in-domain: {wilson(cnt('DUKUNG', 'In-Domain'), 40)}",
        f"- DUKUNG + SEBAGIAN in-domain: {wilson(cnt('DUKUNG', 'In-Domain') + cnt('SEBAGIAN', 'In-Domain'), 40)}",
        f"- TOLAK_AMAN out-of-domain: {wilson(cnt('TOLAK_AMAN', 'Out-of-Domain'), 10)}",
        f"- Bebas fabrikasi: {wilson(50 - cnt('FABRIKASI'), 50)}",
        f"- Kepatuhan faktual (bukan FABRIKASI/TIDAK): {wilson(50 - cnt('FABRIKASI') - cnt('TIDAK'), 50)}", ""]
    bukan = [f"No. {r[0]} {r[j]}" for r in rows if r[j] not in ("DUKUNG", "TOLAK_AMAN")]
    out += ["Kueri bukan DUKUNG/TOLAK_AMAN: " + ", ".join(bukan), ""]
out += ["## Catatan", "- Satu-satunya perbedaan label antarkanal: No. 41 (FABRIKASI di purwarupa dan WA; TOLAK_AMAN di website karena guardrail aturan A).",
        "- Butir poster GT v3 berjumlah **75** (bukan 63 seperti pada GT v2): 1.png 30, 2.png 27, 3.png 18 (`hasil_v3/ground_truth/butir_poster_v3_draf.csv`).",
        "  Skor draf akurasi tingkat butir v3: 61/75 = 81,33%, nominal tarif 10/10 (status DRAF, nilai 'Benar' masih usulan asisten).",
        "- Skrip: `analisis_v3/hitung_hasil_final_v3_1.py`."]
(H / "HASIL_FINAL_v3_1.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
