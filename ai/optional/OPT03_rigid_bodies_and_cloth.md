# OPT03 Selective Rigid Bodies and Chaos Cloth

## META

```yaml
spec: UE5-SPEC/1.0
id: OPT03
required: false
source_episodes: [11]
depends_on: [OPT02]
rigid_driver: [component_begin_play, animgraph_rigid_body]
```

## REQUIRES

- `OPT02`, its `${PHYSICS_ASSET}`, and the corresponding `${SKEL_MESH}` and `${SKELETON}`. The selected mesh must have skinned dangling chains for rigid bodies, a dedicated garment section for cloth, or both. Enable only branches whose inputs exist.
- The component driver uses `BP_PlayerChar.Mesh`. The AnimGraph alternative additionally requires `${ABP_ASSET}` with `[HOOK:PostFullBodySlot]`, available when CORE05 installs the FullBody slot. Mesh-section cloth requires the skeletal-mesh Clothing Tool with Chaos Cloth.

## PROVIDES

- Selective rigid-body simulation for the chosen chains while the anchor remains animated. The course driver and the AnimGraph alternative are mutually exclusive.
- A mesh-owned Chaos Clothing Data entry and its `Max Distance` mask. The worked cloth asset is `nyra_skirt` on Nyra LOD0 Section 4.

## ASSETS_USED

Use the Nyra entries for the worked values below. `opt.physics.nyra_secondary_override` is used only by the AnimGraph alternative. For other profiles resolve corresponding assets from OPT02 and the active core bindings.

- Anim `opt.anim.abp_nyra`.
- Character `opt.character.nyra_mesh`, `opt.character.nyra_skeleton`.
- Cloth `opt.cloth.chaos_cloth_config`, `opt.cloth.chaos_cloth_shared_sim_config`, `opt.cloth.nyra_skirt`.
- Material `opt.material.mi_nyrabody`, `opt.material.nyra_material`.
- Physics `opt.physics.nyra_secondary_override`, `opt.physics.nyra_skeletalmesh_physics`.

## SPEC

### Generic Secondary Motion and Cloth Procedure

1. Resolve `${SECONDARY_ANCHOR_BONE}`, ordered `${SECONDARY_BONES}`, and obstacle bodies in `${PHYSICS_ASSET}` for rigid bodies. For cloth resolve `${CLOTH_LOD}`, `${CLOTH_SECTION}` and its material slot by isolating the garment. Check those inputs independently.
2. Preserve the OPT02 baseline as a recoverable asset revision. Add fitted shapes and nearest-ancestor constraints along each desired chain. For component simulation compare the exact set of descendant body setups under the anchor to the intended simulated set. If that set includes unrelated bodies, call `Set All Bodies Below Simulate Physics` on each chain root with `Include Self=true` after checking its descendants. Leave the external anchor animated. Choose one rigid-body driver and apply its graph patch once to the opted-in profile. Keep startup ordering so the mesh and assigned asset are valid before enabling component bodies.
3. Filter the overlapping stationary and adjacent pairs, then enable tested appendage-to-obstacle pairs. Save the explicit enabled/disabled pair matrix. For a cloth-only build leave the rigid driver off and retain the matching collision shapes the garment requires.
4. Create clothing data on the resolved render LOD and section, choose the fitted Physics Asset, bind the cloth LOD to that render section, then paint zero at the attachments and a gradient toward the free fabric. Apply the worked values only when reproducing Nyra. Recheck each authored render LOD in PIE. [Epic Clothing Tool for UE 5.6](https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine?application_version=5.6)

### Nyra Worked Reference Values

#### Ep11 Physics Asset Delta

Open `${PHYSICS_ASSET}` at its verified OPT02 state. For the full Ep11 setup apply both body edits below. On reruns update bodies, shapes and constraints by bone or parent-child pair. Keep all existing skeleton bones.

```yaml
modify_asset: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Physics
remove_bodies_keep_bones: [C_chest_BIND_jnt, C_neckBase_BIND_jnt]
reshape_for_cloth:
  L_upperLeg_BIND_jnt: Enlarge and translate to cover the outer thigh under the skirt
  L_lowerLeg_BIND_jnt: Refit knee-to-ankle length, radius and placement
  ultimate_bilateral_dimensions: unobserved
capsule_delta: {added: 9, removed: 2, final: 29}
post_cut_hud: {bodies: 29, capsules: 29, constraints: 28, cross_constraints: 4, collision_interactions: 361}
new_ribbon_geometry_per_body: {radius_cm: null, cylinder_length_cm: null, center_xyz_cm: null, rotation_xyz_deg: null}
ribbon_geometry_evidence: unobserved
ribbon_body_settings:
  shape: Capsule
  Physics Type: Default
  evidence: Selected left bodies show Default, other chain bodies are a reconstruction assumption
  visible_body_linear_damping: 0.01
  visible_body_angular_damping: 0.0
  visible_body_enable_gravity: true
  observed_selected_left_A_and_C_solver_iterations: {Position Solver Iteration Count: 8, Velocity Solver Iteration Count: 2, Projection Solver Iteration Count: 1}
  per_body_collision_response: unobserved
  primitive_collision_enabled: unobserved
```

Create one capsule per chain row. Fit A just behind the hair tie at its anchor. Fit each successive capsule along the corresponding strip toward the next joint, with coverage continuous between segments, including the last segment toward its Tip. The two chains have different lengths. Skip their Tip bodies and the waist bow ribbons.

| Constraint parent | Body bone and constraint child | Swing 1 | Swing 2 | Twist |
|---|---|---:|---:|---:|
| `C_head_BIND_jnt` | `L_hairRibbonA_BIND_jnt` | F/45 | L/120 | F/45 |
| `L_hairRibbonA_BIND_jnt` | `L_hairRibbonB_BIND_jnt` | L/45 | L/45 | L/45 |
| `L_hairRibbonB_BIND_jnt` | `L_hairRibbonC_BIND_jnt` | L/45 | L/45 | L/45 |
| `L_hairRibbonC_BIND_jnt` | `L_hairRibbonD_BIND_jnt` | L/45 | L/45 | L/45 |
| `C_head_BIND_jnt` | `R_hairRibbonA_BIND_jnt` | F/45 | L/120 | F/45 |
| `R_hairRibbonA_BIND_jnt` | `R_hairRibbonB_BIND_jnt` | L/45 | L/45 | L/45 |
| `R_hairRibbonB_BIND_jnt` | `R_hairRibbonC_BIND_jnt` | L/45 | L/45 | L/45 |
| `R_hairRibbonC_BIND_jnt` | `R_hairRibbonD_BIND_jnt` | L/45 | L/45 | L/45 |
| `R_hairRibbonD_BIND_jnt` | `R_hairRibbonE_BIND_jnt` | L/45 | L/45 | L/45 |

Keep linear X/Y/Z `Locked` on all nine new constraints. The example segment shows soft Swing, stiffness `50`. The bilateral root rule and the remaining segment angles are corroborated by narration. `F/45` records an inactive displayed limit for Free motion. `L` means Limited and the active values are degrees.

Remove the five Ep10 edges incident on the removed bodies: spineC–chest, chest–neckBase, neckBase–neckA, chest–left clavicle and chest–right clavicle. Keep the 16 other Ep10 edges. Reconnect `C_spineC_BIND_jnt` to `C_neckA_BIND_jnt`, `L_clavicle_BIND_jnt` and `R_clavicle_BIND_jnt` via the nearest remaining physics ancestor. These three edges are a reconstruction from the edited topology. This yields `16 retained + 3 replacement + 9 ribbon = 28` constraints. When the saved course asset is unavailable, use each child's prior linear and angular limits as the fitting baseline, align the new frames at the child pivot, and label the resulting constraints reconstructed. The exact course frame transforms, limits and collision flags for those three edges are `unobserved`.

```yaml
ep11_pair_filter:
  recorded:
    - Disable collision within the selected overlapping torso group
    - Enable collision selectively between ribbon capsules and intended obstacles
    - Post-edit HUD at Ep11 12:48 shows 361 Collision Interactions
  proposed_reconstruction:
    - Disable every overlapping pair in the COG, spineA, spineB, spineC and neckA chain
    - Enable selected non-joint ribbon-to-head and ribbon-to-upper-torso pairs one at a time, test contact and reject jitter
  exact_enabled_and_disabled_pair_lists: unobserved
  constraint_Disable_Collision_flags: unobserved
```

#### Ep11 Course Driver at BeginPlay

```yaml
graph: BP_PlayerChar.EventGraph
purpose: Enable simulation below Nyra's head while keeping the head animated
nodes:
  N1: {type: Event BeginPlay, class: K2Node_Event}
  N2: {type: Set All Bodies Below Simulate Physics, class: K2Node_CallFunction, function: "USkeletalMeshComponent::SetAllBodiesBelowSimulatePhysics", inputs: {New Simulate: true, Include Self: false}}
  N3: {type: Mesh, class: K2Node_VariableGet, component: CharacterMesh0}
  N4: {type: Make Literal Name, class: K2Node_CallFunction, inputs: {Value: C_head_BIND_jnt}}
exec:
  - N1.Then -> N2.Execute
data:
  - N3.Mesh -> N2.Target
  - N4.Return Value -> N2.In Bone Name
notes:
  - Then and Execute name the unlabeled white execution pins.
  - This is the course branch on the opted-in player. If BeginPlay already executes startup work, preserve the existing work and issue this call from the same entry after mesh initialization.
  - Check that the player mesh and assigned asset match this profile before running the branch. Use profile-specific defaults or an existing profile condition when a Blueprint is shared by multiple profiles.
```

```yaml
component:
  owner: /Game/Workshop/Blueprints/BP_PlayerChar
  name: Mesh
  inherited_instance_name: CharacterMesh0
  class: SkeletalMeshComponent
  attach_parent: CapsuleComponent
  Skeletal Mesh: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh
  Anim Class: ABP_Nyra_C
  Collision Presets: Ragdoll
  collision_preset_evidence: Course narration confirms the selected destination; frame shows dropdown during edit
  Clothing / Collide with Environment: false
  Clothing / Collide with Attached Children: false
```

Verify the component receives its animation pose at the head and the only simulating descendants are the nine ribbon bodies. If switching away from this driver, remove or disable the BeginPlay call, restore the profile's pre-OPT03 mesh collision preset and restart PIE.

#### Alternative AnimGraph Driver at [HOOK:PostFullBodySlot]

This is a proposed integration for `${ABP_ASSET}`. Insert at `[HOOK:PostFullBodySlot]` on that wire. Create a dedicated `${SECONDARY_OVERRIDE_PHYSICS_ASSET}` by duplicating the fitted mesh Physics Asset. For Nyra use `/Game/Workshop/Characters/Nyra/nyra_skeletalmesh_SecondaryOverride_Physics`. Set the nine Nyra ribbon bodies or the equivalent custom bones to `Simulated`. Set all other bodies, including the head and obstacles, to `Kinematic` in that override. Preserve a separate mesh Physics Asset for the cloth collision source. Enable collision in the override only for the desired pairs. Use this path with the course BeginPlay branch inactive and retain the character's normal collision preset. [Epic RigidBody setup and property reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-rigid-body-in-unreal-engine)

```yaml
graph: ${ABP_ASSET}.AnimGraph
purpose: Run optional secondary rigid-body animation on the final slot pose
nodes:
  N1: {type: "Slot 'FullBody'", class: AnimGraphNode_Slot, Slot Name: DefaultGroup.FullBody}
  N2: {type: Local To Component, class: AnimGraphNode_LocalToComponentSpace}
  N3:
    type: RigidBody
    class: AnimGraphNode_RigidBody
    inputs: {Alpha: 1.0, External Force: {X: 0.0, Y: 0.0, Z: 0.0}}
    settings:
      Override Physics Asset: "${SECONDARY_OVERRIDE_PHYSICS_ASSET}"
      Simulation Space: Component Space
      Base Bone Ref: None
      "Override World Gravity (toggle)": false
      Enable World Geometry: false
      Freeze Incoming Pose on Start: false
      Force Disable Collision Between Constraint Bodies: false
  N4: {type: Component To Local, class: AnimGraphNode_ComponentToLocalSpace}
  N5: {type: Output Pose, class: AnimGraphNode_Root}
exec: []
data:
  - N1.Pose -> N2.Local Pose
  - N2.Component Pose -> N3.Component Pose
  - N3.Component Pose -> N4.Component Pose
  - N4.Local Pose -> N5.Result
notes:
  - "[HOOK:PostFullBodySlot] Replace N1.Pose -> N5.Result only on the opted-in character graph."
  - Pose and converter endpoint names describe unlabeled pose connectors. RigidBody has visible Component Pose, Alpha and External Force inputs and an unlabeled component-space pose output.
  - The override asset supplies body gravity enablement, damping and joint properties. Leave other node simulation settings at the defaults of the installed UE build for the proposed baseline.
  - Confirm the slot still plays a full-body montage, the output remains local space and the selected simulation space gives the intended appendage response during actor translation and turning. Component Space omits actor motion by default. For actor-motion inertia, tune Sim Space Settings or separately verify a World Space configuration.
```

#### LOD0 Legacy Chaos Cloth

Set `M_Nyra.Two Sided=true`, apply and save the material. Open `nyra_skeletalmesh` and use section selection to isolate `LOD0 - Section 4` (`mat_body1`). Create the mesh-owned entry and point it to the updated Physics Asset. Rename it, apply it to the same section, then select that entry and its enabled Max Distance mask in Cloth Paint.

```yaml
clothing_data:
  owner_mesh: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh
  section: {lod: 0, section_index: 4, material_element: 4, slot_name: mat_body1, material: MI_NyraBody}
  material_parent:
    ue_path: /Game/Workshop/Characters/Nyra/Material/M_Nyra
    properties: {Material Domain: Surface, Blend Mode: Masked, Shading Model: Default Lit, Two Sided: true}
  create_menu: Create Clothing Data from Section
  initial_Asset_Name: nyra_skeletalmesh_Clothing
  Remove from Mesh: false
  Physics Asset: /Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Physics
  final_name: nyra_skirt
  apply_menu: Apply Clothing Data...
  applied_choice: nyra_skirt - LOD0
  mesh_skinning:
    Smooth Transition From Skin to Cloth: true
    Use Multiple Influences: false
    Kernel Radius: 100.0
paint:
  mask: {Name: None, Target: Max Distance, enabled: true, lod: 0}
  initial_fixed_distance_cm: 0.0
  view: {View Min: 0.0, View Max: 100.0, Auto View Range: false, Vertex Preview Size: 3.0}
  brush: {Tool: Brush, Paint Value: 100.0, Radius: 20.0, Strength: 0.5, Falloff: 0.5, Enable Brush Flow: true, Ignore Back-Facing: false}
  smooth: {Tool: Smooth, Strength: 0.2, action: Smooth Mesh, repeat_count: null}
  region_targets_cm:
    waist_attachment_and_upper_panel_under_armor: 0.0
    free_lower_panels_to_hems: 100.0
    transition_around_mid_panel: "greater than 0 and less than 100 after smoothing"
  vertex_indices_and_final_values: unobserved
```

Keep the waist attachment and the upper skirt beneath the waist and hip armor at zero. In front and rear views paint the lower panels, inner split edges, sides and visible hems. Stop near mid-panel and apply the Smooth action. Check for a narrow gray transition band between the magenta upper region and white lower fields at the 0–100 view range. Reset any softened attachment vertices to zero. Brush and anchor values are targets. The final vertex array and the number of smoothing passes are `unobserved`.

```yaml
ChaosClothConfig:
  Mass Properties:
    Mass Mode: Density
    Density: 0.4
  Material Properties:
    Edge Stiffness: {Lo: 1.0, Hi: 1.0}
    Bending Stiffness: {Lo: 1.0, Hi: 1.0}
    Use Bending Elements: false
    Area Stiffness: {Lo: 1.0, Hi: 1.0}
  Long Range Attachment:
    Tether Stiffness: {Lo: 1.0, Hi: 1.0}
    Tether Scale: {Lo: 1.0, Hi: 1.0}
    Use Geodesic Distance: true
  Collision Properties:
    Collision Thickness: 1.0
    Friction Coefficient: 1.0
    Use CCD: false
    Use Self Collisions: true
    Self Collision Thickness: 2.0
    Self Collision Friction: 0.0
    Use Self Intersections: false
    Use Self Collision Spheres: false
    Use Legacy Backstop: false
  observed_inactive_fields:
    Uniform Mass: 0.00015
    Total Mass: 0.5
    Buckling Ratio: 0.0
    Buckling Stiffness: {Lo: 1.0, Hi: 1.0}
    Flatness Ratio: {Lo: 0.0, Hi: 1.0}
    Self Collision Sphere Radius: 0.5
    Self Collision Sphere Stiffness: 1.0
    Self Collision Sphere Radius Cull Multiplier: 1.0
  unobserved_sections:
    Environmental Properties: [Damping, Drag, Lift, Gravity Scale, Wind]
    Animation Properties: unobserved
    explicit_gravity_override: unobserved
ChaosClothSharedSimConfig:
  source_state: present_and_collapsed
  shared_solver_iterations_and_substeps: unobserved
```

Set only observed active values. Leave Environmental Properties, Animation Properties and shared solver iterations/substeps at the installed UE defaults on a new build. Preserve existing values in imported course assets. Apply the same rule to unobserved gravity overrides and inactive fields. For exact readback, use the course Physics Asset and Skeletal Mesh packages or a saved export containing body geometry, joint frames and profiles, pair filtering, cloth configs and the LOD0 simulation mask.

## VERIFY

1. With the full Nyra delta, verify 29 body setups, 29 capsules and 28 constraints. Read back each ribbon edge and both mirrored root constraint modes and limits. Check the two removed bones still exist in the Skeleton Tree. Compare the course's four cross-constraints and 361-interaction HUD as evidence checkpoints. Exact pair identities remain `unobserved`; validate any fitted reconstruction by testing each intended contact and overlapping stationary pair.
2. For the course driver, inspect saved defaults (`Ragdoll`, target Physics Asset) and the single BeginPlay execution. In PIE confirm the nine ribbon bodies simulate, the head and the other primary body bones follow animation, and there is no second AnimGraph simulation. For the alternative, inspect the override and converter wiring, check the normal mesh collision preset and confirm the component-driver branch is inactive. Play a FullBody montage through the hook.
3. Reopen the mesh and assert `nyra_skirt` is bound only to LOD0 Section 4 (`mat_body1`), the Physics Asset reference resolves, `M_Nyra.Two Sided=true`, and the enabled `Max Distance` mask has zeroed attachments, nonzero free hems and a graded transition. Read back each observed active `ChaosClothConfig` field and preserve the unobserved defaults. Switch between the front and rear views to inspect both garment panels.
4. Run idle, walking, turning, sprint, jump and a full-body montage in PIE where available. Check the anchors track the body and the ribbons settle without sustained jitter. Inspect skirt clearance against thigh and shin in motion. Record visible clipping or stretching, which also occurs in the course preview. Test section bindings on any additional LOD independently.
