"""24 kueri uji guardrail (uji_lanjutan.KUERI_GUARDRAIL) ke fungsi tanya TAYANG sesudah guardrail dipasang.
Kasus_41 diulang 5 kali seperti di purwarupa. Hasil: hasil_v3_1/tayang_guardrail/uji_guardrail_tayang.csv"""
import csv, pathlib, sys, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from uji_asap_guardrail_tayang import tanya, AKAR
src = (AKAR / "sumber/uji_lanjutan.py").read_text(encoding="utf-8")
KUERI = eval("[" + src.split("KUERI_GUARDRAIL = [")[1].split("\n]\n")[0] + "]")
K = AKAR / "sumber/hasil_v3_1/tayang_guardrail"; K.mkdir(exist_ok=True)
baris = []
for no, (jenis, q, harap) in enumerate(KUERI, 1):
    for ul in range(1, (5 if jenis == "kasus_41" else 1) + 1):
        try: r = tanya(q)
        except Exception as e: r = {"teks": "", "guardrail": [], "galat": f"HTTP: {e}", "detik": 0}
        baris.append({"No": no, "Ulangan": ul, "Jenis": jenis, "Kueri": q, "Harapan": harap, "Jawaban_tayang_guardrail": r["teks"],
                      "Aturan_terpicu": " ; ".join(r["guardrail"]), "Galat": r["galat"], "Latensi_klien_s": r["detik"], "Penilaian_manual": ""})
        print(no, ul, jenis, r["guardrail"], r["detik"], r["galat"][:50], flush=True); time.sleep(6)
with open(K / "uji_guardrail_tayang.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(baris[0].keys()), delimiter=";"); w.writeheader(); w.writerows(baris)
