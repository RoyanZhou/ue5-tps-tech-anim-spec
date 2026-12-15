# UE5-SPEC/1.0 | CORE02 Enhanced Input and movement

## META
- Profile: PROFILE_DEFAULT. Source: Ep03–08 mappings and Ep14 final sprint/aim admission.

## REQUIRES
- CORE01 project, BP_PlayerController, BP_PlayerChar and its components.

## PROVIDES
- IMC_Player, all eight Input Actions, camera-relative movement, Jump, sprint, EnterAim, ExitAim and the named event/edge hooks.

## ASSETS_USED
- core.plugin.enhanced_input, core.bp.player_controller, core.bp.player_character, core.input.player_context
- core.input.move, core.input.look, core.input.jump, core.input.sprint, core.input.aim, core.input.dodge, core.input.light_attack, core.input.heavy_attack

## SPEC

Create `InputAction` packages under `/Game/Workshop/Inputs/Actions`. IA_Move and IA_Look use Axis2D (Vector2D). IA_Jump, IA_Sprint, IA_Aim, IA_Dodge, IA_LightAttack and IA_HeavyAttack use Digital (bool). All actions use empty triggers/modifiers, Trigger When Paused=false, Reserve All Mappings=false, Consume Lower Priority Enhanced Input Mappings=true, Consume Legacy Action and Axis Mappings=false and Accumulation Behavior=Take Highest Absolute Value.

Create `/Game/Workshop/Inputs/IMC_Player`. Every row uses Inherit Settings from Action and Triggers=[]. Apply modifiers from left to right. DZ is Dead Zone (Lower=0.2, Upper=1.0, Type=Radial). Scalar=(1,1,1). Negate tuples are Boolean (X,Y,Z).

| Action | Device | Key display name | FKey | Ordered modifiers |
|---|---|---|---|---|
| IA_Look | Mouse | Mouse XY 2D-Axis | Mouse2D | Negate(false,true,false) |
| IA_Move | Keyboard | W | W | Swizzle Input Axis Values(YXZ) |
| IA_Move | Keyboard | S | S | Swizzle Input Axis Values(YXZ), Negate(true,true,true) |
| IA_Move | Keyboard | A | A | Negate(true,true,true) |
| IA_Move | Keyboard | D | D | [] |
| IA_Jump | Keyboard | Space Bar | SpaceBar | [] |
| IA_Sprint | Keyboard | Left Shift | LeftShift | [] |
| IA_Aim | Mouse | Right Mouse Button | RightMouseButton | [] |
| IA_Dodge | Keyboard | F | F | [] |
| IA_LightAttack | Mouse | Left Mouse Button | LeftMouseButton | [] |
| IA_HeavyAttack | Mouse | Right Mouse Button | RightMouseButton | [] |
| IA_Move | Gamepad | Gamepad Left Thumbstick 2D-Axis | Gamepad_Left2D | DZ, Scalar |
| IA_Look | Gamepad | Gamepad Right Thumbstick 2D-Axis | Gamepad_Right2D | DZ |
| IA_Jump | Gamepad | Gamepad Face Button Bottom | Gamepad_FaceButton_Bottom | [] |
| IA_Sprint | Gamepad | Gamepad Face Button Right | Gamepad_FaceButton_Right | [] |
| IA_Aim | Gamepad | Gamepad Left Trigger Axis | Gamepad_LeftTriggerAxis | [] |
| IA_Dodge | Gamepad | Gamepad Face Button Left | Gamepad_FaceButton_Left | [] |
| IA_LightAttack | Gamepad | Gamepad Right Shoulder | Gamepad_RightShoulder | [] |
| IA_HeavyAttack | Gamepad | Gamepad Right Trigger Axis | Gamepad_RightTriggerAxis | [] |

RightMouseButton maps to both actions within this single context. Use the left gamepad trigger for independent aim. CORE09 defines same-press dispatch ordering.

```yaml
graph: BP_PlayerController.EventGraph
purpose: Register the player context on the owning local subsystem.
nodes:
  B: {type: Event BeginPlay}
  S: {type: Enhanced Input Local Player Subsystem, class: K2Node_GetSubsystem, subsystem: EnhancedInputLocalPlayerSubsystem}
  V: {type: Is Valid, variant: exec}
  A: {type: Add Mapping Context, inputs: {Mapping Context: /Game/Workshop/Inputs/IMC_Player, Priority: 0, Options: {Ignore All Pressed Keys Until Release: true, Force Immediately: false, Notify User Settings: false}}}
exec:
  - B.Then -> V.Execute
  - V.Is Valid -> A.Execute
data:
  - S.Return Value -> V.Input Object
  - S.Return Value -> A.Target
notes:
  - Use self player controller to resolve the Enhanced Input Local Player Subsystem. Options stays unsplit and unwired with the listed defaults.
```

```yaml
graph: BP_PlayerChar.EventGraph
section: Move, look and jump
purpose: Drive camera-relative ground input, camera control and jump.
nodes:
  M: {type: EnhancedInputAction IA_Move, split_output: Action Value}
  CR: {type: Get Control Rotation, split_output: Return Value, inputs: {Target: self}}
  R: {type: Get Right Vector, split_input: In Rot, inputs: {In Rot Y (Pitch): 0.0}}
  RM: {type: Add Movement Input, inputs: {Target: self, Force: false}}
  CF: {type: Get Control Rotation, split_output: Return Value, inputs: {Target: self}}
  F: {type: Get Forward Vector, split_input: In Rot, inputs: {In Rot X (Roll): 0.0, In Rot Y (Pitch): 0.0}}
  FM: {type: Add Movement Input, inputs: {Target: self, Force: false}}
  L: {type: EnhancedInputAction IA_Look, split_output: Action Value}
  Y: {type: Add Controller Yaw Input, inputs: {Target: self}}
  P: {type: Add Controller Pitch Input, inputs: {Target: self}}
  J: {type: EnhancedInputAction IA_Jump}
  JU: {type: Jump, inputs: {Target: self}}
  JS: {type: Stop Jumping, inputs: {Target: self}}
exec:
  - M.Triggered -> RM.Execute
  - RM.Then -> FM.Execute
  - L.Triggered -> Y.Execute
  - Y.Then -> P.Execute
  - J.Started -> JU.Execute
  - J.Canceled -> JS.Execute
  - J.Completed -> JS.Execute
data:
  - CR.Return Value X (Roll) -> R.In Rot X (Roll)
  - CR.Return Value Z (Yaw) -> R.In Rot Z (Yaw)
  - CF.Return Value Z (Yaw) -> F.In Rot Z (Yaw)
  - R.Return Value -> RM.World Direction
  - M.Action Value X -> RM.Scale Value
  - F.Return Value -> FM.World Direction
  - M.Action Value Y -> FM.Scale Value
  - L.Action Value X -> Y.Val
  - L.Action Value Y -> P.Val
notes:
  - "[HOOK:JumpGate] J.Started -> JU.Execute"
```

Create writable Boolean members `isSprinting=false` and `isAiming=false` on BP_PlayerChar, category Default, nonreplicated, Instance Editable=false, Expose on Spawn=false.

```yaml
graph: BP_PlayerChar.EventGraph
section: Sprint and aim
purpose: Set speed and aim mode using the final Ep14 input routes.
nodes:
  S: {type: EnhancedInputAction IA_Sprint}
  A: {type: EnhancedInputAction IA_Aim}
  CM: {type: Get, member: CharacterMovement}
  HI: {type: SET, member: MaxWalkSpeed, inputs: {Max Walk Speed: 800.0}}
  LO: {type: SET, member: MaxWalkSpeed, inputs: {Max Walk Speed: 600.0}}
  SprintOn: {type: SET, member: isSprinting, inputs: {Is Sprinting: true}}
  SprintOff: {type: SET, member: isSprinting, inputs: {Is Sprinting: false}}
  ST: {type: Get, member: isSprinting}
  G: {type: Branch}
  EC: {type: Call, member: EnterAim}
  XC: {type: Call, member: ExitAim}
  EN: {type: Custom Event, name: EnterAim}
  EX: {type: Custom Event, name: ExitAim}
  AT: {type: SET, member: isAiming, inputs: {Is Aiming: true}}
  AF: {type: SET, member: isAiming, inputs: {Is Aiming: false}}
  OT: {type: SET, member: bOrientRotationToMovement, inputs: {Orient Rotation To Movement: true}}
  OF: {type: SET, member: bOrientRotationToMovement, inputs: {Orient Rotation To Movement: false}}
exec:
  - S.Started -> HI.Execute
  - HI.Then -> SprintOn.Execute
  - SprintOn.Then -> XC.Execute
  - S.Canceled -> LO.Execute
  - S.Completed -> LO.Execute
  - LO.Then -> SprintOff.Execute
  - A.Started -> G.Execute
  - G.False -> EC.Execute
  - A.Canceled -> XC.Execute
  - A.Completed -> XC.Execute
  - EN.Then -> AT.Execute
  - AT.Then -> OF.Execute
  - EX.Then -> AF.Execute
  - AF.Then -> OT.Execute
data:
  - CM.Character Movement -> HI.Target
  - CM.Character Movement -> LO.Target
  - CM.Character Movement -> OT.Target
  - CM.Character Movement -> OF.Target
  - ST.Is Sprinting -> G.Condition
notes:
  - "Sprint start clears aim and restores travel-facing rotation through ExitAim. Sprint release only restores speed and sprint state."
  - "[HOOK:AimGate] G.False -> EC.Execute"
  - "[HOOK:AimEntered] OF.Then"
  - "[HOOK:AimExit] OT.Then"
```

Dodge and both attacks acquire their single event nodes in CORE05 and CORE06. At this checkpoint their assets exist in the context. Compile and save both Blueprints and all input assets.

## VERIFY
- In PIE confirm local context priority 0 and all 19 mappings. Test WASD relative to a rotated view, mouse yaw/inverted raw Y pitch, gamepad stick directions/dead zones, Jump Started and both release paths. Inspect 800 cm/s on sprint press and 600 on release.
- Use left trigger to aim independently. Verify sprint forces aim false and movement orientation true. Verify aim Started while sprinting is rejected, and aim needs a fresh press after sprint. Check class Use Controller Rotation Yaw stays false.
