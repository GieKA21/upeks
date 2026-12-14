import { cari, catatLog, cors, type Hit, json, layanan, MODEL_CHAT, openai, PESAN_BASIS_KOSONG, pesanChat, terlaluSering } from "../_shared/inti.ts";
import { entitasLain, periksaJawaban, pesanTolakEntitas } from "../_shared/guardrail.ts";

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors(req) });
  if (req.method !== "POST") return json(req, { galat: "Metode tidak didukung." }, 405);
  if (terlaluSering(req)) return json(req, { galat: "Terlalu banyak pertanyaan. Coba lagi sebentar lagi." }, 429);

  let pertanyaan = "";
  try { pertanyaan = String((await req.json()).pertanyaan ?? "").trim(); } catch { /* isi tidak sah */ }
  if (!pertanyaan || pertanyaan.length > 1000) return json(req, { galat: "Pertanyaan kosong atau melebihi 1.000 karakter." }, 400);

  const db = layanan();
  const enc = new TextEncoder();
  const stream = new ReadableStream({
    async start(ctrl) {
      const kirim = (peristiwa: string, data: unknown) => ctrl.enqueue(enc.encode(`event: ${peristiwa}\ndata: ${JSON.stringify(data)}\n\n`));
      const t0 = performance.now();
      let hits: Hit[] = [], jawaban = "", galat = false, tRet = 0, tGen = 0;
      try {
        // Guardrail aturan A: media/perusahaan lain ditolak sebelum pencarian dan LLM.
        const nama = entitasLain(pertanyaan);
        if (nama) {
          jawaban = pesanTolakEntitas(nama); kirim("sumber", []); kirim("guardrail", ["A:entitas_lain=" + nama]); kirim("teks", jawaban);
          console.log("guardrail", "web", ["A:entitas_lain=" + nama]);
        } else {
          hits = await cari(db, pertanyaan);
          tRet = (performance.now() - t0) / 1000;
          kirim("sumber", hits);
          if (!hits.length) { jawaban = PESAN_BASIS_KOSONG; kirim("teks", jawaban); }
          else {
            // Guardrail aturan B dan C memeriksa jawaban UTUH, jadi jawaban tidak lagi di-stream per token:
            // teks dikirim sekali setelah lolos pemeriksaan, agar pengguna tidak pernah melihat nominal liar.
            const t1 = performance.now();
            const j = await (await openai("chat/completions", { model: MODEL_CHAT, temperature: 0.3, messages: pesanChat(pertanyaan, hits) })).json();
            jawaban = j.choices?.[0]?.message?.content ?? "";
            tGen = (performance.now() - t1) / 1000;
            const g = periksaJawaban(jawaban, hits.map((h) => h.teks).join("\n"), pertanyaan);
            if (g.terpicu.length) { kirim("guardrail", g.terpicu); console.log("guardrail", "web", g.terpicu); }
            jawaban = g.jawaban;
            kirim("teks", jawaban);
          }
        }
      } catch (e) {
        galat = true; jawaban = (e as Error).message || "Terjadi gangguan.";
        kirim("galat", jawaban);
      }
      const total = (performance.now() - t0) / 1000;
      kirim("selesai", { latensi: { total, retrieval: tRet, generasi: tGen } });
      await catatLog(db, { kanal: "web", pertanyaan, jawaban, total, retrieval: tRet, generasi: tGen, galat, hits });
      ctrl.close();
    },
  });
  return new Response(stream, { headers: { ...cors(req), "Content-Type": "text/event-stream", "Cache-Control": "no-cache" } });
});
