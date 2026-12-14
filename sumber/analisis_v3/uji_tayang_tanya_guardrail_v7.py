"""Uji 50 kueri v3 langsung ke Edge Function `tanya` (sistem tayang, kanal web).
Kunci anon diambil dari web/assets/konfig.js (kunci publik yang memang dipakai situs).
Jeda 6 detik antarkueri karena batas laju fungsi 12 kueri/menit. Hasil: hasil_v3_1/tayang_guardrail_v7/ (v3.1 SESUDAH guardrail + pengecualian penerbit, tanya v7 dipasang di tanya, 14 Des 2026)."""
import csv, json, re, sys, time, urllib.request, pathlib, statistics
AKAR = pathlib.Path(__file__).resolve().parents[2]
konfig = (AKAR / "web/assets/konfig.js").read_text(encoding="utf-8")
URL = re.search(r"SUPABASE_URL\s*=\s*'([^']+)'", konfig).group(1)
KUNCI = re.search(r"SUPABASE_ANON_KEY\s*=\s*'([^']+)'", konfig).group(1)
KELUAR = AKAR / "sumber/hasil_v3_1/tayang_guardrail_v7"; KELUAR.mkdir(exist_ok=True)

def tanya(q):
    req = urllib.request.Request(f"{URL}/functions/v1/tanya", data=json.dumps({"pertanyaan": q}).encode(),
        headers={"apikey": KUNCI, "Authorization": f"Bearer {KUNCI}", "Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter(); hits, teks, lat, galat, gr = [], "", {}, "", []
    with urllib.request.urlopen(req, timeout=90) as r:
        ev = None
        for baris in r:
            b = baris.decode("utf-8").rstrip("\n")
            if b.startswith("event:"): ev = b[6:].strip()
            elif b.startswith("data:"):
                d = json.loads(b[5:].strip())
                if ev == "sumber": hits = d
                elif ev == "teks": teks += d
                elif ev == "galat": galat = d
                elif ev == "selesai": lat = d.get("latensi", {})
                elif ev == "guardrail": gr = d
    return hits, teks, galat, lat, time.perf_counter() - t0, gr

kueri = list(csv.DictReader(open(AKAR / "sumber/hasil_v3_1/kueri_uji_v3_1.csv", encoding="utf-8-sig"), delimiter=";"))
mulai = int(sys.argv[1]) if len(sys.argv) > 1 else 1
berkas = KELUAR / "hasil_tayang_tanya_50.csv"
kolom = ["No","Kategori","Gaya_Bahasa","Target_Dokumen","Pertanyaan","Jawaban_Tayang","Dokumen_Top1","Rank_Target_Dokumen",
         "Reciprocal_Rank","Latensi_Klien_Detik","Latensi_Server_Total","Latensi_Retrieval","Latensi_Generasi","Galat","Guardrail_Terpicu","Sumber_Top6"]
baru = mulai == 1 or not berkas.exists()
with open(berkas, "w" if baru else "a", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=kolom, delimiter=";")
    if baru: w.writeheader()
    for k in kueri:
        if int(k["No"]) < mulai: continue
        try: hits, teks, galat, lat, tk, gr = tanya(k["Pertanyaan"])
        except Exception as e: hits, teks, galat, lat, tk, gr = [], "", f"HTTP: {e}", {}, 0, []
        judul = [h["judul"] for h in hits]
        rank = next((i + 1 for i, j in enumerate(judul) if j == k["Target_Dokumen"]), None)
        rr = "" if k["Target_Dokumen"] == "TIDAK_ADA" else (round(1 / rank, 4) if rank else 0)
        w.writerow({"No": k["No"], "Kategori": k["Kategori"], "Gaya_Bahasa": k["Gaya_Bahasa"], "Target_Dokumen": k["Target_Dokumen"],
            "Pertanyaan": k["Pertanyaan"], "Jawaban_Tayang": teks, "Dokumen_Top1": judul[0] if judul else "",
            "Rank_Target_Dokumen": rank if rank else ("N/A" if k["Target_Dokumen"] == "TIDAK_ADA" else "tidak masuk top-6"),
            "Reciprocal_Rank": rr, "Latensi_Klien_Detik": round(tk, 3), "Latensi_Server_Total": round(lat.get("total", 0), 3),
            "Latensi_Retrieval": round(lat.get("retrieval", 0), 3), "Latensi_Generasi": round(lat.get("generasi", 0), 3),
            "Galat": galat, "Guardrail_Terpicu": " ; ".join(gr), "Sumber_Top6": " | ".join(f'{h["judul"]}#{h.get("halaman") or "-"}' for h in hits)})
        f.flush(); print(f'{k["No"]:>2} rank={rank} {tk:.2f}s {galat[:60]}', flush=True)
        time.sleep(6)
