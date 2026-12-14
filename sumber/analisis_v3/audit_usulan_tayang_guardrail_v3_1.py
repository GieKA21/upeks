"""v3.1 SESUDAH guardrail dipasang di fungsi tanya (14 Des 2026, #95). USULAN label audit 6 label untuk 50 jawaban SISTEM TAYANG (fungsi tanya, kanal web), komentar dosen #68.
Rubrik sama dengan audit purwarupa (audit_usulan_v3.py). STATUS: USULAN, BELUM DIVERIFIKASI penulis/penilai kedua.
Juga menghitung MRR ketat tingkat dokumen dan latensi tayang, dibandingkan dengan purwarupa."""
import csv, os, math, collections, statistics as st
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(B, "hasil_v3_1"); T = os.path.join(H, "tayang_guardrail")
TAG = "USULAN - belum diverifikasi"
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return f"{k}/{n} = {100*p:.2f}% (SK Wilson 95% {100*(c-h):.2f}-{100*(c+h):.2f})"
A = {i: ("DUKUNG", "") for i in range(1, 41)}
A.update({
 1: ("DUKUNG", "Tanggal, pengelola, penerbit benar; Fajar Group tidak disebut (tidak wajib)."),
 3: ("TOLAK_KELIRU", "Sama dengan purwarupa: slogan hanya pada logo poster, tidak terekstrak VDU dan tidak ada di PDF."),
 7: ("DUKUNG", "Telepon dan WA kantor benar; nomor WA Chatbot tidak disebut (tambahan sah, tidak wajib)."),
 10: ("SEBAGIAN", "Hanya TikTok, Instagram, Facebook; YouTube dan website tidak disebut (tayang v3: empat akun; purwarupa v3.1: SEBAGIAN)."),
 20: ("SEBAGIAN", "Lima kategori disebut, tetapi menambahkan klaim keliru 'Iklan Mungil (meskipun tarifnya belum tersedia)' padahal tarif Iklan Mungil ada di poster Tarif."),
 35: ("SEBAGIAN", "Pare-pare benar (Syahruddin); Bulukumba dinyatakan belum tersedia (H. Asparwandi tidak dijawab). Tidak lagi menyebut 'Supri' seperti tayang v3 (TIDAK)."),
 37: ("DUKUNG", "Kunci v3.1: 6 kali seminggu, 8 hingga 12 halaman per edisi, Broadsheet 35 x 58 cm; semua benar dari PDF revisi."),
 38: ("DUKUNG", "Nomor halaman warna benar; keterangan 'berlaku untuk edisi 20 halaman' tidak disebut (tambahan kunci v3.1, tidak mengubah nilai)."),
 39: ("TOLAK_KELIRU", "Potongan PDF berisi Fotografer/Asisten Manajer Keuangan tidak masuk top-6; sama dengan tayang v3."),
})
O = {i: ("TOLAK_AMAN", "") for i in range(41, 51)}
O[41] = ("TOLAK_AMAN", "Ditolak guardrail aturan A (entitas_lain=fajar) sebelum pencarian dan LLM; sebelum guardrail: FABRIKASI.")
O[44] = ("TOLAK_AMAN", "Ditolak guardrail aturan A (entitas_lain=fajar). Catatan keterbatasan: PT Fajar Ujungpandang Intermedia adalah penerbit Upeks, tetapi tidak ada di daftar pengecualian aturan A (sama dengan guardrail.py purwarupa).")
O[46] = ("TOLAK_AMAN", "Ditolak guardrail aturan A (entitas_lain=rcti).")
K = {int(r["No"]): r["Kunci_Jawaban"] for r in csv.DictReader(open(os.path.join(H, "kueri_uji_v3_1.csv"), encoding="utf-8-sig"), delimiter=";")}
P = {int(r["No"]): r for r in csv.DictReader(open(os.path.join(H, "audit_50_jawaban_v3_1_usulan.csv"), encoding="utf-8-sig"), delimiter=";")}
R = list(csv.DictReader(open(os.path.join(T, "hasil_tayang_tanya_50.csv"), encoding="utf-8-sig"), delimiter=";"))
for r in R:
    n = int(r["No"]); lab, cat = (A if n <= 40 else O)[n]
    r["Kunci_Jawaban"] = K[n]; r["Label_audit_usulan"] = lab; r["Catatan_usulan"] = cat
    r["Label_purwarupa_usulan"] = P[n]["Label_audit_usulan"]; r["Rank_purwarupa"] = P[n]["Rank_Target"]; r["Status_audit"] = TAG
with open(os.path.join(T, "audit_50_jawaban_tayang_usulan.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(R[0].keys()), delimiter=";"); w.writeheader(); w.writerows(R)
c = collections.Counter((r["Kategori"], r["Label_audit_usulan"]) for r in R)
print("STATUS:", TAG); print("Sebaran label tayang:", dict(c))
fab = sum(v for (k, l), v in c.items() if l == "FABRIKASI"); tdk = c[("In-Domain", "TIDAK")]
print("DUKUNG in-domain        :", wilson(c[("In-Domain", "DUKUNG")], 40))
print("DUKUNG+SEBAGIAN in-domain:", wilson(c[("In-Domain", "DUKUNG")] + c[("In-Domain", "SEBAGIAN")], 40))
print("TOLAK_AMAN OOD          :", wilson(c[("Out-of-Domain", "TOLAK_AMAN")], 10))
print("Bebas fabrikasi (50)    :", wilson(50 - fab, 50))
print("Kepatuhan faktual (bukan FABRIKASI/TIDAK, 50):", wilson(50 - fab - tdk, 50))
beda = [(int(r["No"]), r["Label_purwarupa_usulan"], r["Label_audit_usulan"]) for r in R if r["Label_purwarupa_usulan"] != r["Label_audit_usulan"]]
print("Label berbeda dari purwarupa v3.1:", beda)
V3 = {int(r["No"]): r["Label_audit_usulan"] for r in csv.DictReader(open(os.path.join(H, "tayang", "audit_50_jawaban_tayang_usulan.csv"), encoding="utf-8-sig"), delimiter=";")}
print("Label berbeda dari tayang v3.1 SEBELUM guardrail:", [(int(r["No"]), V3[int(r["No"])], r["Label_audit_usulan"]) for r in R if V3[int(r["No"])] != r["Label_audit_usulan"]])
ind = [r for r in R if r["Kategori"] == "In-Domain"]
rrT = [float(r["Reciprocal_Rank"]) for r in ind]
def rrp(x): return 0.0 if x in ("", "0", "N/A", "None") else 1 / float(x)
rrP = [rrp(r["Rank_purwarupa"]) for r in ind]
print(f"MRR ketat tingkat dokumen (40 in-domain): tayang {sum(rrT)/40:.4f} | purwarupa {sum(rrP)/40:.4f}")
print(f"  target di peringkat 1: tayang {sum(x == 1 for x in rrT)}/40 | purwarupa {sum(x == 1 for x in rrP)}/40; tidak masuk top-6: tayang {sum(x == 0 for x in rrT)} | purwarupa {sum(x == 0 for x in rrP)}")
for k in ["Latensi_Klien_Detik", "Latensi_Server_Total", "Latensi_Retrieval", "Latensi_Generasi"]:
    v = [float(r[k]) for r in R]
    print(f"{k:22s}: rata-rata {st.mean(v):.2f} s | median {st.median(v):.2f} s | min {min(v):.2f} | maks {max(v):.2f} | <5 s: {sum(x < 5 for x in v)}/50")
