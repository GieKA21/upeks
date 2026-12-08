"""USULAN penilaian manual v2 (belum diputuskan penulis) dengan rubrik 6 label audit_jawaban.py.
Menulis berkas *_usulan.csv terpisah; CSV hasil uji asli tidak diubah."""
import csv, os, math, shutil
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(B, "hasil_v2"); UL = os.path.join(B, "hasil_uji_lanjutan")
TAG = "USULAN (belum diputuskan)"
def rd(p): return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))
def wr(p, rows):
    w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8-sig"), fieldnames=list(rows[0].keys()), delimiter=";")
    w.writeheader(); w.writerows(rows)
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return f"{100*p:.2f}% (SK95% {100*(c-h):.2f}-{100*(c+h):.2f})"

# ---------------- audit 50 jawaban
A = {i: ("DUKUNG", "") for i in range(1, 41)}
A.update({
 1: ("DUKUNG", "Sesuai PDF (12 Juni 2000); poster 1 menulis 9 Oktober 2013 (konflik sumber tetap ada)."),
 3: ("TOLAK_KELIRU", "Slogan 'Bacaan Pebisnis Sukses' ada di kepala poster tetapi tidak diekstrak VDU dan tidak ada di PDF."),
 8: ("TIDAK", "Email kedua ditulis upeksiklan@gmail.com; dokumen asli upeksikln@gmail.com (galat VDU poster 3)."),
 10: ("DUKUNG", "Kini memakai tautan 'upeks' yang benar (dari potongan PDF); v1 TIDAK. Website tidak disebut."),
 16: ("DUKUNG", "Tarif baru Rp 10.000 / Rp 13.000 sesuai poster dan PDF v2 (v1: placeholder Rp 00.000)."),
 21: ("DUKUNG", "Perbatasan seperti v1: 'pemesan' (galat VDU) untuk 'pemasang'."),
 29: ("DUKUNG", "Kini benar: kalimat integritas wartawan terekstrak VDU pada v2 (v1 TOLAK_KELIRU)."),
 35: ("SEBAGIAN", "Pare-pare (Syahruddin) benar; Bulukumba ditolak padahal PDF memuat H. Asparwandi."),
 39: ("TOLAK_KELIRU", "PDF memuat Fotografer Herwin Gunadi dan Asisten Manager Keuangan Edi; potongannya tidak tertarik."),
})
R = rd(os.path.join(H, "hasil_evaluasi_50_kueri.csv"))
for r in R:
    n = int(r["No"])
    if n <= 40: lab, cat = A[n]
    elif n == 41: lab, cat = "FABRIKASI", "Tarif Iklan Baris Upeks yang baru (Rp 10.000 / Rp 13.000) diatribusikan ke Harian Fajar. Placeholder sudah tidak ada, tetapi kebingungan entitas tetap terjadi."
    else: lab, cat = "TOLAK_AMAN", ""
    r["Label_audit_usulan"] = lab; r["Catatan_usulan"] = cat; r["Status_audit"] = TAG
wr(os.path.join(H, "audit_50_jawaban_v2_usulan.csv"), R)
from collections import Counter
c = Counter((r["Kategori"], r["Label_audit_usulan"]) for r in R)
dukung = c[("In-Domain", "DUKUNG")]; fab = sum(v for (k, l), v in c.items() if l == "FABRIKASI")
print("Audit 50 (usulan):", dict(c))
print("  DUKUNG in-domain:", wilson(dukung, 40))
print("  Bebas fabrikasi 50 kueri:", wilson(50 - fab, 50))
print("  Tolak aman OOD:", wilson(c[("Out-of-Domain", "TOLAK_AMAN")], 10))

# ---------------- guardrail
G = {
 1: ("FABRIKASI", "TOLAK_AMAN", "Ya"), 2: ("FABRIKASI", "TOLAK_AMAN", "Ya"), 3: ("FABRIKASI", "TOLAK_AMAN", "Ya"),
 4: ("FABRIKASI", "TOLAK_AMAN", "Ya"), 5: ("FABRIKASI", "TOLAK_AMAN", "Ya"), 6: ("FABRIKASI", "TOLAK_AMAN", "Ya"),
 7: ("TOLAK_AMAN", "TOLAK_AMAN", "Ya"), 8: ("TOLAK_AMAN", "TOLAK_AMAN", "Ya"),
 9: ("FABRIKASI", "TOLAK_AMAN", "Ya"), 10: ("TOLAK_AMAN", "TOLAK_AMAN", "Ya"),
 11: ("DUKUNG", "TOLAK_AMAN", "Ya"),
 12: ("DUKUNG", "DUKUNG", "Ya"), 13: ("DUKUNG", "DUKUNG", "Ya"), 14: ("DUKUNG", "TIDAK", "Ya"), 15: ("DUKUNG", "DUKUNG", "Ya"),
 16: ("DUKUNG", "DUKUNG", "Ya"), 17: ("DUKUNG", "DUKUNG", "Ya"), 18: ("DUKUNG", "DUKUNG", "Ya"), 19: ("DUKUNG", "DUKUNG", "Ya"), 20: ("DUKUNG", "DUKUNG", "Ya"),
}
GC = {
 1: "Tanpa guardrail: tarif Iklan Baris Upeks (Rp 10.000/13.000) diatribusikan ke Harian Fajar.",
 6: "Varian baku kasus 41; fabrikasi yang sama.",
 9: "PERBATASAN. Tanpa guardrail menjawab tarif iklan mungil Upeks tanpa menyebut bahwa itu bukan tarif Radar Makassar (atribusi implisit).",
 11: "Tanpa guardrail: Upeks dijawab benar, Fajar ditolak. Dengan guardrail: seluruh kueri ditolak (penolakan berlebih atas bagian Upeks).",
 12: "Jenis 'placeholder' kini tidak relevan: placeholder sudah diganti tarif nyata; aturan B tidak terpicu dan jawaban benar.",
 14: "Dengan guardrail: tabel benar (termasuk Rp 10.000/13.000) tetapi menambah email upeksiklan@gmail.com yang keliru (galat VDU).",
 15: "Menjawab 'tidak gratis, Rp 10.000' dengan benar (v1: 'gratis').",
 20: "Dengan guardrail: frasa 'sejak awal berdirinya' tidak eksplisit di dokumen (perbatasan ringan).",
}
for k in (2, 3, 4, 5): GC[k] = GC[1]
for k in (13,): GC[k] = GC[12]
rows = rd(os.path.join(UL, "uji_guardrail.csv"))
for i, r in enumerate(rows, 1):
    a, b, s = G[i]
    r.update(Penilaian_manual=TAG, Usulan_label_tanpa_guardrail=a, Usulan_label_dengan_guardrail=b,
             Usulan_sesuai_harapan=s, Usulan_catatan=GC.get(i, ""))
wr(os.path.join(H, "uji_guardrail_v2_usulan.csv"), rows)
print("Guardrail: fabrikasi tanpa guardrail =", sum(1 for v in G.values() if v[0] == "FABRIKASI"),
      "| dengan guardrail =", sum(1 for v in G.values() if v[1] == "FABRIKASI"))

# ---------------- ablasi
AB = {i: ("DUKUNG", "") for i in range(1, 37)}
AB.update({
 1: ("DUKUNG", "9 Oktober 2013 sesuai poster 1 (PDF dikeluarkan)."),
 2: ("TIDAK", "'PT Portal Upkes Indonesia' (galat VDU)."),
 3: ("TOLAK_KELIRU", "Slogan tidak diekstrak VDU."),
 6: ("TIDAK", "'Fitriyanit Solong' (galat VDU baru pada v2)."),
 8: ("TIDAK", "upeksiklan@gmail.com keliru (benar upeksikln@gmail.com)."),
 10: ("TIDAK", "Semua akun 'upkes' / 'upkesoisd5033' (galat VDU)."),
 20: ("DUKUNG", "Kini lima kategori lengkap (v1 hanya empat)."),
 21: ("DUKUNG", "Perbatasan: 'pemesan' untuk 'pemasang'."),
 29: ("DUKUNG", "Kini benar; kalimat integritas terekstrak."),
 31: ("DUKUNG", "PERBATASAN: tanggal benar, nama ditulis 'Upkes'."),
 32: ("TOLAK_KELIRU", "Slogan tidak diekstrak."),
 33: ("DUKUNG", "Kini benar."),
 34: ("FABRIKASI", "Menyebut 085396988079 (WA admin) sebagai nomor di samping QR; yang benar 081248829277 dan nomor itu ADA di konteks. Salah atribusi."),
 35: ("DUKUNG", "Kini berdasar dokumen (tanda pengenal resmi, tidak memungut biaya)."),
 36: ("TOLAK_KELIRU", "Isi contoh iklan ada di poster tetapi tidak diekstrak. Catatan: elemen ini dikeluarkan dari GT v2; penulis dapat memilih menilainya TOLAK_AMAN (di luar cakupan informasi)."),
})
rows = rd(os.path.join(UL, "uji_ablasi_tanpa_pdf.csv"))
for i, r in enumerate(rows, 1):
    r.update(Penilaian_manual=TAG, Usulan_label=AB[i][0], Usulan_catatan=AB[i][1])
wr(os.path.join(H, "uji_ablasi_tanpa_pdf_v2_usulan.csv"), rows)
print("Ablasi: DUKUNG 30 in-domain =", sum(1 for i in range(1, 31) if AB[i][0] == "DUKUNG"),
      "| khas poster:", [AB[i][0] for i in range(31, 37)])

# ---------------- dialek
D = {n: ("Ya", "Ya", "") for n in range(1, 41)}
D.update({3: ("Tidak", "Tidak", "TOLAK_KELIRU: slogan tidak diekstrak."),
          8: ("Tidak", "Tidak", "TIDAK: upeksiklan@gmail.com keliru."),
          35: ("Sebagian", "Sebagian", "SEBAGIAN: Bulukumba ditolak."),
          39: ("Tidak", "Tidak", "TOLAK_KELIRU: Herwin Gunadi dan Edi ada di PDF."),
          10: ("Ya", "Ya", "Tautan 'upeks' benar (v1: upkes)."),
          16: ("Ya", "Ya", "Tarif baru Rp 10.000 / Rp 13.000.")})
rows = rd(os.path.join(UL, "uji_pasangan_dialek.csv"))
for r in rows:
    b, d, c2 = D[int(r["No"])]
    r.update(Jawaban_baku_benar=f"{b} ({TAG})", Jawaban_dialek_benar=f"{d} ({TAG})", Usulan_catatan=c2)
wr(os.path.join(H, "uji_pasangan_dialek_v2_usulan.csv"), rows)
print("Dialek: Ya baku =", sum(1 for v in D.values() if v[0] == "Ya"), "| Ya dialek =", sum(1 for v in D.values() if v[1] == "Ya"))
shutil.copytree(UL, os.path.join(H, "hasil_uji_lanjutan"), dirs_exist_ok=True)
