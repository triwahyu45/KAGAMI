# Live Avatar Runtime (VTube Studio / OBS WebSocket) & Mixamo Retargeting

## 1. Live Avatar Runtime Integrations
- **VTube Studio Public API (`ws://127.0.0.1:8001`)**:
  - Request auth token once (`AuthenticationTokenRequest`), persist locally (never commit), then trigger hotkeys (`HotkeyTriggerRequest`), inject custom tracking parameters (`InjectParameterDataRequest`), or swap expressions in real time.
- **OBS Studio WebSocket v5 (`ws://127.0.0.1:4455`)**:
  - Use `obsws-python` (`pip install obsws-python`) to switch scenes (`set_current_program_scene`), toggle avatar overlay sources (`set_scene_item_enabled`), or start/stop recording cleanly from Python scripts.

---

## 2. Mixamo `.fbx` -> VRM Retargeting Pipelines
Adobe Mixamo has no public REST API (download `.fbx` *Without Skin* manually or via logged-in browser):
- **Runtime Web (`Three.js` + `@pixiv/three-vrm`)**: Load VRM via `VRMLoaderPlugin` and Mixamo `.fbx` via `FBXLoader`, map Mixamo `mixamorig:*` bone names to VRM humanoid bones (`vrm-mixamo-retarget` or custom quaternion delta map accounting for VRM 0.0 vs 1.0 Z-forward polarity), and play through `THREE.AnimationMixer`.
- **Offline Batch (`atelier` Headless Blender `bpy`)**: Use `saturday06/VRM-Addon-for-Blender` with `blender --background --python` to batch-retarget Mixamo `.fbx` clips onto `.vrm` armatures and export clean `.glb`/`.vrm`.
