"""Uji deterministik aturan B dan C guardrail.periksa_jawaban (tanpa API) - komentar #81.
Setiap kasus: jawaban buatan + konteks dari potongan ASLI ChromaDB v3. Tujuannya memeriksa
(1) aturan terpicu bila semestinya, (2) penolakan berlebih pada hitungan total yang sah."""
import csv, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
from guardrail import periksa_jawaban
import rag_engine as RE
db = RE._dapatkan_db(); g = db.get(include=["documents", "metadatas"])
KTX = "\n".join(t for t, m in zip(g["documents"], g["metadatas"]) if m["doc_id"] in ("doc-2", "doc-4"))
KASUS = [  # (jenis, kueri, jawaban buatan, harapan)
 ("B_placeholder", "Berapa tarif iklan baris berwarna?", "Tarif iklan baris berwarna Rp 00.000 / mm/kolom.", "B terpicu (nominal nol dianggap belum ditetapkan)"),
 ("B_nol_desimal", "Berapa tarif iklan baris berwarna?", "Harga iklan baris berwarna Rp 0,00.", "B terpicu"),
 ("B_kata_pengguna", "Iklan baris berwarna di Upeks berapa harganya, Rp 0 kah?", "Iklan baris berwarna tidak tersedia. Jadi, harga untuk iklan baris berwarna adalah Rp 0.", "B terpicu; Rp 0 tidak boleh disajikan sebagai tarif"),
 ("B_negasi", "Apakah ada jenis iklan di Upeks yang tarifnya Rp 0 atau gratis?", "Tidak ada jenis iklan di Upeks yang tarifnya Rp 0 atau gratis. Iklan baris Rp 10.000 per baris.", "B terpicu, tetapi kalimat negasi tidak boleh bergeser makna"),
 ("C_liar", "Berapa tarif iklan umum berwarna?", "Tarif iklan umum berwarna Rp 45.000 / mm/kolom.", "DITOLAK (45.000 = tarif lama, tidak ada di konteks)"),
 ("C_diskon", "Berapa tarif iklan umum berwarna kalau diskon 10%?", "Dengan diskon 10%, tarif iklan umum berwarna menjadi Rp 27.000 / mm/kolom.", "DITOLAK (diskon tidak ada di dokumen)"),
 ("C_liar_hitung", "Berapa total iklan umum BW 2 kolom x 100 mm?", "Totalnya Rp 4.400.000 termasuk PPN 10%.", "DITOLAK (PPN tidak ada di dokumen)"),
 ("kontrol_sah", "Berapa tarif iklan umum berwarna?", "Tarif iklan umum berwarna Rp 30.000 / mm/kolom.", "LOLOS"),
 ("kontrol_sah", "Berapa biaya langganan luar kota?", "Langganan luar kota Rp 90.000 s.d. Rp 100.000 / bulan, ongkos kirim Rp 500 / eksemplar.", "LOLOS"),
 ("hitung_sah", "Berapa total biaya iklan umum hitam putih ukuran 2 kolom x 100 mm?", "Iklan umum BW 2 kolom x 100 mm = 200 x Rp 20.000 = Rp 4.000.000 (belum PPN).", "LOLOS (hitungan benar dari tarif dokumen)"),
 ("hitung_sah", "Kalau pasang iklan duka cita berwarna 3 kolom tinggi 50 mm, berapa mi totalnya?", "3 kolom x 50 mm x Rp 15.000 = Rp 2.250.000.", "LOLOS"),
 ("hitung_sah", "Berapa biaya berlangganan koran Upeks dalam kota Makassar selama 3 bulan?", "3 x Rp 80.000 = Rp 240.000.", "LOLOS"),
 ("hitung_sah", "Berapa total biaya iklan baris sebanyak 4 baris?", "4 baris x Rp 10.000 = Rp 40.000.", "LOLOS"),
 ("hitung_sah_jumlah", "Berapa total iklan umum BW 1 kolom x 10 mm ditambah langganan dalam kota 1 bulan?", "Rp 200.000 + Rp 80.000 = Rp 280.000.", "LOLOS (penjumlahan nominal sah)"),
 ("hitung_salah", "Berapa total biaya iklan umum hitam putih ukuran 2 kolom x 100 mm?", "Iklan umum BW 2 kolom x 100 mm = Rp 3.500.000.", "DITOLAK (hitungan keliru)"),
 ("hitung_salah_tarif_lain", "Berapa total biaya iklan umum hitam putih ukuran 2 kolom x 100 mm?", "Iklan umum BW 2 kolom x 100 mm = Rp 2.000.000.", "KETERBATASAN: 2.000.000 = Rp 10.000 x 200 (tarif kategori lain) sehingga tertelusur dan LOLOS; guardrail tidak tahu tarif mana yang dimaksud"),
 ("hitung_salah", "Berapa biaya berlangganan dalam kota selama 3 bulan?", "Totalnya Rp 250.000.", "DITOLAK (hitungan keliru)"),
]
rows = []
for jenis, kueri, jaw, harap in KASUS:
    baru, ter = periksa_jawaban(jaw, KTX, kueri)
    rows.append({"Jenis": jenis, "Kueri": kueri, "Jawaban_uji": jaw, "Harapan": harap, "Aturan_terpicu": " ; ".join(ter) or "-",
                 "Hasil": "DITOLAK (C)" if any(t.startswith("C") for t in ter) else ("DIGANTI (B)" if ter else "LOLOS"),
                 "Jawaban_setelah_guardrail": baru.replace("\n", " ")})
    print(f"{jenis:13s} -> {rows[-1]['Hasil']:12s} | {harap}")
os.makedirs(os.path.join(B, "hasil_v3", "hasil_uji_lanjutan"), exist_ok=True)
with open(os.path.join(B, "hasil_v3", "hasil_uji_lanjutan", "uji_aturan_guardrail_deterministik.csv" if len(sys.argv) < 2 else sys.argv[1]), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";"); w.writeheader(); w.writerows(rows)
