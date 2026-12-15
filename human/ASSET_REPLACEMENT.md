# 资产替换清单

必需项指默认流程所需的资产角色。
课程基准可以用满足条件的自备素材替换。
已绑定目标骨架的合格片段可直接使用。
可选项只用于对应扩展。
完整参数见[机器可读资产清单](../ai/assets.json)。

## 角色与骨架

| 必需基准 | 替换要求 |
| - | - |
| `SKM_Quinn_Simple` | 保留根骨链，脊柱链和双手骨链。沿用模板的厘米比例和前向轴。更换角色后重新校准网格和插槽偏移。为新骨架绑定动画蓝图。 |
| `SK_Mannequin` | 映射根骨 `root` 和脊柱 `spine_01`。映射右手 `hand_r` 和左手 `hand_l`。动画蓝图和运行时动画资产共用目标骨架。注册 `DefaultGroup.FullBody` 和 `DefaultGroup.UpperBody`。验证根运动带动胶囊体。 |
| `MI_Quinn_01` 和 `MI_Quinn_02` | 材质须匹配网格 UV。保留 `Quinn_01` 和 `Quinn_02` 的材质引用。更换引用时重新绑定对应网格元素。 |
| 动画起步包中的 `SK_Mannequin` 和 `UE4_Mannequin_Skeleton` | 同组源动画须共用源骨架。源预览网格须匹配源骨架。映射根骨与脊柱。映射双臂与双腿。保留骨盆朝向和手部骨链。 |

## 移动与跳跃

移动和跳跃片段均关闭根运动。
这些片段均关闭叠加。

| 必需基准 | 替换要求 |
| - | - |
| `Idle_Rifle_Ironsights` | 提供稳定的中立持枪姿势。第 0 帧作为持枪叠加动画的参考。 |
| `Walk_Fwd_Rifle_Ironsights` | 提供持枪前进循环。四向步态须对齐循环相位和骨盆姿势。 |
| `Walk_Bwd_Rifle_Ironsights` | 提供持枪后退循环。方向轴正负 180 度共用此片段。 |
| `Walk_Lt_Rifle_Ironsights` 和 `Walk_Rt_Rifle_Ironsights` | 提供角色左移和右移的持枪循环。左移用负 90 度。右移用正 90 度。 |
| `Sprint_Fwd_Rifle` | 提供持枪前冲循环。绑定到零度和每秒 800 厘米的采样点。 |
| `BS_IdleToSprint` | 方向轴范围为负 180 度到正 180 度。速度轴范围为每秒 0 到 800 厘米。保留 12 个采样点。四向步态同时用于每秒 200 和 600 厘米。后退接缝须连续。 |
| `MM_Rifle_Jump_Start` 和 `MM_Rifle_Jump_Fall_Land` | 分别提供起跳和落地动作。每段仅播一次。每段长于零点二秒。 |
| `MM_Rifle_Jump_Fall_Loop` | 提供无缝的空中循环。`isFalling` 为真时循环播放。 |

## 瞄准偏移

瞄准姿势使用 `Mesh Space` 叠加。
瞄准姿势关闭根运动。
所有姿势以同骨架持枪待机第 0 帧为参考。
每个姿势只取一帧。
各姿势保持肩部和握把对齐。

| 必需基准 | 替换要求 |
| - | - |
| `Aim_Space_Ironsights` | 提供每秒 30 帧的姿势序列。三组依次朝前，朝左和朝右。每组依次平视，抬头和低头。从第 0 帧开始每隔 10 帧取一个姿势。源序列关闭叠加和根运动。 |
| `Aim_Ironsights_C`，`Aim_Ironsights_CU` 和 `Aim_Ironsights_CD` | 偏航均为零度。俯仰依次为零度，正 90 度和负 90 度。 |
| `Aim_Ironsights_LC`，`Aim_Ironsights_LU` 和 `Aim_Ironsights_LD` | 偏航均为负 90 度。俯仰依次为零度，正 90 度和负 90 度。 |
| `Aim_Ironsights_RC`，`Aim_Ironsights_RU` 和 `Aim_Ironsights_RD` | 偏航均为正 90 度。俯仰依次为零度，正 90 度和负 90 度。 |
| `AO_Ironsights` | 两轴范围均为负 90 度到正 90 度。保留三乘三姿势网格。用轮廓匹配的持枪待机姿势预览。 |

## 根运动闪避

| 必需基准 | 替换要求 |
| - | - |
| 免费动作样例包中的 `SKM_Manny_Simple` 和 `SK_Mannequin` | 源网格须匹配滚翻片段的源骨架。源根骨须带动画。重定向时保留根骨位移和朝向。 |
| `A_Roll_IdleFwd` | 提供每秒 30 帧的一秒向前滚翻。片段从站定姿势起步。起始十帧允许转向。启用根运动和归一化根运动缩放。根锁定使用 `Ref Pose`。关闭 `Force Root Lock` 和叠加。结束时角色须站稳。胶囊体位移须保留。 |
| `AM_Roll_IdleFwd` | 使用 `DefaultGroup.FullBody`。完整片段以原速播放一次。`Default` 段没有后继。`ANS_DisableRootRotation` 从第 0 帧持续到第 10 帧。 |

## 近战连招

五段攻击均关闭叠加和循环。
帧数以每秒 30 帧为准。
源片段须保留手部运动和根骨轨迹。
重击的根锁定使用 `Ref Pose`。
重击启用归一化根运动缩放。
重击关闭 `Force Root Lock`。

| 必需基准 | 替换要求 |
| - | - |
| `SM_Countess` | 源预览网格须匹配五段攻击的源骨架。重定向须映射根骨和握持骨链。 |
| `Primary_Attack_A_Normal` | `light_1` 首击使用 27 帧间隔。结束姿势须能接入第二击。关闭根运动。 |
| `Primary_Attack_B_Normal` | `light_2` 第二击使用 27 帧间隔。结束姿势须能接入终结动作。关闭根运动。 |
| `Ability_RMB` | `light_3` 终结与收势使用 40 帧间隔。关闭根运动。 |
| `Ability_Q` | `heavy_1` 向前重击使用 29 帧间隔。启用带前向位移的根运动。 |
| `Ability_E` | `heavy_2` 重击终结与收势使用 35 帧间隔。启用根运动。 |
| `AM_Primary_Attack_A_Normal` 和 `AM_Secondary_Attack_A` | 两者均用 `DefaultGroup.FullBody`。每段从对应片段的起点开始。各段均不设自动后继。`ANS_ComboWindow` 只放在 `light_1`，`light_2` 和 `heavy_1` 内。保留连段和轻重互接的目标。 |

## 开火与换弹

两段动画均使用 `Local Space` 叠加。
叠加参考为同骨架的持枪待机第 0 帧。
两段动画均关闭根运动。

| 必需基准 | 替换要求 |
| - | - |
| `Fire_Rifle_Ironsights` | 提供每秒 30 帧的 7 帧间隔。后坐力循环须在中立握姿处衔接。 |
| `Reload_Rifle_Ironsights` | 提供每秒 30 帧的 65 帧间隔。一次换弹须回到待机握姿。 |
| `AM_Fire_Rifle_Ironsights` | 使用 `DefaultGroup.UpperBody`。完整片段按原速播放。`Default` 从零秒开始。此段循环到松开输入或遭到打断。 |
| `AM_Reload_Rifle_Ironsights` | 使用 `DefaultGroup.UpperBody`。完整片段按原速播放。`Default` 从零秒开始。此段没有后继。完成或中断时清理换弹状态。 |

## 武器与贴图

三种道具均使用厘米比例的静态网格。
保留道具组件名与插槽名。
组件使用 `Movable` 和 `NoCollision`。
更换枢轴后重新校准组件变换。

| 必需基准 | 替换要求 |
| - | - |
| `AK-74` | 挂到 `R_hand_socket`。第 0 材质槽为 `AK74`。右手对齐扳机握把。持枪待机时左手接触前握把。 |
| `nyra_sword` | 挂到 `R_hand_socket`。第 0 材质槽为 `mat_body`。刀柄须匹配右掌与挥击轨迹。 |
| `nyra_knife` | 挂到 `L_hand_socket`。第 0 材质槽为 `mat_body`。刀柄须匹配左掌与挥击轨迹。 |
| `M_BladeFallback` | 两把刀可共用不透明的 `Default Lit` 材质。材质须呈现金属外观。材质须独立于角色贴图图集。 |
| `M_AK47` | 使用不透明的 `Default Lit` 材质。四类贴图均使用 `UV0`。更换图集时同步更新材质。 |
| `AK-74HP_Material_001_BaseColor` | 使用 `Color` 采样和 sRGB。RGB 接入 `Base Color`。 |
| `AK-74HP_Material_001_Normal` | 提供切线空间法线。使用 `Normal` 采样和法线贴图压缩。关闭 sRGB。RGB 接入 `Normal`。 |
| `AK-74HP_Material_001_Metallic` | 提供灰度金属度。使用匹配的 `Color` 采样。将标量接入 `Metallic`。通道打包时须显式选取目标通道。 |
| `AK-74HP_Material_001_Roughness` | 提供灰度粗糙度。使用匹配的 `Color` 采样。将标量接入 `Roughness`。通道打包时须显式选取目标通道。 |

## 可选角色与布料

| 可选基准 | 替换要求 |
| - | - |
| `nyra_skeletalmesh` | 导入到新目标骨架。使用第 0 帧作为参考姿势。提供可映射的四肢和脊柱。材质分区与贴图须匹配。 |
| `nyra_skeletalmesh_Skeleton` | 将换角后的动画资产绑定到目标骨架。映射根骨，骨盆和脊柱。手臂重定向链止于手腕。武器插槽绑定手掌骨。保留核心蒙太奇槽位。 |
| `IK_SKM_Quinn_Simple` | 以 `pelvis` 为重定向根。保留全身 IK 和 28 条源链及 4 个目标。 |
| `IK_nyra_skeletalmesh` | 映射 21 条目标链。以 `C_COG_BIND_jnt` 为重定向根。以 `root_jnt` 为全身 IK 根。保留双腕和双脚前掌的 IK 目标。保留求解器骨骼覆盖。 |
| `RTG_nyra_skeletalmesh` | 沿用源链与目标链映射。校准目标重定向姿势。保留目标求解器和源根运动。 |
| `ABP_Nyra` 和重定向动画 | 保留核心状态机，缓存和蒙太奇槽位。仅从蒙太奇提取根运动。重绑移动与瞄准采样。参考姿势使用目标角色持枪待机第 0 帧。保留跳跃和攻击的时序。重绑连招通知的蒙太奇引用。 |
| `M_Nyra` | 使用遮罩式 `Default Lit` 表面。保留 `Diffuse`，`Specular` 和 `Normal` 参数。保留 `Use Alpha` 遮罩开关。此开关默认关闭。启用布料时开启 `Two Sided`。 |
| `MI_NyraBody` | 绑定 `mat_body` 和 `mat_body1`。使用身体贴图。关闭 `Use Alpha`。课程用此材质覆盖两把刀的第 0 槽。 |
| `MI_NyraHead` | 绑定 `mat_head`。使用头部贴图。关闭 `Use Alpha`。 |
| `MI_NyraEyes` | 绑定 `cornea` 和 `mat_headAlpha`。使用头部贴图。开启 `Use Alpha`。 |
| `body_d` 和 `head_d` | 提供匹配网格 UV 的底色 RGB。头部贴图须保留睫毛和角膜的透明通道。 |
| `body_s` 和 `head_s` | 提供匹配网格 UV 的高光 RGB。 |
| `body_n` 和 `head_n` | 提供匹配网格 UV 的切线空间法线。按法线贴图方式导入。 |
| `nyra_skeletalmesh_Physics` | 在替换网格上创建物理资产。按骨骼重配碰撞体和关节坐标。检查碰撞配对。组件驱动时将资产绑定到网格。布料须明确引用此碰撞资产。 |
| `nyra_skeletalmesh_SecondaryOverride_Physics` | 动画图驱动时使用独立的同骨架覆盖资产。课程只模拟九个飘带刚体。锚点和保留的碰撞体使用 `Kinematic`。检查碰撞配对。 |
| `nyra_skirt` | 在替换网格的独立服装分区创建布料数据。课程使用 `LOD0` 的第 4 分区。绘制 `Max Distance` 顶点遮罩。固定点为零。自由边为非零值。按需重映射渲染 LOD。绑定匹配的物理资产。 |
| `ChaosClothConfig` 和 `ChaosClothSharedSimConfig` | 使用网格内嵌的旧版 Chaos 布料配置。核对密度和约束。检查固定点与碰撞。沿用兼容的求解器设置。在替换网格上验证模拟。 |
