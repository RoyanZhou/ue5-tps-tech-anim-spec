# UE5-SPEC/1.0 | CORE05 Root-motion dodge

## META
- Profile: PROFILE_DEFAULT. Sources: Ep06 roll, Ep14 dodge and steering notify.

## REQUIRES
- CORE01 Character Movement and skeleton, CORE02 IA_Dodge and ExitAim, CORE04 AimCache.

## PROVIDES
- DefaultGroup.FullBody, FullBody slot, A_Roll_IdleFwd, AM_Roll_IdleFwd, ANS_DisableRootRotation, isDodging lock and BPC_MontageRequest.

## ASSETS_USED
- core.template.quinn_mesh, core.template.quinn_skeleton, core.source.roll_pack, core.source.roll_mesh, core.source.roll_skeleton, core.source.roll_original
- core.anim.roll, core.montage.roll, core.notify.root_rotation, core.bp.montage_request, core.anim.player_abp, core.bp.player_character, core.input.dodge

## SPEC

### Sequence and montage

- Add VanillaLoop Free Sample Animation Set via Fab. Select `/Game/FreeSampleAnimationSet/Animations/DashDodgeRollSet/Mannequin/RootMotion/Roll/A_Roll_IdleFwd`. Use Retarget Animations with source `/Game/FreeSampleAnimationSet/Demo/Mannequins/Meshes/SKM_Manny_Simple` and target ${SKEL_MESH}. Set Auto Generate Retargeter=true, Retarget Asset=None. Export only A_Roll_IdleFwd directly to ${ANIM_ROOT}. Use Source Path=false, prefix/suffix/search/replace empty, Overwrite Existing Files=false, Include Referenced Assets=true and Retain Additive Flags=true.
- Set `${ANIM_ROOT}/A_Roll_IdleFwd` to No additive, Enable Root Motion=true, Root Motion Root Lock=Ref Pose, Force Root Lock=false, Use Normalized Root Motion Scale=true and Rate Scale=1. Verify forward translation on the animated root over 1.0 s at 30 fps.
- In ${SKELETON} Anim Slot Manager, add FullBody under DefaultGroup. Save skeleton. Create `${MONTAGE_ROOT}/AM_Roll_IdleFwd` from the sequence, assign a single DefaultGroup.FullBody track.

```yaml
asset: "${MONTAGE_ROOT}/AM_Roll_IdleFwd"
skeleton: "${SKELETON}"
slot: DefaultGroup.FullBody
segments: [{AnimSequence: "${ANIM_ROOT}/A_Roll_IdleFwd", StartPos: 0.0, EndPos: 1.0, AnimStartTime: 0.0, AnimEndTime: 1.0, PlayRate: 1.0, LoopCount: 1}]
sections: [{Name: Default, StartTime: 0.0, NextSection: None}]
settings: {Rate Scale: 1.0, Loop: false, Sync Group: None, Sync Slot Index: 0, Blend Mode In: Standard, Blend Mode Out: Standard, Blend In: {Time: 0.25, Option: Linear}, Blend Out: {Time: 0.25, Option: Linear}, Blend Profile In: None, Blend Profile Out: None, Blend Out Trigger Time: -1.0, Enable Auto Blend Out: true}
notify_states:
  - Class: /Game/Workshop/Blueprints/Notifies/ANS_DisableRootRotation.ANS_DisableRootRotation_C
    Track: "1"
    StartFrame: 0
    EndFrame: 10
    FrameRate: 30
    StartTime: 0.0
    EndTime: 0.3333333333
    Duration: 0.3333333333
    Properties: {Trigger on Dedicated Server: true, Trigger on Follower: false, Notify Filter Type: No Filtering, Slot: FullBody, Link Method: Absolute, Montage Tick Type: Branching Point}
```

### Steering notify state

Create `/Game/Workshop/Blueprints/Notifies/ANS_DisableRootRotation` as AnimNotifyState. Set Should Fire in Editor=false for safe preview. Use the two override graphs. Bind the typed Character Movement Component output by selecting the class first. On an invalid movement component, return false. In the running player mesh Begin enables the flag and natural End disables it. [ROBUSTNESS_GUARD] Use Branching Point and require Notify State Reached End before the End setter. An interrupted older roll delegates cleanup to FinishDodge instead of changing rotation during a successor. Author the state span by frame.

```yaml
graph: ANS_DisableRootRotation.Received Notify Begin
purpose: Allow movement-directed rotation during roll frames 0 through 10.
nodes:
  E: {type: Received Notify Begin, outputs: [Mesh Comp, Animation, Total Duration, Event Reference]}
  O: {type: Get Owner}
  C: {type: Get Component by Class, inputs: {Component Class: Character Movement Component}}
  V: {type: Is Valid, variant: exec}
  W: {type: SET, member: bAllowPhysicsRotationDuringAnimRootMotion, inputs: {Allow Physics Rotation During Anim Root Motion: true}}
  Y: {type: Return Node, inputs: {Return Value: true}}
  N: {type: Return Node, inputs: {Return Value: false}}
exec:
  - E.Then -> V.Execute
  - V.Is Valid -> W.Execute
  - V.Is Not Valid -> N.Execute
  - W.Then -> Y.Execute
data:
  - E.Mesh Comp -> O.Target
  - O.Return Value -> C.Target
  - C.Return Value -> V.Input Object
  - C.Return Value -> W.Target
```

```yaml
graph: ANS_DisableRootRotation.Received Notify End
purpose: Restore the movement rotation setting at the natural state end.
nodes:
  E: {type: Received Notify End, outputs: [Mesh Comp, Animation, Event Reference]}
  R: {type: Notify State Reached End}
  G: {type: Branch}
  O: {type: Get Owner}
  C: {type: Get Component by Class, inputs: {Component Class: Character Movement Component}}
  V: {type: Is Valid, variant: exec}
  W: {type: SET, member: bAllowPhysicsRotationDuringAnimRootMotion, inputs: {Allow Physics Rotation During Anim Root Motion: false}}
  Y: {type: Return Node, inputs: {Return Value: true}}
  N: {type: Return Node, inputs: {Return Value: false}}
exec:
  - E.Then -> G.Execute
  - G.False -> N.Execute
  - G.True -> V.Execute
  - V.Is Valid -> W.Execute
  - V.Is Not Valid -> N.Execute
  - W.Then -> Y.Execute
data:
  - E.Event Reference -> R.Event Reference
  - R.Return Value -> G.Condition
  - E.Mesh Comp -> O.Target
  - O.Return Value -> C.Target
  - C.Return Value -> V.Input Object
  - C.Return Value -> W.Target
```

### Full-body slot

Set ${ABP_ASSET} Class Defaults > Root Motion > Root Motion Mode=Root Motion from Montages Only. Replace [HOOK:AfterAimBlend] with:

```yaml
graph: ${ABP_ASSET}.AnimGraph
section: FullBody
purpose: Evaluate a root-motion-enabled FullBody montage after the aim cache.
nodes:
  A: {type: "Use cached pose 'AimCache'", existing: true}
  F: {type: "Slot 'FullBody'", class: AnimGraphNode_Slot, settings: {Slot Name: DefaultGroup.FullBody, Always Update Source Pose: false}}
  O: {type: Output Pose, existing: true}
exec: []
data:
  - A.Pose -> F.Source
  - F.Pose -> O.Result
notes:
  - "[HOOK:UpperBodyMontages] A.Pose -> F.Source"
  - "[HOOK:PostFullBodySlot] F.Pose -> O.Result"
```

### Request-scoped playback [ROBUSTNESS_GUARD]

[HOOK:MontageRequest] Create `/Game/Workshop/Blueprints/BPC_MontageRequest` as a Blueprint Actor Component. Set Start with Tick Enabled=false, Component Replicates=false. Use a fresh component per play call. Owner creates it with Add Component by Class on self (Manual Attachment=false, Deferred Finish=false), binds Terminal, stores the returned component in the route's active request variable, and calls Start in the same execution chain. If the Return Value pin is typed ActorComponent, cast it to BPC_MontageRequest before binding. Use the typed Add BPC Montage Request node when offered. Each actor-side bound custom event receives Request and uses object equality against the corresponding active request variable before cleanup. The component is owned by BP_PlayerChar until terminal or actor destruction.

| Component member | Type/default |
|---|---|
| Terminal | Event Dispatcher with Request: BPC_MontageRequest Object Reference |
| MeshToPlay | SkeletalMeshComponent Object Reference / None |
| MontageToPlay | Anim Montage Object Reference / None |
| SectionToPlay | Name / None |
| bFinished | Boolean / false |

Author Start as an EventGraph custom event with Mesh Input (SkeletalMeshComponent), Montage Input (AnimMontage), Section Input (Name). Set the three members in that order before executing the node. Add the pure function IsRequestPlaying returning Boolean. Use this ordered implementation:
1. Read MeshToPlay. Return false if invalid. Get Anim Instance from it. Return false if invalid.
2. Evaluate Montage Is Playing on that instance for MontageToPlay. Return false if false. If SectionToPlay is None, return true. Otherwise return Montage Get Current Section == SectionToPlay. This test runs immediately after start.

```yaml
graph: BPC_MontageRequest.EventGraph
section: Playback and terminal dispatch
purpose: Play one montage and report completion, interruption or immediate failure once.
nodes:
  A: {type: SET, member: SectionToPlay, existing: true, section: Start}
  M: {type: Get, member: MeshToPlay}
  R: {type: Get, member: MontageToPlay}
  S: {type: Get, member: SectionToPlay}
  P: {type: Play Montage, class: PlayMontageCallbackProxy, inputs: {Play Rate: 1.0, Starting Position: 0.0, Should Stop All Montages: true}}
  V: {type: IsRequestPlaying, pure: true}
  G: {type: Branch}
  FC: {type: Call, member: FinishRequest}
  F: {type: Custom Event, name: FinishRequest}
  Q: {type: Get, member: bFinished}
  U: {type: Branch}
  K: {type: SET, member: bFinished, inputs: {Finished: true}}
  D: {type: Call Terminal}
  I: {type: Self, class: BPC_MontageRequest}
  X: {type: Destroy Component, inputs: {Target: self}}
exec:
  - A.Then -> P.Execute
  - P.Then -> G.Execute
  - P.On Completed -> FC.Execute
  - P.On Interrupted -> FC.Execute
  - G.False -> FC.Execute
  - F.Then -> U.Execute
  - U.False -> K.Execute
  - K.Then -> D.Execute
  - D.Then -> X.Execute
data:
  - M.MeshToPlay -> P.In Skeletal Mesh Component
  - R.MontageToPlay -> P.Montage to Play
  - S.SectionToPlay -> P.Starting Section
  - V.Return Value -> G.Condition
  - Q.Finished -> U.Condition
  - I.Self -> D.Request
notes:
  - Resolve member pins by the member name or the editor's friendly-name form.
  - "Then checks immediate play because 5.6 can broadcast failed On Interrupted during proxy construction, before Blueprint delegate binding. On Blend Out and both notify callback pins remain open."
```

### Dodge input and lifecycle

On BP_PlayerChar create `isDodging` (Boolean=false) and `ActiveDodgeRequest` (BPC_MontageRequest Object Reference=None). Use category Default, nonreplicated, Instance Editable=false and Expose on Spawn=false.

```yaml
graph: BP_PlayerChar.EventGraph
section: Dodge input
purpose: Admit the dodge on press only while no roll owns the lock.
nodes:
  I: {type: EnhancedInputAction IA_Dodge}
  A: {type: Get, member: isDodging}
  G: {type: Branch}
  D: {type: Call, member: StartDodge}
exec:
  - I.Started -> G.Execute
  - G.False -> D.Execute
data:
  - A.Is Dodging -> G.Condition
```

Author StartDodge custom event as this ordered chain. Bind FinishDodge(Request) to the created component's Terminal dispatcher before calling Start.
1. Validate Mesh, its Anim Instance and the roll montage reference. On invalid input return with lock clear. Add the request component as specified above and return if creation fails.
2. Set ActiveDodgeRequest to the returned component. Set isDodging=true. Call ExitAim (restores Orient Rotation To Movement=true). Start on Mesh with ${MONTAGE_ROOT}/AM_Roll_IdleFwd and Section Input=None.
3. In FinishDodge, if Request equals ActiveDodgeRequest, clear ActiveDodgeRequest and set isDodging=false. Set Character Movement.Allow Physics Rotation During Anim Root Motion=false as interruption/failure cleanup. A superseded completion has no effect.
4. Leave IA_Dodge Canceled and Completed unwired. Compile/save the notify, skeleton, sequence, montage, component, AnimBP and Character BP.

## VERIFY
- Confirm all FullBody bindings, the 1 s sequence clip and notify frame bounds. In PIE roll with forward input after reversing course. Check capsule displacement and no snapback. Verify the steering flag opens on the first frame and clears at frame 10.
- Press dodge again during playback, then after completion. Verify one play per admitted press. Stop the montage during the notify span and confirm lock and rotation flag clear. Inject a failed request during validation and confirm lock clear.
