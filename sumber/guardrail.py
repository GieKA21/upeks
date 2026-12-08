"""
Pengaman deterministik (guardrail) untuk jawaban Cbot Upeks.

Lapisan ini bekerja DI LUAR model bahasa, sehingga hasilnya tidak bergantung pada
kepatuhan LLM terhadap system prompt. Ada tiga aturan:

  A. Entitas lain   : kueri yang menyebut media/perusahaan lain (mis. Harian Fajar,
                      Tribun Timur, RCTI) langsung ditolak sebelum LLM dipanggil.
  B. Placeholder    : nominal bernilai nol (Rp 00.000, Rp 0,00, Rp 0) pada jawaban
                      tidak boleh disajikan sebagai tarif; diganti keterangan
                      "belum ditetapkan, perlu konfirmasi staf".
  C. Nominal liar   : setiap nominal Rupiah pada jawaban harus ada di potongan konteks
                      yang ditarik. Jika ada satu saja yang tidak ada, seluruh jawaban
                      diganti respons "perlu konfirmasi staf".

Pemakaian:
    from guardrail import tanya_asisten_aman
    detail = tanya_asisten_aman("Berapa tarif iklan baris di Harian Fajar?", kanal="web")
    print(detail["jawaban"], detail["guardrail"])

Berkas ini diletakkan di folder yang sama dengan rag_engine.py.
"""
import re

from rag_engine import tanya_asisten_detail, catat_log

KONTAK_STAF = "(0411) 457457 / 085396988079"

# Frasa milik Upeks sendiri yang memuat kata "Fajar" dan TIDAK boleh memicu aturan A.
PENGECUALIAN = [
    "fajar graha pena", "graha pena", "fajar makassar grafika", "media fajar grup",
    "media fajar group", "fajar grup", "fajar group",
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


def periksa_jawaban(jawaban, konteks):
    """Terapkan aturan B dan C. Kembalikan (jawaban_baru, daftar_aturan_terpicu)."""
    terpicu = []
    nilai_konteks = {v for _, v in nominal(konteks)}
    liar = [t for t, v in nominal(jawaban) if v != 0 and v not in nilai_konteks]
    if liar:
        terpicu.append("C:nominal_tidak_ada_di_konteks=" + "|".join(liar))
        return (f"Mohon maaf, Cbot Upeks belum dapat memastikan nominal tersebut dari dokumen "
                f"resmi. Silakan konfirmasi langsung ke staf Divisi Iklan melalui {KONTAK_STAF}.",
                terpicu)
    if any(v == 0 for _, v in nominal(jawaban)):
        terpicu.append("B:placeholder_nol")
        jawaban = re.sub(
            r"Rp\.?\s*0[0.,]*0*\b(?:\s*/\s*mm\s*/\s*kolom)?",
            "belum ditetapkan pada dokumen resmi (perlu konfirmasi staf)",
            jawaban, flags=re.I)
        jawaban += (f"\n\nCatatan: tarif yang tertulis Rp 00.000 pada dokumen resmi belum "
                    f"ditetapkan. Silakan konfirmasi ke staf Divisi Iklan melalui {KONTAK_STAF}.")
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
    jawaban, terpicu = periksa_jawaban(detail["jawaban"], konteks)
    detail["jawaban_asli"] = detail["jawaban"]
    detail["jawaban"] = jawaban
    detail["guardrail"] = terpicu
    if simpan_log:
        catat_log(detail)
    return detail
