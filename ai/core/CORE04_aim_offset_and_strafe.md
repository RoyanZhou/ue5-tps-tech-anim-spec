# UE5-SPEC/1.0 | CORE04 Aim Offset and strafe

## META
- Profile: PROFILE_DEFAULT. Sources: Ep05 aim poses, Ep08 aim selector and Timeline, Ep12 cache and Ep14 aim-exit integration.

## REQUIRES
- CORE02 EnterAim, ExitAim and movement orientation hooks. CORE03 LocomotionCache, Animation Blueprint, rifle idle and aim reel.

## PROVIDES
- AO_Ironsights and nine aim poses. AimCache, 0.5 s actor yaw alignment and aim-exit Timeline stop.

## ASSETS_USED
- core.bp.player_character, core.template.quinn_skeleton, core.anim.player_abp, core.anim.aim_reel, core.anim.rifle_idle, core.anim.aim_offset
- core.anim.aim_c, core.anim.aim_cu, core.anim.aim_cd, core.anim.aim_lc, core.anim.aim_lu, core.anim.aim_ld, core.anim.aim_rc, core.anim.aim_ru, core.anim.aim_rd

## SPEC

### Slice and configure aim poses

Use the retargeted `${ANIM_ROOT}/AO/Aim_Space_Ironsights` reel at 30 fps. Duplicate it for each output under `${ANIM_ROOT}/AO`. Scrub to Source Frame and use Remove Frames in Range on the timeline ruler for the head trim. Scrub to the new frame 0 and remove the indicated tail. Read back Number of Sampled Frames=1 and stationary preview.

| Output AnimSequence | Source Frame | Head Trim | Tail Trim | Aim Yaw | Aim Pitch |
|---|---:|---|---|---:|---:|
| Aim_Ironsights_C | 0 | omit | 1 to 86 | 0 | 0 |
| Aim_Ironsights_CU | 10 | 0 to 10 | 1 to 76 | 0 | 90 |
| Aim_Ironsights_CD | 20 | 0 to 20 | 1 to 66 | 0 | -90 |
| Aim_Ironsights_LC | 30 | 0 to 30 | 1 to 56 | -90 | 0 |
| Aim_Ironsights_LU | 40 | 0 to 40 | 1 to 46 | -90 | 90 |
| Aim_Ironsights_LD | 50 | 0 to 50 | 1 to 36 | -90 | -90 |
| Aim_Ironsights_RC | 60 | 0 to 60 | 1 to 26 | 90 | 0 |
| Aim_Ironsights_RU | 70 | 0 to 70 | 1 to 16 | 90 | 90 |
| Aim_Ironsights_RD | 80 | 0 to 80 | 1 to 6 | 90 | -90 |

Select the nine sequences and use Asset Actions > Edit Selection in Property Matrix. Apply Skeleton=${SKELETON}, Additive Anim Type=Mesh Space, Base Pose Type=Selected animation frame, Base Pose Animation=${ANIM_ROOT}/Idle_Rifle_Ironsights, Ref Frame Index=0, Enable Root Motion=false. Save all nine.

### Aim Offset

Create Animation > Aim Offset (2D AimOffsetBlendSpace) at ${AO_ASSET} on ${SKELETON}. Use the table coordinates and rate 1 for all nine samples. Axes are in degrees.

```yaml
asset: "${AO_ASSET}"
skeleton: "${SKELETON}"
details:
  Input Interpolation: {Use Grid: false, Preferred Triangulation Direction: Tangential, Axis to Scale Animation: None}
  Horizontal Axis: {Name: Aim Yaw, Minimum Axis Value: -90.0, Maximum Axis Value: 90.0, Grid Divisions: 4, Snap to Grid: false, Wrap Input: false, Smoothing Time: 0.0, Smoothing Type: Spring Damper, Damping Ratio: 1.0, Max Speed: 0.0}
  Vertical Axis: {Name: Aim Pitch, Minimum Axis Value: -90.0, Maximum Axis Value: 90.0, Grid Divisions: 4, Snap to Grid: false, Wrap Input: false, Smoothing Time: 0.0, Smoothing Type: Spring Damper, Damping Ratio: 1.0, Max Speed: 0.0}
  Analysis: {Horizontal Axis Function: None, Vertical Axis Function: None}
  Sample Smoothing: {Weight Speed: 0.0, Smoothing: true, Allow Mesh Space Blending: false, Per Bone Blend Mode: Manual Per Bone Override, Per Bone Overrides: []}
  Animation: {Preview Pose Asset: None, Loop: true, Allow Marker Based Sync: true, Should Match Sync Phases: false}
  Preview Base Pose: "${ANIM_ROOT}/Idle_Rifle_Ironsights"
  Notify Trigger Mode: Highest Weighted Animation
```

### Aim Timeline

```yaml
graph: BP_PlayerChar.EventGraph
section: Aim facing Timeline
purpose: Ease actor yaw toward control yaw when entering aim.
nodes:
  EN: {type: SET, member: bOrientRotationToMovement, existing: true, section: EnterAim, inputs: {Orient Rotation To Movement: false}}
  EX: {type: SET, member: bOrientRotationToMovement, existing: true, section: ExitAim, inputs: {Orient Rotation To Movement: true}}
  T: {type: Timeline, name: Timeline, settings: {Length: 0.5, Tick Group: TG_PrePhysics, Loop: false, AutoPlay: false, tracks: []}, inputs: {New Time: 0.0}}
  AR: {type: Get Actor Rotation, inputs: {Target: self}}
  CR: {type: Get Control Rotation, inputs: {Target: self}}
  BA: {type: Break Rotator}
  BC: {type: Break Rotator}
  TR: {type: Make Rotator}
  DT: {type: Get World Delta Seconds}
  RI: {type: RInterp To, inputs: {Interp Speed: 8.0}}
  SR: {type: Set Actor Rotation, inputs: {Target: self, Teleport Physics: false}}
exec:
  - EN.Then -> T.Play from Start
  - EX.Then -> T.Stop
  - T.Update -> SR.Execute
data:
  - AR.Return Value -> BA.Rotation
  - AR.Return Value -> RI.Current
  - CR.Return Value -> BC.Rotation
  - BA.X (Roll) -> TR.X (Roll)
  - BA.Y (Pitch) -> TR.Y (Pitch)
  - BC.Z (Yaw) -> TR.Z (Yaw)
  - TR.Return Value -> RI.Target
  - DT.Return Value -> RI.Delta Time
  - RI.Return Value -> SR.New Rotation
notes:
  - "[HOOK:AimEntered] EN.Then feeds Timeline.Play from Start."
  - "[HOOK:AimExit] EX.Then stops the Timeline. CORE09 adds ExitRifle using a Sequence."
  - "[ROBUSTNESS_GUARD] Stop the Timeline on exit. Finished stays unwired."
```

### Animation Blueprint pose path

Retain the LocomotionCache producer. Replace its reader's output edge at [HOOK:LocomotionBasePose].

```yaml
graph: ${ABP_ASSET}.AnimGraph
purpose: Blend aiming against locomotion and cache the selected pose.
nodes:
  L1: {type: "Use cached pose 'LocomotionCache'", existing: true}
  L2: {type: "Use cached pose 'LocomotionCache'"}
  Y: {type: Get, member: Aim Yaw}
  P: {type: Get, member: Aim Pitch}
  A: {type: AO_Ironsights, class: AnimGraphNode_RotationOffsetBlendSpace, asset: "${AO_ASSET}", inputs: {Alpha: 1.0}}
  B: {type: Get, member: Is Aiming}
  S: {type: Blend Poses by bool, inputs: {True Blend Time: 0.1, False Blend Time: 0.1}, settings: {Transition Type: Standard Blend, Blend Type: Linear, Reset Child on Activation: false}}
  C: {type: Save Cached Pose, class: AnimGraphNode_SaveCachedPose, name: AimCache}
  U: {type: "Use cached pose 'AimCache'"}
  O: {type: Output Pose, existing: true}
exec: []
data:
  - L1.Pose -> S.False Pose
  - L2.Pose -> A.Base Pose
  - Y.Aim Yaw -> A.Aim Yaw
  - P.Aim Pitch -> A.Aim Pitch
  - A.Pose -> S.True Pose
  - B.Is Aiming -> S.Active Value
  - S.Pose -> C.Pose
  - U.Pose -> O.Result
notes:
  - "[HOOK:AfterAimBlend] U.Pose -> O.Result"
```

Compile/save BP_PlayerChar and ${ABP_ASSET}.

## VERIFY
- Preview center and all eight extremes against rifle idle. Confirm Mesh Space additive, idle frame 0, signs and one-frame stability.
- Begin aim with the camera behind the pawn. Verify the actor turns toward control yaw during the 0.5 s Timeline. Check strafe and aim angles during movement and 0.1 s pose blending in each direction.
- Release aim or start sprint before 0.5 s. Verify the Timeline stops and Orient Rotation To Movement returns true.
