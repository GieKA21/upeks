"""Membuat HTML lembar verifikasi perusahaan v3.1 (Bagian A: butir poster GT v3; Bagian B: 50 kueri x 3 kanal;
Bagian C: konfirmasi dokumen dan kesimpulan). HTML dikonversi ke .docx/.pdf oleh Word (buat_lembar_verifikasi_perusahaan_v3_1.ps1).
Hanya kueri uji resmi; pesan WA di luar kueri uji tidak dimuat."""
import csv, json, sys, html
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
S = Path(__file__).resolve().parent.parent
keluar = Path(sys.argv[1])
e = lambda s: html.escape(str(s)).replace("\n", "<br>")
NAMA = {"DUKUNG": "Didukung", "SEBAGIAN": "Jawaban sebagian", "TIDAK": "Tidak didukung", "TOLAK_KELIRU": "Penolakan keliru",
        "TOLAK_AMAN": "Penolakan aman", "FABRIKASI": "Fabrikasi"}
butir = list(csv.DictReader(open(S / "hasil_v3/ground_truth/butir_poster_v3_draf.csv", encoding="utf-8-sig"), delimiter=";"))
rows = json.load(open(S / "hasil_v3_1/verifikasi_label_v3_1_data.json", encoding="utf-8"))
kotak = "&#9744;"
h = ["""<html><head><meta charset="utf-8"><style>
@page Section1 {size:841.9pt 595.3pt; mso-page-orientation:landscape; margin:36pt 36pt 36pt 36pt;}
div.Section1 {page:Section1;}
body {font-family:Calibri; font-size:9pt;}
h1 {font-size:14pt; text-align:center; margin:0;} h2 {font-size:11pt; margin:10pt 0 4pt 0;}
p {margin:3pt 0;} table {border-collapse:collapse; width:100%;}
td, th {border:0.5pt solid #777; padding:2pt 3pt; vertical-align:top; font-size:8pt;}
th {background:#D9E2F3;} .q td {background:#F2F2F2;} .c {text-align:center;}
</style></head><body><div class="Section1">""",
 "<h1>LEMBAR VERIFIKASI HASIL PENGUJIAN SISTEM (v3.1)</h1>",
 "<p style='text-align:center'><i>Sistem Chatbot Question Answering untuk Layanan Informasi Periklanan dan Sirkulasi pada PT Ujungpandang Ekspres Harian Bisnis Berbasis Visual Document Understanding dan Retrieval-Augmented Generation</i></p>",
 "<p>Peneliti: M. Syfa Alifisra Ibrahim (NIM 60200122120), Teknik Informatika UIN Alauddin Makassar</p>",
 "<p>Kepada Yth. Ibrahim, S.E., Manajer Sirkulasi PT Ujungpandang Ekspres Harian Bisnis</p>",
 "<h2>Petunjuk pengisian</h2>",
 f"<p>Lembar ini berisi hasil pengujian sistem versi 3.1 (data poster dan Panduan Layanan versi 14 Desember 2026) yang telah dipra-audit oleh peneliti. "
 f"Mohon Bapak memeriksa setiap baris dengan membandingkannya terhadap poster dan dokumen resmi perusahaan, lalu memberi tanda centang (&#10003;) pada kolom "
 f"Setuju/Sesuai atau Tidak, dan menuliskan koreksi pada kolom Catatan bila diperlukan.</p>",
 f"<p>Bagian A memuat {len(butir)} butir informasi poster beserta nilai hasil ekstraksi sistem (VDU). Bagian B memuat 50 pertanyaan uji; setiap pertanyaan "
 "dijawab oleh tiga kanal: purwarupa (Python), website (dengan pengaman/guardrail), dan WhatsApp. Bagian C memuat konfirmasi dokumen yang berlaku, "
 "catatan beda pendapat, kesimpulan, dan tanda tangan.</p>",
 "<p>Keterangan label pada Bagian B: <b>Didukung</b> = jawaban benar dan sesuai dokumen; <b>Jawaban sebagian</b> = hanya sebagian jawaban benar; "
 "<b>Tidak didukung</b> = jawaban memuat klaim yang tidak sesuai dokumen; <b>Penolakan keliru</b> = sistem menolak padahal informasi tersedia; "
 "<b>Penolakan aman</b> = sistem menolak pertanyaan di luar cakupan dokumen; <b>Fabrikasi</b> = sistem mengarang informasi yang tidak ada di dokumen.</p>",
 f"<h2>A. Verifikasi {len(butir)} Butir Informasi Poster</h2>",
 "<table><tr><th>No</th><th>Poster</th><th>Butir</th><th>Nilai pada poster</th><th>Nilai hasil ekstraksi sistem</th><th>Penilaian usulan peneliti</th><th>Sesuai</th><th>Tidak sesuai</th><th>Koreksi / catatan</th></tr>"]
for i, b in enumerate(butir, 1):
    h.append(f"<tr><td class=c>{i}</td><td>{e(b['Poster'])}</td><td>{e(b['Kelompok'] + ': ' + b['Butir'])}</td><td>{e(b['Nilai pada poster'])}</td>"
             f"<td>{e(b['Nilai hasil ekstraksi'])}</td><td>{'Benar' if b['Benar'] == '1' else 'Salah'}</td><td class=c>{kotak}</td><td class=c>{kotak}</td><td style='width:110pt'></td></tr>")
h.append("</table>")
h.append("<h2 style='page-break-before:always'>B. Verifikasi 50 Jawaban Sistem pada Tiga Kanal</h2>")
h.append("<table><tr><th style='width:22pt'>No</th><th style='width:70pt'>Kanal</th><th>Jawaban sistem</th><th style='width:62pt'>Label usulan peneliti</th><th style='width:30pt'>Setuju</th><th style='width:30pt'>Tidak</th><th style='width:110pt'>Catatan</th></tr>")
KANAL = [("Purwarupa v3.1", 6, 7), ("Website (guardrail v7)", 9, 10), ("WhatsApp", 12, 13)]
for r in rows:
    h.append(f"<tr class=q><td class=c rowspan=4><b>{r[0]}</b></td><td colspan=6><b>{e(r[1])}</b> | <b>Pertanyaan:</b> {e(r[4])}<br><b>Kunci jawaban:</b> {e(r[5])}</td></tr>")
    for nama, j, l in KANAL:
        h.append(f"<tr><td>{nama}</td><td>{e(r[j])}</td><td>{NAMA[r[l]]}</td><td class=c>{kotak}</td><td class=c>{kotak}</td><td></td></tr>")
h.append("</table>")
garis = "<tr><td style='height:20pt'></td><td></td><td></td></tr>" * 6
h += ["<h2 style='page-break-before:always'>C. Konfirmasi, Catatan Beda Pendapat, dan Kesimpulan</h2>",
      "<p><b>1. Dokumen yang berlaku.</b> Poster layanan periklanan dan sirkulasi (3 lembar) serta <i>Panduan Layanan Periklanan dan Sirkulasi Upeks</i> (PDF) versi 14 Desember 2026 yang dipakai dalam pengujian ini adalah versi resmi yang berlaku di perusahaan:</p>",
      f"<p style='margin-left:20pt'>{kotak} Ya &nbsp;&nbsp;&nbsp; {kotak} Tidak, keterangan: ..........................................................................................................</p>",
      "<p><b>2. Butir yang berbeda pendapat dan keputusannya.</b></p>",
      "<table><tr><th style='width:90pt'>Bagian / No.</th><th>Penilaian peneliti dan koreksi verifikator</th><th style='width:200pt'>Keputusan akhir</th></tr>" + garis + "</table>",
      "<p><b>3. Kesimpulan verifikasi.</b></p>",
      f"<p style='margin-left:20pt'>{kotak} Hasil pengujian sesuai tanpa perubahan.<br>{kotak} Hasil pengujian sesuai dengan perbaikan sebagaimana dicatat pada Bagian A, B, dan C.2.<br>{kotak} Hasil pengujian tidak sesuai dan perlu diuji ulang.</p>",
      "<p><b>4. Identitas verifikator.</b></p>",
      "<table style='width:60%'><tr><td style='width:120pt'>Nama</td><td>Ibrahim, S.E.</td></tr><tr><td>Jabatan</td><td>Manajer Sirkulasi, PT Ujungpandang Ekspres Harian Bisnis</td></tr>"
      "<tr><td>Tanggal verifikasi</td><td></td></tr><tr><td>Tempat</td><td></td></tr><tr><td style='height:60pt'>Tanda tangan dan stempel perusahaan</td><td></td></tr></table>",
      "<p>Peneliti: M. Syfa Alifisra Ibrahim (NIM 60200122120)</p>", "</div></body></html>"]
keluar.write_text("\n".join(h), encoding="utf-8")
print("butir:", len(butir), "kueri:", len(rows))
