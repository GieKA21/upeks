# Protokol Anotasi Ground Truth v3 (14 Desember 2026) — DRAF

Status: DRAF, ditranskripsi asisten langsung dari citra poster baru; wajib diperiksa penulis.

Sumber: poster baru `data/images/1.png`, `2.png`, `3.png` (salinan dari
`D:\insyallah  S.KOM\proposal\Judul ke 3\project terbaru hasil\data\1-3.png`, 14 Des 2026).
GT v1/v2 dan seluruh hasil lama dipindahkan ke `_arsip_lama_2026-12-14/` di akar repo.

## Aturan cakupan (sama dengan v2)
1. Ditranskripsi: seluruh teks informasi layanan Upeks pada poster, termasuk kepala surat dan
   slogan, judul, paragraf, tabel tarif, keterangan jenis iklan, kotak kontak, struktur
   organisasi, nomor WA di bawah kode QR, dan kaki halaman.
2. Dikeluarkan: contoh materi iklan pihak lain yang ditempel di poster beserta judul bingkai dan
   keterangannya. Pada v3 hanya di poster 2: bingkai "Contoh Iklan di Koran" (advertorial
   Bappeda Kota Makassar, edisi 30 November 2026, hlm. 2).
3. Kode QR, ikon, logo grafis, dan dekorasi tanpa teks tidak ditranskripsi.
4. Penulisan istilah mengikuti poster (mis. "MANAJER", "Seremoni", "H. Abdul Jabbar").

## Perubahan isi poster v3 dibanding v2
- Poster 1: tanggal berdiri 12 Juni 2000 (sebelumnya 9 Oktober 2013); PT Ujungpandang Intermedia
  Makassar dan PT Portal Upeks Indonesia dihapus; kini pengelola PT Ujungpandang Ekspres Harian
  Bisnis dan penerbit PT Fajar Ujungpandang Intermedia (Fajar Group); tambahan WhatsApp Chatbot
  0851-9908-5200; email iklan kedua upeksiklan@gmail.com; website www.upeks.co.id; jabatan
  "Manajer"; alamat "Graha Pena Fajar Makassar".
- Poster 2: Iklan Umum Rp 20.000 (BW) / Rp 30.000 (FC); Iklan Baris Rp 10.000 per baris, berwarna
  tidak tersedia; blok baru "Keterangan Jenis Iklan" dan "Cara hitung ... belum termasuk PPN";
  langganan luar kota Rp 90.000 s.d. Rp 100.000 + ongkos kirim Rp 500/eksemplar; contoh iklan
  website diganti contoh iklan koran (dikeluarkan dari GT).
- Poster 3: WA Admin menjadi WA Kantor; tambahan WhatsApp Chatbot; email gmail diperbaiki;
  ajakan chatbot "pindai kode QR"; nomor di bawah QR 0851-9908-5200.
- Semua poster: kaki halaman memuat WA Kantor, Chatbot WA, dan web www.upeks.co.id.
- PDF: `Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf` menggantikan `SOP TERBARU.pdf`.

## Evaluasi tingkat butir
`analisis_v3/butir_poster_v3.py` -> `hasil_v3/ground_truth/butir_poster_v3_draf.csv`.
Kriteria sama dengan v2. Nilai kolom "Benar" adalah USULAN asisten.

## Verifikasi 14 Des 2026
GT dicocokkan kata demi kata dengan teks acuan resmi poster. Perbaikan: baris "Tabel Tarif Iklan:" dihapus dari 2_gt.txt (bukan teks poster). Kepala logo dan slogan tetap ditranskripsi sesuai aturan v2.
