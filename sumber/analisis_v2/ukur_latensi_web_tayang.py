"""Ukur ulang latensi kanal Web sistem tayang (Supabase Edge Function `tanya`).

Mengirim 50 kueri uji yang sama dengan evaluasi_50 ke endpoint yang dipakai
aplikasi web higieka.web.id/upeks, satu per satu dengan jeda 6 detik (batas
fungsi: 12 permintaan/menit per IP). Dicatat dua ukuran:
  - latensi peladen (retrieval, generasi, total) dari peristiwa `selesai`,
    yaitu angka yang sama dengan yang tersimpan di tabel log_kueri;
  - latensi ujung ke ujung di sisi klien: waktu sampai token pertama tampil
    dan waktu sampai jawaban selesai diterima (termasuk jaringan dan
    cold start), tanpa waktu render peramban.
Setiap permintaan juga tercatat di log_kueri dengan kanal "web".
"""
import csv, json, re, sys, time, urllib.request
from datetime import datetime
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
konfig = (AKAR / "web/assets/konfig.js").read_text(encoding="utf-8")
URL = re.search(r"SUPABASE_URL = '([^']+)'", konfig).group(1) + "/functions/v1/tanya"
ANON = re.search(r"SUPABASE_ANON_KEY = '([^']+)'", konfig).group(1)
KUERI = list(csv.DictReader(open(AKAR / "sumber/hasil_v2/hasil_evaluasi_50_kueri.csv", encoding="utf-8-sig"), delimiter=";"))
KELUAR = AKAR / "sumber/hasil_v2/latensi_web_tayang.csv"


def tanya(q):
    req = urllib.request.Request(URL, data=json.dumps({"pertanyaan": q}).encode(), method="POST",
                                 headers={"apikey": ANON, "Authorization": f"Bearer {ANON}", "Content-Type": "application/json",
                                          "Origin": "https://higieka.web.id"})
    t0 = time.perf_counter(); t_pertama = None; jawaban = ""; lat = {}; galat = ""
    with urllib.request.urlopen(req, timeout=90) as r:
        ev = None
        for baris in r:
            baris = baris.decode("utf-8").rstrip("\n")
            if baris.startswith("event:"): ev = baris[6:].strip()
            elif baris.startswith("data:"):
                d = json.loads(baris[5:].strip())
                if ev == "teks":
                    if t_pertama is None: t_pertama = time.perf_counter() - t0
                    jawaban += d
                elif ev == "galat": galat = d
                elif ev == "selesai": lat = d["latensi"]
    t_total = time.perf_counter() - t0
    return jawaban, galat, lat, t_pertama, t_total


def main():
    kolom = ["No", "Kategori", "Gaya_Bahasa", "Pertanyaan", "Waktu_kirim", "Peladen_retrieval_s", "Peladen_generasi_s",
             "Peladen_total_s", "Klien_token_pertama_s", "Klien_total_s", "Galat", "Jawaban"]
    with open(KELUAR, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=kolom, delimiter=";"); w.writeheader()
        for k in KUERI:
            mulai = time.time()
            try:
                jw, gl, lat, tp, tt = tanya(k["Pertanyaan"])
            except Exception as e:
                jw, gl, lat, tp, tt = "", str(e), {}, None, None
            w.writerow({"No": k["No"], "Kategori": k["Kategori"], "Gaya_Bahasa": k["Gaya_Bahasa"], "Pertanyaan": k["Pertanyaan"],
                        "Waktu_kirim": datetime.now().isoformat(timespec="seconds"),
                        "Peladen_retrieval_s": f"{lat.get('retrieval', 0):.3f}" if lat else "",
                        "Peladen_generasi_s": f"{lat.get('generasi', 0):.3f}" if lat else "",
                        "Peladen_total_s": f"{lat.get('total', 0):.3f}" if lat else "",
                        "Klien_token_pertama_s": f"{tp:.3f}" if tp else "", "Klien_total_s": f"{tt:.3f}" if tt else "",
                        "Galat": gl, "Jawaban": jw.replace("\n", " ")})
            f.flush()
            print(k["No"], lat.get("total") if lat else None, tt, gl[:60], flush=True)
            time.sleep(max(0, 6 - (time.time() - mulai)))


if __name__ == "__main__":
    main()
