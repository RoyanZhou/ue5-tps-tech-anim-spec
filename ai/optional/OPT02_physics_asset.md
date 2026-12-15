# OPT02 Physics Asset

## META

```yaml
spec: UE5-SPEC/1.0
id: OPT02
required: false
source_episodes: [10]
depends_on: [CORE01]
conditional_dependencies: {PROFILE_NYRA: [OPT01]}
```

## REQUIRES

- `CORE01` and the selected `${SKEL_MESH}` with a loaded, matching `${SKELETON}` and reference pose. Require `OPT01` only for the registered `PROFILE_NYRA` target. A different mesh can supply equivalent local bindings directly.

## PROVIDES

- `${PHYSICS_ASSET}`, assigned on the target Skeletal Mesh. For Nyra, `/Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Physics` is the Ep10 baseline consumed by OPT03.

## ASSETS_USED

Resolve Nyra entries for the worked reference. For another profile, resolve its own mesh, skeleton and Physics Asset package before editing. CORE01 supplies the shared player when testing in PIE.

- Character `opt.character.nyra_mesh`, `opt.character.nyra_skeleton`.
- Physics `opt.physics.nyra_skeletalmesh_physics`.

## SPEC

### Generic Physics Asset Construction

1. Open the target mesh and confirm the package, reference skeleton, and existing Physics Asset assignment. Preserve a recoverable revision if an existing asset is in use. In the Content Browser use `Create > Physics Asset > Create and Assign` when creating a new asset. Save the matching asset assignment on the mesh. Use supported Unreal operations or the Physics Asset Editor for bodies and constraint properties.
2. For a manual build, remove the generated body set in the new asset and confirm an empty tree. Turn on `Show All Bones` and `Show Constraints`. Select deform bones for the pelvis, torso, head and limb segments. Create one capsule and the appropriate constraints per chosen body via `Create Bodies / Constraints > Create Bodies with Capsule`. Connect each child body to the nearest ancestor that owns a body. Mirror left-to-right only if the selected skeleton maps both names and frames; otherwise fit each side.
3. Fit in reference pose from front, side, and top orthographic views. Locate both anatomical endpoints of a segment and inspect a cross section perpendicular to its long axis. Rotate the capsule's local Z to the desired axis, translate the center between fitted ends, size the radius against the skinned cross section and adjust cylinder length to keep the tips within coverage. Radius, `Length` and bone-relative `Center` are in cm. `Length` is the straight cylinder length, so total extent along its axis is `Length + 2 × Radius`. Record per-body center, rotation, radius and length from the authored result. [Epic FKSphylElem API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FKSphylElem?application_version=5.8)
4. Lock linear X/Y/Z and orient each constraint at its anatomical pivot. For an elbow or knee, use `To Hinge` and align Twist to the actual flexion axis, then check both parent and child frames. If the frames are misaligned, rotate the indicated frame in the editor and test that mirrored joints bend in their expected directions. For other joints fit available angular limits and test motion across their intended range.
5. Configure the collision generation switch, the asset's body pair table, any per-constraint `Disable Collision`, each primitive's collision setting and the component's channel profile separately. Simulate in the asset editor and use `Ctrl + right mouse drag` on each major articulation to detect separation, unexpected yaw or jitter. Stop simulation and save. Keep ordinary gameplay mesh simulation off unless an opted-in driver is installed.

### Nyra Worked Reference Values

Apply exact observed values below. `unobserved` fields require the saved asset for a literal match. For a new reconstruction, use the described fit and save the actual values recovered from the editor. `null` denotes missing source data and must never be entered as a numeric zero.

```yaml
asset:
  type: PhysicsAsset
  name: nyra_skeletalmesh_Physics
  ue_path: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Physics
  create_on: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh
  skeleton: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Skeleton
  action: Create and Assign
  creation_dialog:
    Min Bone Size: 20.0
    Primitive Type: Capsule
    Vertex Weighting Type: Dominant Weight
    Auto Orient to Bone: true
    Walk Past Small Bones: true
    Create Body for All Bones: false
    Disable Collisions by Default: true
    Create Constraints: true
    Angular Constraint Mode: Limited
  generated_set: Delete all automatic bodies and confirm 0 before manual creation
  final_counts: {bodies: 22, capsules: 22, constraints: 21}
  after_mirroring_hud: {cross_constraints: 1, collision_interactions: 0}
  assigned_to_mesh: true
body_profile:
  per_row_geometry: {radius_cm: null, cylinder_length_cm: null, center_xyz_cm: null, rotation_xyz_deg: null}
  geometry_evidence: unobserved
  primitive_collision_enabled: unobserved
  per_body_collision_response: unobserved
  recorded_selected_bodies:
    Physics Type: Default
    Linear Damping: 0.01
    Angular Damping: 0.0
    Enable Gravity: true
    Gravity Group Index: 0
    Simple Collision Physical Material: None
    Consider for Bounds: true
  mirrored_types: Inherit source body settings via Mirror and verify in the saved asset
```

Each row is one `Capsule`. `Default` applies to the visibly selected body setups. Mirrored bodies inherit the source type as a reconstruction rule. The fit column gives the observed target for manual reconstruction. The four geometry fields in `body_profile.per_row_geometry` apply to every row.

| Bone | Physics Type | Fit or generation |
|---|---|---|
| `C_COG_BIND_jnt` | Default | Transverse pelvis, centered between both hips |
| `C_spineA_BIND_jnt` | Default | Transverse lower abdomen just above pelvis |
| `C_spineB_BIND_jnt` | Default | Transverse central waist, translated toward abdomen |
| `C_spineC_BIND_jnt` | Default | Transverse rib and upper abdomen, initial quarter turn, then tilt/fit by silhouette, reduce height, move posteriorly |
| `C_chest_BIND_jnt` | Default | Upper chest inside shoulder line, shifted upward and posteriorly |
| `C_neckBase_BIND_jnt` | Default | Shoulder line to lower neck, final shorter/wider and posterior |
| `C_neckA_BIND_jnt` | Default | Up the neck, below jaw, approximate quarter turn during fitting |
| `C_head_BIND_jnt` | Default | Head center, jaw to crown, hair bun outside |
| `L_clavicle_BIND_jnt` | Default | Short capsule along clavicle from chest toward shoulder |
| `L_upperArm_BIND_jnt` | Default | Align shoulder to elbow |
| `L_lowerArm_BIND_jnt` | Default | Slender, align elbow to wrist |
| `L_wrist_BIND_jnt` | Default | Fit wrist and palm toward fingers with a single capsule |
| `R_clavicle_BIND_jnt` | Default by mirror | Mirror the left clavicle |
| `R_upperArm_BIND_jnt` | Default by mirror | Mirror the left upper arm |
| `R_lowerArm_BIND_jnt` | Default by mirror | Mirror the left forearm |
| `R_wrist_BIND_jnt` | Default by mirror | Mirror the left wrist |
| `L_upperLeg_BIND_jnt` | Default | Align hip to just above knee |
| `L_lowerLeg_BIND_jnt` | Default | Align knee to ankle |
| `L_ankle_BIND_jnt` | Default | Align heel to toe, center shifted forward, preserve foot turnout |
| `R_upperLeg_BIND_jnt` | Default by mirror | Mirror the left thigh |
| `R_lowerLeg_BIND_jnt` | Default by mirror | Mirror the left shin |
| `R_ankle_BIND_jnt` | Default by mirror | Mirror the left foot |

Skip `root_jnt`, `C_neckB_BIND_jnt`, and individual finger and toe bones when creating bodies. Leave the corresponding skeleton bones in place.

```yaml
ep10_constraint_baseline:
  linear_motion_xyz: [Locked, Locked, Locked]
  displayed_inactive_linear_limit_cm: 0.0
  Scale Linear Limits: true
  Enable Mass Conditioning: true
  Use Linear Joint Solver: true
  observed_COG_to_spineA_behavior:
    Disable Collision: false
    Parent Dominates: false
    Enable Projection: true
    Projection Linear Tolerance: 5.0
  observed_soft_baseline_on_expanded_panels:
    Swing Limits: {Soft Constraint: true, Stiffness: 50.0, Damping: 5.0, Restitution: 0.0}
    Twist Limits: {Soft Constraint: true, Stiffness: 50.0, Damping: 5.0, Restitution: 0.0}
    Angular Breakable: false
  full_constraint_collision_flag_matrix: unobserved
  exact_final_local_joint_frames: unobserved
ep10_asset_collision_pairs:
  default_disable: true
  disabled_pair_domain: All unordered distinct body pairs after generation and mirroring
  expected_pair_count_from_domain: 231
  evidence: inferred from Disable Collisions by Default and the 0-interaction HUD with 22 bodies
  post_generation_pair_exceptions: none recorded in Ep10
```

The **Disable Collision** field on a constraint can be unchecked while the asset pair table disables contact. Below, `L` means Limited, `K` means Locked, and `F` means Free. Order is Swing 1, Swing 2, Twist. `K/0` and `F/45` give the inactive displayed limit or the shown hinge preset. A dagger marks the course's bilateral instruction where the corresponding right-side final Details panel is absent from the selected manual frame.

| Parent Bone Name | Child Bone Name | Swing 1 | Swing 2 | Twist | Override |
|---|---|---:|---:|---:|---|
| `C_COG_BIND_jnt` | `C_spineA_BIND_jnt` | L/20 | L/20 | L/5 | |
| `C_spineA_BIND_jnt` | `C_spineB_BIND_jnt` | L/20 | L/20 | L/5 | |
| `C_spineB_BIND_jnt` | `C_spineC_BIND_jnt` | L/20 | L/20 | L/5 | |
| `C_spineC_BIND_jnt` | `C_chest_BIND_jnt` | L/20 | L/20 | L/5 | |
| `C_chest_BIND_jnt` | `C_neckBase_BIND_jnt` | L/10 | L/10 | L/5 | |
| `C_neckBase_BIND_jnt` | `C_neckA_BIND_jnt` | L/10 | L/10 | L/5 | |
| `C_neckA_BIND_jnt` | `C_head_BIND_jnt` | L/5 | L/5 | L/5 | Soft twist 100 stiffness, 15 damping |
| `C_chest_BIND_jnt` | `L_clavicle_BIND_jnt` | L/5 | L/5 | L/5 | |
| `C_chest_BIND_jnt` | `R_clavicle_BIND_jnt` | L/5 | L/5 | L/5 | Check right frame alignment |
| `L_clavicle_BIND_jnt` | `L_upperArm_BIND_jnt` | L/15 | L/10 | L/15 | |
| `R_clavicle_BIND_jnt` | `R_upperArm_BIND_jnt` | L/15 | L/10 | L/15 | † |
| `L_upperArm_BIND_jnt` | `L_lowerArm_BIND_jnt` | K/0 | K/0 | F/45 | To Hinge |
| `R_upperArm_BIND_jnt` | `R_lowerArm_BIND_jnt` | K/0 | K/0 | F/45 | To Hinge † |
| `L_lowerArm_BIND_jnt` | `L_wrist_BIND_jnt` | L/20 | L/20 | L/5 | |
| `R_lowerArm_BIND_jnt` | `R_wrist_BIND_jnt` | L/20 | L/20 | L/5 | † |
| `C_COG_BIND_jnt` | `L_upperLeg_BIND_jnt` | L/20 | L/20 | L/20 | Soft twist 200 stiffness, 20 damping, swing remains 50/5 |
| `C_COG_BIND_jnt` | `R_upperLeg_BIND_jnt` | L/20 | L/20 | L/20 | Soft twist 200 stiffness, 20 damping, swing remains 50/5 |
| `L_upperLeg_BIND_jnt` | `L_lowerLeg_BIND_jnt` | K/0 | K/0 | F/45 | To Hinge |
| `R_upperLeg_BIND_jnt` | `R_lowerLeg_BIND_jnt` | K/0 | K/0 | F/45 | To Hinge † |
| `L_lowerLeg_BIND_jnt` | `L_ankle_BIND_jnt` | K/0 | L/15 | L/45 | |
| `R_lowerLeg_BIND_jnt` | `R_ankle_BIND_jnt` | K/0 | L/15 | L/45 | † |

## VERIFY

1. Reopen `${SKEL_MESH}` and `${PHYSICS_ASSET}`. Confirm the mesh assignment and one connected body tree on the selected skeleton. On Nyra confirm 22 body setups, 22 capsules and 21 constraints, including the edge crossing the skipped neck bone. Compare every named constraint's saved modes, values and applicable soft overrides with the table. Inspect both hinge twist axes and both ankle swing axes.
2. Confirm the creation setting `Disable Collisions by Default=true`. Verify the Ep10 reference shows zero enabled inter-body interactions in the authoring HUD. Inspect the asset pair table independently from the `Disable Collision` checkbox on individual constraints and keep each source observation distinct.
3. Read back all authored capsule fields and inspect the coverage in orthographic views. Treat exact course geometry, local joint frames, and unobserved collision response values as pending if no saved source data is available.
4. Test editor simulation for a connected response with no obvious inversion or body separation. With OPT03 off, test idle, movement and installed core montages in PIE to confirm core animation still drives the character.
