#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, glob, json, html
from build_ships import *

AI={
 "S-05":("media-generation-16-9-45-pbr-0-f99042a2-d486-43e7-8031-b21c9cebcb71.webp",
         "media-generation-16-9-0-ec4ab90d-70f0-4743-a4f1-835dc9989bfa.webp"),
 "S-01":("media-generation-16-9-45-pbr-0-a67e0e5b-4f8a-4be6-9dbc-317806284fb0.webp",
         "media-generation-16-9-0-4d60ddc5-29f7-4478-9530-0475f9275ed9.webp"),
}
# module meta: id,name,class,dims,center,explode,desc,steps_extra
S05_MODS=[
 ("M01","舰桥驾驶舱","B实体建模","18x19x11m","(25,0,2.5)","(14,0,6)","楔形驾驶舱,斜面玻璃,橙条纹","斜面玻璃倾角28度,玻璃面宽10.5m"),
 ("M02","主货舱载员舱","B实体建模","46x20x12m","(-6,0,2)","(0,0,0)","货舱/载员主体,顶甲板,腹舱","货舱净高7.5m,载员座椅48席两列"),
 ("M03","主引擎组","B实体建模","7x24x15m","(-30.5,0,2)","(-16,0,0)","4具主引擎,喷口直径6.2m","喷口中心y=±7.5,z=6/-2"),
 ("M04","自卫炮塔","B实体建模","9.5x4.6x3.4m","(13,0,11)","(4,0,12)","双联自卫炮,炮管长6.5m","回转座直径6.8m,俯仰-10~65度"),
 ("M05","登陆坡道门","B实体建模","0.9x11x11.5m","(-34.2,0,1.2)","(-26,0,-4)","尾坡道门,警示带,铰链","坡道放下角18度,净宽10.4m"),
 ("M06","装甲板组","B实体建模","全舰覆板","(0,0,4)","(0,0,14)","侧/顶装甲覆板,板厚0.7m","单板8.2x8.6m,缝宽0.12m"),
 ("M07","传感器阵列","B实体建模","桅杆高6.2m","(-2,0,12)","(-2,0,20)","雷达板/天线群/光电球","雷达板4.6x2.6m倾角-18度"),
 ("M08","姿态推进器组","B实体建模","8组","(0,±9.5,1.5)","(0,0,-14)","8组姿态喷口,口径1.5m","艏艉上下四象限对称"),
 ("M09","起落架组","B实体建模","4腿","(-4,±10.5,-8)","(0,0,-20)","4条液压腿,脚盘直径6m","放下总高含舰23m,行程1.8m"),
 ("M10","侧推进散热舱","B实体建模","20x4.4x7.5mx2","(-12,±12.2,2.5)","(0,0,8)","两侧推进/散热舱,辅助喷口","辅助喷口直径3.4m"),
 ("M11","警示涂装贴图组","A贴图绑定","展开2048","(0,±10.9,0)","(0,16,0)","条纹/警示斜纹/舷号,贴图绑定","UV展开后贴MAT-02/MAT-06"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(10,0,3)","(0,-16,4)","驾驶舱玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红"),
]
S01_MODS=[
 ("M01","舰桥塔","B实体建模","74x58x40m","(-95,0,47)","(-10,0,55)","多层舰桥塔,环形玻璃","环形玻璃高5.5m,塔顶66m"),
 ("M02","舰艏主脊柱","B实体建模","355x64x52m","(32,0,0)","(0,0,0)","楔形舰艏+主脊柱舰身","艏尖x=210,脊柱宽64m"),
 ("M03","主引擎组","B实体建模","50x98x52m","(-182,0,0)","(-70,0,0)","4主引擎+2辅助引擎","主喷口直径22m,中心y=±22,z=±13"),
 ("M04","主炮塔组","B实体建模","3座双联","(48,0,35)","(0,0,60)","3座双联主炮,炮管长35m","炮塔x=118/48/-22,座径26m"),
 ("M05","机库舷舱","B实体建模","110x24x34mx2","(-55,±44,0)","(0,0,-55)","双侧机库,开口86x22m","机库净高18m,停机位6x2"),
 ("M06","龙骨炮","B实体建模","172x20x10m","(60,0,-33)","(20,0,-70)","舰腹龙骨炮,炮管长52m","炮口x=172,z=-35"),
 ("M07","装甲板组","B实体建模","全舰覆板","(0,0,6)","(0,0,85)","侧/顶装甲覆板,板厚2.2m","单板38x34m,缝宽0.5m"),
 ("M08","传感器阵列","B实体建模","桅杆高26m","(-100,0,66)","(-16,0,95)","桅杆/天线群/传感器球","桅杆顶z=78,横杆16m"),
 ("M09","姿态推进器组","B实体建模","10组","(40,±28,0)","(60,0,-40)","10组姿态喷口,口径5.4m","艏艉舷侧对称"),
 ("M10","近防炮组","B实体建模","7座","(60,0,20)","(70,0,45)","7座双联近防炮","炮管长11m,座径9.2m"),
 ("M11","警示涂装贴图组","A贴图绑定","展开4096","(30,±34.6,0)","(0,70,0)","橙条纹/警示/舷号,贴图绑定","UV展开后贴MAT-02/MAT-06"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开4096","(-60,0,20)","(0,-70,20)","环形玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红"),
]
SHIPS=[
 dict(code="S-05",name="登陆舰1型",folder="S-05-登陆舰",L=68,W=28,H=23,mods=S05_MODS,build=build_s05,
      crew="舰长1 舵手1 副驾驶1 炮手2 雷达/通信2 工程3 载荷长1 医护1 =岗位12人;载员48人",
      weapons="双联自卫炮1座(炮管6.5m);无主炮;可挂2组干扰弹",
      armor="舰体装甲板厚0.7m覆板+主体结构;驾驶舱加强框",
      power="4具主引擎(喷口直径6.2m)+2辅助喷口(3.4m)+8组姿态推进器",
      cargo="主货舱净空约36x14x7.5m;载员48席;尾坡道净宽10.4m,可进2辆步兵车",
      rooms=[("驾驶舱",0.03,0.16,0.30,0.70,(70,90,110)),("雷达/通信舱",0.16,0.27,0.14,0.42,(60,80,95)),
             ("工程舱",0.16,0.27,0.58,0.86,(95,75,55)),("载员舱48席",0.27,0.52,0.12,0.88,(55,85,70)),
             ("主货舱",0.52,0.78,0.10,0.90,(85,70,50)),("动力舱",0.78,0.94,0.14,0.86,(110,60,45)),
             ("逃生舱x4",0.30,0.72,0.02,0.10,(150,60,50)),("逃生舱x4",0.30,0.72,0.90,0.98,(150,60,50))],
      stations=[("舰长",0.10,0.50),("舵手",0.06,0.38),("副驾驶",0.06,0.62),("炮手",0.20,0.50),
                ("雷达",0.21,0.28),("通信",0.21,0.72),("工程",0.85,0.50),("载荷长",0.64,0.50)]),
 dict(code="S-01",name="主力舰1型",folder="S-01-主力舰",L=420,W=118,H=112,mods=S01_MODS,build=build_s01,
      crew="舰长1 副舰长1 舵手2 炮手6(主炮3座x2) 近防炮手4 雷达4 通信4 工程12 机库12 医护4 后勤8 =岗位58人;轮换编制174人",
      weapons="3座双联主炮(炮管35m)+龙骨炮1门(炮管52m)+7座双联近防炮",
      armor="装甲覆板厚2.2m+分层舰体;舰桥塔加强环",
      power="4具主引擎(喷口直径22m)+2辅助引擎(13m)+10组姿态推进器",
      cargo="双侧机库各86x18m开口,停机位6x2;货舱/弹药舱沿脊柱布置",
      rooms=[("舰艏传感器舱",0.03,0.14,0.32,0.68,(60,80,95)),("主炮弹药舱",0.14,0.38,0.18,0.82,(110,70,45)),
             ("机库左",0.38,0.62,0.04,0.30,(85,70,50)),("机库右",0.38,0.62,0.70,0.96,(85,70,50)),
             ("作战指挥舱",0.62,0.76,0.26,0.74,(70,90,110)),("工程/动力舱",0.76,0.94,0.16,0.84,(110,60,45)),
             ("逃生舱x12",0.16,0.84,0.01,0.07,(150,60,50)),("逃生舱x12",0.16,0.84,0.93,0.99,(150,60,50)),
             ("生活/医护舱",0.44,0.62,0.36,0.64,(55,85,70))],
      stations=[("舰长",0.69,0.50),("舵手",0.66,0.40),("炮手x6",0.28,0.50),("雷达",0.69,0.32),
                ("通信",0.69,0.68),("工程",0.85,0.50),("机库长",0.50,0.17),("医护",0.53,0.50)]),
]

def write(path,text):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,"w",encoding="utf-8") as f: f.write(text)

for ship in SHIPS:
    base=os.path.join(ROOT,ship["folder"]); code=ship["code"]
    mods=ship["build"]()
    all_faces=[]
    for mid,*_ in ship["mods"]: all_faces+=mods[mid]
    # ---- design originals 8 ----
    d0=os.path.join(base,"00-设计原图")
    ai45,aiside=AI[code]
    caption_ai(os.path.join(d0,ai45) if os.path.exists(os.path.join(d0,ai45)) else os.path.join(base,"_源文件",ai45),os.path.join(d0,"01-效果45度-定版.jpg"),f"{code} {ship['name']} · 效果45°定版(AI原图) · {ship['L']}x{ship['W']}x{ship['H']}m")
    caption_ai(os.path.join(d0,aiside) if os.path.exists(os.path.join(d0,aiside)) else os.path.join(base,"_源文件",aiside),os.path.join(d0,"03-效果侧视.jpg"),f"{code} {ship['name']} · 效果侧视(AI,以45°定版为参考)")
    render(all_faces,"front","effect",f"{code} {ship['name']} · 效果正视(同模工程渲染)",os.path.join(d0,"02-效果正视.jpg"),stars=True)
    render(all_faces,"back","effect",f"{code} {ship['name']} · 效果背视(同模工程渲染)",os.path.join(d0,"04-效果背视.jpg"),stars=True)
    render(all_faces,"top","effect",f"{code} {ship['name']} · 效果顶视(同模工程渲染)",os.path.join(d0,"05-效果顶视.jpg"),stars=True)
    render(all_faces,"front","white",f"{code} {ship['name']} · 白膜正视",os.path.join(d0,"06-白膜正视.jpg"))
    render(all_faces,"side","white",f"{code} {ship['name']} · 白膜侧视",os.path.join(d0,"07-白膜侧视.jpg"))
    exploded=[]
    for mid,name,cls,dims,center,off,desc,extra in ship["mods"]:
        o=tuple(float(v) for v in off.strip("()").split(","))
        for verts,color,em,glow in mods[mid]:
            exploded.append(([tuple(p[k]+o[k] for k in range(3)) for p in verts],color,em,glow))
    render(exploded,"iso","effect",f"{code} {ship['name']} · 爆炸拆解(12模块)",os.path.join(d0,"08-爆炸拆解.jpg"),stars=True)
    # remove raw ai webp (keep only captioned jpg to avoid duplicate confusion) -> move to hidden
    os.makedirs(os.path.join(base,"_源文件"),exist_ok=True)
    for fn in (ai45,aiside):
        src=os.path.join(d0,fn)
        if os.path.exists(src): os.rename(src,os.path.join(base,"_源文件",fn))
    # ---- modules ----
    for mid,name,cls,dims,center,off,desc,extra in ship["mods"]:
        mf=os.path.join(base,"01-模块",f"{mid}-{name}")
        cap=f"{code} {mid} {name} · {cls} · {dims}"
        render(mods[mid],"iso","effect",cap+" · 效果图",os.path.join(mf,f"{mid}-{name}-效果图.jpg"),stars=True)
        render(mods[mid],"iso","white",cap+" · 白膜图",os.path.join(mf,f"{mid}-{name}-白膜图.jpg"))
        render(mods[mid],"iso","topo",cap+" · 拓扑示意图(禁止照描)",os.path.join(mf,f"{mid}-{name}-拓扑示意图.jpg"))
        write(os.path.join(mf,"模块卡.md"),
f"""# {code} {mid} {name}

- 分类:{cls}({'表面细节:展开UV+贴图通道+绑定参数,不单独建实体' if cls.startswith('A') else '轮廓细节:逐件单独建模'})
- 外形尺寸:{dims}
- 装配中心坐标(m,原点=舰体中心,x艏+ y右舷+ z上+):{center}
- 爆炸偏移(m):{off}
- 说明:{desc}
- 冻结参数:{extra}
- 材质:{'MAT-02/MAT-06/MAT-04(见03-材质包)' if cls.startswith('A') else 'MAT-01舰体装甲为主,橙件MAT-02,发光件MAT-03,玻璃MAT-04,格栅MAT-05'}
- 图:效果图/白膜图/拓扑示意图各1张,单物件单图。
- 标注:拓扑图为代码低模示意,非真实网格导出,禁止照描;正式建模按施工步骤数值重拓扑,四边面为主,硬边倒角0.03~0.08倍板厚。
""")
    # ---- layout ----
    layout(ship,os.path.join(base,"02-内部布局",f"{code}-内部舱室布局图.jpg"))
    # ---- materials ----
    material_pack(base,code)
    # ---- docs ----
    doc=os.path.join(base,"04-文档")
    write(os.path.join(doc,"01-参数卡.md"),
f"""# {code} {ship['name']} 参数卡(冻结值)

| 项 | 数值 |
|---|---|
| 长x宽x高 | {ship['L']}m x {ship['W']}m x {ship['H']}m |
| 乘员岗位 | {ship['crew']} |
| 武器 | {ship['weapons']} |
| 装甲 | {ship['armor']} |
| 动力 | {ship['power']} |
| 货舱/机库 | {ship['cargo']} |
| 配色 | 深灰黑装甲 RGB(52,57,64) + 余烬橙 RGB(232,106,26) |
| 坐标系 | 原点舰体中心,x艏+ y右舷+ z上+,单位m;UE5导入缩放100(1m=100cm) |
| 编号说明 | {code}为本样板包编号,若与设计册冲突以本包为准并在此注明 |

造型基准:00-设计原图/01-效果45度-定版.jpg(AI原图);其余视角/模块图为同模代码工程渲染,轮廓与尺寸按本卡冻结,细节密度低于AI定版图,建模时以定版图补细节、以本卡数值定尺寸。
""")
    rows="\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[6]} |" for m in ship["mods"])
    write(os.path.join(doc,"02-模块清单.md"),
f"""# {code} {ship['name']} 模块清单(12模块)

顺序:模块→其拓扑→其材质包紧随;每模块单独文件夹,效果/白膜/拓扑各1张单图。

| 编号 | 模块 | A/B分类 | 尺寸 | 装配中心(m) | 说明 |
|---|---|---|---|---|---|
{rows}

A类=贴图绑定件(细节在表面:展开图+贴图通道+绑定参数);B类=实体建模型(细节在轮廓:逐件单独建模)。
""")
    steps=[f"# {code} {ship['name']} 照书施工步骤(Blender 4.x,单位m)\n",
"通用冻结规则:场景单位Metric,Unit Scale=1;原点舰体中心,x艏+ y右舷+ z上+(Blender中建模时x艏+、y左舷、z上,导出UE5时勾选X Forward/Y Right转换,数值不变)。每步做完对照对应模块效果图;禁止改数值,禁止二选一。最后仅光影/材质粗糙度±0.05/棱角手感可微调。\n"]
    n=1
    for mid,name,cls,dims,center,off,desc,extra in ship["mods"]:
        steps.append(f"\n## {mid} {name}({cls})\n")
        if cls.startswith("B"):
            seq=[
             f"新建集合 {code}_{mid};在集合内按Shift+A→Mesh→Cube建主体,尺寸填{dims}中的主体值,位置填{center}。",
             f"冻结参数照填:{extra}。圆柱件Shift+A→Mesh→Cylinder,Vertices=24(大喷口32),半径/深度按模块卡。",
             "硬边:全选边Ctrl+B倒角,Width=板厚0.05倍,Segments=2;曲面件Shade Smooth+Auto Smooth 35度。",
             "面板线:用Knife(K)切线或薄盒凹槽,槽宽0.06m(S-01为0.3m),深度0.03m(S-01为0.15m),间距按效果图均布。",
             "UV:U→Smart UV Project,Island Margin=0.003;装甲大面Texel Density统一1024px/m(S-05)/256px/m(S-01)。",
             f"材质槽按模块卡分配MAT编号;命名 {code}_{mid}_LOD0;原点设到装配中心{center}(右键→Set Origin→Origin to 3D Cursor,游标先Shift+S吸附)。",
             f"验收:与01-模块/{mid}-{name}效果图同角度截图比对,轮廓偏差≤2%,尺寸偏差≤0.5%。",
            ]
        else:
            seq=[
             f"本件不建实体:在对应B类模块UV展开图上绘制,贴图尺寸{'2048' if code=='S-05' else '4096'}x同高。",
             f"冻结参数照填:{extra}。条纹色RGB(232,106,26),警示斜纹45度,条宽按模块卡。",
             "通道:BaseColor画条纹/舷号,Roughness=0.48,Metallic=0.35,Emissive仅灯光件强度3。",
             "绑定:贴图与宿主模块同UV集,命名后缀_Decal;导出时与宿主同材质实例参数开关。",
             f"验收:与01-模块/{mid}-{name}效果图比对,条纹位置偏差≤1%舰长。",
            ]
        for s in seq:
            steps.append(f"{n}. {s}"); n+=1
    write(os.path.join(doc,"03-照书施工步骤.md"),"\n".join(steps)+"\n")
    write(os.path.join(doc,"04-组装顺序与验收清单.md"),
f"""# {code} {ship['name']} 组装顺序与验收

## 组装顺序(照此序,每步锁定上一模块)
1. 主体脊柱/货舱(M02)置于原点,锁定位置(0,0,0)。
2. 舰桥(M01)→引擎组(M03)→装甲板组(M06),坐标按模块清单装配中心填入,逐件吸附对齐。
3. 武器塔(M04)→传感器(M07/M08)→姿态推进器→其余B类模块。
4. A类贴图组最后绑定(M11/M12),检查条纹跨模块连续。
5. 全舰对照01-效果45度-定版与08-爆炸拆解,爆炸偏移按模块卡数值验证可拆。

## 验收清单(逐项打勾,任一不合格返工)
- [ ] 全长{ship['L']}m/宽{ship['W']}m/高{ship['H']}m,偏差≤0.5%
- [ ] 12模块齐全,命名{code}_M01~M12,无融合单体、无拼图裁切件
- [ ] 45°/正/侧/背/顶五视角轮廓与设计原图一致,偏差≤2%
- [ ] 引擎喷口数量/位置与参数卡一致,Emissive强度8
- [ ] 橙条纹连续,警示带位置正确,玻璃不透明深色
- [ ] 白膜无破面/法线翻转,拓扑四边面≥95%,无n-gon残留
- [ ] LOD0/1/2面数达标(见05),碰撞体为凸包组合
- [ ] UE5导入缩放100,前向+X,材质实例参数齐全
""")
    lod0="180k" if code=="S-05" else "650k"; lod1="70k" if code=="S-05" else "260k"; lod2="25k" if code=="S-05" else "90k"
    write(os.path.join(doc,"05-LOD碰撞与UE5导入.md"),
f"""# {code} {ship['name']} LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤{lod0} | ≤{lod1} | ≤{lod2} |
| 切换距离(m) | 0~{'300' if code=='S-05' else '1500'} | {'300~900' if code=='S-05' else '1500~4000'} | >{'900' if code=='S-05' else '4000'} |
| 贴图 | {'2048' if code=='S-05' else '4096'} | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_{code}_Mxx),全舰另加1个整体包围盒;炮塔/坡道/起落架等活动件碰撞随骨骼/Actor独立。
- 活动件枢轴:炮塔回转轴z向,炮管俯仰轴y向;{'坡道铰链轴y向,起落架收放轴y向' if code=='S-05' else '机库门滑移轴x向'}。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换为材质实例;Nanite={'关(可动件多)' if code=='S-05' else '开(静态舰体),炮塔关'}。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity引擎8/灯光3。
- 标注:本包拓扑/UV图为AI与代码示意,非真实网格导出,禁止照描;LOD面数为预算规格,须建模后实测回填。
""")
    write(os.path.join(base,"README.md"),
f"""# {code} {ship['name']} 样板工程包

- 00-设计原图:8张(效果45°定版/正/侧/背/顶、白膜正/侧、爆炸拆解)
- 01-模块:12模块x3图(效果/白膜/拓扑)+模块卡
- 02-内部布局:舱室布局图1张(岗位站位)
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/模块清单/照书施工步骤/组装验收/LOD碰撞UE5
- 查看版.html:一页总览

标准:单物件单图,模块→拓扑→材质包紧随,A贴图绑定/B实体建模分类,数值写死。AI/代码示意如实标注,拓扑UV禁止照描。
""")
    # ---- HTML viewer ----
    def imgs(rel_list):
        return "\n".join(f'<figure><img src="{html.escape(p)}" loading="lazy"><figcaption>{html.escape(os.path.basename(p))}</figcaption></figure>' for p in rel_list)
    design=[f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    mod_imgs=[]
    for mid,name,*_ in ship["mods"]:
        mod_imgs.append(f"01-模块/{mid}-{name}/{mid}-{name}-效果图.jpg")
    page=f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{code} {ship['name']} 查看版</title>
<style>body{{background:#0d1117;color:#e6edf3;font-family:sans-serif;margin:24px}}
h1{{color:#ff8c3a}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px}}
figure{{margin:0}} img{{width:100%;border:1px solid #30363d;border-radius:8px}} figcaption{{color:#9aa7b4;font-size:13px;margin-top:4px}}
table{{border-collapse:collapse}} td,th{{border:1px solid #30363d;padding:6px 12px}}</style></head><body>
<h1>{code} {ship['name']} 样板工程包</h1>
<table><tr><th>尺寸</th><td>{ship['L']}x{ship['W']}x{ship['H']}m</td><th>岗位</th><td>{ship['crew']}</td></tr>
<tr><th>武器</th><td>{ship['weapons']}</td><th>动力</th><td>{ship['power']}</td></tr>
<tr><th>装甲</th><td>{ship['armor']}</td><th>货舱</th><td>{ship['cargo']}</td></tr></table>
<h2>设计原图(8张)</h2><div class="grid">{imgs(design)}</div>
<h2>内部舱室布局</h2><div class="grid">{imgs([f"02-内部布局/{code}-内部舱室布局图.jpg"])}</div>
<h2>模块效果图(12模块,每模块另有白膜+拓扑)</h2><div class="grid">{imgs(mod_imgs)}</div>
<p>文档:04-文档/01-参数卡.md 起五份;材质:03-材质包。拓扑/UV为示意,禁止照描。</p>
</body></html>"""
    write(os.path.join(base,"查看版.html"),page)
    print(code,"done")
print("ALL DONE")
