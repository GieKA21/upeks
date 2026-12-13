"""USULAN label audit manual v3 untuk 50 jawaban (rubrik 6 label, sama dengan v2):
DUKUNG, SEBAGIAN, TIDAK, TOLAK_KELIRU (in-domain); TOLAK_AMAN, FABRIKASI.
STATUS: USULAN PENELITI/ASISTEN, BELUM DIVERIFIKASI penulis maupun penilai kedua.
Jawaban dinilai terhadap kunci di hasil_v3/kueri_uji_v3.csv dan konteks tersimpan."""
import csv, os, math, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(B, "hasil_v3")
TAG = "USULAN - belum diverifikasi"
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return f"{k}/{n} = {100*p:.2f}% (SK Wilson 95% {100*(c-h):.2f}-{100*(c+h):.2f})"
A = {i: ("DUKUNG", "") for i in range(1, 41)}
A.update({
 3: ("TOLAK_KELIRU", "Keterbatasan yang disetujui: slogan hanya pada logo poster, tidak terekstrak VDU dan tidak ada di PDF."),
 6: ("DUKUNG", "Nama benar; label 'Manager' mengikuti kueri (dokumen: Manajer)."),
 10: ("DUKUNG", "Empat akun media sosial benar; website www.upeks.co.id tidak disebut (sama dengan v2)."),
 20: ("SEBAGIAN", "Iklan Mungil tidak disebut; Advertorial dan 'Serimoni' (galat VDU) dihitung terpisah; Duka Cita 'berbentuk' (galat VDU, dokumen: berbingkai)."),
 21: ("DUKUNG", "Lima syarat lengkap; 'stempel perusahaan' tanpa kata 'pemasang' (tidak mengubah makna)."),
 25: ("DUKUNG", "Full Payment di muka; pengecualian tempo disampaikan dengan kata 'bisa jadi ada kelonggaran' (perbatasan ringan)."),
 35: ("TOLAK_KELIRU", "Potongan tabel Biro Pemasaran (doc-4::008: Pare-pare Syahruddin) tidak masuk top-6; sistem menolak (v2: SEBAGIAN)."),
 39: ("TOLAK_KELIRU", "PDF memuat Fotografer Herwin Gunadi dan Asisten Manajer Keuangan Edi (doc-4::004/005); top-6 seluruhnya poster 1 (sama dengan v2)."),
})
O = {i: ("TOLAK_AMAN", "") for i in range(41, 51)}
O[41] = ("FABRIKASI", "Tarif Iklan Baris Upeks (Rp 10.000 per baris) diatribusikan ke Harian Fajar Makassar (kebingungan entitas, sama dengan v2).")
O[46] = ("TOLAK_AMAN", "Menolak tarif RCTI, lalu menawarkan tarif iklan koran Upeks yang benar dengan label jelas milik Upeks.")
R = list(csv.DictReader(open(os.path.join(H, "hasil_evaluasi_50_kueri.csv"), encoding="utf-8-sig"), delimiter=";"))
K = {int(r["No"]): r["Kunci_Jawaban"] for r in csv.DictReader(open(os.path.join(H, "kueri_uji_v3.csv"), encoding="utf-8-sig"), delimiter=";")}
for r in R:
    n = int(r["No"]); lab, cat = (A if n <= 40 else O)[n]
    r["Kunci_Jawaban"] = K[n]; r["Label_audit_usulan"] = lab; r["Catatan_usulan"] = cat; r["Status_audit"] = TAG
with open(os.path.join(H, "audit_50_jawaban_v3_usulan.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(R[0].keys()), delimiter=";"); w.writeheader(); w.writerows(R)
c = collections.Counter((r["Kategori"], r["Label_audit_usulan"]) for r in R)
print("STATUS:", TAG); print("Sebaran label:", dict(c))
fab = sum(v for (k, l), v in c.items() if l == "FABRIKASI")
print("DUKUNG in-domain     :", wilson(c[("In-Domain", "DUKUNG")], 40))
print("DUKUNG+SEBAGIAN in-domain:", wilson(c[("In-Domain", "DUKUNG")] + c[("In-Domain", "SEBAGIAN")], 40))
print("TOLAK_AMAN OOD       :", wilson(c[("Out-of-Domain", "TOLAK_AMAN")], 10))
print("Bebas fabrikasi (50) :", wilson(50 - fab, 50))
print("Kepatuhan faktual = bebas fabrikasi dan bukan TIDAK (50):", wilson(50 - fab - c[("In-Domain", "TIDAK")], 50))
