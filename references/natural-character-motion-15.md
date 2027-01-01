# 15 Natural Character Animation Techniques (Procedural, IK & Physics Reference)

> Absorbed from `@anotechhub` (`DhpP6SgJXNA`, 2027-01-01, Bujang Ganong / Reog Ponorogo side-by-side comparison). Use these exact terms and formulas when authoring **Three.js / VRM**, **Blender `bpy`**, **MuJoCo**, or **LLM-prompted** character motion so characters never look robotic or stiff.

## Scope & Trigger Context
- **Triggers**: "natural animation", "stiff animation", "walk cycle", "gait", "foot locking", "foot sliding", "counter rotation", "overlapping action", "additive lean", "stride warping", "anticipation", "hang time", "landing recovery", "motion warping", "surface normal", "hand IK", "inertialization", "kinetic chain", "active ragdoll", "Reog / martial arts / dance motion".

---

## 1. Master Reference Table (15 Techniques)

| # | Technique | Core Meaning | Stiff (Avoid) | Natural Cue (Target) | Primary Formula / Implementation Cue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Gait** | Step-cycle pattern controlling foot contact order & weight transfer | Flat-footed robot shuffle, constant hip height | **Heel-first roll** (`heel -> flat -> toe-off`) + vertical CoM bob (2× step freq) | `hips.y += A * abs(sin(phase))`; ankle pitch leads knee flexion on strike |
| **2** | **Foot Locking** | Pin stance foot in world space while bearing weight | Feet ice-skate / slide across the ground | Stance foot stays glued until heel-lift threshold | Capture `lockPosWorld` on `contact=true`; solve leg 2-bone IK to `lockPosWorld` until `phase > toeOff` |
| **3** | **Counter Rotation** | Rotate shoulders opposite to hips for balance | Torso and pelvis lock as one rigid box | Pelvic yaw `+θ` paired with chest/shoulder yaw `-k·θ` (`k ≈ 0.5–0.8`) | `chest.y = -0.65 * hips.y` (+ slight opposite arm swing in phase with opposite leg) |
| **4** | **Overlapping Action** | Secondary parts (hair, cloth, plumes, mask tassels) lag behind root motion | Rigid helmet/hair moving in lockstep with head | Hair/cloth trails start, overshoots stop, settles smoothly | Damped spring / Verlet chain or VRM `springBoneManager` with `dragForce 0.35–0.7`, `stiffness 0.25–0.8` |
| **5** | **Additive Lean** | Layer banking/pitch tilt over base locomotion when turning or accelerating | Upright vertical spine even on tight high-speed turns | Body leans inward toward turn radius & forward on accel | `leanRoll = clamp(speed * yawRate * k, -0.35, 0.35)`; apply **additively** on `spine`/`hips` |
| **6** | **Stride Warping** | Scale step length dynamically with movement speed | Short fast tip-toe steps or slow giant leaps | Stride stretches smoothly with speed while cadence caps naturally | `strideLen = lerp(baseStride, baseStride * (v / vRef), alpha)`; clamp IK reach to `<= 0.96 * maxLegLen` |
| **7** | **Anticipation** | Wind-up pose telegraphing intent before the main action | Instant jump/punch from straight standing pose | Deep squat / hip drop + torso coil before explosive push-off | Insert `0.12–0.28s` ease-in compression (`hips.y -= h*0.18..0.28`, knee bend, slight opposite twist) |
| **8** | **Hang Time** | Perceived slow-down / hold around jump apex for dramatic readability | Linear triangle arc (`up -> instant down`) | Character lingers briefly near peak with tucked legs | Natural parabola `y(t)=v0·t-0.5·g·t²` or mild apex `smoothstep` gravity easing (`0.75–0.9× g` near `|vy| < eps`) |
| **9** | **Landing Recovery** | Absorb impact through knee/hip flexion before returning upright | Stiff straight-legged stop on ground impact | Impact squash into knees/hips, then damped rebound to neutral | Trigger `impactVel` spring impulse into `hips.y` (`down -> settle`) over `0.18–0.35s` with foot lock |
| **10** | **Motion Warping** | Adjust root trajectory/scale so action meets an exact target point/ring | Character jumps short/overshoots hoops, ledges, or props | Arc curves cleanly to pass through hoop or land on exact marker | Compute delta `Δp = targetPos - refRootEnd`; distribute smoothly via window weight `w(t) ∈ [0,1]` across flight/approach |
| **11** | **Surface Normal** | Align character up-vector with the supporting surface (slopes, walls, curved props) | Character stays world-vertical on angled ground or walls | Up-axis smoothly aligns to surface normal ("wall becomes floor") | `qTarget = Quaternion.setFromUnitVectors(UP, smoothNormal)`; `slerp` root orientation with raycast normal |
| **12** | **Hand IK** | Fix target palm position/orientation; auto-solve shoulder & elbow angles | Floating palms during handstands, pushes, wall leans, or grips | Palms plant flush on ground/wall/prop with valid elbow pole | `solveTwoBoneArmIK(shoulder, elbow, wrist, targetPos, poleVec)` **after** grounding (`lockFeetToGround`); match wrist normal |
| **13** | **Inertialization** | Smoothly decay residual pose offset + velocity from previous clip into new clip | Hard snap / pop or muddy linear crossfade between poses | Zero-hitch transitions preserving momentum across pose switches | Track offset `x0 = oldPose - newPose`, `v0 = oldVel - newVel`; decay via critically damped spring or quintic polynomial over `t1` (`0.12–0.28s`) |
| **14** | **Kinetic Chain** | Propagate power sequentially from ground up: feet → hips → torso → shoulders → arms → prop | Arm waves alone with static lower body (weak/weightless) | Whip-like phase-delayed impulse wave launching from rooted stance | Stagger peak angular velocity per link by `Δt ≈ 0.04–0.08s` distally; lock back foot during push-off |
| **15** | **Active Ragdoll** | Physics simulation responding to hits while PD-driving joints toward target pose | Pure floppy ragdoll collapse OR zero reaction to collisions | Hit throws character backward while limbs still fight/recover via muscle torque | `τ = Kp * (qTarget - q) - Kd * qDot`, scale `Kp` down briefly on impulse (`0.15–0.4s`), then ramp back for recovery |

---

## 2. Ready-to-Paste Animation Prompt Spec

Include only the relevant subset when prompting **Claude / Three.js / Blender `bpy` / WebGL** character animations:

```text
Apply these natural-motion constraints (avoid robotic/stiff movement):
- Locomotion: Gait (heel-first roll + 2x step-freq hip bob), Foot Locking (world-pin stance foot via leg IK), Counter Rotation (chest yaw opposite hips), Stride Warping (scale step length with speed), Additive Lean (bank into turns).
- Jump & Contact: Anticipation (0.18s deep squat wind-up), Hang Time (subtle apex slowdown + tucked knees), Landing Recovery (knee/hip impact absorption + damped rebound), Motion Warping (warp root arc onto exact target/ring), Surface Normal (slerp up-axis to ground/wall normal), Hand IK (plant palms flush via 2-bone IK with elbow pole).
- Feel & Physics: Overlapping Action (lagged damped springs for hair/cloth/plumes), Inertialization (decay pose+velocity delta smoothly on transitions), Kinetic Chain (phase-delayed power wave feet -> hips -> torso -> arms -> prop), Active Ragdoll (PD-driven muscles yielding briefly to hit impulses before recovering).
```

---

## 3. Stiff-vs-Natural Pre-Render QA Checklist

Check these in multi-angle `--precheck` keyframes (or 2–3 sampled motion frames) before full renders:
1. **Heel-strike & zero slide:** At mid-stance, stance foot world XYZ delta between consecutive frames is near `0`.
2. **Counter-twisted torso:** Pelvis and shoulders show opposite yaw at full stride (never flat/locked together).
3. **Wind-up & follow-through:** Jumps/strikes show compressed anticipation frame before launch and bent-knee landing recovery after contact.
4. **Contact flushness:** Handstands, grabs, and prop strikes show palms/soles meeting the exact surface normal (no floating gap or mesh clipping).
5. **Transition smoothness:** Pose changes preserve velocity direction with zero 1-frame snap or hair-whip spike (damped `springBoneManager` / inertialization).
6. **Sequential whip:** Strikes/flicks peak hips first, then torso, then arms/mask/cloth with visible timing lag.
