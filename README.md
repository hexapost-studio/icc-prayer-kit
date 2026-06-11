# ICC Prayer Kit — Live Streaming with AI

**Prière du Midi · Impact Centre Chrétien Bordeaux**

A complete live streaming starter kit for church prayer sessions. Combines OBS Studio, HTML overlays, real-time prayer point management, and Claude AI integration.

---

## What's inside

```
├── overlays/          → 12 HTML browser sources for OBS (transparent layers)
│   ├── 01–12 *.html   → Individual overlay scenes
│   ├── 08_verset_elements/   → Verse display broken into separate layers
│   ├── 08_verset_template/   → Verse template with URL parameter slots
│   ├── 09_prayer_elements/   → Prayer points broken into separate layers
│   └── assets/        → PNG backgrounds, logos, preview thumbnails
├── server/            → Node.js server (Express + Anthropic SDK)
│   ├── server.js      → SSE broadcast, Claude API, session management
│   └── public/        → Dashboard + overlay UI
├── obs-config/
│   ├── profiles/      → OBS profile (1080p 30fps, YouTube RTMPS)
│   └── scenes/        → 8-scene collection pre-wired for prayer sessions
└── docs/
    ├── DOCUMENTATION.html  → All overlay parameters, API reference
    └── TUTORIEL_OBS.html   → Full OBS tutorial (multi-stream, camera, launch)
```

## Quick start

**Requirements:** Node.js 18+, OBS Studio 30+, `obs-multi-rtmp` plugin

```bash
# 1. Clone
git clone https://github.com/hexapost-studio/icc-prayer-kit.git
cd icc-prayer-kit

# 2. Set your Anthropic API key
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env

# 3. Start the server
./start.sh        # macOS/Linux
start.bat         # Windows
# → opens dashboard at http://localhost:3000
```

## OBS Setup

1. Copy `obs-config/profiles/` → `~/Library/Application Support/obs-studio/basic/profiles/ICC - Prière du Midi/`
2. Copy `obs-config/scenes/` → `~/Library/Application Support/obs-studio/basic/scenes/`
3. Open OBS → Profile: **ICC – Prière du Midi** → Scene Collection: **ICC – Prière du Midi**
4. Update the file paths in browser sources to match your local clone path

## Multi-streaming

| Platform | Method | Bitrate |
|----------|--------|---------|
| YouTube  | RTMPS (OBS main output) | 6000 kbps |
| Twitch   | obs-multi-rtmp plugin | 4500 kbps |
| Zoom     | OBS Virtual Camera | auto |

See `docs/TUTORIEL_OBS.html` for step-by-step instructions.

## Adapting to your church

1. Replace colors: search `#ff8c00` (orange) and `#100600` (dark brown) in the HTML files
2. Replace "Impact Centre Chrétien / Bordeaux-Ville" text in overlay files
3. Update the WhatsApp/social links in `06_whatsapp_cta.html`
4. Regenerate PNG assets: `python3 overlays/assets/generate_assets.py`

## Tech stack

- **OBS Studio** — scene management, multi-streaming
- **HTML/CSS** — transparent overlay layers (Browser Source)
- **Node.js + Express** — session server, SSE broadcast
- **Anthropic Claude** (claude-opus-4-8, adaptive thinking) — AI prayer assistant
- **Server-Sent Events** — real-time overlay updates without refresh

## Use this template

Click **"Use this template"** on GitHub to get your own copy → customize colors/branding → stream.

---

*Built by [Hexapost Studio](https://hexapost.studio) · MIT License*
