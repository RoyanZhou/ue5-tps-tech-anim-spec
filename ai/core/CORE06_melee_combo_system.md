# UE5-SPEC/1.0 | CORE06 Melee combo system

## META
- Profile: PROFILE_DEFAULT. Sources: Ep07 combo, Ep08 root motion and Ep14 attack admission and interruptions.

## REQUIRES
- CORE01 mesh/skeleton. CORE02 IA_LightAttack and IA_HeavyAttack. CORE05 FullBody, montage request component and isDodging.

## PROVIDES
- Five retargeted attack clips, two montages, ANS_ComboWindow, ResetDefaultCombo, TryMelee and input/prop hooks.

## ASSETS_USED
- core.template.quinn_mesh, core.template.quinn_skeleton, core.bp.player_character, core.bp.montage_request, core.anim.player_abp, core.input.light_attack, core.input.heavy_attack
- core.source.countess_pack, core.source.countess_mesh, core.source.countess_primary_a, core.source.countess_primary_b, core.source.countess_rmb, core.source.countess_q, core.source.countess_e
- core.anim.primary_a, core.anim.primary_b, core.anim.ability_rmb, core.anim.ability_q, core.anim.ability_e, core.montage.light, core.montage.heavy, core.notify.combo_window

## SPEC

### Retarget and assemble montages

Add Epic Games Paragon: Countess via Fab. Select the five AnimSequences by leaf under `/Game/ParagonCountess/Characters/Heroes/Countess/Animations`. Use Retarget Animations, source skeletal mesh SM_Countess from the pack (verify the source sequences' preview mesh), target ${SKEL_MESH}, Auto Generate Retargeter=true and Retarget Asset=None. Export to ${ANIM_ROOT}/Countess. Use Source Path=false, empty prefix/suffix/search/replace, Overwrite Existing Files=false, Include Referenced Assets=true, Retain Additive Flags=true. Verify all five target ${SKELETON}. Set No additive on all five. Set Enable Root Motion=true on Ability_Q and Ability_E, Root Motion Root Lock=Ref Pose, Force Root Lock=false and Use Normalized Root Motion Scale=true. Preserve pose-only light playback with Enable Root Motion=false on Primary_Attack_A_Normal, Primary_Attack_B_Normal and Ability_RMB.

Create `${MONTAGE_ROOT}/AM_Primary_Attack_A_Normal` and `${MONTAGE_ROOT}/AM_Secondary_Attack_A`. Use one DefaultGroup.FullBody track and ${SKELETON}. Set Rate Scale=1, Loop=false, Blend Mode In/Out=Standard, Blend In/Out=0.25 s Linear (UE 5.6 new montage defaults), Blend Profiles and Custom Curves=None, Blend Out Trigger Time=-1, Enable Auto Blend Out=true, Sync Group=None. Every segment uses AnimStartTime=0, AnimEndTime=GetPlayLength(sequence), PlayRate=1, LoopCount=1. Segment EndPos is segment StartPos plus its play length. Define one section per row at the exact segment StartPos. Use Clear in Montage Sections to set each NextSection=None. Name the initial section per table.

| Montage | Section | Sequence in ${ANIM_ROOT}/Countess | Segment StartPos / Section StartTime | Reference frames at 30 fps |
|---|---|---|---|---|
| AM_Primary_Attack_A_Normal | light_1 | Primary_Attack_A_Normal | 0 | 0–27 |
| AM_Primary_Attack_A_Normal | light_2 | Primary_Attack_B_Normal | len(Primary_Attack_A_Normal) | 27–54 |
| AM_Primary_Attack_A_Normal | light_3 | Ability_RMB | len(Primary_Attack_A_Normal)+len(Primary_Attack_B_Normal) | 54–94 |
| AM_Secondary_Attack_A | heavy_1 | Ability_Q | 0 | 0–29 |
| AM_Secondary_Attack_A | heavy_2 | Ability_E | len(Ability_Q)=29/30 | 29–64, Ability_E length=35/30 |

### Combo windows

Create `/Game/Workshop/Blueprints/Notifies/ANS_ComboWindow` as AnimNotifyState. Use Should Fire in Editor=false. On each montage create a single notify track named 1 and add only the rows below. Set Link Method=Absolute, Slot=FullBody, Trigger on Dedicated Server=true, Trigger on Follower=false, Notify Filter Type=No Filtering. [ROBUSTNESS_GUARD] Set Montage Tick Type=Branching Point on these three spans. This makes Begin/End synchronous with the owning montage and enables the natural-end test. On 5.6, interrupted montage instances skip further advancement notifies. The termination End carries Notify State Reached End=false.

Times are deterministic authoring targets measured to approximately one frame from Ep07. Authored float values from the course packages are unavailable. Interpret the time columns as montage-relative seconds. L and H are the two light/heavy montage references declared above, by full canonical package.

| Section | StartTime | EndTime | Duration | Light Attack Montage | Light Attack Section | Heavy Attack Montage | Heavy Attack Section |
|---|---:|---:|---:|---|---|---|---|
| light_1 | 0.22 | 0.59 | 0.37 | L | light_2 | H | heavy_2 |
| light_2 | 1.06 | 1.41 | 0.35 | L | light_3 | None | None |
| heavy_1 | 0.20 | 0.60 | 0.40 | L | light_1 | H | heavy_2 |

The light_2 heavy payload uses the inferred inherited defaults. Keep light_3 and heavy_2 free of combo notify states. Reject a heavy follow-up during light_2 without consuming its light follow-up.

### Variables and notify overrides

BP_PlayerChar members are category Default, Instance Editable=false, Expose on Spawn=false, Blueprint writable and nonreplicated. ANS_ComboWindow members are category Default, Instance Editable=true, Expose on Spawn=true, Blueprint writable. Mount payloads are explicit per notify instance and profile.

| Owner | Member | Type | Default |
|---|---|---|---|
| BP_PlayerChar | combo_window_open | Boolean | true |
| BP_PlayerChar | light_attack_montage | Anim Montage Object Reference | L |
| BP_PlayerChar | light_attack_section | Name | light_1 |
| BP_PlayerChar | heavy_attack_montage | Anim Montage Object Reference | H |
| BP_PlayerChar | heavy_attack_section | Name | heavy_1 |
| BP_PlayerChar | default_light_attack_montage | Anim Montage Object Reference | L |
| BP_PlayerChar | default_light_attack_section | Name | light_1 |
| BP_PlayerChar | default_heavy_attack_montage | Anim Montage Object Reference | H |
| BP_PlayerChar | default_heavy_attack_section | Name | heavy_1 |
| BP_PlayerChar | ActiveMeleeRequest | BPC_MontageRequest Object Reference | None |
| ANS_ComboWindow | Light Attack Montage | Anim Montage Object Reference | L |
| ANS_ComboWindow | Light Attack Section | Name | light_1 |
| ANS_ComboWindow | Heavy Attack Montage | Anim Montage Object Reference | None |
| ANS_ComboWindow | Heavy Attack Section | Name | None |

Create pure BP_PlayerChar function IsMeleeNotifyOwner(Mesh Comp: SkeletalMeshComponent, Animation: AnimSequenceBase) → Boolean. Return false if Mesh Comp differs from Mesh or ActiveMeleeRequest is invalid. Otherwise return ActiveMeleeRequest.MontageToPlay == Animation. Use the active request plus synchronous notify delivery for the same-package replacement case. Never store playback state on the shared AnimNotifyState object.

Author the const Blueprint override Received_NotifyBegin (Received Notify Begin in UI). From Mesh Comp get Owner, Cast To BP_PlayerChar, and evaluate IsMeleeNotifyOwner using Mesh Comp and Animation. Return false on cast/ownership failure. On success use the cast output as the Target for the following setters. Read the four values from the notify instance in this order, then return true:
1. light_attack_montage = Light Attack Montage
2. light_attack_section = Light Attack Section
3. heavy_attack_montage = Heavy Attack Montage
4. heavy_attack_section = Heavy Attack Section
5. combo_window_open = true

Author Received_NotifyEnd (Received Notify End in UI). Cast and perform the same ownership check. Evaluate Notify State Reached End on the override's Event Reference. Call ResetDefaultCombo on the cast character only on successful ownership and natural End, then return true. Other exits return false. [ROBUSTNESS_GUARD] Interruption relies on request cleanup instead of the old window's End.

```yaml
graph: BP_PlayerChar.EventGraph
section: ResetDefaultCombo
purpose: Restore both starter pairs and rearm combo input.
nodes:
  E: {type: Custom Event, name: ResetDefaultCombo, replication: Not Replicated}
  LM: {type: Get, member: default_light_attack_montage}
  LS: {type: Get, member: default_light_attack_section}
  HM: {type: Get, member: default_heavy_attack_montage}
  HS: {type: Get, member: default_heavy_attack_section}
  A: {type: SET, member: light_attack_montage}
  B: {type: SET, member: light_attack_section}
  C: {type: SET, member: heavy_attack_montage}
  D: {type: SET, member: heavy_attack_section}
  W: {type: SET, member: combo_window_open, inputs: {Combo Window Open: true}}
exec:
  - E.Then -> A.Execute
  - A.Then -> B.Execute
  - B.Then -> C.Execute
  - C.Then -> D.Execute
  - D.Then -> W.Execute
data:
  - LM.Default Light Attack Montage -> A.Light Attack Montage
  - LS.Default Light Attack Section -> B.Light Attack Section
  - HM.Default Heavy Attack Montage -> C.Heavy Attack Montage
  - HS.Default Heavy Attack Section -> D.Heavy Attack Section
```

### Attack entry points and playback

```yaml
graph: BP_PlayerChar.EventGraph
section: Light and heavy attack input
purpose: Route both Started actions through the dodge gate and the selected combo pair.
nodes:
  L: {type: EnhancedInputAction IA_LightAttack}
  H: {type: EnhancedInputAction IA_HeavyAttack}
  HC: {type: Call, member: DispatchHeavyAttack}
  HE: {type: Custom Event, name: DispatchHeavyAttack}
  D: {type: Get, member: isDodging}
  LG: {type: Branch}
  HG: {type: Branch}
  TL: {type: Call, member: TryMelee, inputs: {Heavy: false}}
  TH: {type: Call, member: TryMelee, inputs: {Heavy: true}}
exec:
  - L.Started -> LG.Execute
  - H.Started -> HC.Execute
  - HE.Then -> HG.Execute
  - LG.False -> TL.Execute
  - HG.False -> TH.Execute
data:
  - D.Is Dodging -> LG.Condition
  - D.Is Dodging -> HG.Condition
notes:
  - "[HOOK:LightAttackGate] LG.False -> TL.Execute"
  - "[HOOK:HeavyAttackGate] H.Started -> HC.Execute and HG.False -> TH.Execute"
```

Author TryMelee(Heavy: Boolean) as a BP_PlayerChar custom event with this chain:
1. Branch on combo_window_open. On False return. Select the light or heavy montage and section by the Heavy input. Capture the selected values for this play before anything can replace the active montage.
2. Validate Mesh, its Anim Instance, selected montage and section. Recognize only L with light_1/2/3 and H with heavy_1/2. Resolve the actual section names against the saved montage in the editor before PIE. On invalid selection return with no changes to props or combo values.
3. Call an impure CreateMeleeRequest function. Return PreviousRequest from the current ActiveMeleeRequest and NewRequest from Add Component by Class as in CORE05. Use these output pins as captured values. Bind NewRequest.Terminal to FinishMelee(Request). If creation fails, leave the existing request and state intact.
4. Set combo_window_open=false. Set ActiveMeleeRequest=NewRequest before invoking Start, so any predecessor callback fails the identity check. Run [HOOK:MeleeStart]. Call Start with Mesh, selected montage and section. After Start returns, if ActiveMeleeRequest is None and PreviousRequest is valid, read PreviousRequest.MontageToPlay. If the current AnimInstance reports that montage is still playing, call Stop Anim Montage for that asset. This cleans up a predecessor still playing after a failed replacement.
5. FinishMelee(Request) is a bound custom event on the character. If Request differs from ActiveMeleeRequest, return. Clear ActiveMeleeRequest, run [HOOK:MeleeEnd], then call ResetDefaultCombo. Completion, interruption and immediate play failure converge on this event.
6. Compile/save both montages, source retargets, notify and BP_PlayerChar. The two montages reference ANS_ComboWindow and that class's default light reference points to L. Create package shells first, compile the notify class before adding notify instances, then assign class defaults and save both sides.

## VERIFY
- In PIE check L→L→L produces light_1, light_2, light_3. Check H→H produces heavy_1, heavy_2. Check light_1→heavy_2 and heavy_1→light_1. Perform follow-ups inside their authored windows. Check release and expiry, default starter recovery, and rejection of heavy inside light_2 without consuming the valid light_3 route.
- Interrupt an open combo window by replacing L with L in a different section. The old notify end and request callback must preserve the new request. Interrupt with dodge and confirm defaults restored. Confirm Ability_Q and Ability_E displace the capsule.
