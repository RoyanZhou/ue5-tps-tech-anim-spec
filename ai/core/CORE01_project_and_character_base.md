# UE5-SPEC/1.0 | CORE01 Project and character base

## META
- Profile: PROFILE_DEFAULT. Engine of record: 5.6. Source: Ep00–03 project setup.
- Create the project and default gameplay classes. CORE02 adds input. CORE03 attaches the animation class.

## REQUIRES
- Installed Unreal Engine 5.6+ with Third Person Blueprint template and the editor plugins below.

## PROVIDES
- TechAnim_WKSHP, Lvl_ThirdPerson, BP_ThirdPersonGameMode, BP_PlayerController, BP_PlayerChar and profile-bound component bases.

## ASSETS_USED
- core.template.level, core.template.game_mode, core.template.quinn_mesh, core.template.quinn_skeleton, core.template.quinn_material_01, core.template.quinn_material_02
- core.bp.player_character, core.bp.player_controller
- core.plugin.modeling_tools, core.plugin.gameplay_state_tree, core.plugin.enhanced_input, core.plugin.control_rig, core.plugin.interchange, core.plugin.ik_rig, core.plugin.fab

## SPEC

### Project and folders

```yaml
project:
  Name: TechAnim_WKSHP
  Template: {Category: Games, Template: Third Person, Type: Blueprint, Target Platform: Desktop, Quality Preset: Maximum, Variant: None}
  Editor Startup Map: /Game/ThirdPerson/Lvl_ThirdPerson.Lvl_ThirdPerson
  Game Default Map: /Game/ThirdPerson/Lvl_ThirdPerson.Lvl_ThirdPerson
  Default GameMode: /Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode.BP_ThirdPersonGameMode_C
  Default Player Input Class: /Script/EnhancedInput.EnhancedPlayerInput
  Default Input Component Class: /Script/EnhancedInput.EnhancedInputComponent
  Windows: {DefaultGraphicsRHI: DefaultGraphicsRHI_DX12, D3D12TargetedShaderFormats: [PCD3D_SM6], D3D11TargetedShaderFormats: [PCD3D_SM5]}
  Renderer: {r.ReflectionMethod: 1, r.GenerateMeshDistanceFields: true, r.DynamicGlobalIlluminationMethod: 1, r.Lumen.TraceMeshSDFs: 0, r.Shadow.Virtual.Enable: 1, r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange: true, r.AllowStaticLighting: false}
  Enable: [EnhancedInput, ControlRig, ModelingToolsEditorMode, GameplayStateTree, Interchange, IKRig, Fab]
```

Preserve the stock Characters/Mannequins, ThirdPerson, Input and LevelPrototyping content. Keep ModelingToolsEditorMode Editor-only. Fab is the editor acquisition path. Enable Python Editor Script Plugin only for the Python authoring route. Restart on plugin requests before creating assets.

| Package folder | Contents when full core is installed |
|---|---|
| /Game/Workshop/Blueprints | BP_PlayerChar, BP_PlayerController, BPC_MontageRequest |
| /Game/Workshop/Blueprints/Notifies | ANS_DisableRootRotation, ANS_ComboWindow |
| /Game/Workshop/Inputs | IMC_Player |
| /Game/Workshop/Inputs/Actions | Eight IA assets |
| `${CHAR_ROOT}` | Quinn ABP_Player |
| `${ANIM_ROOT}` | Rifle sequence exports and roll sequence |
| `${ANIM_ROOT}/BS`, `${ANIM_ROOT}/AO`, `${ANIM_ROOT}/Countess` | BlendSpace, aim reel/poses/AO, melee sequences respectively |
| `${MONTAGE_ROOT}` | Five montages |
| `${WEAPON_ROOT}`, `${WEAPON_ROOT}/Materials`, `${WEAPON_ROOT}/Materials/Textures` | Three static meshes, surface materials, four rifle textures |

### Classes and components

- Create `/Game/Workshop/Blueprints/BP_PlayerController` as PlayerController Blueprint with inherited root Transform Component (TransformComponent0). Create `/Game/Workshop/Blueprints/BP_PlayerChar` as Character Blueprint. Set Use Controller Rotation Pitch/Yaw/Roll=false, Jump Max Count=1 and Jump Max Hold Time=0. Exclude template input and animation graphs from these Workshop classes.
- In the stock `/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode`, set Default Pawn Class=BP_PlayerChar and Player Controller Class=BP_PlayerController. Retain GameSession, GameStateBase, PlayerState, HUD, SpectatorPawn, PlayerController replay spectator and ServerStatReplicator stock classes. Set Lvl_ThirdPerson World Settings GameMode Override to BP_ThirdPersonGameMode.
- Set all scene component scales to (1,1,1). Relative locations/rotations are (0,0,0) unless listed. Leave SpringArm and Camera Parent Socket=None. Keep native inherited Capsule, Arrow, Mesh and Character Movement components.

| Component (object name) | Class | Parent | Authored values |
|---|---|---|---|
| Capsule Component (CollisionCylinder) | CapsuleComponent | root | Capsule Half Height=95.683075, Capsule Radius=39.71883, Line Thickness=0, Collision Profile=Pawn |
| Arrow Component (Arrow) | ArrowComponent | Capsule | Inherited editor-only facing indicator |
| Mesh (CharacterMesh0) | SkeletalMeshComponent | Capsule | Location (0,0,-95), Rotation (0,0,-90), Skeletal Mesh Asset=`${SKEL_MESH}`, Animation Mode=Use Animation Blueprint, Anim Class=None initially and `${ABP_ASSET}` generated class after CORE03, Disable Post Process Blueprint=false, Collision Profile=CharacterMesh, Generate Overlap Events=false. Keep stock Quinn_01 and Quinn_02 material assignments on Quinn. |
| SpringArm | SpringArmComponent | Capsule | Location (0,0,39), Target Arm Length=300, Socket Offset=(0,0,0), Target Offset=(0,0,0), Probe Size=12, Probe Channel=Camera, Do Collision Test=true, Use Pawn Control Rotation=true, Inherit Pitch/Yaw/Roll=true, Enable Camera Lag=false, Enable Camera Rotation Lag=false |
| Camera | CameraComponent | SpringArm | Perspective, Field Of View=90, Aspect Ratio=1.777778, Constrain Aspect Ratio=false, Use Pawn Control Rotation=false, Post Process Blend Weight=1, Lock To Hmd=true. Keep the component at the arm endpoint with zero relative transform. |
| Character Movement (CharMoveComp) | CharacterMovementComponent | non-scene, UpdatedComponent=Capsule | Use Controller Desired Rotation=false, Orient Rotation To Movement=true, Rotation Rate=(0,0,360), Allow Physics Rotation During Anim Root Motion=false |

- [HOOK:CharacterProfileBinding] Bind the Skeletal Mesh Asset and mesh-relative transform on Mesh (CharacterMesh0). CORE03 sets this component's Anim Class once the Animation Blueprint has compiled.
- Character Movement: MaxWalkSpeed=600, GravityScale=1, MaxAcceleration=2048, BrakingFrictionFactor=2, BrakingFriction=0, UseSeparateBrakingFriction=false, BrakingDecelerationWalking=2048, GroundFriction=8, Mass=100, CrouchedHalfHeight=40, MaxWalkSpeedCrouched=300, MinAnalogWalkSpeed=0.
- Character Movement: DefaultLandMovementMode=Walking, DefaultWaterMovementMode=Swimming, BasedMovementIgnorePhysicsBase=false, BaseOnAttachmentRoot=false, MaxStepHeight=45, WalkableFloorAngle=44.765083 degrees (derived WalkableFloorZ=0.71), JumpZVelocity=420, JumpOffJumpZFactor=0.5, ApplyGravityWhileJumping=true, AirControl=0.05, AirControlBoostMultiplier=2, AirControlBoostVelocityThreshold=25.
- Keep the generated Construction Script empty. Compile/save controller and character, then GameMode, then the level.

## VERIFY
- PIE Lvl_ThirdPerson with one local player. Confirm BP_PlayerController possesses BP_PlayerChar through the configured GameMode. Confirm Quinn stands above the ground, the camera is attached at the end of the arm, Mesh binds the expected skeleton and Capsule retains the numeric dimensions. Expect input and authored animation only after their respective modules.
