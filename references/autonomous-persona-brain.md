# Autonomous Persona Brain, 4GB-VRAM Hybrid Routing & Real-Time Avatar Bridge

Reusable architecture for building an always-on 3D/2D AI character companion or VTuber on a **4 GB VRAM consumer GPU** paired with optional cloud LLM/VLM failover, persistent memory, emotion state transitions, vision commentary, and live TTS-to-viseme animation.

---

## 1. 4GB-VRAM Local + Cloud LLM/VLM Routing Loop

On a 4 GB laptop GPU, keep only **one small quantized model** hot in VRAM at a time (`num_ctx: 4096`) and route heavy reasoning, multi-step tool calling, and high-res vision to an official cloud OpenAI-compatible API (**1 official API key per provider** — no multi-key pooling).

| Lane / Role | Target Hardware / Endpoint | Typical Constraints & Routing Rule |
| :--- | :--- | :--- |
| **Local Fast Chat / Offline Fallback** | 4 GB VRAM GPU (e.g., `3B–4B` quantized model via Ollama/llama.cpp) | Keep `num_ctx <= 4096` so 100% of layers fit in VRAM (~2.4 GB); zero network cost |
| **Local Background CPU Planner** | System RAM + CPU offload (optional `7B–8B` quantized) | Non-blocking background reflection only; never stall live voice replies |
| **Cloud VL / Reasoning Lane** | Official OpenAI-compatible endpoint (`$LLM_API_KEY`, 1 key per provider) | Route screenshots, complex tool calls, and long context here; **avoid silent hidden failover during benchmarks** |
| **Ordered Provider Fallback** | App-level fallback list across distinct providers / local model | Enforce per-request timeout, detect HTTP `404`/`429`/timeout, and fall back to a secondary provider or local model instead of hanging or rotating multiple keys for the same API |

### Routing Rules (Learned from Real Runs)
- **Check live catalog health before pinning a model:** Cloud endpoints periodically deprecate or stall specific models (`404` or timeout). Keep a small ordered fallback list per role (`vision`, `chat`, `reasoning`).
- **Separate streaming vs thinking budgets:** Reasoning models can return `content: null` when `max_tokens` is exhausted by hidden reasoning tokens; leave generous `max_tokens` or disable thinking mode for real-time voice replies.
- **Load env keys only from environment variables** (`$LLM_API_KEY`, `$TTS_API_KEY`, `$BOT_TOKEN`) — never hardcode tokens inside persona configs or committed state JSON.

---

## 2. Persona Memory & Emotion State Machine

Maintain an explicit, serializable state dictionary (`persona_state.json`) updated atomically on every chat turn and idle tick:

```json
{
  "location": "desk_studio",
  "activity": "idle_reading",
  "mood": "calm_focused",
  "emotion_tag": "neutral",
  "energy": 85,
  "curiosity": 80,
  "creativity": 82,
  "autonomous_mode": false,
  "last_tick": 0
}
```

### Memory Layers
1. **Short-Term Rolling Window:** Last `N` turns (e.g., 10–16 messages) kept verbatim for conversational continuity.
2. **Long-Term Persistent Store:** Append-only JSON/SQLite facts (user preferences, recurring projects, past milestones) queried via keyword/FTS5 lookup instead of stuffing the entire history into `num_ctx: 4096`.
3. **Self-Model Identity Anchor:** Inject the active model name, persona constraints, and voice/rig capabilities into the system prompt so the character stays grounded and avoids contradicting its own runtime.

### Emotion Tag State Machine
- Emit **one discrete emotion tag** per reply (`neutral`, `happy`, `curious`, `focused`, `surprised`, `tired`, `empathetic`) alongside spoken text, parsed out **before** sending text to TTS.
- Smooth transitions with exponential decay back toward `neutral` after `T` idle seconds (`energy` slowly decreases during autonomous ticks and recovers during quiet/rest states).
- Gate autonomous background actions (diary logs, scheduled posts, feed checks) behind an explicit `autonomous_mode: true` toggle and rate-limit cooldown timestamps (`last_tick`, `last_action`).

---

## 3. Vision Commentary Loop

For watch-along or screen-reaction commentary without burning VRAM:
1. Capture a downscaled frame (`<= 1280px` wide JPEG) only on **scene change** (pixel diff above threshold) or a fixed cooldown (`>= 6–12s`), never every rendered frame.
2. Skip duplicate/static frames before calling the VLM.
3. Combine the compressed image + last 2–3 spoken lines + current `emotion_tag` into a terse 1–2 sentence commentary prompt (`max_tokens` capped so latency stays under `~2s`).
4. Drop stale commentary results if a newer user voice/chat turn arrived while the VLM was in flight (user interruption always wins).

---

## 4. Real-Time TTS → Viseme → VTube Studio / Web VRM / OBS Bridge

```text
LLM Reply ([emotion] + clean text)
   ├─► Strip stage directions / emojis before TTS
   ├─► TTS Synthesizer (local or cloud; 48 kHz mono/stereo WAV/PCM)
   ├─► Envelope / Formant Lip-Sync Analyzer (RMS -> jawOpen; band ratios -> A/I/U/E/O)
   └─► Dual Output Driver:
         ├─► VTube Studio API (ws://127.0.0.1:8001) — HotkeyTriggerRequest + InjectParameterDataRequest
         ├─► Web VRM Rig (Three.js @pixiv/three-vrm) — expressionManager.setValue() + blink/head-sway
         └─► OBS WebSocket v5 (ws://127.0.0.1:4455) — scene switches & subtitle overlay toggles
```

- **Priority Queue:** Interruptible speech queue cancels pending TTS chunks cleanly on barge-in.
- **Audio Hygiene:** Resample TTS output to `48000 Hz`, verify loudness before mixing with BGM, and never feed raw emotion tags or Markdown symbols (`*`, `#`) into the speech synthesizer.
- **Auth & Token Safety:** Store VTube Studio auth tokens and OBS WebSocket passwords strictly outside git (local env/secret store).

---

## 5. Dead-Ends, Pitfalls & Verified Fixes

- `[4 GB VRAM spilled to system RAM and stalled reply latency]` -> `[Loaded >4B model or default 32k context]` -> `[Pin a 3B–4B quantized local model with num_ctx <= 4096 and offload heavy/VL calls to cloud failover.]`
- `[Cloud model returned empty string despite HTTP 200]` -> `[Reasoning tokens consumed full max_tokens budget]` -> `[Increase max_tokens or disable thinking mode for low-latency chat/TTS turns.]`
- `[Bot silently ignored messages after token rotation]` -> `[Hardcoded stale bot token inside config JSON]` -> `[Read tokens solely from environment variables and validate startup auth health.]`
- `[TTS spoke literal brackets/emojis like 'asterisk happy asterisk']` -> `[Passed raw LLM markdown directly to TTS]` -> `[Parse [emotion] tags and strip Markdown/emoji markup before synthesis.]`
- `[VLM commentary spammed stale reactions after user spoke]` -> `[Queued every frame without cancellation]` -> `[Throttle by scene diff + cooldown and abort in-flight commentary on user turn.]`
