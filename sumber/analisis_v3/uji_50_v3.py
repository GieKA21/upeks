"""Uji 50 kueri v3. Memakai DATASET_UJI dari uji_evaluasi.py dan rag_engine.tanya_asisten_detail
(prompt, model, TOP_K, temperatur tidak diubah). Tambahan dibanding uji_evaluasi.py: peringkat
dihitung langsung dari 6 potongan yang ditarik, dan TEKS KONTEKS setiap potongan disimpan
(komentar #76). Keluaran di hasil_v3/."""
import csv, json, os, sys, time
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(B)
import rag_engine as RE
from uji_evaluasi import DATASET_UJI
from kunci_v3 import JAWABAN, memuat
H = os.path.join(B, "hasil_v3"); os.makedirs(H, exist_ok=True)
rek, konteks, potongan = [], [], []
for no, it in enumerate(DATASET_UJI, 1):
    t0 = time.perf_counter()
    d = RE.tanya_asisten_detail(it["pertanyaan"], kanal="evaluasi_50")
    lat = round(time.perf_counter() - t0, 2)
    jud = [h["judul"] for h in d["hits"]]
    rk = next((i + 1 for i, j in enumerate(jud) if j == it["target_dokumen"]), 0) if it["kategori"] == "In-Domain" else None
    rl = next((i + 1 for i, h in enumerate(d["hits"]) if memuat(h["teks"], no)), 0) if it["kategori"] == "In-Domain" else None
    rek.append({"No": no, "Kategori": it["kategori"], "Gaya_Bahasa": it["gaya_bahasa"], "Target_Dokumen": it["target_dokumen"],
                "Pertanyaan": it["pertanyaan"], "Jawaban_AI": str(d["jawaban"]).replace("\n", " "),
                "Dokumen_Tarik_Top1": jud[0] if jud else "-",
                "Rank_Target": rk if rk is not None else "N/A",
                "Reciprocal_Rank": (round(1 / rk, 4) if rk else 0.0) if rk is not None else "N/A",
                "Latensi_Detik": lat, "Latensi_Retrieval": d["latensi"]["retrieval"], "Latensi_Generasi": d["latensi"]["generasi"],
                "Galat": int(d["galat"]), "Status_Halusinasi_Manual": ""})
    konteks.append({"No": no, "Pertanyaan": it["pertanyaan"], "Kunci_Jawaban": JAWABAN[no], "Jawaban_AI": d["jawaban"],
                    "Potongan": [{"Peringkat": i + 1, "id": f"{(doc.metadata or {}).get('doc_id')}::{int((doc.metadata or {}).get('chunk', 0)):03d}",
                                  "Dokumen": (doc.metadata or {}).get("judul"), "Sumber": (doc.metadata or {}).get("source"),
                                  "Halaman": (doc.metadata or {}).get("halaman"), "Jarak_kosinus": round(float(s), 4),
                                  "Pemuat_jawaban": (memuat(doc.page_content, no) if it["kategori"] == "In-Domain" else None),
                                  "Teks": doc.page_content} for i, (doc, s) in enumerate(d["hasil"])]})
    for p in konteks[-1]["Potongan"]:
        potongan.append({"No": no, "Peringkat": p["Peringkat"], "Id_potongan": p["id"], "Dokumen": p["Dokumen"],
                         "Jarak_kosinus": p["Jarak_kosinus"], "Pemuat_jawaban": {True: "Ya", False: "Tidak", None: "-"}[p["Pemuat_jawaban"]],
                         "Teks_potongan": p["Teks"].replace("\n", " \\n ")})
    print(f"[{no:02d}/50] {lat:5.2f}s rank={rk} longgar={rl} | {it['pertanyaan'][:50]}", flush=True)
    time.sleep(0.2)
def tulis(nama, rows):
    with open(os.path.join(H, nama), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";"); w.writeheader(); w.writerows(rows)
tulis("hasil_evaluasi_50_kueri.csv", rek)
tulis("konteks_50_kueri_potongan.csv", potongan)
json.dump(konteks, open(os.path.join(H, "konteks_50_kueri.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("selesai ->", H)
