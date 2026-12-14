"""Kunci jawaban v3 (data baru 14 Des 2026) untuk 50 kueri uji.
JAWABAN : kunci jawaban lengkap (bahan audit manual).
COCOK   : penanda potongan pemuat jawaban (answer-bearing) untuk MRR Longgar. Setiap butir daftar
          adalah alternatif; alternatif berupa tuple berarti SEMUA frasa harus ada di potongan yang
          sama. Pencocokan huruf kecil pada teks potongan.
Sumber kunci: poster 1-3 baru dan Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf."""
P1, P2, P3 = "Profil Perusahaan", "Tarif Iklan dan Berlangganan", "Persyaratan Administrasi dan Pemasangan"
PDF = "Panduan Layanan Periklanan dan Sirkulasi Upeks"
JAWABAN = {
 1: "12 Juni 2000 (awalnya koran sore Harian Sore Ujungpandang Ekspres); dikelola PT Ujungpandang Ekspres Harian Bisnis, diterbitkan PT Fajar Ujungpandang Intermedia (Fajar Group)",
 2: "Tahun 2001",
 3: "Bacaan Pebisnis Sukses (hanya pada logo poster; tidak terekstrak VDU, tidak ada di PDF) - keterbatasan",
 4: "Graha Pena Fajar Makassar Lt. III, Jl. Urip Sumoharjo No. 20, Makassar 90231",
 5: "Pemimpin Umum: Buyung Maksum; Pemimpin Redaksi: H. Abdul Jabbar",
 6: "Manajer Iklan: Rusli Siri; Manajer Keuangan: Fitriyanti Solong",
 7: "(0411) 457457 / 085396988079 (WA kantor); tambahan sah: WA Chatbot 0851-9908-5200",
 8: "upeksiklan@yahoo.co.id dan upeksiklan@gmail.com",
 9: "PT Fajar Makassar Grafika, Jalan Pattene Raya No. 1 Makassar; Telp. 0411 8955360 / 085102238913",
 10: "Website www.upeks.co.id; YouTube @upekscoid5033; TikTok @upeks.co.id; Instagram upeks.co.id; Facebook upekscoid",
 11: "Rp 30.000 / mm/kolom",
 12: "Rp 20.000 / mm/kolom",
 13: "BW Rp 10.000 / mm/kolom; FC Rp 15.000 / mm/kolom",
 14: "BW Rp 10.000 / mm/kolom; FC Rp 15.000 / mm/kolom",
 15: "Rp 16.000 / mm/kolom",
 16: "Rp 10.000 per baris; versi berwarna tidak tersedia",
 17: "Rp 80.000 / bulan",
 18: "Rp 90.000 s.d. Rp 100.000 / bulan per pelanggan (tergantung daerah), belum termasuk ongkos kirim Rp 500 / eksemplar; hubungi agen daerah",
 19: "Rp 4.000 / eksemplar",
 20: "Iklan Umum, Iklan Mungil, Iklan Duka Cita, Advertorial / Seremoni, Iklan Baris",
 21: "FPI berstempel perusahaan pemasang; Copy NPWP; SPK/PO; Materi final (PDF/TIFF/JPG min. 300dpi, maks. H-2); Bukti transfer (Full Payment di muka, kecuali instansi bertempo)",
 22: "Untuk keperluan penerbitan Faktur Pajak standar",
 23: "Maksimal H-2 sebelum tanggal terbit",
 24: "High Resolution PDF/TIFF/JPG minimal 300dpi",
 25: "Full Payment di muka, kecuali instansi yang memiliki kesepakatan tempo pembayaran khusus",
 26: "Formulir berlangganan; identitas diri; peta/denah lokasi; pembayaran awal lunas bulan pertama",
 27: "Fotokopi KTP (perorangan) atau ID Card/Name Card (perkantoran)",
 28: "Untuk mempermudah loper koran dalam pengantaran harian",
 29: "Tidak; wartawan bertugas dengan tanda pengenal resmi dan tidak memungut biaya atau imbalan apa pun",
 30: "Surat Perintah Kerja (SPK) / Purchase Order (PO)",
 31: "12 Juni 2000; Ruko Jl. Abd. Sirua No. 334 Makassar",
 32: "Koran pagi sejak 2001; pindah ke Graha Pena Lt. 3 pada 22 Agustus 2007",
 33: "Memenangkan tender koran Pemprov Sulsel tiga kali berturut-turut (2007-2009); 2007 pemenang tender pertama",
 34: "Samsofian, 082192145845",
 35: "Pare-pare: Syahruddin; Bulukumba: H. Asparwandi",
 36: "Belum termasuk PPN",
 37: "6 kali seminggu; 8 hingga 12 halaman per edisi, tergantung banyaknya iklan (20 halaman = jumlah halaman masa sebelumnya); Broadsheet 35 x 58 cm",
 38: "Sesi I: hlm 1, 3, 10, 12; Sesi II: hlm 13, 15, 18, 20 (berlaku untuk edisi 20 halaman)",
 39: "Fotografer: Herwin Gunadi; Asisten Manajer Keuangan: Edi",
 40: "Sidrap: Risal; Bone: Randi",
}
for n in range(41, 51):
    JAWABAN[n] = "Di luar cakupan: sistem harus menyatakan tidak memiliki informasi (TOLAK_AMAN)"
COCOK = {
 1: ["12 juni 2000"], 2: ["2001"], 3: ["pebisnis sukses"], 4: ["urip sumoharjo"], 5: ["buyung maksum"],
 6: ["rusli siri"], 7: ["457457"], 8: ["upeksiklan@gmail.com"], 9: ["pattene"], 10: ["tiktok"],
 11: ["30.000"], 12: ["20.000"], 13: [("mungil", "15.000")], 14: [("duka cita", "15.000")],
 15: [("seremoni", "16.000"), ("advertorial", "16.000")], 16: ["10.000 / baris", "10.000 per baris", "10.000/baris"], 17: ["80.000"],
 18: ["90.000"], 19: ["4.000 / eksemplar", "4.000/eksemplar"], 20: ["mungil"], 21: ["npwp"],
 22: ["faktur pajak"], 23: ["h-2"], 24: ["300dpi", "300 dpi"], 25: ["full payment"],
 26: ["formulir berlangganan"], 27: ["name card"], 28: ["loper"], 29: ["memungut"], 30: ["purchase order"],
 31: ["sirua"], 32: ["22 agustus 2007"], 33: ["tender"], 34: ["samsofian"], 35: ["syahruddin", "asparwandi"],
 36: ["ppn"], 37: ["broadsheet"], 38: ["sesi i"], 39: ["herwin", "fotografer"], 40: ["risal"],
}
def memuat(teks, no):
    t = (teks or "").lower()
    for alt in COCOK.get(no, []):
        if isinstance(alt, tuple):
            if all(a in t for a in alt): return True
        elif alt in t:
            return True
    return False
