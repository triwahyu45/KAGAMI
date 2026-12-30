# Parametric Photo-to-3D Character & Strand-Hair Pipeline (Open-Source)

Curated Apache-2.0 / MIT toolchain for turning reference photos or AI-generated `.GLB` busts into parametric 3D heads/bodies with dense tracking and production strand-hair grooms — runnable on **RTX 3050 4 GB + RAM** or **Google Colab**.

---

## 1. Verified Ecosystem Stack (`2026-12-28`)

| Tool | License / Source | Key Capability | Role in Pipeline |
| :--- | :--- | :--- | :--- |
| **`google/GNM`** | Apache-2.0 · [GitHub](https://github.com/google/GNM) *(10.5k★)* | Parametric 3DMM ecosystem (**GNM Head**, **GNM Body** preview w/ hands, **GNM Prediction** monocular fitting) | Photo(s) → clean parametric 3D human head/body mesh |
| **`google/glr-v4`** | Apache-2.0 · [HuggingFace](https://huggingface.co/google/glr-v4) *(ungated, 123k dl)* | ViT regressor predicting **729 dense 2D landmarks** (663 face + 66 tongue) + uncertainty (`448×448` ROI, TFLite fp32; `GLR-Small` **~33 MB** CPU-ready) | High-density tracking & GNM v4.0 3D fitting input |
| **`vibegameengine/mesh-2-hair`** | MIT · [GitHub](https://github.com/vibegameengine/mesh-2-hair) *(602★)* | Single-mesh `.GLB` portrait → watertight head + multi-zone 3D strand hair/facial hair groom, WebGPU FTL-XPBD physics, Blender-style Hair Curves sculpting | Fixes plastic/fused AI hair; exports **Ogawa Alembic `.abc`** for Blender 4.3+ / UE5 |
| **`azakhary/humanoit`** | MIT · [GitHub](https://github.com/azakhary/humanoit) *(8.2k★)* | Browser Three.js 3D character editor (Node 22+): sculpting, strand hair, garments, animation, `.GLB`/`.OBJ` export | Zero-Blender interactive sculpting & wardrobe prototyping |
| **`zhojyu/nedo`** | Apache-2.0 · [GitHub](https://github.com/zhojyu/nedo) *(2.7k★)* | **Neural Deformable Optimizer (NeDO)** — self-supervised neural cloth/deformable solver (`SolverNeDO` / Newton integration, pretrained `.pt`, Linux CUDA 12) | Fast realistic multi-layer cloth/garment motion without heavy offline FEM sim |

---

## 2. Seamless Looping 3D Character Showcase Architecture
Verified production combo (*GNM v4 + `mesh-2-hair` + `NeDO` + `Remotion` + `Three.js`*):
- **Body & Face:** `88`-joint rigged cast + `24` OpenXR facial shapes from `GNM v4`.
- **Hair Shading:** continuous 3D hair strands from `mesh-2-hair` rendered with **WebGL2 Kajiya-Kay / Marschner** anisotropic shading.
- **Cloth & Curtain Physics:** two-layer neural cloth / draped fabric motion driven by **`NeDO`** (note: tested on Linux + NVIDIA CUDA 12 — use **Colab/`NOVA`** when running on Windows/4 GB VRAM laptops).
- **Deterministic Loop Check:** render with **`Remotion` + `Three.js`** using a **synced figure-8 ping-pong loop (`frame 0 === frame N`)**. Matching endpoints only guarantees $C^0$ positional closure — inspect seam velocity (no kink/reversal pop) and warm-up/crossfade hair or cloth simulation state before claiming a seamless loop.

---

## 3. Recommended Workflow (Photo → Rigged `.GLB` / Blender)

1. **Capture Clean Inputs:** shoot balanced-lighting references across **~6 angles** (front, left/right 45°, left/right profile, slight upward/downward) to minimize back-head hallucination.
2. **Dense Landmarks + Parametric Fit:** run **`GLR-Small`** (`glr_head_small_v4_0`, CPU/TFLite, `expansion_factor: 0.2`) to extract 729 landmarks + uncertainty → feed into **`GNM Prediction`** for monocular 3D head/body fitting.
3. **Hair Groom Rescue:** export the bare/chroma-keyed bust `.GLB` → run **`mesh-2-hair`** to build multi-zone cranial locks & facial hair → export **Ogawa `.abc`** straight into Blender 4.3+/5.x (or keep in WebGPU for real-time).
4. **Handoff:**
   - **VRM / VTuber / Three.js anime rig:** convert/retarget via `KAGAMI` (`vrm_check.py --strict --json`, `lockFeetToGround` first).
   - **Photoreal PBR / cinema shorts:** shade & light in `ATELIER` (`STUDIO-BENCH` + `AgX`).

---

## 4. Low-VRAM & Colab Practical Notes
- **Local laptop (RTX 3050 4 GB, 16–20 GB RAM):** `GLR-Small` (~33 MB TFLite) runs smoothly on CPU; browser `mesh-2-hair` / `humanoit` run locally with WebGPU/Three.js.
- **Colab offloading (`NOVA`):** run `NeDO` (CUDA 12 Linux) and heavy multi-view `GNM` fitting on Colab; cache Python dependencies on **Google Drive** so each session skips full reinstalls (total end-to-end demo render typically well under 1 hour depending on connection).
- **License boundary:** all five tools above are permissive (`Apache-2.0` / `MIT`), unlike many proprietary avatar SDKs — always verify downstream texture/reference-photo rights before commercial shipping.

---

## 5. 10-Step Real-Time 3D Character Realism Ladder (Browser / Three.js)
Upgrade a bare character mesh **one toggle at a time** (verified on `@arieladhidevara` / *thejawara.com* mobile-browser breakdown — never ask vaguely *"make it realistic"*):

| Step | Technique | Why It Matters |
| :-: | :--- | :--- |
| `01` | **Wireframe Overlay** | Inspect topology & triangle budget (e.g. `~30K` tris) before skinning |
| `02` | **Linear Blend Skinning (`LBS`)** | Smooth bone-weight deformation across torso & limbs |
| `03` | **Two-Bone IK** | Grounded ankle/foot contact & natural knee/elbow bends |
| `04` | **UV Checker** | Catch stretching/distortion *before* painting any texture |
| `05` | **Tangent-Space Normals** | Embossed shirt folds & seam relief with zero extra triangles |
| `06` | **GGX Roughness** | Separate glossy skin/leather sheen from matte fabric |
| `07` | **Facial Blendshapes** | Expressive morph targets (frown → grin, blinks, visemes) |
| `08` | **Three-Point Lighting** | Shape facial planes cleanly with **Key · Fill · Rim** |
| `09` | **PCF Shadow Mapping** | Soften grounded contact shadows under boots/feet |
| `10` | **Depth of Field (`DoF`)** | Keep the hero face sharp while softly blurring the background |

*Tip:* pair with `PRISM`'s `procedural-3d-nature-and-wipe.md` §3 for the surrounding 12-technique urban scene + split-wipe showcase pattern.
