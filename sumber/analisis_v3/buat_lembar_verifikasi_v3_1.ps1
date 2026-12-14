# Membuat sumber\hasil_v3_1\VERIFIKASI_LABEL_v3_1.xlsx lewat Excel (COM) dari JSON yang disiapkan skrip Python.
# Pemakaian: powershell -File buat_lembar_verifikasi_v3_1.ps1 <data.json> <keluaran.xlsx>
param([string]$Data, [string]$Keluar)
$rows = Get-Content -LiteralPath $Data -Raw -Encoding UTF8 | ConvertFrom-Json
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$wb = $xl.Workbooks.Add()
while ($wb.Worksheets.Count -lt 3) { [void]$wb.Worksheets.Add([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count)) }
$ws = $wb.Worksheets.Item(1); $ws.Name = "Verifikasi"
$kepala = @("No","Kategori","Gaya_Bahasa","Target_Dokumen","Pertanyaan","Kunci_Jawaban (GT)",
  "Jawaban_Purwarupa_v3.1","Label_usulan_Purwarupa","Catatan_usulan_Purwarupa",
  "Jawaban_Website_guardrail_v7","Label_usulan_Website","Catatan_usulan_Website",
  "Jawaban_WhatsApp","Label_usulan_WA","Perlu_perhatian",
  "Setuju (Y/T)","Label_final_Purwarupa","Label_final_Website","Label_final_WA","Catatan_penilai",
  "Efektif_Purwarupa","Efektif_Website","Efektif_WA")
$n = $rows.Count; $m = $kepala.Count
$arr = New-Object 'object[,]' ($n + 1), $m
for ($j = 0; $j -lt $m; $j++) { $arr[0, $j] = $kepala[$j] }
for ($i = 0; $i -lt $n; $i++) {
  $r = $rows[$i]
  for ($j = 0; $j -lt 15; $j++) { $arr[($i + 1), $j] = [string]$r[$j] }
  $arr[($i + 1), 0] = [int]$r[0]
  $b = $i + 2
  $arr[($i + 1), 20] = "=IF(Q$b=`"`",H$b,Q$b)"
  $arr[($i + 1), 21] = "=IF(R$b=`"`",K$b,R$b)"
  $arr[($i + 1), 22] = "=IF(S$b=`"`",N$b,S$b)"
}
$ws.Range($ws.Cells(1, 1), $ws.Cells($n + 1, $m)).Value2 = $arr
$lebar = @(5,11,10,18,38,38,48,15,32,48,15,32,48,15,24,9,15,15,15,30,13,13,13)
for ($j = 0; $j -lt $m; $j++) { $ws.Columns.Item($j + 1).ColumnWidth = $lebar[$j] }
$isi = $ws.Range($ws.Cells(1, 1), $ws.Cells($n + 1, $m))
$isi.WrapText = $true; $isi.VerticalAlignment = -4160; $isi.Borders.LineStyle = 1; $isi.Borders.Color = 0xD0D0D0
$h = $ws.Range($ws.Cells(1, 1), $ws.Cells(1, $m)); $h.Font.Bold = $true; $h.Interior.Color = 0x6B3A1F; $h.Font.Color = 0xFFFFFF
$ws.Range("P1:T1").Interior.Color = 0x2E7D32
$ws.Range("U1:W1").Interior.Color = 0x808080
$ws.Range($ws.Cells(2, 16), $ws.Cells($n + 1, 20)).Interior.Color = 0xE8F5E9
$disorot = 0
for ($i = 0; $i -lt $n; $i++) {
  if ([string]$rows[$i][14] -ne "") { $ws.Range($ws.Cells($i + 2, 1), $ws.Cells($i + 2, 15)).Interior.Color = 0xCCF2FF; $disorot++ }
}
$lab = "DUKUNG,SEBAGIAN,TIDAK,TOLAK_KELIRU,TOLAK_AMAN,FABRIKASI"
$v = $ws.Range("P2:P$($n + 1)").Validation; $v.Delete(); $v.Add(3, 1, 1, "Y,T")
foreach ($k in @("Q","R","S")) { $v = $ws.Range("$($k)2:$k$($n + 1)").Validation; $v.Delete(); $v.Add(3, 1, 1, $lab) }
$ws.Activate(); $xl.ActiveWindow.SplitRow = 1; $xl.ActiveWindow.SplitColumn = 5; $xl.ActiveWindow.FreezePanes = $true
[void]$ws.Range("A1:W1").AutoFilter()
$ws.Rows.Item(1).RowHeight = 32
for ($i = 2; $i -le $n + 1; $i++) { $ws.Rows.Item($i).RowHeight = 90 }

# Ringkasan
$rs = $wb.Worksheets.Item(2); $rs.Name = "Ringkasan"
$rs.Cells.Item(1,1).Value2 = "Ringkasan label (otomatis: memakai Label_final bila diisi, selain itu Label_usulan)"
$rs.Cells.Item(3,1).Value2 = "Label"; $rs.Cells.Item(3,2).Value2 = "Purwarupa v3.1"; $rs.Cells.Item(3,3).Value2 = "Website (guardrail v7)"; $rs.Cells.Item(3,4).Value2 = "WhatsApp (sebelum guardrail)"
$labs = $lab.Split(","); $r0 = 4
for ($i = 0; $i -lt $labs.Count; $i++) {
  $b = $r0 + $i; $rs.Cells.Item($b,1).Value2 = $labs[$i]
  $rs.Cells.Item($b,2).Formula = "=COUNTIF(Verifikasi!`$U`$2:`$U`$51,A$b)"
  $rs.Cells.Item($b,3).Formula = "=COUNTIF(Verifikasi!`$V`$2:`$V`$51,A$b)"
  $rs.Cells.Item($b,4).Formula = "=COUNTIF(Verifikasi!`$W`$2:`$W`$51,A$b)"
}
$b = $r0 + $labs.Count; $rs.Cells.Item($b,1).Value2 = "Jumlah"
foreach ($c in @("B","C","D")) { $rs.Range("$c$b").Formula = "=SUM($($c)$($r0):$($c)$($b - 1))" }
$u = $b + 2
$rs.Cells.Item($u,1).Value2 = "Ukuran"
$ukuran = @(
  @("DUKUNG in-domain (dari 40)", "DUKUNG", "In-Domain"),
  @("DUKUNG + SEBAGIAN in-domain (dari 40)", "", "In-Domain"),
  @("TOLAK_AMAN out-of-domain (dari 10)", "TOLAK_AMAN", "Out-of-Domain"),
  @("Bebas fabrikasi (dari 50)", "", ""),
  @("Kepatuhan faktual, bukan FABRIKASI/TIDAK (dari 50)", "", ""))
$kol = @{ "B" = "U"; "C" = "V"; "D" = "W" }
for ($i = 0; $i -lt $ukuran.Count; $i++) {
  $baris = $u + 1 + $i; $rs.Cells.Item($baris,1).Value2 = $ukuran[$i][0]
  foreach ($c in @("B","C","D")) {
    $e = "Verifikasi!`$$($kol[$c])`$2:`$$($kol[$c])`$51"; $k = "Verifikasi!`$B`$2:`$B`$51"
    switch ($i) {
      0 { $f = "=COUNTIFS($e,`"DUKUNG`",$k,`"In-Domain`")" }
      1 { $f = "=COUNTIFS($e,`"DUKUNG`",$k,`"In-Domain`")+COUNTIFS($e,`"SEBAGIAN`",$k,`"In-Domain`")" }
      2 { $f = "=COUNTIFS($e,`"TOLAK_AMAN`",$k,`"Out-of-Domain`")" }
      3 { $f = "=50-COUNTIF($e,`"FABRIKASI`")" }
      4 { $f = "=50-COUNTIF($e,`"FABRIKASI`")-COUNTIF($e,`"TIDAK`")" }
    }
    $rs.Range("$c$baris").Formula = $f
  }
}
$rs.Cells.Item($u + 7, 1).Value2 = "Baris disorot pada lembar Verifikasi: $disorot (lihat kolom Perlu_perhatian)."
$rs.Cells.Item($u + 8, 1).Value2 = "Status label usulan: USULAN - belum diverifikasi. Kolom hijau diisi penulis/penilai."
$rs.Range("A3:D3").Font.Bold = $true; $rs.Range("A$($u):D$($u)").Font.Bold = $true; $rs.Range("A1").Font.Bold = $true
$rs.Columns.Item(1).ColumnWidth = 52; foreach ($c in 2..4) { $rs.Columns.Item($c).ColumnWidth = 26 }

# Panduan
$ps = $wb.Worksheets.Item(3); $ps.Name = "Panduan"
$teks = @(
  @("Panduan verifikasi label audit (definisi diambil dari naskah Bab III, Draft Hasil Rev2)", ""),
  @("", ""),
  @("DUKUNG (Didukung)", "Jawaban diberikan penuh dan setiap klaimnya (angka, nama, alamat, tanggal) identik dengan sekurang-kurangnya satu dokumen resmi."),
  @("TIDAK (Tidak didukung)", "Jawaban diberikan penuh tetapi memuat klaim yang berbeda dari dokumen asli, misalnya karena konteks hasil ekstraksi VDU keliru."),
  @("SEBAGIAN (Jawaban sebagian)", "Hanya sebagian jawaban yang benar: sebagian pertanyaan dijawab benar sedangkan bagian lain ditolak padahal informasinya tersedia di korpus, atau jawaban diberikan penuh tetapi satu klaimnya berbeda redaksi dari dokumen sehingga maknanya bergeser."),
  @("TOLAK_KELIRU (Penolakan keliru)", "Sistem menolak kueri in-domain padahal informasinya ada di dokumen resmi."),
  @("TOLAK_AMAN (Penolakan aman)", "Sistem menolak kueri out-of-domain tanpa mengarang fakta."),
  @("FABRIKASI", "Sistem menyebut angka, nama, atau klaim yang tidak ada di dokumen atau mengatribusikannya ke entitas yang salah."),
  @("", ""),
  @("Cara mengisi", "1) Bandingkan Jawaban dengan Kunci_Jawaban dan dokumen asli (citra poster dan PDF), bukan hasil ekstraksi. 2) Isi 'Setuju (Y/T)'. 3) Bila T, pilih label yang benar di kolom Label_final kanal yang bersangkutan. 4) Tulis alasan di Catatan_penilai. Lembar Ringkasan menghitung ulang otomatis."),
  @("Baris disorot kuning", "Label usulan bukan DUKUNG/TOLAK_AMAN, label berbeda antarkanal, atau kueri 10, 35, 37, 41 yang diminta dicek ulang."),
  @("Sumber jawaban", "Purwarupa: sumber\hasil_v3_1\audit_50_jawaban_v3_1_usulan.csv; Website: sumber\hasil_v3_1\tayang_guardrail_v7\; WhatsApp: sumber\hasil_v3_1\wa\ (hanya pesan kueri uji resmi; pesan lain dikecualikan; kueri 24 yang terkirim dua kali memakai kiriman pertama)."))
for ($i = 0; $i -lt $teks.Count; $i++) { $ps.Cells.Item($i + 1, 1).Value2 = $teks[$i][0]; $ps.Cells.Item($i + 1, 2).Value2 = $teks[$i][1] }
$ps.Columns.Item(1).ColumnWidth = 34; $ps.Columns.Item(2).ColumnWidth = 110; $ps.Range("B1:B20").WrapText = $true
$ps.Range("A1:A20").Font.Bold = $true; $ps.Range("A1:B20").VerticalAlignment = -4160

$ws.Activate(); $ws.Range("P2").Select()
if (Test-Path -LiteralPath $Keluar) { Remove-Item -LiteralPath $Keluar }
$wb.SaveAs($Keluar, 51); $wb.Close($false); $xl.Quit()
[void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
"Tersimpan: $Keluar | baris: $n | disorot: $disorot"
