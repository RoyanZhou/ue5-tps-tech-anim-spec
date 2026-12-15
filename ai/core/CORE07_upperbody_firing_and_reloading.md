# UE5-SPEC/1.0 | CORE07 Upper-body firing and reloading

## META
- Profile: PROFILE_DEFAULT. Source: Ep12 additive rifle and Ep14 input arbitration.

## REQUIRES
- CORE02 IA_LightAttack, IA_HeavyAttack and aim state. CORE03 retargeted rifle clips and AnimBP. CORE04 AimCache. CORE05 FullBody and BPC_MontageRequest. CORE06 attack route hooks.

## PROVIDES
- DefaultGroup.UpperBody, final AnimGraph slot composition, TryFire, StopFire, TryReload, StopReload, ExitRifle, isFiring and isReloading.

## ASSETS_USED
- core.bp.player_character, core.bp.montage_request, core.template.quinn_skeleton, core.anim.player_abp, core.anim.aim_offset
- core.anim.rifle_idle, core.anim.rifle_fire, core.anim.rifle_reload, core.montage.fire, core.montage.reload, core.input.light_attack, core.input.heavy_attack

## SPEC

### Rifle clips and montages

- Use `${ANIM_ROOT}/Fire_Rifle_Ironsights` and `${ANIM_ROOT}/Reload_Rifle_Ironsights` on ${SKELETON}. For both set Additive Anim Type=Local Space, Base Pose Type=Selected animation frame, Base Pose Animation=${ANIM_ROOT}/Idle_Rifle_Ironsights, Ref Frame Index=0. Set Enable Root Motion=false, Root Motion Root Lock=Ref Pose, Force Root Lock=false, Use Normalized Root Motion Scale=true, Rate Scale=1.
- Use CORE03 exports on Quinn. The Nyra profile supplies matching retargeted clips. If the optional adapter has yet to export these two, export its Quinn copies with source SKM_Quinn_Simple, target ${SKEL_MESH}, Auto Generate Retargeter=false, assigned RTG_nyra_skeletalmesh, destination ${ANIM_ROOT}, empty prefix/suffix/search/replace. Reassign the selected profile's idle base.
- On ${SKELETON} Anim Slot Manager, add UpperBody to DefaultGroup. Preserve DefaultSlot and FullBody. Create the following two montages in ${MONTAGE_ROOT} with one DefaultGroup.UpperBody track and one segment each. Set segment StartPos=0, AnimStartTime=0, AnimEndTime=EndPos=GetPlayLength(sequence), PlayRate=1, LoopCount=1. Set Rate Scale=1, Blend Mode In/Out=Standard, Blend In/Out=0.25 s Linear (UE 5.6 new montage defaults), Blend Profiles and Custom Curves=None, Blend Out Trigger Time=-1, Enable Auto Blend Out=true. No notify items.

| Montage | Sequence under ${ANIM_ROOT} | Quinn play length | Section at t=0 | Next Section |
|---|---|---:|---|---|
| AM_Fire_Rifle_Ironsights | Fire_Rifle_Ironsights | 7/30 s | Default | Default |
| AM_Reload_Rifle_Ironsights | Reload_Rifle_Ironsights | 65/30 s | Default | None |

Fire loops through its explicit Default link. Reload is a one-shot. Save the skeleton before assigning the new slot in Animation Blueprint and montages.

### Final Animation Blueprint pose path

Install at [HOOK:UpperBodyMontages]. Retain the producer of AimCache, the existing FullBody slot and its Result connection. Use two readers of AimCache. The layered branch filter uses ${BONE_UPPER_BODY} = spine_01 on Quinn and C_spineC_BIND_jnt on Nyra.

```yaml
graph: ${ABP_ASSET}.AnimGraph
section: UpperBody and FullBody
purpose: Layer upper-body rifle montages inside the full-body override.
nodes:
  B: {type: "Use cached pose 'AimCache'", existing: true}
  S: {type: "Use cached pose 'AimCache'"}
  U: {type: "Slot 'UpperBody'", class: AnimGraphNode_Slot, settings: {Slot Name: DefaultGroup.UpperBody, Always Update Source Pose: false, On Initial Update: None, On Become Relevant: None, On Update: None}}
  L: {type: Layered blend per bone, class: AnimGraphNode_LayeredBoneBlend, inputs: {Blend Weights 0: 1.0}, settings: {Blend Mode: Branch Filter, Layer Setup: [{Branch Filters: [{Bone Name: "${BONE_UPPER_BODY}", Blend Depth: 2}]}], Mesh Space Rotation Blend: false, Root Space Rotation Blend: false, Mesh Space Scale Blend: false, Curve Blend Option: Override, Blend Root Motion Based on Root Bone: true, Tag: None, LOD Threshold: -1}}
  F: {type: "Slot 'FullBody'", class: AnimGraphNode_Slot, existing: true, settings: {Slot Name: DefaultGroup.FullBody}}
  O: {type: Output Pose, existing: true}
exec: []
data:
  - B.Pose -> L.Base Pose
  - S.Pose -> U.Source
  - U.Pose -> L.Blend Poses 0
  - L.Pose -> F.Source
  - F.Pose -> O.Result
```

### Input dispatch and request state

Create the listed BP_PlayerChar members as writable, category Default, Instance Editable=false, Expose on Spawn=false, nonreplicated.

| Member | Type | Default |
|---|---|---|
| FireMontage | Anim Montage Object Reference | ${MONTAGE_ROOT}/AM_Fire_Rifle_Ironsights |
| ReloadMontage | Anim Montage Object Reference | ${MONTAGE_ROOT}/AM_Reload_Rifle_Ironsights |
| isFiring | Boolean | false |
| isReloading | Boolean | false |
| ActiveFireRequest | BPC_MontageRequest Object Reference | None |
| ActiveReloadRequest | BPC_MontageRequest Object Reference | None |

```yaml
graph: BP_PlayerChar.EventGraph
section: Aim-dependent attack routing
purpose: Switch between melee, reload, and hold-to-fire while leaving fire release global.
nodes:
  L: {type: Branch, existing: true, section: Light attack dodge gate}
  H: {type: Branch, existing: true, section: Heavy attack dodge gate}
  I: {type: EnhancedInputAction IA_HeavyAttack, existing: true}
  A: {type: Get, member: isAiming}
  LB: {type: Branch}
  HB: {type: Branch}
  ML: {type: Call, member: TryMelee, existing: true, inputs: {Heavy: false}}
  MH: {type: Call, member: TryMelee, existing: true, inputs: {Heavy: true}}
  R: {type: Call, member: TryReload}
  F: {type: Call, member: TryFire}
  S: {type: Call, member: StopFire}
exec:
  - L.False -> LB.Execute
  - H.False -> HB.Execute
  - LB.False -> ML.Execute
  - LB.True -> R.Execute
  - HB.False -> MH.Execute
  - HB.True -> F.Execute
  - I.Canceled -> S.Execute
  - I.Completed -> S.Execute
data:
  - A.Is Aiming -> LB.Condition
  - A.Is Aiming -> HB.Condition
notes:
  - "Replace the direct TryMelee edges at [HOOK:LightAttackGate] and [HOOK:HeavyAttackGate]."
  - "[HOOK:HeavyAttackRelease] I.Canceled and I.Completed -> S.Execute."
```

Create the following six BP_PlayerChar custom events. Each referenced request object is per-play and uses the helper's [HOOK:MontageRequest].

| Event | Ordered execution |
|---|---|
| TryReload | If isReloading, return. Validate Mesh, Get Anim Instance and ReloadMontage. Add request on self and bind Terminal → FinishReload(Request). If creation fails, return. Call StopFire to end any held fire. Assign ActiveReloadRequest, set isReloading=true, call Start(Mesh, ReloadMontage, None). |
| TryFire | If isReloading or isFiring, return. Validate Mesh, Get Anim Instance and FireMontage. Add request and bind Terminal → FinishFire(Request). If creation fails, return. Assign ActiveFireRequest, set isFiring=true, call Start(Mesh, FireMontage, None). |
| StopFire | Branch on isFiring. On True clear ActiveFireRequest, set isFiring=false and call Stop Anim Montage(Target=self, Anim Montage=FireMontage) when FireMontage and Mesh Anim Instance are valid. On False exit. Explicit stop targets this montage package. |
| StopReload | Branch on isReloading. On True clear ActiveReloadRequest, set isReloading=false and call Stop Anim Montage(Target=self, Anim Montage=ReloadMontage) when ReloadMontage and Mesh Anim Instance are valid. On False exit. |
| FinishFire(Request) | If Request == ActiveFireRequest, clear ActiveFireRequest and set isFiring=false. Other requests exit. |
| FinishReload(Request) | If Request == ActiveReloadRequest, clear ActiveReloadRequest and set isReloading=false. Other requests exit. |

Create BP_PlayerChar custom event ExitRifle with a Sequence: Then 0 calls StopFire, Then 1 calls StopReload. CORE09 installs this at [HOOK:AimExit]. This shutdown preserves the separate Montage asset parameter on both Stop Anim Montage calls. Leave both state flags false on failed starts and reset them on the helper's completion/interruption callbacks.

Compile and save the skeleton, both AnimSequences, both Montages, AnimBP and BP_PlayerChar.

## VERIFY
- Read both additive settings/base bindings and the fire self-loop and reload one-shot section links. In PIE aim with left trigger. Start held Heavy and verify at least two fire cycles while locomotion moves the legs. Release and confirm limited-blend stop and isFiring=false.
- While firing press Light. Confirm the fire request clears and reload plays once. During reload block aimed Heavy and additional aimed Light. On completion clear isReloading and accept a new action.
- Test full-body dodge and both melee montages after upper-body installation. FullBody remains the last evaluated slot. Force interruption of each rifle montage and confirm only the current request may clear its flag.
