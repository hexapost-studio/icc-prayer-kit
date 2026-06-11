import express from "express";
import Anthropic from "@anthropic-ai/sdk";
import { fileURLToPath } from "url";
import { dirname, join } from "path";
import { readFileSync, writeFileSync, existsSync } from "fs";

const __dirname = dirname(fileURLToPath(import.meta.url));
const app = express();
const ai = new Anthropic();
const SESSION_FILE = join(__dirname, "session.json");

const DEFAULT_SESSION = {
  speaker: "",
  theme: "Thème de prière du jour",
  versetRef: "Psaume 100:4",
  versetText: "Entrez dans ses portes avec des actions de grâces, dans ses parvis avec des louanges.",
  points: [
    { num: "01", title: "Louange & Adoration", desc: "Entrer dans Sa présence avec des actions de grâce", verse: "Psaume 100", state: "pending" },
    { num: "02", title: "La Nation & les Autorités", desc: "Prier pour la France, le gouvernement et la paix", verse: "1 Tim. 2:1-2", state: "pending" },
    { num: "03", title: "L'Église & le Réveil", desc: "Pour l'unité du Corps de Christ en France et en Europe", verse: "Jean 17:21", state: "pending" },
    { num: "04", title: "Les Familles & la Jeunesse", desc: "Protection divine sur nos foyers et nos enfants", verse: "Josué 24:15", state: "pending" },
    { num: "05", title: "Besoins Personnels", desc: "Guérisons, délivrances, percées financières", verse: "Phil. 4:6", state: "pending" }
  ]
};

function loadSession() {
  if (existsSync(SESSION_FILE)) {
    try { return JSON.parse(readFileSync(SESSION_FILE, "utf-8")); } catch {}
  }
  return structuredClone(DEFAULT_SESSION);
}

function saveSession() {
  writeFileSync(SESSION_FILE, JSON.stringify(session, null, 2));
}

let session = loadSession();

app.use(express.json());
app.use(express.static(join(__dirname, "public")));

// ── SSE ──────────────────────────────────────────────────────────────────────
const clients = new Set();

app.get("/events", (req, res) => {
  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.flushHeaders();
  clients.add(res);
  // Push current session immediately on connect
  res.write(`data: ${JSON.stringify({ type: "session", session })}\n\n`);
  req.on("close", () => clients.delete(res));
});

function broadcast(payload) {
  const line = `data: ${JSON.stringify(payload)}\n\n`;
  for (const c of clients) c.write(line);
}

// ── Session ───────────────────────────────────────────────────────────────────
app.get("/session", (_req, res) => res.json(session));

app.post("/session", (req, res) => {
  Object.assign(session, req.body);
  saveSession();
  broadcast({ type: "session", session });
  res.json({ ok: true });
});

// Update a single prayer point state: pending / active / done
app.post("/session/state", (req, res) => {
  const { index, state: s } = req.body;
  if (session.points[index]) {
    session.points[index].state = s;
    saveSession();
    broadcast({ type: "session", session });
  }
  res.json({ ok: true });
});

// ── Claude ────────────────────────────────────────────────────────────────────
app.post("/ask", async (req, res) => {
  const { prompt, system } = req.body;
  if (!prompt?.trim()) return res.status(400).json({ error: "prompt requis" });
  res.json({ ok: true });

  broadcast({ type: "claude-start", prompt });

  const systemPrompt = system?.trim() ||
    `Tu es un assistant de prière pour ICC Bordeaux (Impact Centre Chrétien Bordeaux-Ville). ` +
    `Tu réponds en français de façon spirituellement édifiante, concise et appropriée pour un public en direct sur YouTube. ` +
    `Maximum 3 phrases courtes. Cite un verset biblique pertinent si possible. ` +
    `Thème de la session : "${session.theme}".`;

  try {
    const stream = ai.messages.stream({
      model: "claude-opus-4-8",
      max_tokens: 512,
      thinking: { type: "adaptive" },
      system: systemPrompt,
      messages: [{ role: "user", content: prompt }],
    });

    for await (const event of stream) {
      if (event.type === "content_block_delta" && event.delta.type === "text_delta") {
        broadcast({ type: "claude-token", text: event.delta.text });
      }
    }
    broadcast({ type: "claude-done" });
  } catch (err) {
    console.error(err.message);
    broadcast({ type: "claude-error", message: err.message });
  }
});

// ── Start ─────────────────────────────────────────────────────────────────────
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`\n🙏 ICC Prayer Kit`);
  console.log(`─────────────────────────────────────────`);
  console.log(`  Dashboard          → http://localhost:${PORT}/`);
  console.log(`  Overlay Claude     → http://localhost:${PORT}/overlay-claude.html`);
  console.log(`  Points de prière   → http://localhost:${PORT}/overlay-prayer-points.html`);
  console.log(`─────────────────────────────────────────`);
  console.log(`  Bible Plugin OBS   → https://firstfruitsstudio.com/obs-bible/browser/`);
  console.log(`  Bible Plugin Dock  → https://firstfruitsstudio.com/obs-bible/dock/`);
  console.log(`─────────────────────────────────────────\n`);
});
