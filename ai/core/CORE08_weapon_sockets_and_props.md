# UE5-SPEC/1.0 | CORE08 Weapon sockets and props

## META
- Profile: PROFILE_DEFAULT. Sources: Ep13 props and Ep14 visibility routes.

## REQUIRES
- CORE01 defines BP_PlayerChar.Mesh, ${SKEL_MESH} and ${SKELETON}. CORE06 publishes admitted melee start and active melee terminal hooks.

## PROVIDES
- Three static meshes, four rifle textures, M_AK47, M_BladeFallback, two skeleton sockets, three prop components and SetMeleeProps.

## ASSETS_USED
- core.template.quinn_mesh, core.template.quinn_skeleton, core.bp.player_character
- core.weapon.ak74, core.weapon.sword, core.weapon.knife, core.weapon.rifle_material, core.weapon.blade_fallback
- core.texture.rifle_basecolor, core.texture.rifle_metallic, core.texture.rifle_normal, core.texture.rifle_roughness

## SPEC

### Static mesh and texture imports

Import from the existing course source-art collection. Resolve AK-74.fbx by exact basename. Its course tree location is char/nyra/weapons/AK-74.fbx and its distributed manual copy is weapons/ak47/AK-74.fbx. Use weapons/nyra/nyra_knife.fbx and weapons/nyra/nyra_sword.fbx for the blades. Store the three packages under ${WEAPON_ROOT} as AK-74, nyra_knife and nyra_sword. In the Interchange import use zero translation/rotation, scale one, no pivot baking and the settings below. Explicitly assign materials after importing. Reuse the existing static mesh on repeat import.

```yaml
interchange:
  Force All Mesh as Type: None
  Auto Detect Mesh Type: true
  Import Lods: true
  Bake Meshes: true
  Bake Pivot Meshes: false
  Keep Sections Separate: false
  Vertex Color Import Option: Replace
  Import Sockets: true
  Recompute Normals: true
  Recompute Tangents: true
  Use Mikk TSpace: true
  Compute Weighted Normals: false
  Use High Precision Tangent Basis: false
  Use Full Precision UVs: false
  Use Backwards Compatible F16Trunc UVs: false
  Remove Degenerates: false
  Convert Statics with Morph Targets to Skeletals: false
  Import Static Meshes: true
  Combine Static Meshes: true
  LOD Group: None
  Auto Compute LODScreen Sizes: true
```

Import the four Texture2Ds from weapons/ak47/textures into ${WEAPON_ROOT}/Materials/Textures. Keep UV channel 0 and automatic normal detection. For the three Color samples preserve color-compatible texture formats and sampler types. Verify the normal asset has Normalmap compression and sRGB=false.

| Source basename | Texture2D leaf | Material input | Sampler |
|---|---|---|---|
| AK-74HP_Material.001_BaseColor.1001.png | AK-74HP_Material_001_BaseColor | Base Color | Color |
| AK-74HP_Material.001_Metallic.1001.png | AK-74HP_Material_001_Metallic | Metallic | Color |
| AK-74HP_Material.001_Normal.1001.png | AK-74HP_Material_001_Normal | Normal | Normal |
| AK-74HP_Material.001_Roughness.1001.png | AK-74HP_Material_001_Roughness | Roughness | Color |

### Materials

Create `${WEAPON_ROOT}/Materials/M_AK47` as Surface, Opaque, Default Lit. Bind each Texture Sample.Texture from the table's full destination path. Use unwired UVs with Const Coordinate=0. Keep MipValueMode=None, Sampler Source=From texture asset, Gather Mode=None and Automatic View Mip Bias=true. The captured scalar maps are grayscale. Preserve RGB wiring.

```yaml
graph: M_AK47.Material Graph
purpose: Connect the four rifle textures to the surface.
nodes:
  B: {type: Texture Sample, Texture: AK-74HP_Material_001_BaseColor, Sampler Type: Color, Const Coordinate: 0}
  M: {type: Texture Sample, Texture: AK-74HP_Material_001_Metallic, Sampler Type: Color, Const Coordinate: 0}
  N: {type: Texture Sample, Texture: AK-74HP_Material_001_Normal, Sampler Type: Normal, Const Coordinate: 0}
  R: {type: Texture Sample, Texture: AK-74HP_Material_001_Roughness, Sampler Type: Color, Const Coordinate: 0}
  O: {type: Material Output, name: M_AK47, inputs: {Specular: 0.5, Tangent: [1.0, 0.0, 0.0], Ambient Occlusion: 1.0}}
exec: []
data:
  - B.RGB -> O.Base Color
  - M.RGB -> O.Metallic
  - N.RGB -> O.Normal
  - R.RGB -> O.Roughness
```

For Quinn create `M_BladeFallback` under ${WEAPON_ROOT}/Materials as Surface, Opaque, Default Lit. Connect Constant3Vector (0.18,0.19,0.20) to Base Color, Constant 0.65 to Metallic and Constant 0.5 to Roughness. Keep Specular=0.5. Assign Element 0 (AK74) of AK-74 to M_AK47. Assign Element 0 (mat_body) of both blades to ${BLADE_MATERIAL}. The Nyra profile binds MI_NyraBody supplied by its adapter. Save all materials and meshes.

### Skeleton sockets and component transforms

At ${SKELETON}, select ${SKEL_MESH} as preview mesh. In Skeleton Tree, add the following skeleton sockets. Both use Relative Location=(0,0,0), Relative Rotation=(0,0,0), Relative Scale=(1,1,1), Force Always Animated=true.

| Socket | Parent bone |
|---|---|
| L_hand_socket | ${BONE_WEAPON_L} |
| R_hand_socket | ${BONE_WEAPON_R} |

On BP_PlayerChar add each named StaticMeshComponent directly to Mesh (CharacterMesh0). Set the Parent Socket, set the Static Mesh to `${WEAPON_ROOT}/<component leaf>`, Mobility=Movable, Editable When Inherited=true, Collision Preset=NoCollision and Simulate Physics=false. Keep Hidden in Game=false. Below are socket-relative XYZ location, Roll/Pitch/Yaw rotation and XYZ scale. Keep socket transforms at identity.

| Component | Socket | Visible | Quinn Location | Quinn Rotation | Quinn Scale | Nyra Location | Nyra Rotation | Nyra Scale |
|---|---|---|---|---|---|---|---|---|
| AK-74 | R_hand_socket | true | (-4.903253,0.820827,-0.166303) | (4.152244,-13.470810,85.744122) | (0.9,0.9,0.9) | (-1.538462,0,0) | (128.95658,24.178205,198.32252) | (0.9,0.9,0.9) |
| nyra_sword | R_hand_socket | false | (-7.612417,3.040911,-3.823212) | (-0.250862,-12.974457,94.489045) | (1,1,1) | (-5.512721,3.077848,0.611104) | (124.87794,16.913825,193.54906) | (1,1,1) |
| nyra_knife | L_hand_socket | false | (8.800108,-0.307534,0.141339) | (-166.450877,-11.649758,76.736952) | (1,1,1) | (2.044502,-3.821061,0) | (10,0,-155) | (1,1,1) |

Quinn rows are initial values derived from local reference-pose palms. Use PIE front/side views of the rifle pose and melee grips to confirm offsets. Refit prop-local transforms when the source pivot, grip or geometry changes. Use the named bones and sockets on both profiles.

### Visibility hook

```yaml
graph: BP_PlayerChar.SetMeleeProps
purpose: Show both blades during the active melee and show the rifle otherwise.
nodes:
  E: {type: Function Entry, parameters: {Melee: Boolean}}
  S: {type: Get, member: nyra_sword}
  K: {type: Get, member: nyra_knife}
  R: {type: Get, member: AK-74}
  I: {type: NOT Boolean}
  VS: {type: Set Visibility, inputs: {Propagate to Children: false}}
  VK: {type: Set Visibility, inputs: {Propagate to Children: false}}
  VR: {type: Set Visibility, inputs: {Propagate to Children: false}}
exec:
  - E.Then -> VS.Execute
  - VS.Then -> VK.Execute
  - VK.Then -> VR.Execute
data:
  - E.Melee -> VS.New Visibility
  - E.Melee -> VK.New Visibility
  - E.Melee -> I.A
  - I.Return Value -> VR.New Visibility
  - S.Nyra Sword -> VS.Target
  - K.Nyra Knife -> VK.Target
  - R.AK-74 -> VR.Target
```

- [HOOK:MeleeStart] Call SetMeleeProps(true) after assigning ActiveMeleeRequest in TryMelee, before Start.
- [HOOK:MeleeEnd] Call SetMeleeProps(false) in FinishMelee after matching and clearing the active request and before ResetDefaultCombo. Preserve visibility across melee replacement.
- Compile and save BP_PlayerChar, the skeleton and all materials/imports.

## VERIFY
- Inspect socket parent bones, identities, attachment and both profile transform rows. In Quinn PIE, examine each palm grip from multiple angles in the rifle idle and relevant melee sections. Move and rotate to verify prop following and noninterference with collision.
- Confirm at spawn, after a rejected press, after a complete attack and after interruption by dodge. Only a current melee makes both blades visible and the rifle hidden. Reload and fire keep the rifle visible.
