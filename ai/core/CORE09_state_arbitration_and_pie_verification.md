# UE5-SPEC/1.0 | CORE09 State arbitration and PIE verification

## META
- Profile: PROFILE_DEFAULT. Sources: Ep14 final wiring, Ep12–14 Stage 1 integration adjustments.
- Apply the integration edges below once to the prior modules. The matrix gives the complete final input routing and conflict resolution.

## REQUIRES
- CORE02 Jump/Sprint/Aim inputs and base events. CORE04 Timeline. CORE05 dodge and request playback. CORE06 attack dispatch and combo state. CORE07 rifle routes and ExitRifle. CORE08 props.

## PROVIDES
- Final play admission, input release, shared-button dispatch and state/visibility cleanup. End-to-end verification plan.

## ASSETS_USED
- core.template.level, core.template.game_mode, core.template.quinn_mesh, core.template.quinn_skeleton, core.bp.player_controller, core.bp.player_character, core.bp.montage_request
- core.input.player_context, core.input.move, core.input.look, core.input.jump, core.input.sprint, core.input.aim, core.input.dodge, core.input.light_attack, core.input.heavy_attack
- core.anim.player_abp, core.anim.locomotion_blend, core.anim.aim_offset, core.notify.root_rotation, core.notify.combo_window
- core.montage.roll, core.montage.light, core.montage.heavy, core.montage.fire, core.montage.reload, core.weapon.ak74, core.weapon.sword, core.weapon.knife

## SPEC

### Final EventGraph patches

[COURSE_LITERAL] Wire [HOOK:JumpGate] as shown. [ROBUSTNESS_GUARD] Wire [HOOK:AimGate] as shown. Keep existing move, look, jump release, sprint release and Timeline Play from Start routes.

```yaml
graph: BP_PlayerChar.EventGraph
section: Jump and aim lockout
purpose: Reject jump and aim admission while dodging.
nodes:
  J: {type: EnhancedInputAction IA_Jump, existing: true}
  JC: {type: Jump, existing: true, inputs: {Target: self}}
  A: {type: Branch, existing: true, section: Aim sprint admission}
  AC: {type: Call, member: EnterAim, existing: true}
  D: {type: Get, member: isDodging}
  JD: {type: Branch}
  AD: {type: Branch}
exec:
  - J.Started -> JD.Execute
  - JD.False -> JC.Execute
  - A.False -> AD.Execute
  - AD.False -> AC.Execute
data:
  - D.Is Dodging -> JD.Condition
  - D.Is Dodging -> AD.Condition
notes:
  - "Remove the original direct Jump Started and aim-sprint False edges. True remains open on both new branches."
```

[ROBUSTNESS_GUARD] Install ExitRifle at [HOOK:AimExit]. UE Sequence outputs execute synchronously in numbered order. The same ExitAim call is reached from Aim Canceled/Completed, Sprint Started, and a valid Dodge Started after claiming the dodge lock.

```yaml
graph: BP_PlayerChar.EventGraph
section: Aim exit integration
purpose: Stop alignment and terminate active rifle playback before completing aim exit.
nodes:
  R: {type: SET, existing: true, section: ExitAim, member: bOrientRotationToMovement, inputs: {Orient Rotation To Movement: true}}
  S: {type: Sequence}
  T: {type: Timeline, name: Timeline, existing: true}
  X: {type: Call, member: ExitRifle}
exec:
  - R.Then -> S.Execute
  - S.Then 0 -> T.Stop
  - S.Then 1 -> X.Execute
data: []
notes:
  - "Replace the direct R.Then -> T.Stop edge. ExitAim has already set isAiming=false."
```

[ROBUSTNESS_GUARD] RightMouseButton starts IA_Aim and IA_HeavyAttack in the same context. Preserve both mappings. Defer Heavy Started dispatch by one timer turn so its aim test runs after input callbacks. Apply [HOOK:HeavyAttackGate] at the dispatch call only. Keep one IA_HeavyAttack event and one DispatchHeavyAttack event. Use the existing EventGraph action pins plus the following custom events and member.

| Member | Owner / properties | Default |
|---|---|---|
| HeavyDispatchTimer | BP_PlayerChar, Timer Handle, category Default, writable, nonreplicated, Instance Editable=false, Expose on Spawn=false | Invalid |

1. Replace IA_HeavyAttack.Started → DispatchHeavyAttack with QueueHeavyAttack. In QueueHeavyAttack call Clear and Invalidate Timer by Handle on HeavyDispatchTimer. Call Set Timer for Next Tick by Event with Event bound to RunQueuedHeavyAttack. Store its Return Value in HeavyDispatchTimer.
2. RunQueuedHeavyAttack is a zero-input Custom Event. On callback clear and invalidate HeavyDispatchTimer, then call DispatchHeavyAttack. This event rechecks isDodging and isAiming, and TryFire rechecks isReloading/isFiring. A shared mouse press that admits aim dispatches Fire. A press rejected by sprint can still dispatch non-aimed Heavy. A dodge rejects both until a new Started input arrives.
3. At [HOOK:HeavyAttackRelease], route both IA_HeavyAttack.Canceled and Completed into one ReleaseHeavyAttack Custom Event. Clear and invalidate HeavyDispatchTimer, then call StopFire. No dodge, aim or reload check on this route.

### Final state conflict matrix

Defaults: isAiming=false, isSprinting=false, isDodging=false, isFiring=false, isReloading=false, combo_window_open=true. Rows list mutations in execution order. Untouched flags retain their current value. Accepted full-body and rifle plays use Should Stop All Montages=true. Matching callback identity governs ownership cleanup.

| Input or lifecycle | [COURSE_LITERAL] retained route | [ROBUSTNESS_GUARD] integrated result |
|---|---|---|
| Move/Look Triggered | Drive camera-relative movement and view every input tick | Dodge root motion controls travel while active. Use movement input for steering during its first ten frames. |
| Sprint Started | MaxWalkSpeed=800, isSprinting=true, travel orientation=true, isAiming=false | Shared ExitAim stops Timeline, clears any fire or reload and targets their montages for stop. A running melee or roll owns its own lifetime. |
| Sprint Canceled/Completed | MaxWalkSpeed=600, isSprinting=false. Preserve current aim orientation policy. | Held aim requires another Started after sprint. |
| Aim Started | Reject if isSprinting. Otherwise set isAiming=true, Orient Rotation To Movement=false, play Timeline from start. | Also reject if isDodging. Aim admission can happen during a non-dodge melee. The rifle input can subsequently preempt it via montage playback. |
| Aim Canceled/Completed | Clear isAiming and restore Orient Rotation To Movement=true. | Stop Timeline immediately. StopFire and StopReload clear their flags and active references before targeting their montages. |
| Jump Started / release | Reject Started while isDodging. Call Stop Jumping for Canceled and Completed regardless. | Permit Jump during other modes subject to native Character jump rules. |
| Dodge Started | Reject while isDodging. Exit aim, restore movement-facing orientation, play forward full-body roll once. | Validate and claim ActiveDodgeRequest and set isDodging before calling ExitAim and playback. Aim exit clears rifle states, and starting the roll interrupts any melee. |
| Dodge release / terminal | Release leaves roll running. On Completed clears dodge. | Interruption and failed start also clear the active dodge lock and restore root-motion rotation false. |
| Light Started while dodging | Reject. | Visibility and combo data stay owned by current request. |
| Light Started while aiming | Reject while isReloading. Otherwise play one reload. | Check resources first, then stop fire if present, claim reload, and set isReloading before start. Repeated Light during reload has no effect. |
| Heavy Started while dodging | Reject via dodge gate. | Timer dispatch rechecks the gate when it executes. |
| Heavy Started while aiming | Start fire and loop Default while held. | Reject while isReloading or isFiring. Validate, claim fire and set isFiring before starting. |
| Either attack Started with aim false and dodge false | Consult combo_window_open and the selected pair. On admitted play close window and play explicit section. | Validate before any visibility/state mutation. Claim successor request before calling Start. Show both blades and hide rifle for admitted melee. Keep both props and selected pair unchanged on rejected presses. |
| Heavy Canceled/Completed | If isFiring, Stop Anim Montage for FireMontage. | Cancel any dispatch timer and clear the fire reference and Boolean on release before stop. Release works after aim exit and dodge. |
| Fire / Reload terminal | Course clears isReloading on completed reload. Fire's captured terminal and stop tails are unwired. | Matching request's completion, interruption or failed play clears its flag and reference. Old callbacks leave a successor untouched. |
| Open/expire combo window | Begin publishes all four fields and sets combo_window_open=true. End calls ResetDefaultCombo. | Only natural active window End resets starter pairs. On interruption matching playback callback owns cleanup. Superseded playback cannot reopen or reset the successor. |
| Melee completed/interrupted | On Completed restores the rifle and resets the combo. | Matching terminal (completed, interrupted, failed) hides blades, shows rifle and resets combo once. During melee replacement, the newer request owns all state. |

Use clean tabs for saved Blueprint readback. Compile BPC_MontageRequest and both notify classes, compile and save ${ABP_ASSET} and BP_PlayerChar, then save all modified animations, skeletons, input assets, GameMode and Lvl_ThirdPerson. Check that each route can start with default flags after a new PIE spawn.

## VERIFY

### PIE setup and evidence

- Run Lvl_ThirdPerson as one local player with PROFILE_DEFAULT and the nine core modules. Verify the output log for compiler and Blueprint runtime errors. In the Blueprint debugger select the possessed BP_PlayerChar and its AnimInstance. Monitor six flags, request references, speed, Direction, Aim Pitch/Yaw, movement rotation policy, current montage/section and component visibility. Use capsule world transform and movement velocity to measure displacement.
- A = automation-capable. Use Enhanced Input Local Player Subsystem Inject Input for Action with typed values (Vector2D or Boolean), empty trigger/modifier arrays and zero/false on release. For repeatable windows, sample montage position before injecting the next press. Use editor/PIE bridge readbacks or a disposable automation harness. Also test real bindings since action injection bypasses IMC key mappings.
- M = run in focused PIE or preview via keyboard/mouse and connected gamepad. Record observed values or screenshots locally in the execution report. For each row record pass/fail, profile, device, engine version, observed section/flags and relevant timing. Restart PIE between independent rows that require a fresh spawn.

| ID | Driver | Perform | Expected check |
|---|---|---|---|
| V01 | A+M | Launch Lvl_ThirdPerson, idle. Inspect IMC, possession and refs. | BP_PlayerController possesses BP_PlayerChar, IMC_Player priority=0, 19 bindings, Quinn skeleton and AnimBP loaded. All states and props start at listed defaults. |
| V02 | A+M | Orbit 90°, press W/A/S/D individually and diagonally. Move both sticks and mouse. Test stick radius below and above 0.2. | Move axes relative to control yaw. Mouse pitch modifier applies; gamepad look has only radial dead zone. Movement faces travel outside aim. |
| V03 | A+M | Start sprint while moving and release; repeat via gamepad. Try aim during sprint. Start sprint during already active aim. | Speed caps 800/600. Aim fails during sprint. Sprint expires aim, preserves travel-facing rotation during and after sprint. Fresh aim press resumes. |
| V04 | A+M | Jump from ground with Space and face-bottom. Release in air. Check animation transitions. | Jump Start, Jump Loop, Jump End, grounded. Timed rules use seconds <=0.2 on the start and end clips. Stop Jumping executes on release. |
| V05 | A+M | Start aim with camera behind pawn. Apply pitch/yaw and circle, then exit within 0.5 s. | 0.1 s pose transition each direction, Timeline of length 0.5 s, aim rotation follows control yaw during Timeline, AO samples and lateral/rear strafe have correct signs. Explicit exit stops Timeline. |
| V06 | A+M | Dodge from idle and during a direction reversal. Press dodge, jump, aim, light and heavy within the roll. Release any held jump. | One forward roll, same capsule location after return to locomotion as at roll end, root rotation true during first ten frames and false afterward, other start actions rejected, jump release honored. |
| V07 | A | Force-stop the roll before frame 10 with Stop Anim Montage for the roll. Repeat with a failed play in a disposable validation variant. | isDodging and rotation flag clear, request released, subsequent valid dodge works. |
| V08 | A+M | Combo light to light to light and heavy to heavy within the windows. Repeat both crossover pairs. | Correct sections and root motion on heavy. Old callbacks preserve successor, weapons stay in melee mode throughout. Recovery returns to starter pairs. |
| V09 | A+M | Let windows expire. Press Heavy inside light_2, then Light within the same window. Try presses before first window opens and on final no-window sections. | Invalid branch leaves visibility and available choice untouched. Light continues to light_3. After natural window expiry use starter rather than follow-up. |
| V10 | A+M | In melee, interrupt once via dodge, once via firing, and once via reload. Trigger same-montage replacement inside a window. | New owner wins. Rifle visible with fire/reload/roll, blades visible with melee replacement. End restores and rearms combo on both normal and interrupted terminal. |
| V11 | A+M | Independently aim via left gamepad trigger. Hold Heavy more than twice the fire length while moving. Release via Completed and use a Canceled-path trigger injection where supported. | Fire loops Default → Default. Legs continue locomotion, depth-2 branch controls upper body, release stops only FireMontage and clears isFiring. |
| V12 | M | Press and release right mouse from neutral. Repeat while sprinting and while in a roll. | Shared press dispatches after aim. Fire in admitted aim, heavy melee eligible during sprint without aim, both blocked while rolling. No fire survives release or an already canceled dispatch. |
| V13 | A+M | During fire press aimed Light. Inside reload repeatedly press Light and Heavy. Let it finish, reload again and dodge during reload. | First reload interrupts fire, no concurrent shots or repeated reload instances, completion and dodge both release isReloading. Subsequent aim/reload works. |
| V14 | A+M | Exit aim through release, sprint and dodge during fire and reload (six permutations). Release Heavy later. Rapidly re-enter aim and start another valid rifle action. | Both flags and Timeline clear. Stale callbacks leave a newer request intact. Late release only stops an active FireMontage. |
| V15 | M | Inspect all three grips from two angles in rifle idle and melee. Watch props as a denied combo input, natural end and interruption occur. | Correct hands and sockets, no interference with capsule/camera, expected rifle/blade visibility. Record verified Quinn transform fit or adjustment for the installed prop pivots. |
| V16 | A+M | Reopen editor assets after save and start PIE a second time. Drive all base inputs once after prior interrupted actions. | No errors, unresolved references or duplicate event nodes. Root mode, bone filter, section links and notify payloads persist. Each core route runs with default profile alone. |
