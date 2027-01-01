---
name: kagami
description: "PRIMARY VRoid Studio (.vroid) & VRM 3D Character/VTuber Rig suite (Protobuf/UV/BrushHair, NINGYO v2.0 MCP, Three.js 60fps cel-shaded VRM 0.0/1.0 rigs, WebCodecs MP4, VTube Studio/OBS). Use when editing .vroid avatars, rigging VRM characters, or building VTuber/Three.js VRM scenes. NOT for 3D props/environments (kura) or TTS/loudness (sonic)."
license: MIT
compatibility: Windows/Cross-platform, Three.js / @pixiv/three-vrm, VRoid Studio (.vroid)
---

# Kagami — 3D Character & Cinema Rig

Unites **VRoid binary/UV engineering & NINGYO v2.0 MCP automation** with **film camera grammar and VRM anatomical bone guardrails** so 3D characters look custom-crafted and move naturally without inverted knees or elbows.

---

## NINGYO v2.0 Companion MCP (38 Tools)

- **Plugin Architecture**: `VroidStudioMcp.dll` + `NingyoExtensions.dll` (`127.0.0.1:17891/mcp`) adds 15 tools (`export_vrm` v2 with optimization flags, `undo`, `redo`, `body_metrics`, `look_get`/`look_set`, `accessory_list`/`add`/`remove`/`params`, `expressions_list`/`expression_set`, `texture_list`/`texture_export_layer`/`texture_import_layer`, `photobooth`) plus `CameraRebindPatch`.
- **Headless by default.** Check whether VRoid is already running and whether NINGYO responds at the local endpoint above. Never launch or restart the GUI just to test MCP. If offline, continue with file-based checks where possible and report which live operations need VRoid.
- **Interactive work and deployment.** Only launch VRoid visibly when the user requests or approves it. Use `"C:\Program Files (x86)\Steam\steam.exe" -applaunch 1486350` for an interactive window. For an authorized deployment, use `NINGYO/scripts/build.ps1 -DeployToVroid` after confirming that VRoid Studio is closed.

---

## Sub-Modules
- **Golden Starter**: [`templates/vrm_viewer_starter.html`](templates/vrm_viewer_starter.html) (single-HTML Three.js VRM 0.0/1.0 cel-shaded viewer starter) · Low-token custom game character preset engine [`scripts/apply_preset.py`](scripts/apply_preset.py) + [`assets/presets/catalog.json`](assets/presets/catalog.json) (`character@1`: `name`, `role`, `hair_color`, `outfit_color`, `eye_color`).

- **VRoid Protobuf & UV Schemas**: [`references/vroid-protobuf-and-uv.md`](references/vroid-protobuf-and-uv.md)
- **Close-Up Visual Audit & Overlay**: [`references/vroid-closeup-audit.md`](references/vroid-closeup-audit.md)
- **Film Camera Grammar & VRM 0.0/1.0 Clamps**: [`references/cinematic-camera-and-vrm-clamps.md`](references/cinematic-camera-and-vrm-clamps.md)
- **Live Avatar Runtime (VTube Studio / OBS) & Mixamo Retargeting**: [`references/live-avatar-and-mixamo.md`](references/live-avatar-and-mixamo.md)
- **Zero-Install Full-Web 60fps Cel-Shaded VRM Rig (WebCodecs MP4)**: [`references/web-anime-vrm-rig.md`](references/web-anime-vrm-rig.md) *(single-HTML `importmap` Three.js + `@pixiv/three-vrm`, warm sepia inverted-hull outlines, 2-tone `MToonMaterial` cel ramp, fixed-substep springs, & direct browser MP4 export; for pure 2D/2.5D Bezier puppets use `STUDIO`)*
- **Real-Time Face Tracking (ARKit 52), Formant Lip-Sync, Anime Over-Bangs Shading & Static Web Viewer QA**: [`references/realtime-tracking-and-anime-fidelity.md`](references/realtime-tracking-and-anime-fidelity.md) *(local zero-CDN MediaPipe + One-Euro Filter + Privacy Point-Cloud mode, speech-island/formant vowel lip-sync, VBridger fine mouth/cheek mapping, 68%/28% brows-over-bangs anime shading, coupled pendulum physics, & extreme-pose Playwright QA)*
- **Autonomous Persona Brain & 4GB-VRAM Hybrid Routing**: [`references/autonomous-persona-brain.md`](references/autonomous-persona-brain.md) *(4GB VRAM local `num_ctx <= 4096` + single-key-per-provider cloud/local fallback, persona memory & emotion state machine, throttled vision commentary, and live TTS → viseme → VTube Studio / Web VRM / OBS bridge)*
- **Parametric Photo-to-3D Character, Hair & Neural Cloth (`GNM` + `GLR-v4` + `mesh-2-hair` + `NeDO` + `Humanoit`)**: [`references/parametric-photo-to-3d-character.md`](references/parametric-photo-to-3d-character.md) *(Apache-2.0/MIT photo→3D fitting, 729-landmark TFLite, WebGPU hair + `.abc`, neural cloth solver, Remotion/Three.js loop, Colab caching, & **10-step Three.js character realism ladder**)*
- **15 Natural Character Animation Techniques (Procedural, IK & Physics)**: [`references/natural-character-motion-15.md`](references/natural-character-motion-15.md) *(Gait, Foot Locking, Counter Rotation, Overlapping Action, Additive Lean, Stride/Motion Warping, Anticipation, Hang Time, Landing Recovery, Surface Normal, Hand IK, Inertialization, Kinetic Chain, Active Ragdoll + prompt spec & QA checklist)*
---

## Quick Workflow

1. Check VRM spec/bones offline via `python -B scripts/vrm_check.py avatar.vrm --strict --json` (and probe NINGYO MCP if live VRoid editing is requested).
2. Copy [`templates/vrm_viewer_starter.html`](templates/vrm_viewer_starter.html) or edit the `.vroid` scene with 3-pillar PBR/Fresnel/eye-level realism.
3. Run `lockFeetToGround` before arm IK, capture multi-angle close-ups (`--precheck`), and inspect visually.
4. Fix polarity/clipping defects and re-verify before final export.

## Top Pitfalls

- **Inverted knees/elbows:** Mixing VRM 0.0 and 1.0 bone polarity flips joint direction; always verify with `vrm_check.py`.
- **IK running before `lockFeetToGround`:** Shifts seated actors and floats hands/props; ground first, then IK.
- **Flat materials or raw `ConeGeometry` light shafts:** Use roughness/noise variation and Fresnel GLSL fade instead.
- **Dynamic prop meshes vanishing:** Set `frustumCulled = false` and recompute bounding spheres after vertex updates.

## Example Prompt → Output

- *Prompt:* "Audit `mascot.vrm` and preview it in a clean cel-shaded web viewer."
- *Output:* `vrm_check.py --strict --json` verdict + copied `vrm_viewer_starter.html` + inspected close-up screenshots with zero inverted joints.

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before delivering any `.vroid` edit or Three.js VRM scene:
1. Run multi-angle close-up screenshots (`vroid-studio` MCP `batch`/`screenshot` or `--precheck` keyframe PNGs) and inspect via `read_file`.
2. Confirm zero inverted knees/elbows (VRM 0.0 vs 1.0 polarity), zero UV clipping, and natural head/neck bounds; fix and re-verify first.
- Inspect VRM headers, bones, expressions, and metadata offline with [vrm_check.py](scripts/vrm_check.py): `python -B scripts/vrm_check.py avatar.vrm --strict --json`.

## 3-Pillar WebGL Cinema Realism (Anti-"Game HP Jadul" Rules)

Never ship flat-colored, hard-edged Three.js scenes. Enforce all three realism pillars on every 3D environment:
1. **01 Bahan (Zero Flat Colors):** Every architectural/prop surface (asphalt, concrete, curb, steel, walls, bus panels) MUST carry noise, grime/dirt variation, and roughness/normal variation (Poly Haven PBR maps or procedural multi-frequency canvas noise + roughnessMap). Never use flat uniform `MeshStandardMaterial({ color })` alone.
2. **02 Cahaya (Real Bounce & Fresnel Soft-Fade — Never Hard-Edged Cones):**
   - NEVER use raw `ConeGeometry` + `MeshBasicMaterial({ opacity })` for volumetric shafts/headlights (produces fake solid-colored triangle overlays).
   - Use custom GLSL `ShaderMaterial` combining **view-space Fresnel edge fade** (`pow(abs(dot(normalize(vNormal), normalize(vViewDir))), 2.2)`) × **longitudinal smoothstep fade** so light beams dissolve seamlessly into air.
   - Pair with **real-time planar mirror reflections (`Reflector`)** under semi-transparent wet-puddle roughness maps + warm/cool ground-bounce `PointLight` fills so light visibly bounces onto roads, curbs, and legs.
   - Keep face/phone `PointLight` bounce restrained (`<= 0.18`) with `ACESFilmicToneMapping` (`exposure <= 0.90`) so VRM MToon skin never blows out to white.
3. **03 Kamera (Eye-Level Street Perspective & Smooth Motion):**
   - Avoid flat orthographic-feeling side-on establishing shots (`nyamping, datar`). Place wide cameras at human eye-level (`1.45–1.65 m`) with a wide cinema lens (`22–28 mm` eq. / `46–54°` FOV) angled down the street toward a vanishing point for real architectural depth.
   - Use smooth cubic-damped curves (`60 fps` for flagship cinema shorts) and `toneMapped: false` high-res HTML/CSS-rendered PNG + live canvas overlays for readable in-world smartphone screens.

## Verified Lessons: Three.js VRM Short Films (Halte Hujan)
- [Floating phone / chin-raised hands / cropped heads] -> [`lockFeetToGround` ran AFTER arm IK, shifting seated actors] -> [Run `lockFeetToGround` + `updateMatrixWorld(true)` first, then IK with targets relative to live chest/hips world positions, then phone, then camera.]
- [Cuff/fingers covering phone screen in OTS shots] -> [Phone offset along bone-to-head dir] -> [Offset phone along its own screen normal (+Z) and drive camera from phone quaternion (`phoneFrontCam`).]
- [AAC came out 96 kHz; piano inaudible] -> [`loudnorm` upsamples; raw PD piano ~-31 LUFS] -> [`loudnorm` BGM before ducking, `aresample=48000`, output `-ar 48000`.]
- [Indonesian TTS mispronounced] -> [Fish Audio s2.1-pro-free] -> [Gemini Live `Zephyr` + faster_whisper check read cleaner.]
- [Awkward flat-palm umbrella grip / handle drifting off fist] -> [Leaving `rightHand` in T-pose or offsetting prop post-IK] -> [Orient `rightHand` in world space (`thumb=+Y`, fingers forward, palm inward), curl fingers tightly, and snap grip strictly to curled palm center (`avg(IndexProx, LittleProx) -> MiddleInter`) with zero post-offset.]
- [Blurry translucent vertical bar crossing camera in 3D rain] -> [Instanced rain cylinder passing `<0.65m` from lens] -> [Cull raindrop instances within `distCam < 0.72m` of active camera position.]
- [Subtitles colliding with Shorts/Reels/TikTok bottom UI] -> [`bottom: 12–15%` covered by username/caption] -> [Place vertical 9:16 subtitles at `bottom: 24%–26%` with generous word spacing (`gap: 10px 20px`).]
- [Dynamic parametric 3D mesh (e.g. umbrella canopy) vanishing mid-scene while ribs stay visible] -> [Three.js `frustumCulled=true` uses zero-radius frame-0 bounding sphere] -> [Set `frustumCulled = false` on all dynamic prop meshes AND call `computeBoundingSphere()` after vertex updates.]
- [Robotic looping clap / cuff covering two-hand phone macro] -> [Blending looping `talk_gestures.vrma` under IK or placing wrists flush with phone front] -> [Use direct procedural pose+IK without conflicting VRMA clips, and place phone wrists behind bottom corners (`-pNorm * 0.044, -pUp * 0.072`) so thumbs frame screen cleanly without blocking text.]
- Always `--precheck` PNGs of every shot via read_file before full render.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. VRM version (`0.0 / 1.0`), shader look (`MToon cel / soft`), and target app (`Three.js / VTube Studio / OBS`)) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: KAGAMI` (or `Skill: KAGAMI (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary-safe `.gitignore` (`.vrm`/`.vroid`, `.mp4`, frames, `node_modules/`, `dist/`, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified rig/shader/script iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill KAGAMI --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).