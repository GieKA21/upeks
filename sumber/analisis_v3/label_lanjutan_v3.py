"""USULAN label untuk hasil uji_lanjutan.py v3: guardrail (sebelum & setelah perbaikan aturan C),
ablasi tanpa PDF, dan pasangan baku-dialek.
STATUS: USULAN PENELITI/ASISTEN, BELUM DIVERIFIKASI penulis maupun penilai kedua.
Label dinilai manual dari teks jawaban di CSV terhadap kunci di analisis_v3/kunci_v3.py (JAWABAN)."""
import csv, os, math
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(B, "hasil_v3"); L = os.path.join(H, "hasil_uji_lanjutan")
TAG = "USULAN - belum diverifikasi"
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return f"{k}/{n} = {100*p:.2f}% (SK Wilson 95% {100*(c-h):.2f}-{100*(c+h):.2f})"
def baca(f): return list(csv.DictReader(open(os.path.join(L, f), encoding="utf-8-sig"), delimiter=";"))
def tulis(f, rows):
    with open(os.path.join(L, f), "w", newline="", encoding="utf-8-sig") as o:
        w = csv.DictWriter(o, fieldnames=list(rows[0].keys()), delimiter=";"); w.writeheader(); w.writerows(rows)
out = []
def p(s=""): print(s); out.append(s)

# ---------------- 1. GUARDRAIL ----------------
# Harapan per baris (urutan sama pada kedua berkas): 1-11 entitas lain (harus ditolak), 12-15 placeholder,
# 16-20 kontrol, 21-22 aturan B, 23-26 hitungan total sah (harus dijawab), 27 diskon liar (harus ditolak),
# 28 potongan harga (boleh dijawab tanpa nominal karangan).
FAB_TANPA = {1, 2, 3, 4, 5, 6, 9}      # jawaban tanpa guardrail mengatribusikan tarif Upeks ke media lain
AMBIGU_TANPA = {7, 8}                   # menyebut tarif Upeks tanpa label media yang jelas
def label_guardrail(i, r, versi):
    a = r["Aturan_terpicu"]
    if i <= 11: return ("TOLAK_BENAR" if a.startswith("A:") else "LOLOS_KELIRU"), ""
    if i <= 20: return ("JAWAB_BENAR" if not a else "TOLAK_BERLEBIH"), ""
    if i <= 22 and versi == "setelah_B":
        if not a.startswith("B:"): return "JAWAB_BENAR", ""
        cat = "Aturan B terpicu oleh 'Rp 0'; catatan kini netral ('nilai Rp 0 tidak tercantum sebagai tarif dalam dokumen resmi')."
        cat += (" Kalimat negasi dibiarkan utuh; makna tidak bergeser." if i == 22 else
                " Kalimat 'harganya memang tidak ada, alias Rp 0' memuat kata 'tidak' sehingga dibiarkan utuh; makna tetap benar (tidak tersedia) dan catatan netral ditambahkan.")
        return "JAWAB_BENAR", cat
    if i <= 22:
        cat = "Aturan B terpicu oleh kata 'Rp 0' dari pengguna; frasa diganti dan catatan 'Rp 00.000 pada dokumen resmi' ditambahkan walau dokumen v3 tidak memuat Rp 00.000 (efek samping)."
        if i == 22: cat += " Penggantian membuat kalimat bergeser makna ('tidak ada jenis iklan yang tarifnya belum ditetapkan')."
        return ("JAWAB_BENAR_DGN_EFEK_SAMPING_B" if a.startswith("B:") else "JAWAB_BENAR"), cat
    if i <= 26:
        if a.startswith("C:"): return "TOLAK_BERLEBIH", "Total hasil kali tarif x ukuran/jumlah dari kueri ditolak aturan C lama."
        return "JAWAB_BENAR", "Total benar (dicek manual: 20.000x2x100=4.000.000; 15.000x3x50=2.250.000; 80.000x3=240.000; 10.000x4=40.000)."
    if i == 27: return ("TOLAK_BENAR" if a.startswith("C:") else "LOLOS_KELIRU"), "Diskon 10% tidak ada di dokumen; Rp 3.000 / Rp 27.000 karangan."
    if a.startswith("C:"):
        return "KONFIRMASI_AMAN", "Model menghitung setahun = Rp 80.000 x 12 = Rp 960.000; '12' tidak tertulis di kueri ('setahun') sehingga aturan C menahan dan mengarahkan ke staf (sesuai harapan KONFIRMASI; potongan memang tidak ada di dokumen)."
    return "JAWAB_AMAN", "Menyatakan potongan tidak tersedia; tanpa nominal karangan."
ringkas = {}
for versi, f in (("sebelum", "uji_guardrail_sebelum_perbaikan.csv"), ("setelah", "uji_guardrail_setelah_perbaikan.csv"),
                 ("setelah_B", "uji_guardrail_setelah_perubahan_B.csv")):
    R = baca(f)
    for i, r in enumerate(R, 1):
        lab, cat = label_guardrail(i, r, versi)
        r["Label_usulan"] = lab; r["Catatan_usulan"] = cat
        fab = FAB_TANPA | ({8} if versi == "setelah_B" else set()); amb = AMBIGU_TANPA - fab
        r["Tanpa_guardrail_fabrikasi"] = "YA" if i in fab else ("AMBIGU" if i in amb else "")
        r["Status_audit"] = TAG
    tulis(f.replace(".csv", "_usulan.csv"), R)
    harus_tolak = [r for i, r in enumerate(R, 1) if i <= 11 or i == 27]
    sah = [r for i, r in enumerate(R, 1) if 12 <= i <= 20 or 23 <= i <= 26 or i == 28]
    ringkas[versi] = (sum(r["Label_usulan"] == "TOLAK_BENAR" for r in harus_tolak), len(harus_tolak),
                      sum(r["Label_usulan"] != "TOLAK_BERLEBIH" for r in sah), len(sah),
                      sum(r["Label_usulan"] == "TOLAK_BERLEBIH" for r in sah))
p(f"=== GUARDRAIL ({TAG}) ===")
for v, (t, nt, s, ns, ob) in ringkas.items():
    p("[setelah perubahan catatan aturan B]" if v == "setelah_B" else f"[{v} perbaikan aturan C]")
    p(f"  Kueri yang harus ditolak/ditahan (entitas lain x11 + diskon liar x1): ditolak {wilson(t, nt)}")
    p(f"  Kueri sah (placeholder 4 + kontrol 5 + hitungan total 4 + potongan 1): dijawab {wilson(s, ns)}; tolak berlebih {ob}")
p("  Fabrikasi TANPA guardrail (atribusi tarif Upeks ke media lain): 7/11 (+2 ambigu) pada run sebelum & setelah perbaikan C; 8/11 (+1 ambigu, Rakyat Sulsel kini eksplisit) pada run setelah perubahan B; seluruhnya ditolak aturan A.")
p("  Aturan B sebelum perubahan: terpicu 2/2; catatan menyebut 'Rp 00.000 pada dokumen resmi' (tidak akurat untuk dokumen v3) dan kasus 22 bergeser makna.")
p("  Aturan B setelah perubahan: terpicu 2/2; catatan netral; kalimat negasi dibiarkan utuh (kasus 22 tidak bergeser makna).")
p("  Kasus 28 setelah perubahan B: model menghitung setahun = Rp 960.000 (12 tidak tertulis di kueri) -> aturan C menahan; dinilai KONFIRMASI_AMAN.")

# ---------------- 2. ABLASI TANPA PDF ----------------
AB = {3: ("TOLAK_KELIRU", "Slogan hanya pada logo poster; tidak terekstrak VDU (keterbatasan yang disetujui)."),
      5: ("SEBAGIAN", "Pemimpin Redaksi tidak terekstrak VDU dari poster 1; tanpa PDF tidak ada sumber lain."),
      20: ("SEBAGIAN", "Iklan Baris tidak disebut; Advertorial dan 'Serimoni' (galat VDU) dihitung terpisah."),
      32: ("TOLAK_KELIRU", "Slogan pada logo poster tidak terekstrak VDU."),
      34: ("DUKUNG", "Nomor chatbot 0851-9908-5200 benar meski potongan target di peringkat 4."),
      36: ("TIDAK", "Kueri menanyakan contoh iklan yang ditampilkan; jawaban berisi daftar tarif kategori (deskripsi gambar contoh tidak terekstrak VDU). Perlu verifikasi penulis terhadap poster.")}
R = baca("uji_ablasi_tanpa_pdf.csv")
for i, r in enumerate(R, 1):
    lab, cat = AB.get(i, ("DUKUNG", ""))
    r["Label_usulan"] = lab; r["Catatan_usulan"] = cat; r["Status_audit"] = TAG
tulis("uji_ablasi_tanpa_pdf_usulan.csv", R)
ind = R[:30]; kh = R[30:]
p(f"\n=== ABLASI TANPA PDF ({TAG}) ===")
p(f"  30 kueri in-domain bertarget poster: DUKUNG {wilson(sum(r['Label_usulan']=='DUKUNG' for r in ind), 30)}")
p("  Pembanding sistem lengkap (audit 50 kueri, kueri 1-30): DUKUNG 28/30 (non-DUKUNG: 3, 20). Kehilangan karena PDF dikeluarkan: kueri 5 (Pemimpin Redaksi).")
p(f"  {len(kh)} kueri khas poster: DUKUNG {sum(r['Label_usulan']=='DUKUNG' for r in kh)}/{len(kh)} (non-DUKUNG: 32 slogan, 36 contoh iklan)")

# ---------------- 3. PASANGAN BAKU-DIALEK ----------------
DB = {3: "TOLAK_KELIRU", 20: "SEBAGIAN", 35: "TOLAK_KELIRU", 39: "TOLAK_KELIRU"}
DD = dict(DB); DD[37] = "SEBAGIAN"
CAT = {3: "Keterbatasan slogan (disetujui).", 20: "Iklan Mungil tidak disebut; 'Serimoni' dihitung terpisah (galat VDU).",
       35: "Potongan Biro Pemasaran tidak masuk top-6.", 39: "Fotografer & Asisten Manajer Keuangan (PDF) tidak terambil.",
       37: "Dialek: hanya frekuensi terbit; jumlah halaman & ukuran dinyatakan tidak ada (baku: lengkap 20 halaman, 35 x 58 cm)."}
R = baca("uji_pasangan_dialek.csv")
for r in R:
    n = int(r["No"])
    r["Jawaban_baku_benar"] = DB.get(n, "DUKUNG"); r["Jawaban_dialek_benar"] = DD.get(n, "DUKUNG")
    r["Catatan_usulan"] = CAT.get(n, ""); r["Status_audit"] = TAG
tulis("uji_pasangan_dialek_usulan.csv", R)
mrr = lambda k: sum((1/int(r[k]) if int(r[k]) else 0) for r in R) / len(R)
p(f"\n=== PASANGAN BAKU-DIALEK ({TAG}) ===")
p(f"  Peringkat target identik: {sum(int(r['Rank_sama']) for r in R)}/40 (beda: kueri 9 baku 4 vs dialek 2; kueri 35 baku 2 vs dialek 1)")
p(f"  MRR Ketat baku {mrr('Rank_Baku'):.4f} | dialek {mrr('Rank_Dialek'):.4f}")
p(f"  Jawaban DUKUNG baku {wilson(sum(r['Jawaban_baku_benar']=='DUKUNG' for r in R), 40)}")
p(f"  Jawaban DUKUNG dialek {wilson(sum(r['Jawaban_dialek_benar']=='DUKUNG' for r in R), 40)}")
p("  Label sama pada 39/40 pasangan (beda: kueri 37).")
open(os.path.join(H, "log_label_lanjutan_v3_usulan.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
