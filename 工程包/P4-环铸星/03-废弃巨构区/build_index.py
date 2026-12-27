#!/usr/bin/env python3
import os,sys,html,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elements import E
ROOT=os.path.dirname(os.path.abspath(__file__))
SHORT='废弃巨构区'; FULL='第三大区 废弃巨构区'; N=len(E); IDX=2; MAIN_LINE='巨构峡谷主轴'
DESIGN=[('../../../03-巨构星球/01-星球本体.webp', '星球本体-设计原图.webp'), ('../../../03-巨构星球/04-大区场景-废弃巨构内部.webp', '废弃巨构区-设计原图.webp'), ('../../../03-巨构星球/06-区域划分图.png', '区域划分图.png')]; HERO='00-星球层/废弃巨构区-设计原图.webp'; NO_REGION_DESIGN=False
from gen import canvas,save,draw_shape,ground,notes,F,OR,WH,GR
layers=[("00-星球层","星球定位"),("01-大区层","大区总览"),("02-分区层","分区布局")]
zones=sorted(set(e[6] for e in E))
for dname,title in layers:
    for i in range(12):
        im,d=canvas(f"{SHORT}{title} {i+1:02d}",f"P4环铸星{FULL}")
        if dname=="00-星球层":
            d.ellipse([320,200,1120,1000],outline=OR,width=6)
            for j,z in enumerate(["赤道城市带","轨道环港","废弃巨构区","行星引擎区","数据墓园","极点天线阵"]):
                import math; a=j*math.pi/3+i*0.05; x,y=720+math.cos(a)*300,600+math.sin(a)*300
                d.ellipse([x-26,y-26,x+26,y+26],fill=OR if j==IDX else GR); d.text((x,y+40),z,font=F(25,True),fill=WH,anchor="ma")
        else:
            d.rectangle([200,200,1240,1040],outline=GR,width=3)
            for j,z in enumerate(zones):
                x=260+(j%4)*250; y=260+(j//4)*240
                d.rectangle([x,y,x+210,y+180],outline=OR,width=3); d.text((x+105,y+80),z,font=F(27,True),fill=WH,anchor="mm")
                d.text((x+105,y+120),f"{sum(1 for e in E if e[6]==z)}元素",font=F(23),fill=GR,anchor="mm")
            d.line([200,620,1240,620],fill=OR,width=10); d.text((720,580),MAIN_LINE,font=F(25,True),fill=OR,anchor="ma")
        notes(d,[title,f"图{i+1}/12",f"{N}元素","示意非真网格","坐标建议冻结"])
        save(im,os.path.join(ROOT,dname,f"{i+1:02d}-{title}.png"))
os.makedirs(os.path.join(ROOT,"00-星球层"),exist_ok=True)
for src,dst in DESIGN:
    p=os.path.normpath(os.path.join(ROOT,src))
    if os.path.exists(p): shutil.copy(p,os.path.join(ROOT,"00-星球层",dst))
    else: print("MISSING design",p)
def count_png(p): return sum(1 for r,_,fs in os.walk(p) for f in fs if f.lower().endswith((".png",".webp",".jpg")))
total=count_png(ROOT); mats=N*3
rows=""
for code,name,kind,hm,wm,dm,zone,desc in E:
    d=os.path.join(ROOT,"03-元素层",f"{code}-{name}"); c=count_png(d)
    rows+=f'<div class="card"><a href="03-元素层/{code}-{name}/样板图/01-效果-正面.webp"><img loading="lazy" src="03-元素层/{code}-{name}/样板图/01-效果-正面.webp"></a><p>{code} {html.escape(name)}<br>{zone} · {c}图 · {wm}×{dm}×{hm}m</p></div>\n'
extra="本区无专属大区场景设计原图,00-星球层仅含星球本体+区域划分图,验收对照星球本体与区域划分图。" if NO_REGION_DESIGN else ""
with open(os.path.join(ROOT,f"查看版-{SHORT}工程包.html"),"w") as f:
    f.write(f"""<!doctype html><meta charset=utf-8><title>P4{SHORT}工程包查看版</title>
<style>body{{background:#0c121c;color:#eef6fc;font-family:sans-serif}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}} .card{{background:#16202e;padding:10px;border:1px solid #46c8ff}} img{{width:100%}}</style>
<h1>P4 环铸星 · {FULL} 工程包</h1>
<p>{N}元素 · 共{total}图 · {mats}材质 · 程序工程示意渲染,拓扑/UV/碰撞/LOD示意非真实网格,材质程序化非烘焙PBR,尺寸坐标建议冻结值。只做星球与大区地图,无人物/HUD。{extra}</p>
<img src="{HERO}" style="width:100%">
<div class=grid>{rows}</div>""")
with open(os.path.join(ROOT,"README-大区索引.md"),"w") as f:
    f.write(f"""# P4 环铸星 · {FULL} 工程包

- 规模:{N}元素 / {total}图 / {mats}材质(每元素3材质×材质球+五通道) / {N}材质包zip
- 结构:00星球层 / 01大区层 / 02分区层 / 03元素层(逐元素单独文件夹)
- 每元素:样板图40(效果/白膜/拓扑×正侧背俯+爆炸/尺度1.8m/坐标/剖面/平面/LOD/碰撞/UV/大区位置/入口/昼夜黄昏数据雨/破损/动态/尺寸/组装/接口/地基/室内/叠线框)+子件6件×9图+材质18图=112图,参数卡/照书施工/边角规格齐全
- 查看版:查看版-{SHORT}工程包.html
- 边界:逐元素图为程序工程示意渲染(AI写实图为设计原图);拓扑/UV/碰撞/LOD示意非真实网格禁止照描,建模后回填;材质程序化非烘焙PBR(通道1024);尺寸坐标建议冻结值;无人物/HUD。{extra}
- 未上传GitHub,等用户看过再定

## 元素清单
| 编号 | 名称 | 分区 | 尺寸m |
|---|---|---|---|
""")
    for code,name,kind,hm,wm,dm,zone,desc in E:
        f.write(f"| {code} | {name} | {zone} | {wm}×{dm}×{hm} |\n")
print("total images",total,"expected",N*112+36+len(DESIGN))
