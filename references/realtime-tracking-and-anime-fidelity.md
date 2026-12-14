# Real-Time Face Tracking (ARKit 52), Formant Lip-Sync & Anime Visual Fidelity

Clean-room architecture reference for driving **3D VRM (`@pixiv/three-vrm`)** and **2D WebGL2** anime avatars in the browser with zero external CDN dependencies, low-latency tracking, and broadcast-grade anime shading.

---

## 1. Zero-CDN Local MediaPipe ARKit 52 Face Tracking

1. **Bundle Assets Locally:** Ship MediaPipe Vision WASM binaries + `face_landmarker.task` directly under `public/mediapipe/` (`base: './'`) so the web studio never stalls or breaks on external CDNs.
2. **6-DOF Pose + Neutral Calibration + Deadzone:**
   - Decompose the 4×4 facial transformation matrix into Euler head angles (`yaw`, `pitch`, `roll`) and normalized head/body translation (`X/Y/Z`).
   - Provide a 1-click **Neutral Calibration** offset (`calibrateNeutral`) subtracted from live angles, plus a small deadzone around `0` to eliminate micro-drift when the user looks straight ahead.
3. **Per-Channel One-Euro Filter:**
   - Apply a **One-Euro Filter** independently to head angles, eye gaze, and ARKit 52 blendshape weights — yields rock-steady smoothing while still and instant low-latency snap during fast head turns or blinks.
4. **Immediate Boolean Edge Sync:**
   - Never throttle `faceDetected` (`true <-> false`) transitions behind a slow UI polling timer; flush UI telemetry immediately on edge flip so tracking indicators and idle fallback respond instantaneously.
5. **Privacy Mode (Point-Cloud Wireframe):**
   - Hide the raw RGB `<video>` feed and draw a lightweight dark cyan/green landmark wireframe overlay instead — lets users verify tracking alignment on stream/screenshots without exposing their webcam face.

---

## 2. Formant + Speech-Island Audio Lip-Sync & VBridger Mouth Mapping

- **Beyond Single-Axis Jaw Flapping:**
  - Combine RMS amplitude envelope with **percentile normalization** and **speech-island detection** (ignoring constant room-noise floors) + live **spectral formant cues** to drive distinct `aa / ih / ou / ee / oh` vowel weights rather than a single linear `mouthOpen` channel.
- **VBridger / ARKit Fine Mouth & Cheek Expression:**
  - Pair core jaw open with fine ARKit channels (`mouthFunnel`, `mouthPucker`, `mouthPress`, `cheekPuff`, `noseSneer`) to drive inner teeth opacity scaling, mouth cavity vertical lift, and subtle nose/cheek micro-motion.

---

## 3. Signature Anime Fidelity & Coupled Physics Conventions

Applicable to both Three.js VRM shaders and 2D WebGL2 rigs:
- **Brows & Upper Lashes Visible Over Bangs:**
  - Render eyebrows at **`~68%` alpha** and upper eyelashes at **`~28%` alpha** in a secondary over-bangs pass (or MToon renderOrder/depth-test pass) so facial emotion reads clearly even under heavy anime bangs.
- **Dynamic Forehead Cast Shadow:**
  - Project a subtle dynamic bangs shadow onto the forehead/skin layer rather than baking a static line.
- **Unified `Body -> Neck -> Head` Forward Kinematics:**
  - Evaluate head pivot strictly from the live deformed neck/torso endpoint (`Body -> Neck -> Head`) to eliminate neck/jaw gaps at large body leans.
- **Coupled Multi-Pendulum Physics Chains:**
  - Cascade spring/pendulum dynamics from root -> mid -> tip for hair strands, ahoge, ears/headgear, 2D eye jelly micro-bounce, outer lash micro-wiggle, skirt/ribbons, sleeves, and optional tail S-waves.

---

## 4. Zero-Deploy Static Web Viewer & Extreme-Pose Playwright QA

- **Static Zero-Deploy Sharing (`?pkg=owner/repo`):**
  - Keep engine code 100% character-agnostic; load character bundles dynamically via URL query (`?char=<id>` or `?pkg=<owner>/<repo>`) and deploy the static bundle to Cloudflare Workers Static Assets (`not_found_handling: "single-page-application"`, zero external CDN fonts).
- **Mobile Studio Ergonomics (`< 1024px`):**
  - Use `100dvh` + `viewport-fit=cover`, non-blocking translucent bottom sheets (`max-height: 42dvh`, no backdrop dim), gentle vertical framing lift (`0.08–0.10`), and keep idle webcam `<video>` hidden (`1×1 opacity: 0`) until tracking is active.
- **Mandatory Extreme-Pose Playwright Visual QA:**
  - Capture and inspect Desktop (`1440×900`) and Mobile (`390×844` @ 2x) screenshots with WebGL enabled:
    1. Hold torso still -> test neutral, yaw, pitch, and roll independently at both limits.
    2. Isolate left/right arm sliders at `±0.5` and `±1.0`.
    3. Combine head motion + body lean + opposite arm movement -> inspect close-ups of jaw/neck/shoulder joins, tail attachment, and garment clipping.
    4. Require **0 console errors**, **0 page errors**, and **0 failed asset requests**.
