# OPT01 Character Swap and IK Retargeting

## META

```yaml
spec: UE5-SPEC/1.0
id: OPT01
required: false
source_episodes: [09, 12, 13, 14]
depends_on: [CORE01]
activation: explicit_profile_selection
```

## REQUIRES

- `CORE01` and a verified skeletal mesh, skeleton, and reference pose for the target. Start from the working `PROFILE_DEFAULT` character and its animation assets for each installed core stage.
- Apply deltas for `CORE02`–`CORE08` only if present, in their existing dependency order. Retarget assets from `CORE03`–`CORE07` when each first becomes available, then apply that stage's target bindings. A full rollout assumes all eight stages are available. `CORE09` has no additional OPT01 asset prerequisites.
- Enable `IK Rig` for the optional export. Use the UE 5.6+ retarget operation stack. Run supported asset/controller operations in UE MCP or Python. Perform editor-only actions in the matching editor UI and read back the result before advancing.

## PROVIDES

- Target profile bindings. The worked selection is `PROFILE_NYRA`.
- Source and target `IKRigDefinition` assets, target `IKRetargeter`, and a target-skeleton animation library for installed stages.
- Target AnimBlueprint and generated class. The worked asset is `ABP_Nyra` with class `ABP_Nyra_C`.
- Skipping `OPT01` leaves `CORE01`–`CORE09` 100% functional on `PROFILE_DEFAULT` (`Quinn`).

## ASSETS_USED

Resolve the IDs in `ai/assets.json`. CORE01 supplies the shared Quinn mesh and skeleton and the existing player Blueprint. Later installed stages supply their finished Quinn source animations, montages, Blueprint logic, input assets and notify classes. The Nyra prop packages reuse the CORE08 source files and authoring contract.

- Anim `opt.anim.a_roll_idlefwd`, `opt.anim.ability_e`, `opt.anim.ability_q`, `opt.anim.ability_rmb`, `opt.anim.abp_nyra`, `opt.anim.aim_ironsights_c`, `opt.anim.aim_ironsights_cd`, `opt.anim.aim_ironsights_cu`, `opt.anim.aim_ironsights_lc`, `opt.anim.aim_ironsights_ld`, `opt.anim.aim_ironsights_lu`, `opt.anim.aim_ironsights_rc`, `opt.anim.aim_ironsights_rd`, `opt.anim.aim_ironsights_ru`, `opt.anim.ao_ironsights`, `opt.anim.bs_idletosprint`, `opt.anim.fire_rifle_ironsights`, `opt.anim.idle_rifle_ironsights`, `opt.anim.mm_rifle_jump_fall_land`, `opt.anim.mm_rifle_jump_fall_loop`, `opt.anim.mm_rifle_jump_start`, `opt.anim.primary_attack_a_normal`, `opt.anim.primary_attack_b_normal`, `opt.anim.reload_rifle_ironsights`, `opt.anim.sprint_fwd_rifle`, `opt.anim.walk_bwd_rifle_ironsights`, `opt.anim.walk_fwd_rifle_ironsights`, `opt.anim.walk_lt_rifle_ironsights`, `opt.anim.walk_rt_rifle_ironsights`.
- Character `opt.character.nyra_mesh`, `opt.character.nyra_skeleton`.
- Ik `opt.ik.nyra_retargeter`, `opt.ik.nyra_rig`, `opt.ik.quinn_rig`.
- Material `opt.material.m_ak47`, `opt.material.mi_nyrabody`, `opt.material.mi_nyraeyes`, `opt.material.mi_nyrahead`, `opt.material.nyra_material`.
- Montage `opt.montage.am_fire_rifle_ironsights`, `opt.montage.am_primary_attack_a_normal`, `opt.montage.am_reload_rifle_ironsights`, `opt.montage.am_roll_idlefwd`, `opt.montage.am_secondary_attack_a`.
- Prop `opt.prop.ak_74`, `opt.prop.nyra_knife`, `opt.prop.nyra_sword`.
- Texture `opt.texture.ak_74hp_material_001_basecolor`, `opt.texture.ak_74hp_material_001_metallic`, `opt.texture.ak_74hp_material_001_normal`, `opt.texture.ak_74hp_material_001_roughness`, `opt.texture.body_d`, `opt.texture.body_n`, `opt.texture.body_s`, `opt.texture.head_d`, `opt.texture.head_n`, `opt.texture.head_s`.

## SPEC

### Generic Custom-Character Swap Procedure

1. Record the active profile, installed core stages, `BP_PlayerChar.Mesh` class defaults and component transform, graph asset literals, montage object defaults, notify payloads and weapon attachments. Resolve each source asset by package, class and skeleton. Keep source packages available for profile reactivation.
2. Import a rigged humanoid as a `SkeletalMesh` with an independent target `Skeleton`, or select an existing pair with a valid reference pose and matching hierarchy. Resolve reference scale and facing on the target mesh. Inspect skin weights, material-slot names and textures. Assign each target slot by name. Resolve the target motion root, pelvis, an upper-body branch bone and hand attachment bones before exporting. For a legacy humanoid without a separable motion root, supply a valid root track or rig before enabling `CORE05` or root-motion melee. Check that the selected upper-body branch includes both shoulders and leaves the legs outside its subtree.
3. Ensure the source `IK Rig` uses `SKM_Quinn_Simple` and the `SK_Mannequin` skeleton. Define the target pelvis and the ordered start/end bone for each common semantic chain. Use the Nyra source rig table as the Quinn baseline. For target names and endpoints, inspect actual bone paths. Include root, spine, head, both upper and lower limbs, and fingers when present. Map by role. Omit unsupported optional finger chains. Add solver-compatible goals at the target wrists and feet when using the goal op. Check parent/child membership and solve towards each goal before proceeding.
4. Create the target `IK Retargeter`. Assign both rigs and meshes. Initialize the default ops, map FK chains and goal chains explicitly, match the target retarget pose to the source and save. Refine target local rotations against limb direction, heel contact and hand grip. Where an installed stage uses root motion, configure the root-motion op to transfer source root displacement to the target motion root. Preview idle, locomotion and any installed clip with root motion. Resolve asset-specific retarget failures before exporting.
5. Export the finished assets for the installed stages with the resolved retargeter, `Include Referenced Assets=true` and `Retain Additive Flags=true` for ABP/aim/montage batches. Match target references by exact package and class. Use a separate target namespace and one target asset per role. Reuse exports that match. On a deliberate overwrite, read back the target additive bases, montage segments, blend settings, slot registration, section links, notify ranges and payload asset pointers. Select the target idle at frame `0` for additive bases. Resolve mount and root-motion references before compiling.
6. Bind all target profile keys defined in `ai/00_execution_protocol.md`. Set character and asset paths, configure per-bone fields and refit weapon pivots on the target when `CORE08` is installed. Rebind the target AnimBP and player asset defaults using the stage matrix below. Establish stage-specific operands before selecting the target profile. Save and compile the target assets, then apply the selected profile to the player instance/class defaults and any template-spawned instances with overridden values. If a check fails, restore the recorded source bindings before further editing.

### Nyra Worked Reference Values

Use `PROFILE_NYRA` from the execution protocol. The resolved bindings below include the optional geometry and the installed-core references. `Q` in the export tables means `/Game/Workshop/Characters/Quinn/Animation`. UE paths are package names. Resolve `Package.AssetName` for object references and `Package.ABP_Nyra_C` for the generated class.

| Key | Nyra binding |
|---|---|
| `${CHAR_NAME}` | `Nyra` |
| `${CHAR_ROOT}` | `/Game/Workshop/Characters/Nyra` |
| `${SKEL_MESH}` | `${CHAR_ROOT}/nyra_skeletalmesh` |
| `${SKELETON}` | `${CHAR_ROOT}/nyra_skeletalmesh_Skeleton` |
| `${ABP_ASSET}` | `${CHAR_ROOT}/Animation/ABP_Nyra` |
| `${ANIM_ROOT}` | `${CHAR_ROOT}/Animation` |
| `${MONTAGE_ROOT}` | `${ANIM_ROOT}/Montage` |
| `${AO_ASSET}` | `${ANIM_ROOT}/AO/AO_Ironsights` |
| `${JUMP_ROOT}` | `${ANIM_ROOT}/Jump` |
| `${BONE_UPPER_BODY}` | `C_spineC_BIND_jnt` |
| `${BONE_WEAPON_R}` | `R_palm_BIND_jnt` |
| `${BONE_WEAPON_L}` | `L_palm_BIND_jnt` |
| `${WEAPON_ROOT}` | `${CHAR_ROOT}/Weapons` |
| `${BLADE_MATERIAL}` | `${CHAR_ROOT}/Material/MI_NyraBody` |
| `${ROLL_SEQUENCE}` | `${ANIM_ROOT}/A_Roll_IdleFwd` |
| `${ROLL_MONTAGE}` | `${MONTAGE_ROOT}/AM_Roll_IdleFwd` |
| `${FIRE_SEQ}` | `${ANIM_ROOT}/Fire_Rifle_Ironsights` |
| `${RELOAD_SEQ}` | `${ANIM_ROOT}/Reload_Rifle_Ironsights` |
| `${RIFLE_IDLE_SEQ}` | `${ANIM_ROOT}/Idle_Rifle_Ironsights` |
| Target motion root / pelvis | `root_jnt` / `C_COG_BIND_jnt` |

Nyra arm chain endpoints are the wrist bones. Bind prop sockets to the palm bones. Normalize the flat Ep09 AO, BlendSpace and jump exports to `Animation/AO`, `Animation/BS` and `Animation/Jump`. When migrating the course's `Animation/Monage`, move the three used montage packages and their sequence dependencies to the destinations below using Unreal asset moves, update references, fix redirectors in the moved assets' scope and verify one active package per asset role.

#### Skeletal mesh import · Ep09 S001–S007

```yaml
asset: nyra_skeletalmesh
asset_type: SkeletalMesh
path: "${CHAR_ROOT}/nyra_skeletalmesh"
source_root: "TWH02_ProjectFiles/source_art Taylor Whitsett"
source_file: char/nyra/nyra_skeletalmesh.fbx
import:
  Stacks Preset: Assets
  Pipeline: Default Assets Pipeline (InterchangeGenericAssetsPipeline)
  Use the same settings for subsequent files: true
  Common:
    Use Source Name for Asset: true
    Scene Name Sub Folder: false
    Asset Type Sub Folders: false
    Asset Name: ""
    Offset Translation: [0.0, 0.0, 0.0]
    Offset Rotation: [0.0, 0.0, 0.0]
    Offset Uniform Scale: 1.0
  Common Meshes:
    Force All Mesh as Type: None
    Auto Detect Mesh Type: true
    Import LODs: true
    Bake Meshes: true
    Bake Pivot Meshes: false
    Keep Sections Separate: false
    Vertex Color Import Option: Replace
    Vertex Override Color: preset swatch (unused with Replace)
    Import Sockets: true
    Build:
      Recompute Normals: true
      Recompute Tangents: true
      Use Mikk TSpace: true
      Compute Weighted Normals: false
      Use High Precision Tangent Basis: false
      Use Full Precision UVs: false
      Use Backwards Compatible F16Trunc UVs: false
      Remove Degenerates: false
  Common Skeletal Meshes and Animations:
    Import Only Animations: false
    Skeleton: None
    Import Meshes in Bone Hierarchy: true
    Use T0 As Ref Pose: true
    Add Curve Metadata to Skeleton: true
  Skeletal Meshes:
    Import Skeletal Meshes: true
    Import Content Type: Geometry and Skin Weights
    Import Morph Targets: true
    Merge Morph Targets with Same Name: true
    Import Vertex Attributes: false
    Update Skeleton Reference Pose: false
    Create Physics Asset: false
    Physics Asset: None
    Build:
      Use High Precision Skin Weights: false
      Threshold Position: 0.00002
      Threshold Tangent Normal: 0.00002
      Threshold UV: 0.000977
      Morph Threshold Position: 0.015
      Bone Influence Limit: 0
  Static Meshes:
    Build:
      Enable Physical Material Mask: false
  Animations:
    Curves:
      Set Material Curve Type: false
      Material Curve Suffixes: [_mat]
  Materials:
    Import Materials: false
    Search Location: Local
    Material Import: Import as Materials
    Identify Duplicate Materials: false
    Create Material Instance for Parent: false
    Parent Material: None
    Displacement Center: 0.5
outputs:
  Skeleton: "${SKELETON}"
  PhysicsAsset: None
```

The material subfields below `Search Location` are disabled after `Import Materials=false`. The curve settings are also disabled. Confirm the mesh displays five imported slots and the skeleton is a separate Nyra asset. Physics asset creation belongs to OPT02.

#### Materials · Ep09 S008–S028

Import these Texture2D files from `char/nyra/textures/` into `${CHAR_ROOT}/Material/Textures`. Accept the detected normal-map imports for `body_n` and `head_n`.

| Source file | Asset | Use |
|---|---|---|
| body_d.tga | body_d | Body color |
| body_n.tga | body_n | Body tangent-space normal |
| body_s.tga | body_s | Body specular |
| head_d.tga | head_d | Head color and eye/lash opacity mask alpha |
| head_n.tga | head_n | Head tangent-space normal |
| head_s.tga | head_s | Head specular |

```yaml
asset: M_Nyra
asset_type: Material
path: "${CHAR_ROOT}/Material/M_Nyra"
details:
  Material Domain: Surface
  Blend Mode: Masked
  Shading Model: Default Lit
  Two Sided: false
  Use Material Attributes: false
  Enable Exec Wire: false
  Cast Ray Traced Shadows: true
  Subsurface Profile: None
```

```yaml
graph: M_Nyra.Material Graph
purpose: Route overridable textures and select the opacity mask at compile time.
nodes:
  N1: {type: Texture Sample Parameter 2D, title: Diffuse, Texture: body_d, inputs: {UVs: 0}}
  N2: {type: Texture Sample Parameter 2D, title: Specular, Texture: body_s, inputs: {UVs: 0}}
  N3: {type: Texture Sample Parameter 2D, title: Normal, Texture: body_n, Sampler Type: Normal, inputs: {UVs: 0}}
  N4: {type: Static Switch Parameter, title: Use Alpha, Default Value: false}
  N5: {type: Constant3Vector, inputs: {X: 1.0, Y: 1.0, Z: 1.0}}
  N6: {type: Material Output, title: M_Nyra, inputs: {Metallic: 0.0, Roughness: 1.0, Ambient Occlusion: 1.0}}
exec: []
data:
  - N1.RGB -> N6.Base Color
  - N2.RGB -> N6.Specular
  - N3.RGB -> N6.Normal
  - N1.A -> N4.True
  - N5.Result -> N4.False
  - N4.Result -> N6.Opacity Mask
notes:
  - Result denotes the unnamed white output sockets on N4 and N5.
  - N1, N2 and N3 use texture UV channel 0 with no input wire.
```

Create all three MaterialInstanceConstant assets beside their parent `M_Nyra`. The texture override boxes are enabled for all rows.

| Instance | Diffuse | Normal | Specular | Use Alpha override | Effective Use Alpha |
|---|---|---|---|---|---|
| MI_NyraBody | body_d | body_n | body_s | false | false |
| MI_NyraHead | head_d | head_n | head_s | false | false |
| MI_NyraEyes | head_d | head_n | head_s | true | true |

| Material Slots element | Slot | Material |
|---:|---|---|
| 0 | mat_head | MI_NyraHead |
| 1 | cornea | MI_NyraEyes |
| 2 | mat_headAlpha | MI_NyraEyes |
| 3 | mat_body | MI_NyraBody |
| 4 | mat_body1 | MI_NyraBody |

Apply and save `M_Nyra`, all instances, and the mesh. Clear Isolate on every slot.

#### Source IK Rig · Ep09 S029–S030

```yaml
asset: IK_SKM_Quinn_Simple
asset_type: IKRigDefinition
path: /Game/Characters/Mannequins/Meshes/IK_SKM_Quinn_Simple
Preview Skeletal Mesh: /Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple
RetargetRoot: pelvis
solver:
  type: Full Body IK
  enabled: true
  setup: Auto Create IK (Fortnite Humanoid template)
chain_setup: Auto Create Retarget Chains
viewport: {Draw Goals: true, Goal Size: 7.0, Goal Thickness: 0.7}
```

Run `Auto Create IK`, then `Auto Create Retarget Chains`. Preserve the generated solver, goal setup and bone settings. The chain table records the template's endpoint bones and goal assignments. The source pelvis is a rig-level binding.

| ChainName | StartBone | EndBone | RetargetRoot | IKGoal |
|---|---|---|---|---|
| Root | root | root | pelvis | None |
| Spine | spine_01 | spine_05 | pelvis | None |
| Neck | neck_01 | neck_02 | pelvis | None |
| Head | head | head | pelvis | None |
| LeftLeg | thigh_l | ball_l | pelvis | LeftFootIK |
| LeftClavicle | clavicle_l | clavicle_l | pelvis | None |
| LeftArm | upperarm_l | hand_l | pelvis | LeftHandIK |
| LeftThumb | thumb_01_l | thumb_03_l | pelvis | None |
| LeftIndex | index_01_l | index_03_l | pelvis | None |
| LeftMiddle | middle_01_l | middle_03_l | pelvis | None |
| LeftRing | ring_01_l | ring_03_l | pelvis | None |
| LeftPinky | pinky_01_l | pinky_03_l | pelvis | None |
| LeftIndexMetacarpal | index_metacarpal_l | index_metacarpal_l | pelvis | None |
| LeftMiddleMetacarpal | middle_metacarpal_l | middle_metacarpal_l | pelvis | None |
| LeftRingMetacarpal | ring_metacarpal_l | ring_metacarpal_l | pelvis | None |
| LeftPinkyMetacarpal | pinky_metacarpal_l | pinky_metacarpal_l | pelvis | None |
| RightLeg | thigh_r | ball_r | pelvis | RightFootIK |
| RightClavicle | clavicle_r | clavicle_r | pelvis | None |
| RightArm | upperarm_r | hand_r | pelvis | RightHandIK |
| RightThumb | thumb_01_r | thumb_03_r | pelvis | None |
| RightIndex | index_01_r | index_03_r | pelvis | None |
| RightMiddle | middle_01_r | middle_03_r | pelvis | None |
| RightRing | ring_01_r | ring_03_r | pelvis | None |
| RightPinky | pinky_01_r | pinky_03_r | pelvis | None |
| RightIndexMetacarpal | index_metacarpal_r | index_metacarpal_r | pelvis | None |
| RightMiddleMetacarpal | middle_metacarpal_r | middle_metacarpal_r | pelvis | None |
| RightRingMetacarpal | ring_metacarpal_r | ring_metacarpal_r | pelvis | None |
| RightPinkyMetacarpal | pinky_metacarpal_r | pinky_metacarpal_r | pelvis | None |

#### Target IK Rig · Ep09 S031–S066, S072

```yaml
asset: IK_nyra_skeletalmesh
asset_type: IKRigDefinition
path: "${CHAR_ROOT}/IK_nyra_skeletalmesh"
Preview Skeletal Mesh: "${SKEL_MESH}"
RetargetRoot: C_COG_BIND_jnt
solver:
  type: Full Body IK
  enabled: true
  Root Bone: root_jnt
  Iterations: 20
  Sub Iterations: 0
  Mass Multiplier: 1.0
  Allow Stretch: false
  Root Behavior: Pre Pull
viewport: {Draw Goals: true, Goal Size: 7.0, Goal Thickness: 0.7}
```

Add `Full Body IK` and set its start bone using `Set Start Bone on Selected Solver`. Set `C_COG_BIND_jnt` using `Set Pelvis`. Create the following final chains. The course seeds the chain names by changing the preview mesh to Quinn, running `Auto Create Retarget Chains`, restoring Nyra, and reapplying solver root and pelvis. If using this route, delete the seven source-only metacarpal chains shown below and replace the four inherited Quinn goal names with Nyra goals.

| ChainName | StartBone | EndBone | RetargetRoot | IKGoal |
|---|---|---|---|---|
| Root | root_jnt | root_jnt | C_COG_BIND_jnt | None |
| Spine | C_spineA_BIND_jnt | C_chest_BIND_jnt | C_COG_BIND_jnt | None |
| Neck | C_neckBase_BIND_jnt | C_neckB_BIND_jnt | C_COG_BIND_jnt | None |
| Head | C_head_BIND_jnt | C_head_BIND_jnt | C_COG_BIND_jnt | None |
| LeftLeg | L_upperLeg_BIND_jnt | L_footBall_BIND_jnt | C_COG_BIND_jnt | L_footBall_BIND_jnt_Goal |
| LeftClavicle | L_clavicle_BIND_jnt | L_clavicle_BIND_jnt | C_COG_BIND_jnt | None |
| LeftArm | L_upperArm_BIND_jnt | L_wrist_BIND_jnt | C_COG_BIND_jnt | L_wrist_BIND_jnt_Goal |
| LeftThumb | L_thumbA_BIND_jnt | L_thumbB_BIND_jnt | C_COG_BIND_jnt | None |
| LeftIndex | L_indexA_BIND_jnt | L_indexC_BIND_jnt | C_COG_BIND_jnt | None |
| LeftMiddle | L_middleA_BIND_jnt | L_middleC_BIND_jnt | C_COG_BIND_jnt | None |
| LeftRing | L_ringA_BIND_jnt | L_ringC_BIND_jnt | C_COG_BIND_jnt | None |
| LeftPinky | L_pinkyA_BIND_jnt | L_pinkyC_BIND_jnt | C_COG_BIND_jnt | None |
| RightLeg | R_upperLeg_BIND_jnt | R_footBall_BIND_jnt | C_COG_BIND_jnt | R_footBall_BIND_jnt_Goal |
| RightClavicle | R_clavicle_BIND_jnt | R_clavicle_BIND_jnt | C_COG_BIND_jnt | None |
| RightArm | R_upperArm_BIND_jnt | R_wrist_BIND_jnt | C_COG_BIND_jnt | R_wrist_BIND_jnt_Goal |
| RightThumb | R_thumbA_BIND_jnt | R_thumbC_BIND_jnt | C_COG_BIND_jnt | None |
| RightIndex | R_indexA_BIND_jnt | R_indexC_BIND_jnt | C_COG_BIND_jnt | None |
| RightMiddle | R_middleA_BIND_jnt | R_middleC_BIND_jnt | C_COG_BIND_jnt | None |
| RightRing | R_ringA_BIND_jnt | R_ringC_BIND_jnt | C_COG_BIND_jnt | None |
| RightPinky | R_pinkyA_BIND_jnt | R_pinkyC_BIND_jnt | C_COG_BIND_jnt | None |
| RightPinkyMetacarpal | R_pinkyCarpal_BIND_jnt | R_pinkyCarpal_BIND_jnt | C_COG_BIND_jnt | None |

Source-only chains: `LeftIndexMetacarpal`, `LeftMiddleMetacarpal`, `LeftRingMetacarpal`, `LeftPinkyMetacarpal`, `RightIndexMetacarpal`, `RightMiddleMetacarpal`, `RightRingMetacarpal`.

For each row with an IK Goal, right-click the end bone, select `New IK Goal`, connect to the Full Body IK solver and select `Assign Goal` for the matching chain. Keep the generated goal at the bone's reference transform. The inspected goal preview uses `Position Alpha=1.0`, `Rotation Alpha=1.0`, `Preview Mode=Additive`. Use `Reset` after checking goal movement.

| Full Body IK bone settings | Rotation Stiffness | Position Stiffness | Limits X/Y/Z | Use Preferred Angles | Preferred Angles X/Y/Z |
|---|---:|---:|---|---|---|
| C_COG_BIND_jnt | 0.95 | 0.0 | Free / Free / Free | false | [0,0,0] |
| L_clavicle_BIND_jnt | 0.95 | 0.0 | Free / Free / Free | false | [0,0,0] |
| R_clavicle_BIND_jnt | 0.95 | 0.0 | Free / Free / Free | false | [0,0,0] |
| L_lowerArm_BIND_jnt | 0.0 | 0.0 | Locked / Locked / Free | true | [0,0,90] |
| R_lowerArm_BIND_jnt | 0.0 | 0.0 | Locked / Locked / Free | true | [0,0,90] |
| L_lowerLeg_BIND_jnt | 0.0 | 0.0 | Free / Locked / Locked | true | [0,90,0] |
| R_lowerLeg_BIND_jnt | 0.0 | 0.0 | Free / Locked / Locked | true | [0,90,0] |
| L_ankle_BIND_jnt | 0.85 | 0.0 | Free / Free / Free | false | [0,0,0] |
| R_ankle_BIND_jnt | 0.85 | 0.0 | Free / Free / Free | false | [0,0,0] |

Keep the default min/max pair `[0.0,0.0]` on each axis. Verify the final Spine chain before posing.

#### IK Retargeter · Ep09 S067–S080

```yaml
asset: RTG_nyra_skeletalmesh
asset_type: IKRetargeter
path: "${CHAR_ROOT}/RTG_nyra_skeletalmesh"
Source IKRig Asset: /Game/Characters/Mannequins/Meshes/IK_SKM_Quinn_Simple
Source Preview Mesh: /Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple
Default Target IK Rig: "${CHAR_ROOT}/IK_nyra_skeletalmesh"
Target Preview Mesh: "${SKEL_MESH}"
preview:
  Source Mesh Offset: [-187.49403, 0.0, 0.0]
  Target Mesh Offset: [0.0, 0.0, 0.0]
  Target Mesh Scale: 1.0
  Ignore Root Lock in Preview: true
  Debug Draw: false
op_stack:
  - Pelvis Motion
  - Retarget FK Chains
  - Run IK Rig:
      - Retarget IK Goals
  - Root Motion
  - Remap Curves
op_enabled: true
pelvis_motion:
  Source Pelvis Bone: pelvis
  Target Pelvis Bone: C_COG_BIND_jnt
  Rotation Alpha: 1.0
  Rotation Offset: [0.0, 0.0, 0.0]
  Translation Alpha: 1.0
  Translation Offset: [0.0, 0.0, 0.0]
  Blend to Source Translation: 0.0
  Blend to Source Translation Weights: [1.0, 1.0, 1.0]
  Scale Horizontal: 1.0
  Scale Vertical: 1.0
  Affect IK Horizontal: 1.0
  Affect IK Vertical: 0.0
root_motion:
  Source Root: root
  Target Root: root_jnt
  Target Pelvis: C_COG_BIND_jnt
  Root Motion Source: Copy from Source Root
  Root Height Source: Copy Height from Source
  Rotate with Pelvis: true
  Global Offset: operation default
  Maintain Offset from Pelvis: true
  Propagate to Non Retargeted Children: true
remap_curves: operation default
```

Create the retargeter from the target rig. Assign the source rig, initialize the default ops, and apply same-name chain mapping. `Retarget IK Goals` runs as a child of `Run IK Rig` and supplies the goals to the target rig's solver. The target chain table establishes the full FK map by same-name matching. The four IK mappings are explicit in the editor. Use the retargeter defaults that the instructor confirms at 32:17–32:28. Individual settings below come from the engine operation defaults. Read back the loaded operation values. The Python struct constructor signature can display different zero defaults. [UE 5.6 FK setting defaults](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RetargetFKChainSettings?application_version=5.6) [UE 5.6 IK setting defaults](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RetargetIKChainSettings?application_version=5.6)

```yaml
FK_Default:
  Enable FK: true
  Rotation Mode: Interpolated
  Rotation Alpha: 1.0
  Translation Mode: None
  Translation Alpha: 1.0
IK_Default_for_mapped_goals:
  Enable IK: true
  Blend to Source: 0.0
  Blend to Source Translation: 1.0
  Blend to Source Rotation: 0.0
  Blend to Source Weights: [1.0, 1.0, 1.0]
  Static Offset: [0.0, 0.0, 0.0]
  Static Local Offset: [0.0, 0.0, 0.0]
  Static Rotation Offset: [0.0, 0.0, 0.0]
  Scale Vertical: 1.0
  Extension: 1.0
```

| Target chain | Source FK chain | FK settings | Target IK Goal ← source IK chain |
|---|---|---|---|
| Root | Root | FK_Default | — |
| Spine | Spine | FK_Default | — |
| Neck | Neck | FK_Default | — |
| Head | Head | FK_Default | — |
| LeftLeg | LeftLeg | FK_Default | L_footBall_BIND_jnt_Goal ← LeftLeg |
| LeftClavicle | LeftClavicle | FK_Default | — |
| LeftArm | LeftArm | FK_Default | L_wrist_BIND_jnt_Goal ← LeftArm |
| LeftThumb | LeftThumb | FK_Default | — |
| LeftIndex | LeftIndex | FK_Default | — |
| LeftMiddle | LeftMiddle | FK_Default | — |
| LeftRing | LeftRing | FK_Default | — |
| LeftPinky | LeftPinky | FK_Default | — |
| RightLeg | RightLeg | FK_Default | R_footBall_BIND_jnt_Goal ← RightLeg |
| RightClavicle | RightClavicle | FK_Default | — |
| RightArm | RightArm | FK_Default | R_wrist_BIND_jnt_Goal ← RightArm |
| RightThumb | RightThumb | FK_Default | — |
| RightIndex | RightIndex | FK_Default | — |
| RightMiddle | RightMiddle | FK_Default | — |
| RightRing | RightRing | FK_Default | — |
| RightPinky | RightPinky | FK_Default | — |
| RightPinkyMetacarpal | RightPinkyMetacarpal | FK_Default | — |

`—` means the target chain has no IK goal. `Globally Scaled` and `Absolute` are engine enum choices with zero course overrides. Root translation is handled by `Root Motion`. In the editor, a chain normalization warning is visible for the one-bone `Root` chain. Keep the root endpoints and confirm translation on the exported roll.

##### Target retarget pose

In `Editing Retarget Pose > Hierarchy > Target`, use `Current Retarget Pose=Default Pose` and pose weight `1.0`. Run `Auto Align > Alignment Method > Direction` then `Align All Bones` on the target. Set these **final** `Relative Offset` rotator fields in UE's UI X/Y/Z order (Roll/Pitch/Yaw), in degrees. The values replace the aligned offsets for the listed bones. Whole-skeleton alignment generates the remaining offsets. Leave the pose root translation at its generated value.

| Target bone | X | Y | Z |
|---|---:|---:|---:|
| L_ankle_BIND_jnt | -8.259667 | 0.373135 | -3.628033 |
| R_ankle_BIND_jnt | -8.259492 | 0.37309 | -3.627873 |
| C_neckA_BIND_jnt | -23.876814 | -0.000717 | -0.005895 |

Return to `Running Retarget` and save. Preview a roll and an iron-sights clip to check sole contact, head direction and pelvis tracking.

#### Retarget export · Ep09 S081–S083, S089, S096

Use `Retarget Animations` in the Content Browser. Set `Source Skeletal Mesh=SKM_Quinn_Simple`, `Target Skeletal Mesh=nyra_skeletalmesh`, `Auto Generate Retargeter=false`, and `Retarget Asset=RTG_nyra_skeletalmesh`. Set `Use Source Path=false`. Leave `Prefix`, `Suffix`, `Search`, and `Replace` empty.

| Batch | Selected assets | Destination | Overwrite Existing Files | Include Referenced Assets | Retain Additive Flags |
|---|---|---|---|---|---|
| Animation Blueprint | original ABP_Player only | ${ANIM_ROOT} | false | true | true |
| Montage | AM_Primary_Attack_A_Normal, AM_Secondary_Attack_A, AM_Roll_IdleFwd | ${MONTAGE_ROOT} | false | true | true |
| Fire and reload (`CORE07`) | Fire_Rifle_Ironsights, Reload_Rifle_Ironsights | ${ANIM_ROOT} | false | true | true |
| Aim repair | nine Quinn Aim_Ironsights_* sequences | ${ANIM_ROOT}/AO | true | true | true |

Rename the exported `ABP_Player` to `ABP_Nyra`. Ep09 exports all 21 outputs below directly into `${ANIM_ROOT}`. Move AO and the nine aim poses to `${ANIM_ROOT}/AO`, the BlendSpace to `${ANIM_ROOT}/BS`, and the three jump clips to `${JUMP_ROOT}`. Reuse a compatible existing package at the normalized location. The remaining packages stay in `${ANIM_ROOT}`. Run the aim repair batch after normalization. `Q` is `/Game/Workshop/Characters/Quinn/Animation`. For a rebuilt core, resolve these same finished assets using the source profile's actual package paths.

| Target asset | Type | Source package |
|---|---|---|
| ABP_Nyra | anim_blueprint | /Game/Workshop/Characters/Quinn/ABP_Player |
| AO_Ironsights | aim_offset | Q/AO/AO_Ironsights |
| BS_IdleToSprint | blend_space | Q/BS/BS_IdleToSprint |
| Idle_Rifle_Ironsights | anim_sequence | Q/Idle_Rifle_Ironsights |
| Sprint_Fwd_Rifle | anim_sequence | Q/Sprint_Fwd_Rifle |
| Walk_Bwd_Rifle_Ironsights | anim_sequence | Q/Walk_Bwd_Rifle_Ironsights |
| Walk_Fwd_Rifle_Ironsights | anim_sequence | Q/Walk_Fwd_Rifle_Ironsights |
| Walk_Lt_Rifle_Ironsights | anim_sequence | Q/Walk_Lt_Rifle_Ironsights |
| Walk_Rt_Rifle_Ironsights | anim_sequence | Q/Walk_Rt_Rifle_Ironsights |
| MM_Rifle_Jump_Start | anim_sequence | /Game/Characters/Mannequins/Anims/Rifle/Jump/MM_Rifle_Jump_Start |
| MM_Rifle_Jump_Fall_Loop | anim_sequence | /Game/Characters/Mannequins/Anims/Rifle/Jump/MM_Rifle_Jump_Fall_Loop |
| MM_Rifle_Jump_Fall_Land | anim_sequence | /Game/Characters/Mannequins/Anims/Rifle/Jump/MM_Rifle_Jump_Fall_Land |
| Aim_Ironsights_C | anim_sequence | Q/AO/Aim_Ironsights_C |
| Aim_Ironsights_CD | anim_sequence | Q/AO/Aim_Ironsights_CD |
| Aim_Ironsights_CU | anim_sequence | Q/AO/Aim_Ironsights_CU |
| Aim_Ironsights_LC | anim_sequence | Q/AO/Aim_Ironsights_LC |
| Aim_Ironsights_LD | anim_sequence | Q/AO/Aim_Ironsights_LD |
| Aim_Ironsights_LU | anim_sequence | Q/AO/Aim_Ironsights_LU |
| Aim_Ironsights_RC | anim_sequence | Q/AO/Aim_Ironsights_RC |
| Aim_Ironsights_RD | anim_sequence | Q/AO/Aim_Ironsights_RD |
| Aim_Ironsights_RU | anim_sequence | Q/AO/Aim_Ironsights_RU |

Select only installed-stage inputs. Export `ABP_Player` and locomotion from CORE03, the aim poses and AimOffset from CORE04, roll from CORE05, melee from CORE06 and rifle actions from CORE07. Add newly required assets as each stage becomes available. For a core build past the Ep09 snapshot, run the fire/reload sequence export before retargeting a `CORE07`-completed AnimBP. Repoint shared literals after export. Preserve compatible preexisting target packages if the exporter offers reuse. Resolve output name conflicts in the retarget dialog and in the target graph before compiling.

| Target asset | Type | Source package in the course | Runtime target directory |
|---|---|---|---|
| AM_Primary_Attack_A_Normal | AnimMontage | Q/Countess/AM/AM_Primary_Attack_A_Normal | ${MONTAGE_ROOT} |
| AM_Secondary_Attack_A | AnimMontage | Q/Countess/AM/AM_Secondary_Attack_A | ${MONTAGE_ROOT} |
| AM_Roll_IdleFwd | AnimMontage | Q/AM/AM_Roll_IdleFwd | ${MONTAGE_ROOT} |
| A_Roll_IdleFwd | AnimSequence | Q/A_Roll_IdleFwd | ${ANIM_ROOT} |
| Ability_E | AnimSequence | Q/Countess/Ability_E | ${ANIM_ROOT}/Countess |
| Ability_Q | AnimSequence | Q/Countess/Ability_Q | ${ANIM_ROOT}/Countess |
| Ability_RMB | AnimSequence | Q/Countess/Ability_RMB | ${ANIM_ROOT}/Countess |
| Primary_Attack_A_Normal | AnimSequence | Q/Countess/Primary_Attack_A_Normal | ${ANIM_ROOT}/Countess |
| Primary_Attack_B_Normal | AnimSequence | Q/Countess/Primary_Attack_B_Normal | ${ANIM_ROOT}/Countess |
| Fire_Rifle_Ironsights | AnimSequence | Q/Fire_Rifle_Ironsights | ${ANIM_ROOT} |
| Reload_Rifle_Ironsights | AnimSequence | Q/Reload_Rifle_Ironsights | ${ANIM_ROOT} |

When the montage batch emits its sequences into the montage directory, move each sequence to the runtime target directory and read back the montage segment references. In a clean core build resolve all finished Quinn montage inputs from the canonical source profile `${MONTAGE_ROOT}`. Exclude classroom duplicates `AM_Primary_Attack_A_Normal1`, `Primary_Attack_A_Normal1`, `Primary_Attack_B_Normal1` and the broad demo batch under `${CHAR_ROOT}/Material/Animations` from production selection.


#### ABP_Nyra asset references

Retarget the installed source `ABP_Player` and its dependencies through the ABP export batch. The following rebindings describe the complete Ep09 snapshot. Apply each row when its source stage is installed. Preserve its graph, inherited player settings and `Root Motion Mode=Root Motion from Montages Only`.

| Existing graph or node | Nyra asset override |
|---|---|
| locomotion.IdleToSprint / BS_IdleToSprint player | ${ANIM_ROOT}/BS/BS_IdleToSprint |
| locomotion.Jump Start / sequence player | ${JUMP_ROOT}/MM_Rifle_Jump_Start |
| locomotion.Jump Loop / sequence player | ${JUMP_ROOT}/MM_Rifle_Jump_Fall_Loop |
| locomotion.Jump End / sequence player | ${JUMP_ROOT}/MM_Rifle_Jump_Fall_Land |
| AnimGraph / AO_Ironsights node | ${AO_ASSET} |
| AnimGraph / Slot FullBody | DefaultGroup.FullBody on ${SKELETON} |

Match the copied `Direction` and `speed` inputs on the blend-space node, and `Aim Yaw`, `Aim Pitch`, `Base Pose`, and `Alpha` inputs on the aim-offset node. Bind the existing `DefaultGroup.FullBody` slot to the Nyra Skeleton when CORE05 is present. If CORE07 is already present, preserve the existing upper-body composition before `FullBody` and use the rifle bindings below.

##### BS_IdleToSprint

Bind `${ANIM_ROOT}/BS/BS_IdleToSprint` as a 2D `BlendSpace` on `${SKELETON}`. Copy the **final Ep08** source settings and check the remapped samples. The Ep08 manual corrects the classroom's repeated left-walk choice at (90,200). Apply that correction on the source before the batch, or on the copied asset during verification.

| Axis | Name | Min | Max | Grid Divisions | Smoothing Time | Smoothing Type | Damping Ratio | Max Speed | Snap to Grid | Wrap Input |
|---|---|---:|---:|---:|---:|---|---:|---:|---|---|
| X | Direction | -180 | 180 | 4 | 0.0 | Spring Damper | 1.0 | 0.0 | false | false |
| Y | speed | 0 | 800 | 4 | 0.0 | Spring Damper | 1.0 | 0.0 | false | false |

Use Grid=false, Preferred Triangulation Direction=Tangential, Axis to Scale Animation=None, Weight Speed=0.0, Smoothing=true, Per Bone Overrides=[]. These values are inherited from the source and engine defaults. Per-sample Rate Scale=1.0. Target sequences are under `${ANIM_ROOT}`.

| Direction | speed | AnimationSequence |
|---:|---:|---|
| 0 | 0 | Idle_Rifle_Ironsights |
| -180 | 200 | Walk_Bwd_Rifle_Ironsights |
| -90 | 200 | Walk_Lt_Rifle_Ironsights |
| 0 | 200 | Walk_Fwd_Rifle_Ironsights |
| 90 | 200 | Walk_Rt_Rifle_Ironsights |
| 180 | 200 | Walk_Bwd_Rifle_Ironsights |
| -180 | 600 | Walk_Bwd_Rifle_Ironsights |
| -90 | 600 | Walk_Lt_Rifle_Ironsights |
| 0 | 600 | Walk_Fwd_Rifle_Ironsights |
| 90 | 600 | Walk_Rt_Rifle_Ironsights |
| 180 | 600 | Walk_Bwd_Rifle_Ironsights |
| 0 | 800 | Sprint_Fwd_Rifle |

##### AO_Ironsights and additive repair

After the aim overwrite batch, select the nine Nyra sequences from `${ANIM_ROOT}/AO` and open `Asset Actions > Edit Selection in Property Matrix`. Select all nine rows. Apply the settings below and save. Open the exported AimOffset and set the preview base pose.

```yaml
asset: AO_Ironsights
asset_type: AimOffset
ue_class: AimOffsetBlendSpace
path: "${AO_ASSET}"
skeleton: "${SKELETON}"
details:
  Input Interpolation: {Use Grid: false, Preferred Triangulation Direction: Tangential, Axis to Scale Animation: None}
  Axis Settings:
    Horizontal Axis: {Name: Aim Yaw, Minimum Axis Value: -90.0, Maximum Axis Value: 90.0, Grid Divisions: 4, Snap to Grid: false, Wrap Input: false, Smoothing Time: 0.0, Smoothing Type: Spring Damper, Damping Ratio: 1.0, Max Speed: 0.0}
    Vertical Axis: {Name: Aim Pitch, Minimum Axis Value: -90.0, Maximum Axis Value: 90.0, Grid Divisions: 4, Snap to Grid: false, Wrap Input: false, Smoothing Time: 0.0, Smoothing Type: Spring Damper, Damping Ratio: 1.0, Max Speed: 0.0}
  Sample Smoothing: {Weight Speed: 0.0, Smoothing: true, Allow Mesh Space Blending: false, Per Bone Blend Mode: Manual Per Bone Override, Per Bone Overrides: []}
  Animation: {Preview Pose Asset: None, Loop: true, Allow Marker Based Sync: true, Should Match Sync Phases: false, Parent Asset: None, Asset Mapping Table: None}
  Additive Settings: {Preview Base Pose: "${ANIM_ROOT}/Idle_Rifle_Ironsights"}
  Animation Notifies: {Notify Trigger Mode: Highest Weighted Animation}
sample_sequence_settings:
  Additive Anim Type: Mesh Space
  Base Pose Type: Selected animation frame
  Ref Frame Index: 0
  Base Pose Animation: "${ANIM_ROOT}/Idle_Rifle_Ironsights"
  Rate Scale: 1.0
```

The grid is inherited from Ep05. Ep09 confirms the Nyra skeleton, preview idle, and `Aim_Ironsights_CU` sample binding. Verify the nine references below under `${ANIM_ROOT}/AO`.

| Aim Yaw | Aim Pitch | AnimationSequence |
|---:|---:|---|
| 0 | 0 | Aim_Ironsights_C |
| 0 | -90 | Aim_Ironsights_CD |
| 0 | 90 | Aim_Ironsights_CU |
| -90 | 0 | Aim_Ironsights_LC |
| -90 | -90 | Aim_Ironsights_LD |
| -90 | 90 | Aim_Ironsights_LU |
| 90 | 0 | Aim_Ironsights_RC |
| 90 | -90 | Aim_Ironsights_RD |
| 90 | 90 | Aim_Ironsights_RU |

##### Montage rebinding

Copy the finished Ep06–Ep08 montages. Preserve their segment bounds and play rates, section times, Blend In/Out and AnimNotify class, timing, duration, and section properties. Ep09 shows the exported assets and playback bindings. The numeric timing comes from the actual source montage, including the original sequence lengths. Register and slot all three on `DefaultGroup.FullBody` on `${SKELETON}`.

| Montage | Ordered sections and segments in the profile sequence folders | NextSection |
|---|---|---|
| AM_Roll_IdleFwd | Default -> A_Roll_IdleFwd | None |
| AM_Primary_Attack_A_Normal | light_1 -> Primary_Attack_A_Normal, light_2 -> Primary_Attack_B_Normal, light_3 -> Ability_RMB | None for all |
| AM_Secondary_Attack_A | heavy_1 -> Ability_Q, heavy_2 -> Ability_E | None for all |

Keep the roll segment at its source range 0.0–1.0 seconds with PlayRate=1.0 and LoopCount=1. In the roll and the two heavy sequences, preserve `Enable Root Motion=true`, `Root Motion Root Lock=Ref Pose`, `Force Root Lock=false`, and `Use Normalized Root Motion Scale=true` from Ep06/Ep08. Copy the light clips' root-motion flags from the final source assets.

Inspect the copied `ANS_ComboWindow` instance properties. If a copied instance retains a Quinn montage reference, assign the matching Nyra montage to that instance's `Light Attack Montage` or `Heavy Attack Montage` property. Preserve the original section and trigger properties. Keep the shared Notify class usable by either profile via instance overrides. Validate second strikes and light/heavy crossover.

#### Ep12 | Additive sequence assets

Run this subsection when CORE07 is installed. Apply the following properties to the Nyra exports of the two rifle sequences. Select Nyra `Idle_Rifle_Ironsights` as the shared additive base.

```yaml
assets: ["${FIRE_SEQ}", "${RELOAD_SEQ}"]
type: AnimSequence
skeleton: "${SKELETON}"
properties:
  Additive Anim Type: Local Space
  Base Pose Type: Selected animation frame
  Base Pose Animation: "${RIFLE_IDLE_SEQ}"
  Ref Frame Index: 0
  Enable Root Motion: false
  Root Motion Root Lock: Ref Pose
  Force Root Lock: false
  Use Normalized Root Motion Scale: true
```

Add `UpperBody` to the existing `DefaultGroup` on `${SKELETON}`. Retain `FullBody` and `DefaultSlot`. Create each montage from its profile sequence. Use a single segment that covers the installed sequence's complete play length. UE readback of the Quinn assets gives fire 7 frames at 30 fps (0.2333333343 s) and reload 65 frames at 30 fps (2.1666667461 s). The Nyra ruler displays rounded values consistent with those lengths. Set the section graph explicitly. Leave the editor's new montage Blend In and Blend Out values in place. Their expanded settings were outside the source captures. Keep Standard blend modes, Blend Out Trigger Time=-1.0, auto blend-out enabled, rate scale 1, and the default blend profiles.

```yaml
type: AnimMontage
skeleton: "${SKELETON}"
slot: DefaultGroup.UpperBody
montages:
  - path: "${MONTAGE_ROOT}/AM_Fire_Rifle_Ironsights"
    segments: [{AnimSequence: "${FIRE_SEQ}", StartPos: 0.0, EndPos: "GetPlayLength(${FIRE_SEQ})", AnimStartTime: 0.0, AnimEndTime: "GetPlayLength(${FIRE_SEQ})", PlayRate: 1.0, LoopCount: 1}]
    sections: [{Name: Default, StartTime: 0.0, NextSection: Default}]
    notifies: []
  - path: "${MONTAGE_ROOT}/AM_Reload_Rifle_Ironsights"
    segments: [{AnimSequence: "${RELOAD_SEQ}", StartPos: 0.0, EndPos: "GetPlayLength(${RELOAD_SEQ})", AnimStartTime: 0.0, AnimEndTime: "GetPlayLength(${RELOAD_SEQ})", PlayRate: 1.0, LoopCount: 1}]
    sections: [{Name: Default, StartTime: 0.0, NextSection: None}]
    notifies: []
```

#### Switch PROFILE_DEFAULT to PROFILE_NYRA

Resolve the following per-stage changes against the existing core implementation. Apply the mesh, Anim Class, sockets and all loaded asset references together. If CORE03 has yet to create the source AnimBP, keep Animation Mode ready for its target class assignment and activate animation only after that stage's target AnimBP is valid.

| Core stage | Binding changes on activation |
|---|---|
| `CORE01` | At `[HOOK:CharacterProfileBinding]`, set the mesh and transform shown below. Apply the target Anim Class after CORE03. Keep Capsule, camera, movement and core collision settings. |
| `CORE02` | Reuse the existing controller mapping context, input actions and movement logic on the same player Blueprint. |
| `CORE03` | Use `ABP_Nyra_C`, the exported Nyra BlendSpace and the three Nyra jump clips in the existing state machine. Preserve LocomotionCache and the copied event graph and transitions. |
| `CORE04` | Rebind the `AO_Ironsights` player and all nine samples and base pose on Nyra. Keep the existing aim variables, Timeline, selectors and cache wiring. |
| `CORE05` | Rebind the existing `IA_Dodge` playback request to `${ROLL_MONTAGE}` and its segment to `${ROLL_SEQUENCE}`. In legacy course wiring this is `Play Montage.Montage to Play`. Preserve guard and callback routing, the FullBody slot, sequence flags and the installed `ANS_DisableRootRotation` state. |
| `CORE06` | Set `light_attack_montage` and `default_light_attack_montage` to `${MONTAGE_ROOT}/AM_Primary_Attack_A_Normal`. Set `heavy_attack_montage` and `default_heavy_attack_montage` to `${MONTAGE_ROOT}/AM_Secondary_Attack_A`. Keep `light_1` and `heavy_1` as the default sections and rebind populated notify pointers. |
| `CORE07` | Rebind `FireMontage` and `ReloadMontage` to the two Nyra upper-body montages. Set the existing Layered blend per bone branch filter to `C_spineC_BIND_jnt`, `Blend Depth=2`. Use `DefaultGroup.UpperBody` and preserve the `AimCache` to UpperBody to FullBody data flow. |
| `CORE08` | Apply the skeleton sockets and component transforms below. Use `${WEAPON_ROOT}` prop packages and Nyra `MI_NyraBody` on both blade material elements. Preserve component IDs, visibility routes and cosmetic `NoCollision`. |
| `CORE09` if installed | Keep the existing arbitration and completion/interruption routes. Inspect their montage references to ensure they reach the active-profile assets. |

Register slots on Nyra Skeleton and use the exact asset defaults on the player Blueprint. On an installed CORE05, the later course roll adds `ANS_DisableRootRotation` at 0–0.333333 s, frames 0–10 at 30 fps. Copy the installed core montage's notify state and settings rather than creating a second state. Resolve the AnimNotify state class and existing authored payload on the target montage.

```yaml
profile: PROFILE_NYRA
hook: "[HOOK:CharacterProfileBinding]"
asset: /Game/Workshop/Blueprints/BP_PlayerChar
components:
  Mesh:
    parent: Capsule Component
    class: SkeletalMeshComponent
    Skeletal Mesh Asset: "${SKEL_MESH}"
    Animation Mode: Use Animation Blueprint
    Anim Class: /Game/Workshop/Characters/Nyra/Animation/ABP_Nyra.ABP_Nyra_C
    RelativeLocation: [0.0, 0.0, -95.0]
    RelativeRotation: [0.0, 0.0, -89.999999]
    RelativeScale3D: [0.65, 0.65, 0.65]
    Disable Post Process Blueprint: false
```

```yaml
type: SkeletonSocket
target: "${SKELETON}"
preview_mesh: "${SKEL_MESH}"
sockets:
  - {Socket Name: L_hand_socket, Bone Name: "${BONE_WEAPON_L}", Relative Location: [0.0, 0.0, 0.0], Relative Rotation: [0.0, 0.0, 0.0], Relative Scale: [1.0, 1.0, 1.0], Force Always Animated: true}
  - {Socket Name: R_hand_socket, Bone Name: "${BONE_WEAPON_R}", Relative Location: [0.0, 0.0, 0.0], Relative Rotation: [0.0, 0.0, 0.0], Relative Scale: [1.0, 1.0, 1.0], Force Always Animated: true}
```

##### Ep13 BP_PlayerChar weapon components

Create direct children of `Capsule Component -> Mesh (CharacterMesh0)`. Each is a `StaticMeshComponent` with Mobility=Movable and Editable when Inherited=true. In core set Collision Preset=NoCollision and Simulate Physics=false to keep cosmetic props outside movement physics. Attach each child to its Parent Socket. Transforms below are component-relative to the socket in UE Details X/Y/Z order. Rotation X/Y/Z means Roll/Pitch/Yaw in degrees. The socket transforms above stay at identity.

| Component and StaticMesh package leaf | Parent Socket | Visible | Nyra Location | Nyra Rotation | Nyra Scale |
|---|---|---|---|---|---|
| AK-74 | R_hand_socket | true | (-1.538462, 0, 0) | (128.95658, 24.178205, 198.32252) | (0.9, 0.9, 0.9) |
| nyra_sword | R_hand_socket | false | (-5.512721, 3.077848, 0.611104) | (124.87794, 16.913825, 193.54906) | (1.0, 1.0, 1.0) |
| nyra_knife | L_hand_socket | false | (2.044502, -3.821061, 0) | (10.0, 0, -155.0) | (1.0, 1.0, 1.0) |

The rifle Y location and knife Z location show `0.0...`, while knife Y rotation displays `-0.0...` and Z rotation starts with `-154.9999`. Author the canonical zero and -155 values above. Mesh package paths are `${WEAPON_ROOT}/<leaf>`.

## VERIFY

1. Reopen Nyra after save. Assert the five material-slot assignments and matching skeleton, IK Rig and retargeter package paths. Resolve every chain endpoint on its corresponding skeleton and each goal on its target end bone. Check source and target rig pelvis bindings and the three final target pose offsets.
2. Read back the generated AnimBP class, LocomotionCache, BS samples, aim assets, additive bases and slot registration for installed stages. Ensure every animation dependency resolves to the target skeleton. Inspect montage segments, sections, preserved notify timing/payloads, root-motion flags, and the target montage object defaults on `BP_PlayerChar`.
3. In `Lvl_ThirdPerson` PIE on Nyra, test input, directional locomotion, sprint, jump, aim extremes, roll displacement, melee combo progression/reset and crossovers, fire loop/release, reload completion/interruption and all three prop attachments as stages become available. Confirm animation and weapon bindings have no dependency on OPT02/OPT03.
4. Select or restore the saved `PROFILE_DEFAULT` bindings, compile and save, and run installed `CORE01`–`CORE09` checks with OPT01–OPT03 off. Expect the Quinn mesh, Quinn generated class, Quinn animation/montage references and the core weapon material bindings to be active. Restore the user's selected profile after the check.
