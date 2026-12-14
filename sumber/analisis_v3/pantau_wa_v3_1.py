"""Memantau (HANYA MEMBACA) jumlah baris log_kueri kanal whatsapp dengan id > 328 selama uji WA manual v3.1.
Hanya mencetak id, latensi, dan status galat; isi pesan tidak dicetak atau disimpan (pesan bukan uji dari pihak lain
ikut tercatat di log tayang). Berhenti setelah 15 menit tanpa baris baru. Pengolahan hasil: olah_uji_wa_v3_1.py."""
import json, subprocess, time, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
AKAR = pathlib.Path(__file__).resolve().parents[2]
SQL = "select id, latensi_total_s, galat from public.log_kueri where id > 328 and kanal = 'whatsapp' order by id"
def ambil():
    o = subprocess.run([str(AKAR / "alat/supabase.exe"), "db", "query", "--remote=smnqwjpvajrxcifakrxt", "--read-only",
                        "--output-format", "json", SQL], capture_output=True, text=True, encoding="utf-8", timeout=120).stdout
    return json.loads(o[o.index("{"):])["rows"]
terakhir, diam = 0, time.time()
while time.time() - diam < 15 * 60:
    try: rows = ambil()
    except Exception as e: print("galat baca:", e, flush=True); time.sleep(90); continue
    for r in rows[terakhir:]: print(r["id"], r["latensi_total_s"], r["galat"], flush=True)
    if len(rows) > terakhir: terakhir = len(rows); diam = time.time()
    time.sleep(90)
print(f"selesai: {terakhir} baris WA; 15 menit tanpa baris baru", flush=True)
