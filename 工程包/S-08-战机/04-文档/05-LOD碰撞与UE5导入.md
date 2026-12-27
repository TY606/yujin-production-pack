# S-08 战机「烬隼」 LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤90k | ≤36k | ≤12k |
| 切换距离(m) | 0~250 | 250~800 | >800 |
| 贴图 | 2048 | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_S-08_Mxx),全舰另加1个整体包围盒;活动件碰撞随骨骼/Actor独立。
- 活动件枢轴:座舱盖铰链轴y向,起落架收放轴y向,导弹为独立Actor。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换为材质实例;Nanite=关(可动件多)。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity引擎8/灯光3;队色参数攻#FF5A1F/守#2EA8FF。
- 标注:本包拓扑/UV图为代码示意,非真实网格导出,禁止照描;材质程序化非烘焙PBR;LOD面数为预算规格,须建模后实测回填。
