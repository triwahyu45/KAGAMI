# Zero-Install Full-Web 60fps Cel-Shaded VRM Anime Rig (Browser Studio + WebCodecs)

Lightweight, 100% browser-native **Three.js + `@pixiv/three-vrm`** character animation architecture delivering **2D-anime cel-shaded smoothness at 60 FPS on 1s** with zero desktop software install (no Blender, Unity, VRoid desktop launch, Vite bundler, or FFmpeg install required).

---

## 1. Routing: Web-VRM 3D Cel vs `STUDIO` 2D/2.5D Vector Puppet

- **Use `STUDIO` (`references/web-2d-puppet-rig.md`)** when building pure 2D/2.5D Moho-style Bezier vector characters, props, or ultra-light Canvas2D rigs (`~30 KB` code, no `.vrm` asset needed).
- **Use this `KAGAMI` Web-VRM Cel Rig** when the script requires **true 360° camera orbits, dramatic perspective dolly-zooms, multi-angle over-the-shoulder staging, or full-body turns** while preserving crisp 2D anime cel look, buttery 60fps motion, and single-HTML zero-install portability.

---

## 2. Zero-Install Single-HTML ESM Architecture (`importmap`)

Load pinned ESM builds directly in any modern browser (open via `python -m http.server` or static hosting — zero `npm install` or desktop apps):

```html
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.0/examples/jsm/",
    "@pixiv/three-vrm": "https://cdn.jsdelivr.net/npm/@pixiv/three-vrm@3.3.3/lib/three-vrm.module.min.js",
    "mp4-muxer": "https://cdn.jsdelivr.net/npm/mp4-muxer@5.1.4/+esm"
  }
}
</script>
```

### Lightweight Web Performance Budget (Locked 60 FPS on Integrated GPUs)
- **Mesh & Textures**: Optimize `.vrm` under `<= 25,000` triangles with `<= 1024px` WebP/PNG textures (run `KURA` `gltf-transform` texture resize/WebP pass when heavy).
- **Renderer**: `antialias: true`, `powerPreference: 'high-performance'`, cap `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5))` in interactive mode (`1.0` at exact `1080×1920` during export).
- **Lighting**: Single `DirectionalLight` key + `AmbientLight` fill — **disable heavy real-time shadow maps on anime faces** (`castShadow = false` on face/hair; use a soft blob shadow plane under feet) to prevent jagged 3D nose-shadow artifacts AND double frame rate.

---

## 3. 2D Anime Cel-Shading & Warm Sepia Inverted-Hull Outlines

Eliminate the plastic "3D game model" look by enforcing strict **2-tone flat cel shading + warm sepia outlines** across every `MToonMaterial`:

```javascript
export function applyAnime2DCelStyle(vrm, isVrm1 = true) {
  const sepiaOutline = new THREE.Color(0x4a3832); // warm sepia — never harsh #000000
  vrm.scene.traverse((obj) => {
    if (!obj.isMesh) return;
    const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
    for (const mat of mats) {
      if (!mat?.isMToonMaterial) continue;
      // Hard 2-tone anime cel step (no muddy 3D Lambert falloff)
      mat.shadingToonyFactor = 0.96;
      mat.shadingShiftFactor = -0.04;
      // Hue-shifted warm/cool cel shadows instead of desaturated grey
      const isSkin = /skin|face|body/i.test(mat.name || obj.name);
      mat.shadeColorFactor = new THREE.Color(isSkin ? 0xd8a79c : 0x566482);
      // Warm sepia inverted-hull outline scaled cleanly in world coordinates
      mat.outlineWidthMode = 'worldCoordinates';
      mat.outlineWidthFactor = isSkin ? 0.0020 : 0.0026;
      mat.outlineColorFactor = sepiaOutline.clone();
      mat.outlineLightingMixFactor = 0.35;
      // Restrained brightness for VRM 1.0 vs 0.0 parity
      if (isVrm1 && mat.color) mat.color.multiplyScalar(0.58);
      mat.needsUpdate = true;
    }
  });
}
```

- **Key Light Angle**: Place `DirectionalLight` at clean 3/4 anime angle (`azimuth 35°`, `elevation 24°`, `intensity 1.15`) + `AmbientLight(0xffffff, 0.62)` + `THREE.ACESFilmicToneMapping` (`toneMappingExposure = 0.88`).
- **Backdrop Separation**: Place a pre-blurred 2D anime background illustration (`CanvasTexture` or flat plane behind character) with subtle camera parallax so 3D VRM blends effortlessly into 2D anime framing.
- **Fallback Outlines for Non-MToon GLBs**: Attach a cloned `THREE.BackSide` mesh with vertex-normal extrusion (`pos += normal * outlineWidth`) tinted `#4A3832` (`depthWrite: true`, `side: THREE.BackSide`).

---

## 4. 60 FPS on 1s Pose Mixer, Fixed-Substep Springs & Expressions

- **Smooth 60 FPS Pose Interpolation (`Interval = 1`)**:
  - Evaluate bone rotations via **Cubic Hermite / Catmull-Rom spline + `Quaternion.slerp`** at every 60fps frame (zero stepped 12fps jitter).
  - Always enforce VRM 0.0 vs VRM 1.0 anatomical polarity and biological head/neck/arm clamps from [`references/cinematic-camera-and-vrm-clamps.md`](cinematic-camera-and-vrm-clamps.md).
  - Layer overlapping phase offsets: `eyeLook` leads head by `2–3f`, `head` leads `chest` by `3–5f`, continuous `0.28 Hz` breathing on `chest.rotation.x` (`±0.022 rad`) + `hips.position.y` (`±0.004 m`).
- **Fixed-Substep `VRMSpringBoneManager` + Wind**:
  - Never pass variable `requestAnimationFrame` delta straight to `vrm.update(dt)` during export or lag spikes (causes hair/skirt explosion).
  - Step `vrm.update(1 / 120)` **twice per 60fps frame**, run a **`0.5s` (60-substep) warm-up pre-roll** before `t = 0`, tune `dragForce` in `0.48–0.75`, and modulate `joint.settings.gravityDir` subtly with dual-harmonic wind waves (`Math.sin(t * 2.1) + 0.4 * Math.sin(t * 4.7)`).
- **Parametric `ExpressionManager` Blink & Audio Lip-Sync**:
  - **Blink**: Drive `vrm.expressionManager.setValue('blink', blinkCurve(t))` with asymmetric `0.06s` close / `0.03s` hold / `0.11s` ease-out open.
  - **Smooth Lip-Sync**: Drive `aa`, `ih`, `ou`, `ee`, `oh` from Web Audio `AnalyserNode` formant/RMS bands or `words.json` timelines, clamping total viseme weight (`sum <= 1.0`) so jaw geometry never stretches unnaturally.
  - **Mood Blending**: Smoothly cross-fade `happy`, `relaxed`, `angry`, `surprised` (and snap cleanly to `Step` keys for comedy deadpan punchlines paired with FOV punch-in + crimson overlay flash).

---

## 5. 100% Client-Side Deterministic WebCodecs MP4 Export

Export locked **60fps H.264 High MP4** straight from Chrome/Edge without FFmpeg, Playwright, or server rendering by passing `renderer.domElement` directly into WebCodecs `VideoFrame`:

```javascript
import { Muxer, ArrayBufferTarget } from 'mp4-muxer';

export async function exportVrmMP4(renderer, scene, camera, vrm, applyBeatAt, {
  fps = 60, durationSec = 10, bitrate = 12_000_000,
} = {}) {
  const canvas = renderer.domElement;
  const muxer = new Muxer({
    target: new ArrayBufferTarget(),
    video: { codec: 'avc', width: canvas.width, height: canvas.height },
    fastStart: 'in-memory',
  });
  const encoder = new VideoEncoder({
    output: (chunk, meta) => muxer.addVideoChunk(chunk, meta),
    error: (err) => { throw err; },
  });
  encoder.configure({
    codec: 'avc1.640028',
    width: canvas.width,
    height: canvas.height,
    bitrate,
    framerate: fps,
  });

  const subDt = 1 / (fps * 2);
  // Deterministic 0.5s spring warm-up before frame 0
  for (let w = -Math.round(fps * 0.5); w < 0; w++) {
    applyBeatAt(w / fps);
    vrm.update(subDt);
    vrm.update(subDt);
  }

  const totalFrames = Math.round(durationSec * fps);
  for (let i = 0; i < totalFrames; i++) {
    applyBeatAt(i / fps);
    vrm.update(subDt);
    vrm.update(subDt);
    renderer.render(scene, camera);
    const vf = new VideoFrame(canvas, { timestamp: Math.round((i * 1_000_000) / fps) });
    encoder.encode(vf, { keyFrame: i % (fps * 2) === 0 });
    vf.close();
    if (encoder.encodeQueueSize > 8) await new Promise((r) => setTimeout(r, 0));
  }
  await encoder.flush();
  muxer.finalize();
  return new Blob([muxer.target.buffer], { type: 'video/mp4' });
}
```
*(Fallback for non-WebCodecs browsers: `canvas.captureStream(60)` + `MediaRecorder`; or headless Playwright + FFmpeg for CLI batching and `SONIC` `-14 LUFS` audio mastering.)*

---

## 6. Self-Audit Pre-Export Gate

Before finalizing any browser VRM cel-shaded short:
1. Inspect front, 3/4, and close-up preview frames via `read_file` (or in-browser snapshot grid): verify zero inverted VRM 0.0/1.0 elbows/knees, clean `#4A3832` warm sepia outlines (no black clumps on eyelashes/mouth), and crisp 2-tone face shading without 3D nose-shadow artifacts.
2. Confirm `0.5s` spring warm-up ran before frame 0 (zero opening hair-whip) and exported MP4 plays at locked `60fps` H.264/AAC with zero dropped frames.
