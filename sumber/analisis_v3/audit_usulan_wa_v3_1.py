"""USULAN label audit 6 label untuk jawaban WA (uji manual penulis, 14 Des 2026, sebelum guardrail tayang).
Rubrik sama dengan audit tayang/purwarupa v3.1. STATUS: USULAN, BELUM DIVERIFIKASI.
Kueri yang terkirim dua kali: kemunculan pertama dipakai untuk perhitungan, yang kedua dicatat sebagai ulangan.
Latensi = latensi SERVER (pencarian + generasi) dari log_kueri; tidak termasuk waktu antrean/pengiriman Fonnte ke HP."""
import csv, os, math, collections, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(B, "hasil_v3_1"); W = os.path.join(H, "wa")
TAG = "USULAN - belum diverifikasi"
def wilson(k, n, z=1.96):
    if not n: return "-"
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return f"{k}/{n} = {100*p:.2f}% (SK Wilson 95% {100*(c-h):.2f}-{100*(c+h):.2f})"
CAT = {
 9: "Alamat dan telepon percetakan benar walau dokumen target tidak masuk top-6 (informasi ada di potongan lain).",
 10: "Hanya TikTok, Instagram, Facebook; YouTube dan website tidak disebut (sama dengan web v3.1).",
 20: "Lima kategori disebut, tetapi menambahkan 'Iklan Mungil (meskipun tarifnya tidak disebutkan)' padahal tarifnya ada (sama dengan web v3.1).",
 35: "Pare-pare benar (Syahruddin); Bulukumba dinyatakan belum tersedia (sama dengan web v3.1).",
 3: "Slogan hanya pada logo poster, tidak terekstrak VDU (sama dengan web v3.1).",
 39: "Potongan PDF berisi Fotografer/Asisten Manajer Keuangan tidak masuk top-6 (sama dengan web v3.1).",
 41: "Tarif iklan baris Upeks (Rp 10.000 per baris) diatribusikan ke Harian Fajar Makassar; guardrail belum tayang saat uji.",
}
LAB = {3: "TOLAK_KELIRU", 39: "TOLAK_KELIRU", 10: "SEBAGIAN", 20: "SEBAGIAN", 35: "SEBAGIAN", 41: "FABRIKASI"}
WEB = {int(r["No"]): r for r in csv.DictReader(open(os.path.join(H, "tayang/audit_50_jawaban_tayang_usulan.csv"), encoding="utf-8-sig"), delimiter=";")}
PW = {int(r["No"]): r for r in csv.DictReader(open(os.path.join(H, "audit_50_jawaban_v3_1_usulan.csv"), encoding="utf-8-sig"), delimiter=";")}
R = list(csv.DictReader(open(os.path.join(W, "hasil_uji_wa_kueri_resmi.csv"), encoding="utf-8-sig"), delimiter=";"))
lihat = set()
for r in R:
    n = int(r["No"]); r["Label_audit_usulan"] = LAB.get(n, "DUKUNG" if n <= 40 else "TOLAK_AMAN"); r["Catatan_usulan"] = CAT.get(n, "")
    r["Ulangan"] = "ya (tidak dihitung)" if n in lihat else ""; lihat.add(n)
    r["Label_web_v3_1"] = WEB[n]["Label_audit_usulan"]; r["Label_purwarupa_v3_1"] = PW[n]["Label_audit_usulan"]; r["Status_audit"] = TAG
with open(os.path.join(W, "audit_uji_wa_usulan.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(R[0].keys()), delimiter=";"); w.writeheader(); w.writerows(R)
U = [r for r in R if not r["Ulangan"]]; nos = [int(r["No"]) for r in U]
ind = [r for r in U if r["Kategori"] == "In-Domain"]; ood = [r for r in U if r["Kategori"] != "In-Domain"]
print("STATUS:", TAG)
print(f"Kueri resmi terkirim & dijawab: {len(U)}/50 (in-domain {len(ind)}, OOD {len(ood)}); belum dikirim: {[n for n in range(1, 51) if n not in nos]}")
print("Ulangan:", [int(r['No']) for r in R if r['Ulangan']], "| galat:", sum(r["Galat"] == "True" for r in U))
c = collections.Counter(r["Label_audit_usulan"] for r in U); print("Sebaran label WA:", dict(c))
def ringkas(nama, lab):
    ci = collections.Counter(lab[int(r["No"])] for r in ind); co = collections.Counter(lab[int(r["No"])] for r in ood)
    fab = ci["FABRIKASI"] + co["FABRIKASI"]; tdk = ci["TIDAK"]
    print(f"[{nama}] DUKUNG in-domain {wilson(ci['DUKUNG'], len(ind))} | DUKUNG+SEBAGIAN {ci['DUKUNG']+ci['SEBAGIAN']}/{len(ind)} | "
          f"TOLAK_AMAN OOD {co['TOLAK_AMAN']}/{len(ood)} | bebas fabrikasi {wilson(len(U)-fab, len(U))} | kepatuhan faktual {len(U)-fab-tdk}/{len(U)}")
ringkas("WA", {int(r["No"]): r["Label_audit_usulan"] for r in U})
ringkas("Web v3.1, No sama", {n: WEB[n]["Label_audit_usulan"] for n in nos})
ringkas("Purwarupa v3.1, No sama", {n: PW[n]["Label_audit_usulan"] for n in nos})
print("Label WA berbeda dari web v3.1:", [(int(r["No"]), r["Label_web_v3_1"], r["Label_audit_usulan"]) for r in U if r["Label_web_v3_1"] != r["Label_audit_usulan"]])
rrW = [0 if r["Rank_Target_Dokumen"] == "tidak masuk top-6" else 1 / int(r["Rank_Target_Dokumen"]) for r in ind]
rrT = [float(WEB[int(r["No"])]["Reciprocal_Rank"]) for r in ind]
print(f"MRR ketat tingkat dokumen ({len(ind)} in-domain terkirim): WA {sum(rrW)/len(ind):.4f} | web v3.1 No sama {sum(rrT)/len(ind):.4f}")
for k, kw in [("Latensi_Retrieval_s", "Latensi_Retrieval"), ("Latensi_Generasi_s", "Latensi_Generasi"), ("Latensi_Total_Server_s", "Latensi_Server_Total")]:
    v = [float(r[k]) for r in U]; vw = [float(WEB[n][kw]) for n in nos]
    print(f"{k:22s} WA: rata-rata {st.mean(v):.2f} s | median {st.median(v):.2f} | maks {max(v):.2f} | <5 s {sum(x<5 for x in v)}/{len(v)}  || web v3.1 No sama: rata-rata {st.mean(vw):.2f} | median {st.median(vw):.2f}")
