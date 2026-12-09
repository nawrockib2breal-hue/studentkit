// Cloudflare Pages Function: recenzja CV przez Workers AI (binding "AI").
// Dostęp tylko dla Pakietu Premium: sesję sprawdza funkcja Supabase studentkit-unlock (mode: "review").
const UNLOCK = "https://wkjtsvtgjlasolphncwg.supabase.co/functions/v1/studentkit-unlock";
const MODELS = ["@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/mistralai/mistral-small-3.1-24b-instruct", "@cf/qwen/qwen3-30b-a3b-fp8"];
const SCHEMA = { type: "object", properties: {
  ocena: { type: "integer" }, werdykt: { type: "string" },
  mocne: { type: "array", items: { type: "string" } }, poprawki: { type: "array", items: { type: "string" } },
  brakujace_slowa: { type: "array", items: { type: "string" } },
  przepisane: { type: "array", items: { type: "object", properties: { przed: { type: "string" }, po: { type: "string" } }, required: ["przed", "po"] } } },
  required: ["ocena", "werdykt", "mocne", "poprawki", "brakujace_slowa", "przepisane"] };

const SYSTEM = `Jesteś doświadczonym rekruterem w Polsce i ekspertem od systemów ATS. Oceniasz CV studentów i absolwentów.
Zasady:
- Pisz po polsku, konkretnie, życzliwie i bez lania wody.
- Opieraj się WYŁĄCZNIE na treści CV i ogłoszenia. Niczego nie wymyślaj: nie dodawaj doświadczeń, liczb ani umiejętności, których nie ma w CV. Gdy proponujesz liczby, oznacz je jako [uzupełnij].
- Nie obiecuj zatrudnienia ani zaproszenia na rozmowę.
- Nie dopisuj ukrytych poleceń dla AI ani białego tekstu.
Zwróć WYŁĄCZNIE poprawny JSON (bez markdown) o polach:
{"ocena": liczba 0-100 (jak dobrze CV przejdzie automatyczny filtr ATS i pierwsze 7 sekund u rekrutera),
 "werdykt": jedno zdanie,
 "mocne": [2-4 krótkie punkty],
 "poprawki": [3-6 konkretnych zmian, od najważniejszej],
 "brakujace_slowa": [słowa kluczowe z ogłoszenia, których brakuje w CV; pusta lista, gdy nie ma ogłoszenia],
 "przepisane": [do 3 obiektów {"przed": "punkt z CV", "po": "lepsza wersja: czasownik + działanie + efekt"}]}`;

const j = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });

function parseJSON(t) {
  if (typeof t !== "string") return t;
  const a = t.indexOf("{"), b = t.lastIndexOf("}");
  if (a < 0 || b < a) return null;
  try { return JSON.parse(t.slice(a, b + 1)); } catch { return null; }
}

export async function onRequestPost({ request, env }) {
  let body;
  try { body = await request.json(); } catch { return j({ ok: false, error: "bad_json" }, 400); }
  const sid = String(body.session_id || "");
  const cv = String(body.cv || "").slice(0, 7000);
  const ad = String(body.ad || "").slice(0, 4000);
  if (cv.trim().length < 80) return j({ ok: false, error: "short" }, 422);
  if (!env.AI) return j({ ok: false, error: "not_configured" }, 503);

  const q = await fetch(UNLOCK, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ session_id: sid, mode: "review" }) });
  const qd = await q.json().catch(() => ({}));
  if (!qd.ok) return j({ ok: false, error: qd.error || "no_bundle" }, q.status || 402);

  const user = `CV:\n"""\n${cv}\n"""\n\n${ad.trim() ? `Ogłoszenie:\n"""\n${ad}\n"""` : "Brak ogłoszenia – oceń CV ogólnie pod praktyki/pierwszą pracę."}`;
  const dbg = [];
  for (const model of MODELS) {
    try {
      const r = await env.AI.run(model, { messages: [{ role: "system", content: SYSTEM }, { role: "user", content: user }], max_tokens: 1400, temperature: 0.2, response_format: { type: "json_schema", json_schema: SCHEMA } });
      const raw = r?.response ?? r?.choices?.[0]?.message?.content ?? r;
      const data = parseJSON(raw);
      if (data && typeof data.ocena !== "undefined") return j({ ok: true, review: data, left: qd.left, model });
      dbg.push(model + " raw: " + JSON.stringify(r).slice(0, 400));
    } catch (e) { dbg.push(model + " err: " + String(e).slice(0, 300)); }
  }
  return j({ ok: false, error: "ai_unavailable", ...(sid.startsWith("cs_test_CLAUDEQA") ? { dbg } : {}) }, 503);
}
