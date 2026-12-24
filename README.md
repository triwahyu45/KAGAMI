# KAGAMI — 3D VRoid Character Engineering & Cinema Rig

![KAGAMI preview](social-preview.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Unites VRoid Studio binary Protobuf/UV/BrushHair customization (`.vroid`/`.vroidcustomitem`) with Three.js film cinematography grammar and VRM 0.0 vs VRM 1.0 anatomical bone polarity & joint clamp guardrails.

> **Beyond 2D -> Live2D:** Pair `KAGAMI` with [`NINGYO`](https://github.com/triwahyu45/NINGYO) (38-tool VRoid Studio MCP) to automate full **3D anime character rigging, expressions, spring-bone physics, and headless `.vrm` export** directly from AI agents.



---

## Quick Install (Claude Code / Codex / Antigravity)

Clone this skill into your agent's global or project skills directory:

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/KAGAMI` |
| **Claude Code** | `~/.claude/skills/KAGAMI` | `.claude/skills/KAGAMI` |
| **OpenAI Codex** | `~/.codex/skills/KAGAMI` | `.agents/skills/KAGAMI` |

```bash
# Example (Antigravity / Claude Code / Codex — pick your path):
git clone https://github.com/triwahyu45/KAGAMI.git ~/.claude/skills/KAGAMI
```

---

## Requirements & Dependencies (For Agents)

- **Runtime / Tools**: **Python 3.10+** (for Protobuf/ZIP binary `.vroid` edits) and/or **Three.js** (for WebGL VRM scenes); **VRoid Studio 2.14.0** for live MCP editing
- **MCP Servers**: Required for live VRoid Studio editing & `.vrm` export: [`ningyo`](https://github.com/triwahyu45/NINGYO) (`vroid-studio` MCP at `http://127.0.0.1:17891/mcp`)
- **Related Skills**: None required
- **API Keys / Secrets**: None

```json
{
  "mcpServers": {
    "vroid-studio": {
      "url": "http://127.0.0.1:17891/mcp"
    }
  }
}
```

---

## Included Files

- `SKILL.md` — Character & cinema rig workflow + multi-angle visual gate
- `references/vroid-protobuf-and-uv.md` — `v1model/data.bin` Protobuf, `BrushHair`, & UV islands
- `references/vroid-closeup-audit.md` — `vroid-studio` MCP camera calibration & audit
- `references/cinematic-camera-and-vrm-clamps.md` — Film camera grammar & VRM 0.0/1.0 bone clamps
- `references/live-avatar-and-mixamo.md` — VTube Studio / OBS WebSocket & Mixamo `.fbx` retargeting
- `references/web-anime-vrm-rig.md` — Zero-install full-web 60fps cel-shaded VRM rig & WebCodecs MP4 export

## When to Trigger / Search Keywords

`kagami`, `vroid`, `.vroid`, `.vroidcustomitem`, `.vrm`, `threejs vrm`, `vrm bone clamp`, `dolly zoom`, `brushhair`, `uv island`, `web vrm anime`, `cel shader vrm`, `webcodecs mp4`

## Optional Support (Global & Indonesia)

All ARSENAL skills are **100% free & open source (MIT License)**. If this skill saved you time or helped your project, any optional tip genuinely helps keep it maintained and free for everyone!

| Platform | Best For | Payment Methods |
| :--- | :--- | :--- |
| **Direct QRIS** | **Indonesia · 0% Fee (Scan below)** | All m-Banking & E-Wallets (GoPay · DANA · OVO · ShopeePay) |
| [**SociaBuzz TRIBE**](https://sociabuzz.com/triwahyu45/tribe) | **Global / International** | PayPal · Visa · Mastercard · Amex · UnionPay · Apple Pay · Google Pay |
| [**Trakteer**](https://trakteer.id/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · Bank Transfer |
| [**Saweria**](https://saweria.co/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · ShopeePay · Virtual Account |

<p align="center">
  <img src="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png" width="220" alt="Direct QRIS DETRONICS ID - ELECTRONICS NMID ID1026581652942" /><br />
  <sub><b>DETRONICS ID - ELECTRONICS</b> · NMID: <code>ID1026581652942</code> · <a href="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png">Download QRIS</a></sub>
</p>

More skills, live demos & audio: [**ARSENAL Launcher**](https://triwahyu45.github.io/ARSENAL/#support-hub) · [**GitHub Hub**](https://github.com/triwahyu45/ARSENAL)
