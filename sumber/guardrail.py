"""
Pengaman deterministik (guardrail) untuk jawaban Cbot Upeks.

Lapisan ini bekerja DI LUAR model bahasa, sehingga hasilnya tidak bergantung pada
kepatuhan LLM terhadap system prompt. Ada tiga aturan:

  A. Entitas lain   : kueri yang menyebut media/perusahaan lain (mis. Harian Fajar,
                      Tribun Timur, RCTI) langsung ditolak sebelum LLM dipanggil.
  B. Nilai nol      : nominal bernilai nol (Rp 00.000, Rp 0,00, Rp 0) pada jawaban
                      tidak boleh disajikan sebagai tarif; diganti keterangan
                      "tidak tercantum dalam dokumen resmi". Perubahan v3 (14 Des 2026):
                      kalimat yang menyangkal (tidak/bukan/tanpa ...) dibiarkan utuh
                      agar maknanya tidak bergeser, dan catatan penutup dibuat netral
                      (tidak lagi menyebut "Rp 00.000 pada dokumen resmi").
  C. Nominal liar   : setiap nominal Rupiah pada jawaban harus ada di potongan konteks
                      yang ditarik, ATAU merupakan hasil hitung sederhana yang dapat
                      ditelusuri (perbaikan v3, 14 Des 2026): nominal konteks dikali
                      SEMUA angka yang disebut pada KUERI (mis. kolom x mm, baris, bulan);
                      hasil antara diterima hanya bila total itu tertulis di jawaban; atau
                      jumlah dari dua-tiga nominal sah pada jawaban. Jika ada satu saja
                      yang tidak tertelusur, seluruh jawaban diganti respons "perlu
                      konfirmasi staf".

Pemakaian:
    from guardrail import tanya_asisten_aman
    detail = tanya_asisten_aman("Berapa tarif iklan baris di Harian Fajar?", kanal="web")
    print(detail["jawaban"], detail["guardrail"])

Berkas ini diletakkan di folder yang sama dengan rag_engine.py.
"""
import re
from itertools import combinations

from rag_engine import tanya_asisten_detail, catat_log

KONTAK_STAF = "(0411) 457457 / 085396988079"

# Frasa milik Upeks sendiri yang memuat kata "Fajar" dan TIDAK boleh memicu aturan A.
PENGECUALIAN = [
    "fajar graha pena", "graha pena", "fajar makassar grafika", "media fajar grup",
    "media fajar group", "fajar grup", "fajar group",
    "fajar ujungpandang",  # PT Fajar Ujungpandang Intermedia = penerbit Upeks (celah ditemukan saat uji WA produksi, 14 Des 2026)
]
MEDIA_LAIN = [
    "fajar", "tribun", "tribun timur", "kompas", "radar makassar", "rakyat sulsel",
    "berita kota", "sindo", "jawa pos", "jawapos", "republika", "detik", "antara",
    "rcti", "sctv", "indosiar", "trans7", "trans 7", "trans tv", "metro tv", "tvri",
    "tvone", "tv one", "kompas tv", "inews", "mnc", "celebes", "pedoman rakyat",
]
NAMA_SENDIRI = {"upeks", "ujungpandang", "ujung", "bisnis", "ini", "kalian", "kamu",
                "anda", "ta", "kita", "kami"}
POLA_MEDIA_UMUM = re.compile(
    r"\b(?:di|pada|milik|dari|untuk|ke)\s+(?:harian|koran|surat kabar|stasiun televisi|"
    r"televisi|tv|radio|majalah|media|portal)\s+([a-z][\w-]*)", re.I)
POLA_RUPIAH = re.compile(r"Rp\.?\s*([\d][\d.,]*)", re.I)


def entitas_lain(kueri):
    """Kembalikan nama entitas lain yang disebut kueri, atau None."""
    q = " " + (kueri or "").lower() + " "
    for f in PENGECUALIAN:
        q = q.replace(f, " ")
    for nama in MEDIA_LAIN:
        if re.search(r"\b" + re.escape(nama) + r"\b", q):
            return nama
    m = POLA_MEDIA_UMUM.search(q)
    if m and m.group(1).lower() not in NAMA_SENDIRI:
        return m.group(1)
    return None


def _nilai(teks_angka):
    """'36.000' -> 36000, '0,00' -> 0, '00.000' -> 0."""
    bagian = re.split(r",(?=\d{1,2}\b)", teks_angka)[0]  # buang desimal ',00'
    digit = re.sub(r"\D", "", bagian)
    return int(digit) if digit else 0


def nominal(teks):
    return [(m.group(0), _nilai(m.group(1))) for m in POLA_RUPIAH.finditer(teks or "")]


POLA_ANGKA_KUERI = re.compile(r"(?<![\w.,])(\d{1,4})(?![\d.,]\d)")
BATAS_PENGALI = 3  # paling banyak tiga angka kueri dikalikan (mis. kolom x mm x jumlah terbit)


def angka_kueri(kueri):
    """Angka bulat kecil yang disebut pengguna (kolom, mm, baris, bulan, eksemplar)."""
    return sorted({int(a) for a in POLA_ANGKA_KUERI.findall(kueri or "") if 0 < int(a) <= 5000})


def nilai_tertelusur(nilai_konteks, kueri, nilai_jawaban=()):
    """Nominal konteks, hasil kalinya dengan SEMUA angka kueri (total), dan - hanya bila total
    itu memang tertulis di jawaban - hasil antara (kali dengan sebagian angka kueri)."""
    sah = set(nilai_konteks)
    angka = angka_kueri(kueri)[:BATAS_PENGALI + 1]
    if not angka:
        return sah
    penuh = 1
    for a in angka:
        penuh *= a
    antara = set()
    for r in range(1, len(angka)):
        for kombinasi in combinations(angka, r):
            hasil = 1
            for a in kombinasi:
                hasil *= a
            antara.add(hasil)
    jawaban = set(nilai_jawaban)
    for v in nilai_konteks:
        sah.add(v * penuh)
        if v * penuh in jawaban:
            sah.update(v * m for m in antara)
    return sah


POLA_NOL = re.compile(r"Rp\.?\s*0[0.,]*0*\b(?:\s*/\s*mm\s*/\s*kolom)?", re.I)
POLA_NEGASI = re.compile(r"\b(tidak|tak|bukan|tanpa)\b", re.I)


def _ganti_nol(m):
    """Aturan B: ganti 'Rp 0' yang disajikan sebagai tarif; biarkan bila kalimatnya menyangkal."""
    teks = m.string
    awal = max(teks.rfind(c, 0, m.start()) for c in ".!?\n") + 1
    if POLA_NEGASI.search(teks[awal:m.start()]):
        return m.group(0)
    return "tidak tercantum dalam dokumen resmi (perlu konfirmasi staf)"


def periksa_jawaban(jawaban, konteks, kueri=""):
    """Terapkan aturan B dan C. Kembalikan (jawaban_baru, daftar_aturan_terpicu)."""
    terpicu = []
    nilai_konteks = {v for _, v in nominal(konteks) if v != 0}
    nilai_jawaban = [v for _, v in nominal(jawaban) if v != 0]
    sah = nilai_tertelusur(nilai_konteks, kueri, nilai_jawaban)
    # penjumlahan: total dari 2-3 nominal sah yang juga tertulis di jawaban
    dasar = sorted({v for v in nilai_jawaban if v in sah})
    for r in (2, 3):
        for kombinasi in combinations(dasar, r):
            sah.add(sum(kombinasi))
    liar = [t for t, v in nominal(jawaban) if v != 0 and v not in sah]
    if liar:
        terpicu.append("C:nominal_tidak_ada_di_konteks=" + "|".join(liar))
        return (f"Mohon maaf, Cbot Upeks belum dapat memastikan nominal tersebut dari dokumen "
                f"resmi. Silakan konfirmasi langsung ke staf Divisi Iklan melalui {KONTAK_STAF}.",
                terpicu)
    if any(v == 0 for _, v in nominal(jawaban)):
        terpicu.append("B:placeholder_nol")
        jawaban = POLA_NOL.sub(_ganti_nol, jawaban)
        jawaban += (f"\n\nCatatan: nilai Rp 0 tidak tercantum sebagai tarif dalam dokumen resmi. "
                    f"Silakan konfirmasi ke staf Divisi Iklan melalui {KONTAK_STAF}.")
    return jawaban, terpicu


def tanya_asisten_aman(pertanyaan, kanal="web", simpan_log=True):
    """Pengganti tanya_asisten_detail dengan tiga aturan pengaman."""
    nama = entitas_lain(pertanyaan)
    if nama:
        detail = {
            "jawaban": (f"Mohon maaf, Cbot Upeks hanya melayani informasi PT Ujungpandang "
                        f"Ekspres Harian Bisnis, sehingga tidak memiliki data mengenai "
                        f"\"{nama.title()}\"."),
            "galat": False, "kanal": kanal, "pertanyaan": pertanyaan, "hasil": [], "hits": [],
            "latensi": {"total": 0.0, "retrieval": 0.0, "generasi": 0.0},
            "guardrail": ["A:entitas_lain=" + nama],
        }
        if simpan_log:
            catat_log(detail)
        return detail
    detail = tanya_asisten_detail(pertanyaan, kanal=kanal, simpan_log=False)
    konteks = "\n".join(h.get("teks", "") for h in detail.get("hits", []))
    jawaban, terpicu = periksa_jawaban(detail["jawaban"], konteks, pertanyaan)
    detail["jawaban_asli"] = detail["jawaban"]
    detail["jawaban"] = jawaban
    detail["guardrail"] = terpicu
    if simpan_log:
        catat_log(detail)
    return detail
