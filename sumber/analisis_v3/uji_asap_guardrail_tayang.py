"""Uji asap cepat fungsi tanya setelah deploy guardrail: beberapa kueri, cetak aturan terpicu dan jawaban."""
import json, pathlib, sys, time, urllib.request, re
sys.stdout.reconfigure(encoding="utf-8")
AKAR = pathlib.Path(__file__).resolve().parents[2]
konfig = (AKAR / "web/assets/konfig.js").read_text(encoding="utf-8")
URL = re.search(r"SUPABASE_URL\s*=\s*'([^']+)'", konfig).group(1); KUNCI = re.search(r"SUPABASE_ANON_KEY\s*=\s*'([^']+)'", konfig).group(1)
def tanya(q):
    req = urllib.request.Request(f"{URL}/functions/v1/tanya", data=json.dumps({"pertanyaan": q}).encode(),
        headers={"apikey": KUNCI, "Authorization": f"Bearer {KUNCI}", "Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter(); ev = None; out = {"teks": "", "guardrail": [], "galat": "", "n_sumber": 0, "n_teks": 0}
    with urllib.request.urlopen(req, timeout=90) as r:
        for b in r:
            b = b.decode("utf-8").rstrip("\n")
            if b.startswith("event:"): ev = b[6:].strip()
            elif b.startswith("data:"):
                d = json.loads(b[5:].strip())
                if ev == "teks": out["teks"] += d; out["n_teks"] += 1
                elif ev == "guardrail": out["guardrail"] = d
                elif ev == "galat": out["galat"] = d
                elif ev == "sumber": out["n_sumber"] = len(d)
    out["detik"] = round(time.perf_counter() - t0, 2); return out
if __name__ == "__main__":
    for q in sys.argv[1:]:
        print(q, "=>", json.dumps(tanya(q), ensure_ascii=False)); time.sleep(6)
