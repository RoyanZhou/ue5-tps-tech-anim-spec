# UE5-SPEC/1.0 | CORE03 Animation Blueprint, locomotion and jump

## META
- Profile: PROFILE_DEFAULT. Sources: Ep04 jump and owner cache, Ep08 directional locomotion and animation update.

## REQUIRES
- CORE01 mesh, skeleton and plugins. CORE02 BP_PlayerChar input and isAiming.

## PROVIDES
- ${ABP_ASSET}, retargeted rifle locomotion/rifle action clips, locomotion state machine, BS_IdleToSprint and LocomotionCache.

## ASSETS_USED
- core.plugin.fab, core.plugin.ik_rig, core.bp.player_character, core.template.quinn_mesh, core.template.quinn_skeleton, core.anim.player_abp
- core.source.starter_pack, core.source.starter_mesh, core.source.starter_skeleton
- core.source.starter_idle, core.source.starter_walk_fwd, core.source.starter_walk_bwd, core.source.starter_walk_lt, core.source.starter_walk_rt, core.source.starter_sprint, core.source.starter_aim, core.source.starter_fire, core.source.starter_reload
- core.anim.rifle_idle, core.anim.rifle_walk_fwd, core.anim.rifle_walk_bwd, core.anim.rifle_walk_lt, core.anim.rifle_walk_rt, core.anim.rifle_sprint, core.anim.aim_reel, core.anim.rifle_fire, core.anim.rifle_reload
- core.anim.locomotion_blend, core.anim.jump_start, core.anim.jump_loop, core.anim.jump_land

## SPEC

### Sequence acquisition and retarget

1. In Fab, add Epic Games Animation Starter Pack. Select compatible release 5.2 if the 5.6 Add to Project dialog requests a version. Confirm /Game/AnimStarterPack.
2. In Retarget Animations, set Source Skeletal Mesh=/Game/AnimStarterPack/UE4_Mannequin/Mesh/SK_Mannequin, Target Skeletal Mesh=${SKEL_MESH}, Auto Generate Retargeter=true and Retarget Asset=None. Preview the target before export. Use Use Source Path=false, empty prefix/suffix/search/replace, Overwrite Existing Files=false, Include Referenced Assets=true, Retain Additive Flags=true.
3. Export Idle_Rifle_Ironsights, Walk_Fwd_Rifle_Ironsights, Walk_Bwd_Rifle_Ironsights, Walk_Lt_Rifle_Ironsights, Walk_Rt_Rifle_Ironsights, Sprint_Fwd_Rifle, Fire_Rifle_Ironsights and Reload_Rifle_Ironsights to ${ANIM_ROOT}. Export Aim_Space_Ironsights to ${ANIM_ROOT}/AO. Resolve each source at /Game/AnimStarterPack/<leaf>. Save with original sample timing. CORE04 slices the reel and CORE07 applies rifle additive settings.
4. Use the three native template rifle jump sequences listed in the state graphs. In the Nyra adapter retarget these to the bound skeleton and store the resulting sequences in ${JUMP_ROOT}.

### Animation Blueprint

Create ${ABP_ASSET} via Animation > Animation Blueprint with Specific Skeleton=${SKELETON} and parent AnimInstance. Add the variables below to ${ABP_ASSET}, category Default, Blueprint writable, Instance Editable=false, Expose on Spawn=false, Replication=None.

| Member | Type | Default |
|---|---|---|
| As BP Player Char | BP_PlayerChar Object Reference | None |
| Velocity | Vector | (0,0,0) |
| speed | Float (real from Vector Length XY) | 0.0 |
| Direction | Float (real from Calculate Direction) | 0.0 |
| Is Aiming | Boolean | false |
| isFalling | Boolean | false |
| Aim Pitch | Float | 0.0 |
| Aim Yaw | Float | 0.0 |

```yaml
graph: ${ABP_ASSET}.EventGraph
section: Initialize
purpose: Cache the runtime character owner.
nodes:
  I: {type: Event Blueprint Initialize Animation, event: BlueprintInitializeAnimation}
  P: {type: Try Get Pawn Owner, inputs: {Target: self}}
  C: {type: Cast To BP_PlayerChar, pure: false}
  S: {type: SET, member: As BP Player Char}
  Z: {type: SET, member: As BP Player Char, inputs: {As BP Player Char: None}}
exec:
  - I.Then -> C.Execute
  - C.Then -> S.Execute
  - C.Cast Failed -> Z.Execute
data:
  - P.Return Value -> C.Object
  - C.As BP Player Char -> S.As BP Player Char
```



```yaml
graph: ${ABP_ASSET}.EventGraph
section: Animation update
purpose: Refresh locomotion inputs and compute normalized character-relative aim angles.
nodes:
  N1: {type: Event Blueprint Update Animation, event: BlueprintUpdateAnimation}
  V: {type: Is Valid, variant: exec}
  N2: {type: Get, member: As BP Player Char}
  N3: {type: Get Velocity}
  N4: {type: SET, member: Velocity}
  N5: {type: Vector Length XY}
  N6: {type: SET, member: speed}
  N7: {type: Get, member: Velocity}
  N8: {type: Get Actor Rotation}
  N9: {type: Calculate Direction, function: UKismetAnimationLibrary.CalculateDirection}
  N10: {type: SET, member: Direction}
  N11: {type: Get, owner: BP_PlayerChar, member: isAiming, pin: Is Aiming}
  N12: {type: SET, member: Is Aiming}
  N13: {type: Get, owner: BP_PlayerChar, member: CharacterMovement, pin: Character Movement}
  N14: {type: Is Falling}
  N15: {type: SET, member: isFalling}
  N16: {type: Get Base Aim Rotation}
  N17: {type: Get Actor Rotation}
  N18: {type: Delta (Rotator), split_output: Return Value}
  N19: {type: Normalize Axis}
  N20: {type: Normalize Axis}
  N21: {type: SET, member: Aim Pitch}
  N22: {type: Get, member: Aim Yaw}
  N23: {type: Get World Delta Seconds}
  N24: {type: FInterp To, inputs: {Interp Speed: 8.0}}
  N25: {type: SET, member: Aim Yaw}
exec:
  - N1.Then -> V.Execute
  - V.Is Valid -> N4.Execute
  - N4.Then -> N6.Execute
  - N6.Then -> N10.Execute
  - N10.Then -> N12.Execute
  - N12.Then -> N15.Execute
  - N15.Then -> N21.Execute
  - N21.Then -> N25.Execute
data:
  - N2.As BP Player Char -> V.Input Object
  - N2.As BP Player Char -> N3.Target
  - N2.As BP Player Char -> N8.Target
  - N2.As BP Player Char -> N11.Target
  - N2.As BP Player Char -> N13.Target
  - N2.As BP Player Char -> N16.Target
  - N2.As BP Player Char -> N17.Target
  - N3.Return Value -> N4.Velocity
  - N3.Return Value -> N5.A
  - N5.Return Value -> N6.Speed
  - N7.Velocity -> N9.Velocity
  - N8.Return Value -> N9.Base Rotation
  - N9.Return Value -> N10.Direction
  - N11.Is Aiming -> N12.Is Aiming
  - N13.Character Movement -> N14.Target
  - N14.Return Value -> N15.Is Falling
  - N16.Return Value -> N18.A
  - N17.Return Value -> N18.B
  - N18.Return Value Y (Pitch) -> N19.Angle
  - N18.Return Value Z (Yaw) -> N20.Angle
  - N19.Return Value -> N21.Aim Pitch
  - N20.Return Value -> N24.Target
  - N22.Aim Yaw -> N24.Current
  - N23.Return Value -> N24.Delta Time
  - N24.Return Value -> N25.Aim Yaw
notes:
  - "Split Delta (Rotator).Return Value. Roll and Event Blueprint Update Animation.Delta Time X are unwired. The course uses world delta seconds for the yaw interpolation."
  - "[ROBUSTNESS_GUARD] Skip the update when the cached owner is invalid, including asset preview."
```

### Locomotion BlendSpace

Create a 2D Blend Space at ${ANIM_ROOT}/BS/BS_IdleToSprint, skeleton ${SKELETON}.

| Axis | Name | Minimum Axis Value | Maximum Axis Value | Grid Divisions | Snap to Grid | Wrap Input | Smoothing Time s | Smoothing Type | Damping Ratio | Max Speed |
|---|---|---:|---:|---:|---|---|---:|---|---:|---:|
| X | Direction | -180.0 | 180.0 | 4 | false | false | 0.0 | Spring Damper | 1.0 | 0.0 |
| Y | speed | 0.0 | 800.0 | 4 | false | false | 0.0 | Spring Damper | 1.0 | 0.0 |

Input interpolation `Use Grid=false`, `Preferred Triangulation Direction=Tangential`, `Axis to Scale Animation=None`. Horizontal and vertical Analysis functions are `None`. Retain the Ep04/native sample interpolation configuration `Weight Speed=0.0`, `Smoothing=true`, `Per Bone Overrides=[]`. Sample smoothing has no active speed limit at zero weight speed. These sample smoothing fields were below the captured scroll position.

Use the following 12 authoring samples. Bind the sequence below `${ANIM_ROOT}`, `Z=0`, `Rate Scale=1.0` and leave the existing `Blendspace Player.Loop=true`. The four diagonal directions are interpolated by the triangulation. `speed=400` has zero authored samples.

| X Direction | Y speed | AnimSequence | Source observation |
|---:|---:|---|---|
| 0 | 0 | Idle_Rifle_Ironsights | Idle |
| -180 | 200 | Walk_Bwd_Rifle_Ironsights | Backward seam, left edge |
| -90 | 200 | Walk_Lt_Rifle_Ironsights | Low-speed left |
| 0 | 200 | Walk_Fwd_Rifle_Ironsights | Low-speed forward |
| 90 | 200 | Walk_Rt_Rifle_Ironsights | Manual correction for the unconfirmed course sample binding. |
| 180 | 200 | Walk_Bwd_Rifle_Ironsights | Backward seam, right edge |
| -180 | 600 | Walk_Bwd_Rifle_Ironsights | Backward seam, left edge |
| -90 | 600 | Walk_Lt_Rifle_Ironsights | High-speed left |
| 0 | 600 | Walk_Fwd_Rifle_Ironsights | Forward |
| 90 | 600 | Walk_Rt_Rifle_Ironsights | High-speed right |
| 180 | 600 | Walk_Bwd_Rifle_Ironsights | Backward seam, right edge |
| 0 | 800 | Sprint_Fwd_Rifle | Forward sprint |

### State machine and cached output

Build a single state machine named locomotion. Entry connects to IdleToSprint. Set Max Transitions Per Frame=3, Max Transitions Requests=32, Skip First Update Transition=true, Reinitialize on Becoming Relevant=true, Create Notify Meta Data=true. For each transition use Duration=0.2 s, Blend Logic=Standard Blend, Mode=Hermite Cubic, Priority Order=1, transition sharing=None, Automatic Rule Based on Sequence Player in State=false, Automatic Rule Trigger Time=-1.0. Build the following four state graphs and four one-way transition graphs. The two timed rules use remaining seconds with a 0.2 threshold. The takeoff and landing admission rules use falling state.



```yaml
graph: ${ABP_ASSET}.locomotion.IdleToSprint
purpose: Drive the existing 2D blend by actor-relative direction and planar speed.
nodes:
  N1: {type: Get, member: Direction, pin: Direction}
  N2: {type: Get, member: speed, pin: Speed}
  N3: {type: BS_IdleToSprint, class: AnimGraphNode_BlendSpacePlayer, asset: "${ANIM_ROOT}/BS/BS_IdleToSprint", settings: {Loop: true, Play Rate: 1.0, Start Position: 0.0}}
  N4: {type: Output Animation Pose}
exec: []
data:
  - N1.Direction -> N3.Direction
  - N2.Speed -> N3.speed
  - N3.Pose -> N4.Result

```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump Start
purpose: Play the rifle takeoff sequence once.
nodes:
  N1: {type: MM_Rifle_Jump_Start, class: AnimGraphNode_SequencePlayer, asset: "${JUMP_ROOT}/MM_Rifle_Jump_Start", settings: {Loop Animation: false, Play Rate Basis: 1.0, Play Rate: 1.0, Start Position: 0.0}}
  N2: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N2.Result
```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump Loop
purpose: Loop the rifle airborne sequence until landing.
nodes:
  N1: {type: MM_Rifle_Jump_Fall_Loop, class: AnimGraphNode_SequencePlayer, asset: "${JUMP_ROOT}/MM_Rifle_Jump_Fall_Loop", settings: {Loop Animation: true, Play Rate Basis: 1.0, Play Rate: 1.0, Start Position: 0.0}}
  N2: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N2.Result
```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump End
purpose: Play the rifle landing sequence once.
nodes:
  N1: {type: MM_Rifle_Jump_Fall_Land, class: AnimGraphNode_SequencePlayer, asset: "${JUMP_ROOT}/MM_Rifle_Jump_Fall_Land", settings: {Loop Animation: false, Play Rate Basis: 1.0, Play Rate: 1.0, Start Position: 0.0}}
  N2: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N2.Result
```

```yaml
graph: ${ABP_ASSET}.locomotion.IdleToSprint to Jump Start
purpose: Enter takeoff when movement reports falling.
nodes:
  N1: {type: Is Falling, operation: Get, member: isFalling}
  N2: {type: Result, class: AnimGraphNode_TransitionResult}
exec: []
data:
  - N1.Is Falling -> N2.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump Start to Jump Loop
purpose: Enter the airborne loop during the takeoff clip's final 0.2 seconds.
nodes:
  N1: {type: Get Relevant Anim Time Remaining (Jump Start), state: Jump Start, unit: seconds}
  N2: {type: "<=", operation: Less Equal, inputs: {B: 0.2}}
  N3: {type: Result, class: AnimGraphNode_TransitionResult}
exec: []
data:
  - N1.Return Value -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump Loop to Jump End
purpose: Enter landing after movement stops reporting falling.
nodes:
  N1: {type: Is Falling, operation: Get, member: isFalling}
  N2: {type: NOT, operation: NOT Boolean}
  N3: {type: Result, class: AnimGraphNode_TransitionResult}
exec: []
data:
  - N1.Is Falling -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.locomotion.Jump End to IdleToSprint
purpose: Return to the grounded blend during the landing clip's final 0.2 seconds.
nodes:
  N1: {type: Get Relevant Anim Time Remaining (Jump End), state: Jump End, unit: seconds}
  N2: {type: "<=", operation: Less Equal, inputs: {B: 0.2}}
  N3: {type: Result, class: AnimGraphNode_TransitionResult}
exec: []
data:
  - N1.Return Value -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph
purpose: Publish a single cached locomotion pose and output it until aim blending is installed.
nodes:
  L: {type: locomotion, class: AnimGraphNode_StateMachine}
  S: {type: Save Cached Pose, class: AnimGraphNode_SaveCachedPose, name: LocomotionCache}
  U: {type: "Use cached pose 'LocomotionCache'", class: AnimGraphNode_UseCachedPose, name: LocomotionCache}
  O: {type: Output Pose}
exec: []
data:
  - L.Pose -> S.Pose
  - U.Pose -> O.Result
notes:
  - "[HOOK:LocomotionBasePose] U.Pose -> O.Result"
```

Compile and save the Animation Blueprint. Set BP_PlayerChar.Mesh Animation Mode=Use Animation Blueprint and Anim Class to the generated ${ABP_ASSET} class. Compile and save BP_PlayerChar.

## VERIFY
- Inspect the skeleton of every clip and the twelve sample coordinates. At (+90,200) check the right-walk asset by reading the sample reference. Confirm both backward seam copies at both walk speeds.
- In PIE inspect character speed, Direction, Is Aiming, falling, and normalized pitch/yaw. Speed is planar. At 0 select idle and at forward 800 select sprint. Verify reverse, lateral and diagonal direction while aiming.
- Press and release jump. Confirm IdleToSprint ? Jump Start ? Jump Loop ? Jump End ? IdleToSprint. Inspect 0.2 s blend times independently from the two rules that compare remaining seconds. In Animation Blueprint editor preview the owner guard remains quiet.
