# Konversi HTML lembar verifikasi v3.1 menjadi .docx dan .pdf lewat Word (COM).
# Pemakaian: powershell -File buat_lembar_verifikasi_perusahaan_v3_1.ps1 <masuk.html> <keluar_tanpa_ekstensi>
param([string]$Masuk, [string]$Keluar)
$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0
$d = $w.Documents.Open($Masuk, $false, $true)
$d.PageSetup.Orientation = 1
$d.PageSetup.TopMargin = 36; $d.PageSetup.BottomMargin = 36; $d.PageSetup.LeftMargin = 36; $d.PageSetup.RightMargin = 36
foreach ($t in $d.Tables) { $t.Rows.AllowBreakAcrossPages = $true; $t.AllowAutoFit = $true; $t.PreferredWidthType = 2; $t.PreferredWidth = 100 }
$d.Tables.Item(1).Rows.Item(1).HeadingFormat = -1
$d.Sections.Item(1).Footers.Item(1).PageNumbers.Add(2, $true) | Out-Null
$d.SaveAs2("$Keluar.docx", 16); $d.SaveAs2("$Keluar.pdf", 17)
"halaman: " + $d.ComputeStatistics(2)
$d.Close($false); $w.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($w)
