# UE5-SPEC/1.0 | Core execution protocol

## Execution
1. Read this file, resolve the profile and catalog, then execute each required module in DAG order. Start with PROFILE_DEFAULT on the stock UE 5.6 Third Person Blueprint template. The specification targets single local-player PIE. Test 5.6 first and inspect any changed defaults or renamed pins before applying on later versions.
2. Use UE MCP for supported asset, property, graph, compile, save and PIE operations. Discover its actual tools first. Issue editor mutations serially. With UE Python, use editor libraries, asset factories, property setters and supported controllers. Read the property or package back after a write. For Blueprint pins, Timelines, transitions, animation graphs, montage tracks or sockets lacking a supported API, use the matching Unreal Editor UI. Resolve nodes by function/class plus displayed title and read back each edge. Computer Use is also a complete path for editor authoring. Python is editor-only and is absent from gameplay.
3. Execute a module's SPEC, compile changed Blueprint assets from leaves toward consumers, save changed packages including skeleton/level/inputs, reload or inspect saved values, and perform its VERIFY. Finish the CORE09 matrix in PIE. Capture package names, engine version, expected/actual states and first failing step in the execution report.
4. Use exact soft paths and classes. Reuse a compatible package at the canonical location. Check skeleton, source, type, settings and dependencies before reuse. If an edit, retarget, compile, save or readback fails, stop the affected dependency chain. Record operation, package, pin or field and diagnostic. Repair in place, recheck, then resume. Keep changes scoped to the specified package and hooks. Resolve ambiguous assets by full package path, Asset Registry type and skeleton before binding.
5. Keep one event node per Enhanced Input action and one Initialize/Update event per AnimBP. Add graph sections to the existing graph. Re-run by matching stable section/member names and rewiring the named edges. Materialize the latest edge at each hook once. After moving an asset, save referring packages and run Fix Up Redirectors. Confirm no old references in Reference Viewer.
6. Keep source packs and project assets local. Version the text spec separately. Set asset references as objects and class references as generated classes. For package `P/Leaf`, object path is `P/Leaf.Leaf` and Blueprint class path is `P/Leaf.Leaf_C`.

## Presets

- `core_tps_quinn`: Execute CORE01–CORE09 with `PROFILE_DEFAULT`. Finish the CORE09 PIE matrix on Quinn.
- `full_course_nyra`: Execute and verify the same Quinn baseline first. At OPT01, resolve `PROFILE_NYRA` as the target, retarget the completed source assets and apply the target bindings. Verify the Nyra gameplay bindings, then apply OPT02 and OPT03 on Nyra in order. For the Ep11 course driver choose `component_begin_play`. The AnimGraph driver is a separate alternative.
- Resolve manifest paths from the repository root. Module dependencies list the universal predecessors. Apply profile-dependent and branch-dependent prerequisites when their documented conditions hold.

## Grammar
```text
graph: <owner package leaf or profile parameter>.<graph name>
section: <patch scope within graph>                         # optional
purpose: <one executable intent>
nodes:
  <id>: {type: <title>, class: <class>, member: <member>, inputs: {...}, settings: {...}}
exec:
  - <id>.<out exec> -> <id>.<in exec>
data:
  - <id>.<out value> -> <id>.<in value>
notes:
  - <critical authoring, hookup or split-pin instructions>
```
- GRAPH blocks are YAML. Keys `graph`, `purpose`, `nodes`, `exec`, `data` are required. Use `[]` for no edges. IDs are local to the block. Resolve every edge endpoint in `nodes`. Node keys besides `type` refine lookup, ownership, pin splitting, asset, internal name, existing status or property settings.
- Edge format is literal text. Split each endpoint at the first dot. `Then`/`Execute` spell unlabeled white pins and `Pose` spells unlabeled pose pins. Explicit event/callback names override those aliases. Read `Return Value`, `Result` and named pin labels contextually on the resolved node. `inputs` contains unwired values. Use `existing: true` to resolve an existing node. Graphs with separate sections share the Unreal graph.
- A Custom Event's `parameters` defines its public signature. A call with `member` resolves an authored graph/function or event with that member. Structured operations outside a GRAPH block define functional graphs or asset editor steps using the given signatures, values, order and exit conditions.
- Asset/property blocks assign displayed fields. Tables specify exact values. Expand `${PARAM}` before resolving paths. Transforms use cm, XYZ location and scale, and Roll/Pitch/Yaw degrees. Times are seconds except explicit frame columns. Rotations per second and movement cm/s are explicit in component config.
- `[HOOK:Name]` resolves the registry entry. Use declared fallback when consumer is absent. `[COURSE_LITERAL]` identifies captured topology/settings. `[ROBUSTNESS_GUARD]` marks integrated changes. Only the executable end state is installed.

## Character Profile Binding Table

| Binding | PROFILE_DEFAULT = Quinn | PROFILE_NYRA = Nyra [OPT01] |
|---|---|---|
| `${CHAR_NAME}` | Quinn | Nyra |
| `${CHAR_ROOT}` | /Game/Workshop/Characters/Quinn | /Game/Workshop/Characters/Nyra |
| `${SKEL_MESH}` | /Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple | /Game/Workshop/Characters/Nyra/nyra_skeletalmesh |
| `${SKELETON}` | /Game/Characters/Mannequins/Meshes/SK_Mannequin | /Game/Workshop/Characters/Nyra/nyra_skeletalmesh_Skeleton |
| `${ABP_ASSET}` | `${CHAR_ROOT}/ABP_Player` | `${ANIM_ROOT}/ABP_Nyra` |
| `${ANIM_ROOT}` | `${CHAR_ROOT}/Animation` | `${CHAR_ROOT}/Animation` |
| `${MONTAGE_ROOT}` | `${ANIM_ROOT}/Montage` | `${ANIM_ROOT}/Montage` |
| `${AO_ASSET}` | `${ANIM_ROOT}/AO/AO_Ironsights` | `${ANIM_ROOT}/AO/AO_Ironsights` |
| `${BONE_UPPER_BODY}` | spine_01 | C_spineC_BIND_jnt |
| `${BONE_WEAPON_R}` | hand_r | R_palm_BIND_jnt |
| `${BONE_WEAPON_L}` | hand_l | L_palm_BIND_jnt |
| `${WEAPON_ROOT}` | `${CHAR_ROOT}/Weapons` | `${CHAR_ROOT}/Weapons` |
| `${BLADE_MATERIAL}` | `${WEAPON_ROOT}/Materials/M_BladeFallback` | `${CHAR_ROOT}/Material/MI_NyraBody` |
| `${JUMP_ROOT}` | /Game/Characters/Mannequins/Anims/Rifle/Jump | `${ANIM_ROOT}/Jump` |

Build and verify Quinn first. The Nyra adapter provides the mesh, skeleton, compatible retargeted animations/ABP and body material. Rebind generated Anim Class and every montage segment, additive base, BlendSpace/AO sample, notify payload and class default to the selected profile. Normalize imported Nyra flat AO/BS/jump assets into AO, BS and Jump, and melee clips into Countess. Use the reference selected by each active montage segment to resolve duplicates. Under either profile all five montage packages are direct children of `${MONTAGE_ROOT}`. Migrate legacy `Animation/AM`, `Animation/Countess/AM` and `Animation/Monage` with editor Move Here. Keep roll sequence directly under `${ANIM_ROOT}` and the nine aim poses and source reel in AO. Fix references and verify one active package per leaf/purpose. The catalog uses concrete default-profile paths.

## Module dependency DAG

| Module | Direct predecessors |
|---|---|
| CORE01 | ∅ |
| CORE02 | CORE01 |
| CORE03 | CORE01, CORE02 |
| CORE04 | CORE02, CORE03 |
| CORE05 | CORE01, CORE02, CORE04 |
| CORE06 | CORE01, CORE02, CORE05 |
| CORE07 | CORE02, CORE03, CORE04, CORE05, CORE06 |
| CORE08 | CORE01, CORE06 |
| CORE09 | CORE02, CORE04, CORE05, CORE06, CORE07, CORE08 |

Execute CORE01 through CORE09 in numeric order. CORE08 and CORE07 share the predecessor CORE06 and have separate edits. If an editor session is shared, apply the edits serially.

## Cross-module hook registry

| Hook | Producer → consumer | Exact anchor and fallback |
|---|---|---|
| [HOOK:CharacterProfileBinding] | CORE01, CORE03 → OPT01 | BP_PlayerChar.Mesh (CharacterMesh0) defaults for mesh asset and relative transform. CORE03 also sets the generated Anim Class. Keep the default bindings unless applying the adapter. |
| [HOOK:JumpGate] | CORE02 → CORE09 | IA_Jump.Started → Jump.Execute. Gate start on !isDodging. Release always reaches Stop Jumping. |
| [HOOK:AimGate] | CORE02 → CORE09 | IA_Aim Started sprint branch False → EnterAim.Execute. Add !isDodging. |
| [HOOK:AimEntered] | CORE02 → CORE04 | EnterAim orientation setter Then → Timeline.Play from Start. No-op before CORE04. |
| [HOOK:AimExit] | CORE02 → CORE04, CORE05, CORE09 | ExitAim orientation setter Then. CORE04 adds Timeline.Stop. CORE05 calls ExitAim after claiming dodge. CORE09 adds ExitRifle after the setters. |
| [HOOK:LocomotionBasePose] | CORE03 → CORE04 | LocomotionCache reader → Output.Result. CORE04 uses two readers at AO.Base Pose and aim selector False Pose. |
| [HOOK:AfterAimBlend] | CORE04 → CORE05 | AimCache reader → Output.Result. Insert FullBody slot. |
| [HOOK:UpperBodyMontages] | CORE05 → CORE07 | AimCache reader → FullBody.Source. Insert UpperBody slot and branch filter. |
| [HOOK:PostFullBodySlot] | CORE05 → OPT03 AnimGraph driver | FullBody.Pose → Output Pose.Result. CORE07 preserves this edge. |
| [HOOK:MontageRequest] | CORE05 → CORE06, CORE07 | Reuse BPC_MontageRequest Start/Terminal contract. Each route owns a per-call instance. |
| [HOOK:LightAttackGate] | CORE06 → CORE07 | IA_LightAttack Started dodge branch False → TryMelee(Light). Add aim branch True → TryReload. |
| [HOOK:HeavyAttackGate] | CORE06 → CORE07, CORE09 | IA_HeavyAttack Started → DispatchHeavyAttack → dodge branch False → TryMelee(Heavy). CORE07 adds aim branch True → TryFire. CORE09 defers Started dispatch one timer turn. |
| [HOOK:HeavyAttackRelease] | CORE07 → CORE09 | IA_HeavyAttack Canceled/Completed → StopFire. Insert clearing pending dispatch before StopFire. |
| [HOOK:MeleeStart] | CORE06 → CORE08 | TryMelee after new ActiveMeleeRequest is assigned, before Start → SetMeleeProps(true). No-op before CORE08. |
| [HOOK:MeleeEnd] | CORE06 → CORE08 | FinishMelee after matching request cleared, before ResetDefaultCombo → SetMeleeProps(false). No-op before CORE08. |
