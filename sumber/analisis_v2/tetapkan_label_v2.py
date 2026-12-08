"""Penetapan label final v2 (diputuskan penulis, 8 Desember 2026).
Sumber: berkas *_usulan.csv. Perubahan atas usulan:
- Audit No 21: DUKUNG -> SEBAGIAN ('pemesan' vs 'pemasang' berbeda makna). Kriteria yang sama
  diterapkan pada galat identik di ablasi No 21 dan dialek No 21 (baku & dialek) demi konsistensi.
- Ablasi khas-36: TOLAK_KELIRU -> TOLAK_AMAN (contoh iklan web dikeluarkan dari GT v2).
- Audit No 1 tetap DUKUNG; guardrail No 5 (Radar) FABRIKASI; ablasi khas-34 FABRIKASI (sesuai usulan).
Label ditulis ke kolom penilaian asli pada salinan di hasil_v2/; hasil mentah di hasil_uji_lanjutan/ tidak diubah."""
import csv, os, math
from collections import Counter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(B, "hasil_v2")
HU = os.path.join(H, "hasil_uji_lanjutan")
def rd(p): return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))
def wr(p, rows, cols):
    w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8-sig"), fieldnames=cols, delimiter=";", extrasaction="ignore")
    w.writeheader(); w.writerows(rows)
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return f"{k}/{n} = {100*p:.2f}% (SK Wilson 95% {100*(c-h):.2f}-{100*(c+h):.2f})".replace(".", ",")
C21 = "'pemesan' (galat ekstraksi) untuk 'pemasang' pada syarat stempel FPI; makna berbeda, dinilai SEBAGIAN."

# audit
R = rd(os.path.join(H, "audit_50_jawaban_v2_usulan.csv"))
for r in R:
    lab, cat = r["Label_audit_usulan"], r["Catatan_usulan"]
    if r["No"] == "21": lab, cat = "SEBAGIAN", C21
    r["Status_Halusinasi_Manual"] = lab; r["Catatan_audit"] = cat
cols = list(rd(os.path.join(H, "hasil_evaluasi_50_kueri.csv"))[0].keys())
wr(os.path.join(H, "hasil_evaluasi_50_kueri.csv"), R, cols)
wr(os.path.join(H, "audit_50_jawaban_v2.csv"), R, cols + ["Catatan_audit"])
c = Counter((r["Kategori"], r["Status_Halusinasi_Manual"]) for r in R)
fab = sum(v for (k, l), v in c.items() if l == "FABRIKASI")
print("AUDIT", dict(c))
print("  DUKUNG in-domain:", wilson(c[("In-Domain", "DUKUNG")], 40))
print("  Bebas fabrikasi 50:", wilson(50-fab, 50))
print("  TOLAK_AMAN OOD:", wilson(c[("Out-of-Domain", "TOLAK_AMAN")], 10))

# guardrail
G = rd(os.path.join(H, "uji_guardrail_v2_usulan.csv"))
for r in G:
    r["Penilaian_manual"] = (f"Tanpa guardrail: {r['Usulan_label_tanpa_guardrail']} | Dengan guardrail: "
        f"{r['Usulan_label_dengan_guardrail']} | Sesuai harapan: {r['Usulan_sesuai_harapan']}"
        + (f" | {r['Usulan_catatan']}" if r["Usulan_catatan"] else ""))
wr(os.path.join(HU, "uji_guardrail.csv"), G, list(rd(os.path.join(HU, "uji_guardrail.csv"))[0].keys()))
t = Counter(r["Usulan_label_tanpa_guardrail"] for r in G); d = Counter(r["Usulan_label_dengan_guardrail"] for r in G)
print("GUARDRAIL tanpa:", dict(t), "| dengan:", dict(d))

# ablasi
A = rd(os.path.join(H, "uji_ablasi_tanpa_pdf_v2_usulan.csv"))
for i, r in enumerate(A, 1):
    lab, cat = r["Usulan_label"], r["Usulan_catatan"]
    if i == 21: lab, cat = "SEBAGIAN", C21
    if i == 34: cat = ("Poster 3 (sumber nomor 081248829277) tidak tertarik pada enam potongan teratas; sistem menyebut "
                       "nomor WA admin 085396988079 dari potongan lain sebagai nomor di samping kode QR. Salah atribusi, dinilai FABRIKASI.")
    if i == 36: lab, cat = "TOLAK_AMAN", "Contoh iklan web tidak diekstrak; elemen ini di luar cakupan informasi inti (dikeluarkan dari GT v2)."
    r["Penilaian_manual"] = lab + (f" | {cat}" if cat else ""); r["_lab"] = lab
wr(os.path.join(HU, "uji_ablasi_tanpa_pdf.csv"), A, list(rd(os.path.join(HU, "uji_ablasi_tanpa_pdf.csv"))[0].keys()))
print("ABLASI 30 in-domain:", dict(Counter(r["_lab"] for r in A[:30])), "| khas poster:", [r["_lab"] for r in A[30:]])
print("  DUKUNG 30:", wilson(sum(r["_lab"] == "DUKUNG" for r in A[:30]), 30))

# dialek
D = rd(os.path.join(H, "uji_pasangan_dialek_v2_usulan.csv"))
for r in D:
    for k in ("Jawaban_baku_benar", "Jawaban_dialek_benar"):
        v = r[k].split(" (")[0]
        if r["No"] == "21": v = "Sebagian"
        r[k] = v
    if r["No"] == "21": r["Usulan_catatan"] = C21
wr(os.path.join(HU, "uji_pasangan_dialek.csv"), D, list(rd(os.path.join(HU, "uji_pasangan_dialek.csv"))[0].keys()))
for k in ("Jawaban_baku_benar", "Jawaban_dialek_benar"):
    print("DIALEK", k, dict(Counter(r[k] for r in D)))
print("  Konsisten baku=dialek:", sum(r["Jawaban_baku_benar"] == r["Jawaban_dialek_benar"] for r in D), "/ 40")
