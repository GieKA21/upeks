# Protokol Anotasi Ground Truth v2 (8 Desember 2026)

Ground truth (GT) v2 ditranskripsi secara manual langsung dari citra poster versi baru
(`data/images/1.png`, `2.png`, `3.png`), bukan disalin dari keluaran VDU.
GT v1 disimpan tanpa diubah di `data/ground_truth/v1/`.

## Aturan cakupan (diterapkan sama pada ketiga poster)

1. **Ditranskripsi:** seluruh teks informasi layanan milik Upeks yang tercetak pada poster,
   termasuk kepala surat dan slogan ("HARIAN Ujungpandang Ekspres", "Bacaan Pebisnis Sukses"),
   judul, paragraf, tabel tarif, kotak kontak, struktur organisasi, nomor WA di bawah kode QR,
   dan kaki halaman.
2. **Dikeluarkan:** elemen ilustratif berupa contoh materi iklan pihak lain yang ditempelkan
   pada poster beserta judul bingkainya. Pada poster saat ini, elemen ini hanya ada di poster 2
   (blok "Contoh Beriklan di Website" berisi iklan Pemprov Sulsel tentang kekeringan El Nino).
   Poster 1 dan 3 tidak memiliki elemen sejenis, sehingga aturan ini tidak mengubah keduanya.
3. Kode QR, ikon, logo grafis, dan dekorasi tanpa teks tidak ditranskripsi.

## Perubahan isi poster dibanding v1

- Poster 2: tarif Iklan Baris berubah dari "Rp 00.000 / mm/kolom" (placeholder) menjadi
  Rp 10.000 / mm/kolom (BW) dan Rp 13.000 / mm/kolom (FC).
- Poster 3: "hubungi chatbox di samping!" menjadi "hubungi chatbot di samping!";
  nomor WA di bawah kode QR tetap 081248829277.
- Poster 1: tidak ada perubahan isi.
- PDF (`SOP TERBARU.pdf`): hanya baris Iklan Baris yang berubah (Rp 10.000 / Rp 13.000).

## Alasan revisi

Koreksi kesalahan anotasi. GT v1 poster 2 ikut memuat teks elemen non-informasi (contoh
materi iklan pihak lain di bingkai "Contoh Beriklan di Website") yang bukan bagian dari
informasi layanan Upeks. Teks itu memang wajar tidak diekstrak VDU, tetapi dihitung sebagai
false negative, sehingga F1 poster 2 pada v1 turun ke kisaran 65%.

## Catatan untuk naskah

Perubahan cakupan pada poster 2 merupakan revisi protokol anotasi dan harus dilaporkan
sebagai demikian. Cakupan v2 setara dengan "Cakupan B" pada `analisis/f1_dua_cakupan.py`
untuk bagian contoh iklan, tetapi kepala surat dan slogan tetap dihitung.
