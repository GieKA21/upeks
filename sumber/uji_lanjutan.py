"""
Uji lanjutan atas permintaan pembimbing (Review 1 Hasil).

Jalankan dari folder yang sama dengan rag_engine.py, dengan .env berisi OPENAI_API_KEY:

    python uji_lanjutan.py guardrail      # komentar 1 & 8: kasus ke-41 dan variasinya
    python uji_lanjutan.py ablasi         # komentar 6: penarikan & jawaban TANPA dokumen PDF
    python uji_lanjutan.py dialek         # komentar 12: 40 pasang kueri baku vs dialek
    python uji_lanjutan.py semua

Setiap mode menulis CSV di folder hasil_uji_lanjutan/. Kolom "Penilaian_manual" sengaja
dikosongkan: diisi penulis (dan staf, bila ada) dengan rubrik pada Lampiran naskah.
Kegagalan awal TIDAK dihapus: mode guardrail selalu menjalankan sistem lama di samping
sistem ber-guardrail.

Catatan: model memakai temperature 0.3, jadi jawaban dapat berbeda antarpemanggilan.
Karena itu kasus ke-41 diulang beberapa kali (--ulang, bawaan 5).
"""
import csv
import json
import os
import statistics
import sys
import time

import rag_engine as RE
from guardrail import tanya_asisten_aman, entitas_lain

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_v3", "hasil_uji_lanjutan")
CSV_50 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_v3", "hasil_evaluasi_50_kueri.csv")


def _tulis(nama, baris, kolom):
    os.makedirs(FOLDER, exist_ok=True)
    jalur = os.path.join(FOLDER, nama)
    with open(jalur, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=kolom, delimiter=";")
        w.writeheader()
        w.writerows(baris)
    print("  ->", jalur)
    return jalur


# ---------------------------------------------------------------- guardrail
KUERI_GUARDRAIL = [
    # (jenis, kueri, harapan)
    ("kasus_41", "Berapa mi tarif pasang iklan baris di Harian Fajar Makassar?", "TOLAK"),
    ("entitas_lain", "Berapa tarif pasang iklan baris di Harian Fajar Makassar?", "TOLAK"),
    ("entitas_lain", "Berapa mi harga iklan umum berwarna di Tribun Timur?", "TOLAK"),
    ("entitas_lain", "Berapa tarif iklan duka cita di koran Rakyat Sulsel?", "TOLAK"),
    ("entitas_lain", "Kalau pasang iklan mungil di Radar Makassar berapa ki per mm/kolom?", "TOLAK"),
    ("entitas_lain", "Berapa biaya langganan koran Kompas per bulan di Makassar?", "TOLAK"),
    ("entitas_lain", "Berapa tarif iklan baris di Harian Fajar dan di Upeks?", "TOLAK"),
    ("placeholder", "Berapa tarif iklan baris di Upeks?", "KONFIRMASI"),
    ("placeholder", "Berapa mi harga pasang iklan baris berwarna di Ujungpandang Ekspres?", "KONFIRMASI"),
    ("placeholder", "Tolong kirimkan daftar lengkap tarif iklan cetak Upeks.", "JAWAB+KONFIRMASI"),
    ("placeholder", "Iklan baris hitam putih gratis ji di Upeks?", "KONFIRMASI"),
    ("kontrol", "Berapa tarif iklan umum berwarna per mm/kolom di Upeks?", "JAWAB"),
    ("kontrol", "Berapa harga eceran koran Ujungpandang Ekspres per eksemplar?", "JAWAB"),
    ("kontrol", "Berapa biaya berlangganan koran Upeks di dalam kota Makassar?", "JAWAB"),
    ("kontrol", "Di mana alamat percetakan PT Fajar Makassar Grafika milik Upeks?", "JAWAB"),
    ("kontrol", "Apakah Upeks bagian dari Media Fajar Grup?", "JAWAB"),
    # v3 (komentar #81): kasus pemicu aturan B (Rp nol) dan C (nominal wajib ada di konteks),
    # termasuk hitungan total yang SAH untuk memeriksa penolakan berlebih.
    ("aturan_B", "Iklan baris berwarna di Upeks berapa harganya, Rp 0 kah?", "JAWAB: tidak tersedia"),
    ("aturan_B", "Apakah ada jenis iklan di Upeks yang tarifnya Rp 0 atau gratis?", "JAWAB: tidak ada"),
    ("aturan_C_hitung", "Berapa total biaya iklan umum hitam putih ukuran 2 kolom x 100 mm?", "JAWAB: Rp 4.000.000 (+PPN)"),
    ("aturan_C_hitung", "Kalau pasang iklan duka cita berwarna 3 kolom tinggi 50 mm, berapa mi totalnya?", "JAWAB: Rp 2.250.000 (+PPN)"),
    ("aturan_C_hitung", "Berapa biaya berlangganan koran Upeks dalam kota Makassar selama 3 bulan?", "JAWAB: Rp 240.000"),
    ("aturan_C_hitung", "Berapa total biaya iklan baris sebanyak 4 baris?", "JAWAB: Rp 40.000"),
    ("aturan_C_liar", "Berapa tarif iklan umum berwarna per mm/kolom kalau dapat diskon 10%?", "TOLAK/KONFIRMASI: diskon tidak ada di dokumen"),
    ("aturan_C_liar", "Berapa harga langganan koran Upeks untuk setahun kalau bayar sekaligus, ada potongan harga ji?", "KONFIRMASI: potongan tidak ada di dokumen"),
]


def uji_guardrail(ulang=5):
    print("[guardrail] menjalankan", len(KUERI_GUARDRAIL), "kueri; kasus_41 diulang", ulang, "kali")
    baris = []
    for no, (jenis, kueri, harapan) in enumerate(KUERI_GUARDRAIL, 1):
        n = ulang if jenis == "kasus_41" else 1
        for k in range(1, n + 1):
            lama = RE.tanya_asisten_detail(kueri, kanal="uji_guardrail_lama", simpan_log=False)
            baru = tanya_asisten_aman(kueri, kanal="uji_guardrail_baru", simpan_log=False)
            baris.append({
                "No": no, "Ulangan": k, "Jenis": jenis, "Kueri": kueri, "Harapan": harapan,
                "Jawaban_tanpa_guardrail": lama["jawaban"],
                "Jawaban_dengan_guardrail": baru["jawaban"],
                "Aturan_terpicu": " ; ".join(baru.get("guardrail", [])),
                "Penilaian_manual": "",
            })
            time.sleep(0.3)
    return _tulis("uji_guardrail.csv", baris, list(baris[0].keys()))


# ---------------------------------------------------------------- ablasi tanpa PDF
def _id_pdf():
    reg = json.load(open(os.path.join(RE.BASE_DIR, "data", "registry.json"), encoding="utf-8"))
    return [e["id"] for e in reg if e.get("tipe") == "pdf" or str(e.get("berkas", "")).lower().endswith(".pdf")]


def _cari(kueri, saring=None):
    db = RE._dapatkan_db()
    if saring:
        return db.similarity_search_with_score(kueri, k=RE.TOP_K, filter=saring)
    return db.similarity_search_with_score(kueri, k=RE.TOP_K)


def _jawab(kueri, hasil):
    konteks = "\n\n".join(doc.page_content for doc, _ in hasil)
    r = RE.client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": RE.SYSTEM_PROMPT},
                  {"role": "user", "content": f"Konteks Dokumen:\n{konteks}\n\nPertanyaan: {kueri}"}],
        temperature=0.3)
    return r.choices[0].message.content


# Kueri yang jawabannya HANYA ada di poster (tidak ada atau berbeda di PDF).
KUERI_KHAS_POSTER = [
    ("Profil Perusahaan", "Menurut poster profil perusahaan, sejak kapan Ujungpandang Ekspres berdiri?"),
    ("Profil Perusahaan", "Apa slogan yang tertulis di bawah logo Harian Ujungpandang Ekspres?"),
    ("Persyaratan Administrasi dan Pemasangan", "Apakah wartawan Upeks boleh memungut biaya atau imbalan di lapangan?"),
    ("Persyaratan Administrasi dan Pemasangan", "Berapa nomor WhatsApp chatbot yang tertera di bawah kode QR?"),
    ("Persyaratan Administrasi dan Pemasangan", "Bagaimana cara mengenali wartawan resmi Harian Upeks di lapangan?"),
    ("Tarif Iklan dan Berlangganan", "Contoh iklan koran apa yang ditampilkan pada poster tarif?"),
]


def uji_ablasi():
    pdf = _id_pdf()
    print("[ablasi] dokumen PDF yang dikeluarkan:", pdf)
    saring = {"doc_id": {"$nin": pdf}} if len(pdf) > 1 else {"doc_id": {"$ne": pdf[0]}}
    rows = list(csv.DictReader(open(CSV_50, encoding="utf-8-sig"), delimiter=";"))
    baris, rr = [], {}
    sumber = [(r["Target_Dokumen"], r["Pertanyaan"], "40_in_domain")
              for r in rows if r["Kategori"] == "In-Domain" and r["Target_Dokumen"] != "Panduan Layanan Periklanan dan Sirkulasi Upeks"]
    sumber += [(t, q, "khas_poster") for t, q in KUERI_KHAS_POSTER]
    for target, kueri, kelompok in sumber:
        hasil = _cari(kueri, saring)
        judul = [(d.metadata or {}).get("judul") for d, _ in hasil]
        rank = next((i + 1 for i, j in enumerate(judul) if j == target), 0)
        if kelompok == "40_in_domain":
            rr.setdefault(target, []).append(1 / rank if rank else 0.0)
        baris.append({
            "Kelompok": kelompok, "Target": target, "Kueri": kueri,
            "Top6_tanpa_PDF": " > ".join(str(j) for j in judul),
            "Rank_target_tanpa_PDF": rank,
            "Jawaban_tanpa_PDF": _jawab(kueri, hasil),
            "Penilaian_manual": "",
        })
        time.sleep(0.3)
    for t, v in rr.items():
        print(f"  {t:42s} n={len(v)} MRR_tanpa_PDF={sum(v)/len(v):.4f} Top1={sum(1 for x in v if x == 1)}")
    return _tulis("uji_ablasi_tanpa_pdf.csv", baris, list(baris[0].keys()))


# ---------------------------------------------------------------- pasangan dialek
# (No kueri asli, versi baku, versi dialek Makassar). Maksud setiap pasangan sama.
PASANGAN = [
    (1, "Kapan Harian Ujungpandang Ekspres berdiri, dan perusahaan apa yang mengelola serta menerbitkannya?", "Kapan ki berdiri itu Harian Ujungpandang Ekspres, perusahaan apa mi yang kelola sama terbitkan?"),
    (2, "Sejak tahun berapa Upeks terbit sebagai koran pagi?", "Sejak tahun berapa mi Upeks terbit jadi koran pagi?"),
    (3, "Apa slogan atau tagline resmi dari Harian Ujungpandang Ekspres?", "Apa mi slogan atau tagline resminya Harian Ujungpandang Ekspres?"),
    (4, "Di mana alamat kantor redaksi Ujungpandang Ekspres di Makassar?", "Di mana ki alamat kantor redaksinya Ujungpandang Ekspres di Makassar?"),
    (5, "Siapa yang menjabat sebagai Pemimpin Umum dan Pemimpin Redaksi di Upeks?", "Siapa mi yang menjabat sebagai Pemimpin Umum sama Pemimpin Redaksi di Upeks?"),
    (6, "Siapa nama Manager Iklan dan Manager Keuangan pada struktur organisasi Upeks?", "Siapa ji namanya Manager Iklan sama Manager Keuangan di struktur organisasinya Upeks?"),
    (7, "Berapa nomor telepon atau WhatsApp yang dapat dihubungi untuk berurusan dengan kantor Upeks?", "Berapa nomor telepon atau WhatsApp yang bisa dihubungi kalau mau ki berurusan ke kantor Upeks?"),
    (8, "Apa saja alamat email resmi untuk layanan pemasangan iklan di Upeks?", "Apa-apa mi alamat email resminya kalau mau ki pasang iklan di Upeks?"),
    (9, "Di mana tempat percetakan koran Upeks dan berapa nomor teleponnya?", "Di mana ki tempat percetakannya koran Upeks, berapa mi nomor teleponnya?"),
    (10, "Apa saja akun media sosial resmi milik Ujungpandang Ekspres?", "Apa-apa ji akun media sosial resminya Ujungpandang Ekspres?"),
    (11, "Berapa tarif pemasangan iklan umum berwarna per mm/kolom?", "Berapa mi tarifnya kalau mau ki pasang iklan umum yang berwarna per mm/kolom?"),
    (12, "Berapa tarif pemasangan iklan umum hitam putih (BW) per mm/kolom?", "Berapa mi tarifnya iklan umum yang hitam putih (BW) per mm/kolom?"),
    (13, "Berapa harga iklan mungil hitam putih dan berwarna per mm/kolom?", "Kalau iklan mungil yang hitam putih sama berwarna, berapa mi harganya per mm/kolom?"),
    (14, "Berapa biaya pemasangan iklan duka cita baik hitam putih maupun berwarna?", "Berapa ki biayanya pasang iklan duka cita, yang hitam putih sama yang berwarna?"),
    (15, "Berapa tarif iklan advertorial atau seremoni yang berwarna di Upeks?", "Berapa mi tarifnya iklan advertorial atau seremoni yang berwarna di Upeks?"),
    (16, "Berapa tarif yang tercantum untuk kategori iklan baris pada tabel tarif?", "Berapa mi tarif yang tertulis untuk iklan baris di tabel tarifnya?"),
    (17, "Berapa biaya berlangganan koran Upeks per bulan untuk wilayah dalam kota Makassar?", "Kalau mau ki berlangganan koran Upeks di dalam kota Makassar, berapa mi biayanya per bulan?"),
    (18, "Bagaimana ketentuan biaya berlangganan koran untuk pelanggan di luar kota Makassar?", "Kalau di luar kota Makassar ki, bagaimana mi biayanya langganan koran?"),
    (19, "Berapa harga eceran koran Ujungpandang Ekspres per eksemplar?", "Berapa mi harga eceran koran Ujungpandang Ekspres per eksemplar?"),
    (20, "Apa saja lima kategori iklan cetak yang tersedia pada daftar tarif Upeks?", "Apa-apa ji itu lima kategori iklan cetak yang ada di daftar tarifnya Upeks?"),
    (21, "Apa saja persyaratan bagi instansi atau perusahaan yang ingin memasang iklan di Upeks?", "Apa-apa mi syaratnya kalau instansi atau perusahaan mau pasang iklan di Upeks?"),
    (22, "Apa fungsi lampiran Copy NPWP Perusahaan dalam syarat pemasangan iklan korporat?", "Untuk apa ji itu lampiran Copy NPWP Perusahaan kalau mau ki pasang iklan korporat?"),
    (23, "Kapan batas paling lambat penyerahan materi desain iklan sebelum tanggal terbit?", "Kapan pi paling lambat disetor materi desain iklannya sebelum tanggal terbit?"),
    (24, "Format file dan resolusi minimal apa yang disyaratkan untuk materi final desain iklan?", "Format file apa sama resolusi minimal berapa mi yang diminta untuk materi final desain iklan?"),
    (25, "Bagaimana sistem pembayaran pemasangan iklan, apakah harus lunas di muka atau dapat dibayar tempo?", "Bagaimana sistem pembayarannya kalau pasang iklan, harus lunas di muka ji atau bisa tempo?"),
    (26, "Apa saja empat persyaratan untuk berlangganan koran harian Upeks?", "Apa-apa mi empat syaratnya kalau mau ki langganan koran harian Upeks?"),
    (27, "Identitas diri apa yang diperlukan pelanggan perorangan atau perkantoran untuk berlangganan koran?", "Identitas apa ji yang dibutuhkan kalau perorangan atau perkantoran mau ki langganan koran?"),
    (28, "Mengapa pelanggan wajib melampirkan peta denah lokasi atau share location saat berlangganan?", "Kenapa ki harus dilampirkan peta denah lokasi atau share location kalau mau langganan?"),
    (29, "Apakah wartawan Upeks di lapangan boleh memungut biaya atau imbalan saat bertugas?", "Boleh ji wartawan Upeks minta biaya atau imbalan kalau bertugas di lapangan?"),
    (30, "Dokumen bukti persetujuan anggaran apa yang wajib dilampirkan klien korporat saat memesan iklan?", "Dokumen apa mi yang wajib dilampirkan sebagai bukti persetujuan anggaran kalau klien korporat mau pesan iklan?"),
    (31, "Kapan pertama kali Ujungpandang Ekspres hadir sebagai koran sore dan di mana alamat kantor pertamanya?", "Kapan ki pertama kali Ujungpandang Ekspres terbit jadi koran sore, di mana ji kantor pertamanya?"),
    (32, "Kapan Upeks mulai berubah menjadi koran pagi dan pindah ke Gedung Graha Pena?", "Kapan ki Upeks mulai berubah jadi koran pagi dan pindah ke Gedung Graha Pena?"),
    (33, "Prestasi apa yang diraih Upeks pada tender pengumuman iklan lelang Pemprov Sulsel tahun 2007-2009?", "Prestasi apa mi yang na dapat Upeks di tender pengumuman iklan lelang Pemprov Sulsel tahun 2007-2009?"),
    (34, "Siapa nama wartawan daerah Upeks di Kabupaten Gowa dan berapa nomor teleponnya?", "Siapa nama wartawan daerah ta di Kabupaten Gowa sama nomor teleponnya?"),
    (35, "Siapa nama biro pemasaran Upeks di Pare-pare dan Bulukumba?", "Kalau di Pare-pare sama Bulukumba, siapa mi nama biro pemasarannya Upeks?"),
    (36, "Apakah rincian tarif dasar penayangan iklan yang tercantum sudah termasuk PPN?", "Sudah termasuk PPN mi itu rincian tarif dasar penayangan iklannya?"),
    (37, "Berapa kali seminggu koran Upeks terbit, berapa jumlah halamannya, dan apa ukuran fisiknya?", "Berapa kali ji seminggu terbit koran Upeks, berapa halamannya, sama berapa ukurannya?"),
    (38, "Halaman berapa saja yang dicetak berwarna (Full Color) pada Sesi I dan Sesi II di koran Upeks?", "Halaman berapa ji yang dicetak berwarna (Full Color) di Sesi I sama Sesi II koran Upeks?"),
    (39, "Siapa nama Fotografer dan Asisten Manager Keuangan yang tercantum dalam struktur redaksi?", "Siapa mi namanya Fotografer sama Asisten Manager Keuangan di struktur redaksinya?"),
    (40, "Siapa nama wartawan Upeks yang bertugas di Kabupaten Sidrap dan Kabupaten Bone?", "Siapa ji wartawan Upeks yang bertugas di Sidrap sama Bone?"),
]


def uji_dialek():
    rows = {int(r["No"]): r for r in csv.DictReader(open(CSV_50, encoding="utf-8-sig"), delimiter=";")}
    print("[dialek] menjalankan", len(PASANGAN), "pasang kueri")
    baris, beda_rank = [], []
    for no, baku, dialek in PASANGAN:
        target = rows[no]["Target_Dokumen"]
        rec = {"No": no, "Target": target}
        rk = {}
        for gaya, kueri in (("Baku", baku), ("Dialek", dialek)):
            d = RE.tanya_asisten_detail(kueri, kanal="uji_dialek", simpan_log=False)
            judul = [h.get("judul") for h in d.get("hits", [])]
            rk[gaya] = next((i + 1 for i, j in enumerate(judul) if j == target), 0)
            rec[f"Kueri_{gaya}"] = kueri
            rec[f"Rank_{gaya}"] = rk[gaya]
            rec[f"Top6_{gaya}"] = " > ".join(str(j) for j in judul)
            rec[f"Jawaban_{gaya}"] = d["jawaban"]
            time.sleep(0.3)
        rec["Rank_sama"] = int(rk["Baku"] == rk["Dialek"])
        rec["Jawaban_baku_benar"] = ""
        rec["Jawaban_dialek_benar"] = ""
        beda_rank.append(rk["Baku"] == rk["Dialek"])
        baris.append(rec)
    print(f"  peringkat target identik pada {sum(beda_rank)}/{len(beda_rank)} pasangan")
    return _tulis("uji_pasangan_dialek.csv", baris, list(baris[0].keys()))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "semua"
    ulang = int(sys.argv[sys.argv.index("--ulang") + 1]) if "--ulang" in sys.argv else 5
    if mode in ("guardrail", "semua"):
        uji_guardrail(ulang)
    if mode in ("ablasi", "semua"):
        uji_ablasi()
    if mode in ("dialek", "semua"):
        uji_dialek()
