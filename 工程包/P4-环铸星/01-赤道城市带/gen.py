#!/usr/bin/env python3
# P4赤道城市带工程包量产: 程序工程示意渲染(对齐旧星球包方法)
# 拓扑/UV/碰撞/LOD为示意非真实网格; 材质程序化非烘焙PBR; 尺寸坐标建议冻结值
import os,math,random,zipfile,sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elements import E
ROOT=os.path.dirname(os.path.abspath(__file__))
FB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_fc={}
def F(s,b=False):
    k=(s,b)
    if k not in _fc: _fc[k]=ImageFont.truetype(FB if b else FR,s)
    return _fc[k]
W,H=2048,1280
BG=(10,15,22); PANEL=(18,27,38); WH=(238,246,252); GR=(165,185,200)
OR=(70,200,255); OR2=(255,150,50); RD=(255,80,60); CY=(140,230,255); GN=(120,230,170); DK=(30,40,52)
MATS={
 "巨构合金":((96,112,128),0.9,0.35),"环体白":((228,234,240),0.25,0.4),"数据青发光体":((70,200,255),0.1,0.25),
 "警示橙涂层":((255,140,40),0.3,0.5),"锈蚀钢":((122,84,60),0.75,0.65),"甲板钢":((70,82,96),0.85,0.5),
 "密封玻璃":((150,215,245),0.1,0.08),"冷却液青":((40,170,200),0.0,0.15),"黑数据碑":((18,22,30),0.4,0.3),
 "陶瓷隔热层":((226,230,234),0.0,0.6),"铜合金导体":((185,115,62),0.95,0.3),"发光数据带":((90,225,255),0.1,0.2)}
KIND_MATS={"tower":["巨构合金","环体白","数据青发光体"],"building":["巨构合金","甲板钢","密封玻璃"],
"machine":["巨构合金","铜合金导体","陶瓷隔热层"],"canal":["甲板钢","冷却液青","巨构合金"],
"bridge":["巨构合金","甲板钢","发光数据带"],"platform":["甲板钢","巨构合金","发光数据带"],
"plaza":["甲板钢","巨构合金","发光数据带"],"gate":["巨构合金","警示橙涂层","铜合金导体"],
"vehicle":["环体白","陶瓷隔热层","数据青发光体"],"ring":["环体白","发光数据带","巨构合金"],
"station":["巨构合金","密封玻璃","环体白"],"wall":["甲板钢","巨构合金","警示橙涂层"],
"pipe":["巨构合金","陶瓷隔热层","锈蚀钢"],"terrain":["甲板钢","锈蚀钢","冷却液青"],
"prop":["黑数据碑","铜合金导体","数据青发光体"],"light":["巨构合金","数据青发光体","黑数据碑"],
"interior":["甲板钢","巨构合金","发光数据带"]}
SUBS={"tower":["塔尖段","主塔上段","主塔下段","基座","发光芯槽","入口门洞"],
"building":["屋顶穹顶","主体上层","主体下层","基座","幕墙格栅","入口门廊"],
"machine":["顶部机组","主机身","散热鳍组","基座","管道接口","检修平台"],
"canal":["渠壁左岸","渠壁右岸","渠底","液面/数据面","闸口段","检修步道"],
"bridge":["桥面","主拱/梁","桥墩组","护栏","桥头堡","导光带"],
"platform":["台面","台基","坡道","边缘护栏","导光环","地下层"],
"plaza":["铺地层","中心构筑","导光纹路","台阶组","排水/数据槽","边界收口"],
"gate":["门框","门扇左","门扇右","门楣","铰链机组","门槛基座"],
"vehicle":["船体/车体","驾驶舱","货舱","推进器组","防护裙边","信标灯组"],
"ring":["环体段A","环体段B","支撑柱组","发光带","对接节点","检修舱"],
"station":["站台面","雨棚","立柱组","站台门","信息牌","楼梯坡道"],
"wall":["墙身段","垛口","扶壁组","墙基","巡逻道","发光警戒线"],
"pipe":["管段直段","弯头段","支架组","保温层","阀门节点","膨胀节"],
"terrain":["地表层","岩层剖面","裂隙组","堆积层","边缘过渡","地下层"],
"prop":["主体","基座","发光件","支架","铭牌面","固定件"],
"light":["灯头","灯杆","基座","发光芯","检修盖","供电接口"],
"interior":["地面层","墙体组","天花层","柱网","门洞组","设备墙"]}
def canvas(title,sub):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,0,W,118],fill=PANEL); d.line([0,118,W,118],fill=OR,width=3)
    d.text((52,16),title,font=F(42,True),fill=WH); d.text((54,72),sub,font=F(24),fill=GR)
    d.text((W-52,34),"P4 环铸星 · 赤道城市带工程包",font=F(24),fill=OR2,anchor="ra")
    d.rectangle([0,H-64,W,H],fill=PANEL)
    d.text((52,H-46),"程序工程示意渲染 · 拓扑/UV/碰撞/LOD示意非真实网格 · 材质程序化非烘焙PBR · 尺寸坐标建议冻结值",font=F(23),fill=GR)
    return im,d
def save(im,path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    if path.endswith(".png") and os.path.basename(path) not in("BaseColor.png","Normal.png","Roughness.png","Metallic.png","Emissive.png"):
        t=path[:-4]+".webp"
        if os.path.exists(t) and os.path.getsize(t)>2000: return
        im.convert("RGB").save(t,"WEBP",quality=88,method=0)
    else:
        if os.path.exists(path) and os.path.getsize(path)>2000: return
        im.save(path,optimize=False)
def silhouette(kind,cx,base,s,view,rng):
    # returns polygon points; s=height px
    w=s*(0.55 if view=="side" else 0.8)
    if kind in("tower",): pts=[(cx-w*0.5,base),(cx-w*0.32,base-s*0.55),(cx-w*0.16,base-s*0.88),(cx,base-s),(cx+w*0.16,base-s*0.88),(cx+w*0.32,base-s*0.55),(cx+w*0.5,base)]
    elif kind in("building","station","interior"): pts=[(cx-w*0.55,base),(cx-w*0.55,base-s*0.72),(cx-w*0.3,base-s),(cx+w*0.3,base-s),(cx+w*0.55,base-s*0.72),(cx+w*0.55,base)]
    elif kind in("machine",): pts=[(cx-w*0.4,base),(cx-w*0.4,base-s*0.8),(cx-w*0.18,base-s*0.8),(cx-w*0.12,base-s),(cx+w*0.12,base-s),(cx+w*0.18,base-s*0.8),(cx+w*0.4,base-s*0.8),(cx+w*0.4,base)]
    elif kind in("canal","plaza","terrain"): pts=[(cx-w*0.9,base),(cx-w*0.55,base-s*0.35),(cx-w*0.2,base-s*0.18),(cx+w*0.25,base-s*0.42),(cx+w*0.6,base-s*0.2),(cx+w*0.9,base)]
    elif kind in("bridge",): pts=[(cx-w*0.95,base-s*0.55),(cx-w*0.4,base-s*0.72),(cx+w*0.4,base-s*0.72),(cx+w*0.95,base-s*0.55),(cx+w*0.95,base-s*0.42),(cx+w*0.3,base-s*0.42),(cx+w*0.22,base),(cx+w*0.05,base),(cx,base-s*0.3),(cx-w*0.05,base),(cx-w*0.22,base),(cx-w*0.3,base-s*0.42),(cx-w*0.95,base-s*0.42)]
    elif kind in("platform",): pts=[(cx-w*0.85,base),(cx-w*0.7,base-s*0.6),(cx+w*0.7,base-s*0.6),(cx+w*0.85,base)]
    elif kind in("gate","wall"): pts=[(cx-w*0.6,base),(cx-w*0.6,base-s),(cx-w*0.2,base-s),(cx-w*0.2,base-s*0.45),(cx+w*0.2,base-s*0.45),(cx+w*0.2,base-s),(cx+w*0.6,base-s),(cx+w*0.6,base)]
    elif kind in("vehicle",): pts=[(cx-w*0.8,base-s*0.15),(cx-w*0.6,base-s*0.45),(cx-w*0.25,base-s*0.45),(cx-w*0.15,base-s*0.85),(cx+w*0.25,base-s*0.85),(cx+w*0.4,base-s*0.45),(cx+w*0.8,base-s*0.35),(cx+w*0.65,base-s*0.05)]
    elif kind in("ring",): pts=None
    elif kind in("pipe",): pts=[(cx-w*0.9,base-s*0.62),(cx+w*0.9,base-s*0.62),(cx+w*0.9,base-s*0.3),(cx-w*0.9,base-s*0.3)]
    elif kind in("light","prop"): pts=[(cx-w*0.12,base),(cx-w*0.12,base-s*0.82),(cx-w*0.4,base-s*0.82),(cx,base-s),(cx+w*0.4,base-s*0.82),(cx+w*0.12,base-s*0.82),(cx+w*0.12,base)]
    else: pts=[(cx-w*0.5,base),(cx-w*0.5,base-s),(cx+w*0.5,base-s),(cx+w*0.5,base)]
    return pts
def draw_shape(d,kind,cx,base,s,view,mode,seed,sub_idx=None):
    rng=random.Random(seed)
    if view=="top":
        w=s*0.95; h=s*0.62
        if kind=="ring":
            d.ellipse([cx-w,base-h,cx+w,base+h],outline=OR,width=16); d.ellipse([cx-w*0.78,base-h*0.78,cx+w*0.78,base+h*0.78],outline=GR,width=4)
        elif kind in("canal","pipe","bridge","wall"):
            d.rectangle([cx-w,base-h*0.28,cx+w,base+h*0.28],fill=(44,58,72,255),outline=WH,width=4)
            d.line([cx-w,base,cx+w,base],fill=OR,width=10)
        else:
            d.rectangle([cx-w*0.62,base-h,cx+w*0.62,base+h],fill=(52,66,80,255) if mode!="clay" else (205,200,195,255),outline=WH,width=4)
            d.rectangle([cx-w*0.4,base-h*0.65,cx+w*0.4,base+h*0.65],outline=OR,width=4)
        if mode=="topo":
            for i in range(-4,5):
                d.line([cx+i*w*0.16,base-h,cx+i*w*0.16,base+h],fill=CY,width=2)
                d.line([cx-w*0.62,base+i*h*0.18,cx+w*0.62,base+i*h*0.18],fill=CY,width=2)
        return
    if kind=="ring":
        ry=s*0.34 if view!="side" else s*0.08
        d.ellipse([cx-s*0.85,base-s-ry,cx+s*0.85,base-s+ry],outline=OR if mode=="effect" else WH,width=18)
        for dx in(-0.6,0,0.6): d.line([cx+dx*s,base-s+ry*0.7,cx+dx*s,base],fill=GR,width=10)
        if mode=="topo":
            for i in range(13):
                a=i*math.pi/6; d.line([cx,base-s,cx+math.cos(a)*s*0.85,base-s+math.sin(a)*ry],fill=CY,width=2)
        return
    pts=silhouette(kind,cx,base,s,view,rng)
    if sub_idx is not None:
        # highlight subpart band
        y0=base-s*(sub_idx+1)/6; y1=base-s*sub_idx/6
        d.polygon(pts,fill=(36,48,62,255),outline=WH,width=4)
        xs=[p[0] for p in pts]; half=(max(xs)-min(xs))/2*(1-0.4*(sub_idx+0.5)/6)
        d.rectangle([cx-half,y0,cx+half,y1],fill=OR+(170,))
        d.polygon(pts,outline=WH,width=4)
        return
    if mode=="clay": fill=(208,202,196,255); edge=(90,85,82)
    elif mode=="topo": fill=(38,42,52,255); edge=CY
    elif mode=="night": fill=(16,24,36,255); edge=OR
    elif mode=="broken": fill=(72,60,50,255); edge=RD
    else: fill=(44,58,72,255); edge=WH
    d.polygon(pts,fill=fill,outline=edge,width=5)
    xs=[p[0] for p in pts]; x0,x1=min(xs),max(xs)
    # floor lines / windows / glow seams
    rows=max(3,min(14,int(s/55)))
    for i in range(1,rows):
        y=base-s*i/rows
        if mode=="topo":
            d.line([x0+8,y,x1-8,y],fill=CY,width=2)
            for j in range(1,7):
                x=x0+(x1-x0)*j/7; d.line([x,y,x+(18 if i%2 else -18),y-s/rows],fill=CY,width=2)
        elif mode=="clay":
            d.line([x0+10,y,x1-10,y],fill=(150,145,140),width=2)
        elif kind in("canal","plaza","terrain","pipe","bridge"):
            pass
        else:
            for j in range(6):
                x=x0+(x1-x0)*(j+0.5)/6
                # clip to silhouette width at y
                frac=(base-y)/max(s,1); half=(x1-x0)/2*(1-0.72*frac)
                if abs(x-cx)<half-18 and rng.random()<0.72:
                    c=OR2 if rng.random()<0.75 else CY
                    d.rectangle([x-13,y-9,x+13,y+9],fill=c+(230,))
    if mode in("effect","night") and kind not in("canal","plaza","terrain"):
        d.line([cx,base-s*0.96,cx,base-s*0.08],fill=OR,width=7)
    if kind in("canal","terrain","plaza"):
        d.line([x0+20,base-s*0.16,x1-20,base-s*0.16],fill=OR,width=12)
        for i in range(9):
            x=x0+(x1-x0)*i/8; d.ellipse([x-16,base-s*0.16-10,x+16,base-s*0.16+10],fill=OR2)
    if view=="back" and mode=="effect":
        d.rectangle([cx-s*0.2,base-s*0.62,cx+s*0.2,base-s*0.5],outline=GR,width=4)
        d.text((cx,base-s*0.56),"检修面",font=F(26,True),fill=GR,anchor="mm")
    if mode=="broken":
        for i in range(7):
            x=rng.uniform(x0,x1); y=rng.uniform(base-s,base)
            d.line([x,y,x+rng.uniform(-90,90),y+rng.uniform(30,130)],fill=RD,width=4)
def ground(d,base=1040):
    d.line([90,base,1390,base],fill=GR,width=4)
    for x in range(120,1390,90): d.line([x,base,x-26,base+26],fill=(100,118,132),width=3)
    d.text((110,base+36),"地面 ±0.00",font=F(24),fill=GR)
def person(d,x,base,px_per_m):
    h=max(72,1.8*px_per_m)
    d.ellipse([x-11,base-h,x+11,base-h+22],outline=CY,width=4)
    d.line([x,base-h+22,x,base-h*0.45],fill=CY,width=5)
    d.line([x,base-h*0.72,x-26,base-h*0.5],fill=CY,width=4); d.line([x,base-h*0.72,x+26,base-h*0.5],fill=CY,width=4)
    d.line([x,base-h*0.45,x-20,base],fill=CY,width=4); d.line([x,base-h*0.45,x+20,base],fill=CY,width=4)
    d.text((x,base+34),"1.8m",font=F(24,True),fill=CY,anchor="ma")
def notes(d,items):
    y=210; d.rectangle([1430,170,2000,170+len(items)*54+30],fill=(14,22,32,235),outline=OR,width=2)
    for t in items:
        d.text((1458,y),t,font=F(25),fill=WH); y+=54
def dim(d,x0,x1,y,label):
    d.line([x0,y,x1,y],fill=OR2,width=3)
    for x in(x0,x1): d.line([x,y-14,x,y+14],fill=OR2,width=3)
    d.text(((x0+x1)/2,y-16),label,font=F(26,True),fill=OR2,anchor="mb")
def vdim(d,x,y0,y1,label):
    d.line([x,y0,x,y1],fill=OR2,width=3)
    for y in(y0,y1): d.line([x-14,y,x+14,y],fill=OR2,width=3)
    d.text((x-20,(y0+y1)/2),label,font=F(26,True),fill=OR2,anchor="rm")
def element_images(el):
    code,name,kind,hm,wm,dm,zone,desc=el
    base_dir=os.path.join(ROOT,"03-元素层",f"{code}-{name}")
    seed=int(code[1:])*97
    mats=KIND_MATS[kind]
    s=760 if hm>=40 else 620
    views=[("正面","front"),("侧面","side"),("背面","back"),("俯视","top")]
    def main_img(fname,title,sub,draw,note_items):
        im,d=canvas(f"{code} {name} · {title}",sub); draw(d); notes(d,note_items)
        save(im,os.path.join(base_dir,"样板图",fname))
    common=[f"分区:{zone}",f"尺寸:{wm}×{dm}×{hm}m","坐标:见参数卡","1.8m比例尺","示意非真网格"]
    for i,(vn,v) in enumerate(views):
        for mode,mn,off in [("effect","效果",1),("clay","白膜",5),("topo","拓扑",9)]:
            def dr(d,v=v,mode=mode):
                ground(d); draw_shape(d,kind,720,1040,s,v,mode,seed)
                person(d,1250,1040,s/max(hm,8))
            main_img(f"{off+i:02d}-{mn}-{vn}.png",f"{mn}{vn}",desc,dr,common+[f"视角:{vn}",f"模式:{mn}"])
    # 13-40 special
    specials=[
     ("13-爆炸拆解.png","爆炸拆解",lambda d:[draw_shape(d,kind,720,1040-i*95,430,"front","effect",seed,sub_idx=i) or d.text((1180,1000-i*95),f"S{i+1} {SUBS[kind][i]}",font=F(25,True),fill=OR2) for i in range(6)]),
     ("14-尺度对照.png","尺度对照",lambda d:(ground(d),draw_shape(d,kind,650,1040,s,"front","effect",seed),person(d,1180,1040,s/max(hm,8)),vdim(d,240,1040-s,1040,f"{hm}m"))),
     ("15-坐标摆放.png","坐标摆放",lambda d:(d.rectangle([220,220,1260,1020],outline=GR,width=3),[d.line([220+i*130,220,220+i*130,1020],fill=(56,72,88),width=2) for i in range(9)],[d.line([220,220+i*100,1260,220+i*100],fill=(56,72,88),width=2) for i in range(9)],draw_shape(d,kind,740,760,420,"top","effect",seed),d.text((740,180),f"原点偏移 X={seed%800-400}m Z={seed%600-300}m 朝向南",font=F(28,True),fill=OR2,anchor="ma"))),
     ("16-剖面图.png","剖面图",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"side","clay",seed),d.line([720,1040-s,720,1040],fill=RD,width=5),[d.rectangle([560,1040-s*(i+1)/6+8,880,1040-s*i/6-8],outline=CY,width=3) for i in range(6)])),
     ("17-侧剖面图.png","侧剖面",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","clay",seed),d.line([300,1040-s*0.5,1160,1040-s*0.5],fill=RD,width=5))),
     ("18-平面图.png","平面图",lambda d:(draw_shape(d,kind,720,700,560,"top","effect",seed),dim(d,360,1080,1020,f"{wm}m"),vdim(d,240,300,900,f"{dm}m"))),
     ("19-LOD分档图.png","LOD分档",lambda d:[(draw_shape(d,kind,300+i*330,980,520-i*70,"front","topo" if i else "effect",seed),d.text((300+i*330,1020),f"LOD{i}",font=F(28,True),fill=WH,anchor="ma")) for i in range(4)]),
     ("20-碰撞体图.png","碰撞体",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","clay",seed),d.rectangle([720-s*0.42,1040-s,720+s*0.42,1040],outline=GN,width=6),d.text((720,180),"简化凸包/盒体碰撞",font=F(30,True),fill=GN,anchor="ma"))),
     ("21-UV展开图.png","UV展开",lambda d:[d.rectangle([220+(i%3)*360,220+(i//3)*360,520+(i%3)*360,520+(i//3)*360],outline=CY,width=4) or d.text((370+(i%3)*360,370+(i//3)*360),f"UV{i+1}",font=F(30,True),fill=CY,anchor="mm") for i in range(6)]),
     ("22-大区位置对照.png","大区位置",lambda d:(d.ellipse([260,200,1220,1060],outline=OR,width=5),d.ellipse([660,540,820,700],fill=OR),d.text((740,620),code,font=F(30,True),fill=WH,anchor="mm"),d.text((740,150),"赤道城市带大区范围示意",font=F(28,True),fill=WH,anchor="ma"))),
     ("23-入口近景.png","入口近景",lambda d:(ground(d),draw_shape(d,kind,720,1040,900,"front","effect",seed),person(d,720,1040,120))),
     ("24-夜晚灯光.png","夜晚灯光",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","night",seed))),
     ("25-白天灯光.png","白天灯光",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","effect",seed))),
     ("26-黄昏灯光.png","黄昏灯光",lambda d:(d.rectangle([0,118,1400,1040],fill=(30,50,80,120)),ground(d),draw_shape(d,kind,720,1040,s,"front","effect",seed))),
     ("27-数据雨天气状态.png","数据雨天气",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","clay",seed),[d.ellipse([random.Random(seed+i).uniform(150,1350),random.Random(seed+i+9).uniform(180,1000),random.Random(seed+i).uniform(150,1350)+8,random.Random(seed+i+9).uniform(180,1000)+8],fill=GR) for i in range(160)])),
     ("28-破损状态.png","破损状态",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","broken",seed))),
     ("29-动态开启状态.png","动态开启",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","night",seed),d.line([720,1040-s,720,150],fill=OR,width=14))),
     ("30-动态关闭状态.png","动态关闭",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","clay",seed))),
     ("31-尺寸标注-正面.png","尺寸正面",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","clay",seed),dim(d,720-s*0.4,720+s*0.4,1100,f"{wm}m"),vdim(d,300,1040-s,1040,f"{hm}m"))),
     ("32-尺寸标注-侧面.png","尺寸侧面",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"side","clay",seed),dim(d,720-s*0.28,720+s*0.28,1100,f"{dm}m"),vdim(d,300,1040-s,1040,f"{hm}m"))),
     ("33-尺寸标注-俯视.png","尺寸俯视",lambda d:(draw_shape(d,kind,720,700,560,"top","clay",seed),dim(d,360,1080,1020,f"{wm}m"))),
     ("34-组装顺序编号图.png","组装顺序",lambda d:[(draw_shape(d,kind,720,1040,700,"front","effect",seed,sub_idx=i),d.text((1240,980-i*115),f"{i+1}.S{i+1} {SUBS[kind][i]}",font=F(25,True),fill=OR2)) for i in range(6)]),
     ("35-接口-磁轨连桥.png","接口磁轨连桥",lambda d:(ground(d),draw_shape(d,kind,560,1040,s*0.85,"front","effect",seed),d.rectangle([900,880,1360,1040],fill=(48,62,76,255),outline=GR,width=3),d.text((1130,950),"磁轨连桥接口",font=F(28,True),fill=WH,anchor="mm"))),
     ("36-接口-太空电梯缆索.png","接口太空电梯缆索",lambda d:(ground(d),draw_shape(d,kind,560,1040,s*0.85,"front","effect",seed),d.line([880,760,1380,760],fill=OR,width=12),d.line([880,980,1380,980],fill=RD,width=16),d.text((1130,700),"太空电梯缆索接口",font=F(28,True),fill=WH,anchor="mm"))),
     ("37-地基地下层.png","地基地下",lambda d:(ground(d),draw_shape(d,kind,720,760,s*0.7,"front","clay",seed),d.rectangle([420,760,1020,1040],outline=CY,width=5),[d.line([420,760+i*70,1020,760+i*70],fill=CY,width=2) for i in range(5)])),
     ("38-室内内部拆解.png","室内内部",lambda d:[d.rectangle([240,240+i*130,1240,350+i*130],outline=CY,width=4) or d.text((740,295+i*130),f"内部层{i+1} 层高{max(3,hm//8)}m",font=F(27,True),fill=WH,anchor="mm") for i in range(6)]),
     ("39-动态状态图.png","动态状态",lambda d:(ground(d),draw_shape(d,kind,500,1040,s*0.8,"front","night",seed),draw_shape(d,kind,1020,1040,s*0.8,"front","effect",seed))),
     ("40-效果叠线框对照.png","叠线框",lambda d:(ground(d),draw_shape(d,kind,720,1040,s,"front","effect",seed),draw_shape(d,kind,720,1040,s,"front","topo",seed))),
    ]
    for fname,title,dr in specials:
        main_img(fname,title,desc,dr,common+[title])
    # subparts 6x9
    for si,sub in enumerate(SUBS[kind]):
        sd=os.path.join(base_dir,"子件",f"S{si+1}-{sub}")
        for vn,v in views[:3]:
            for mode,mn in [("effect","效果"),("clay","白膜"),("topo","拓扑")]:
                im,d=canvas(f"{code} {name} · S{si+1}{sub} {mn}{vn}",desc)
                ground(d); draw_shape(d,kind,720,1040,760,v,mode,seed,sub_idx=si)
                notes(d,[f"子件:S{si+1} {sub}",f"视角:{vn}",f"模式:{mn}","单物件单图","示意非真网格"])
                save(im,os.path.join(sd,f"{mn}-{vn}.png"))
        with open(os.path.join(sd,"子件卡.md"),"w") as f:
            f.write(f"# {code} S{si+1} {sub}\n\n- 所属:{name}({zone})\n- 标高段:第{si+1}/6段,约{hm*si/6:.1f}-{hm*(si+1)/6:.1f}m(建议冻结值)\n- 材质:{mats[si%3]}\n- 图:效果/白膜/拓扑×正侧背共9张,单物件单图\n- 边界:程序工程示意渲染,拓扑示意非真实网格,建模后回填真数据\n")
    # materials 3x6
    for mi,mn in enumerate(mats):
        col,metal,rough=MATS[mn]; md=os.path.join(base_dir,"材质包",mn)
        im,d=canvas(f"{code} {name} · 材质球 {mn}",f"Metallic {metal} Roughness {rough} 程序化非烘焙PBR")
        for r in range(300,0,-6):
            c=tuple(int(col[k]*(0.45+0.55*(300-r)/300)) for k in range(3))
            d.ellipse([720-r,620-r,720+r,620+r],fill=c)
        d.ellipse([560,380,700,500],fill=(255,255,255,90))
        notes(d,[f"材质:{mn}",f"BaseColor #{col[0]:02X}{col[1]:02X}{col[2]:02X}",f"Metallic {metal}",f"Roughness {rough}","程序化非烘焙"])
        save(im,os.path.join(md,"材质球.png"))
        rng=random.Random(seed+mi)
        for ch in["BaseColor","Normal","Roughness","Metallic","Emissive"]:
            tim=Image.new("RGB",(1024,1024),col if ch=="BaseColor" else (128,128,255) if ch=="Normal" else (int(rough*255),)*3 if ch=="Roughness" else (int(metal*255),)*3 if ch=="Metallic" else (0,0,0))
            td=ImageDraw.Draw(tim)
            for i in range(260):
                x,y=rng.uniform(0,1024),rng.uniform(0,1024); r=rng.uniform(4,42)
                cc=OR if ch=="Emissive" and rng.random()<0.3 else tuple(max(0,min(255,int(c*rng.uniform(0.75,1.2)))) for c in (col if ch=="BaseColor" else (128,128,255) if ch=="Normal" else (int(rough*255),)*3))
                td.ellipse([x-r,y-r,x+r,y+r],fill=cc)
            td.text((32,32),f"{code} {mn} {ch} 1024 程序化",font=F(30,True),fill=WH)
            save(tim,os.path.join(md,f"{ch}.png"))
    # material zip
    zp=os.path.join(base_dir,f"{code}-材质包.zip")
    with zipfile.ZipFile(zp,"w",zipfile.ZIP_DEFLATED) as z:
        for root,_,files in os.walk(os.path.join(base_dir,"材质包")):
            for fn in files: z.write(os.path.join(root,fn),os.path.relpath(os.path.join(root,fn),base_dir))
    # docs
    ox,oz=seed%800-400,seed%600-300
    with open(os.path.join(base_dir,"参数卡.md"),"w") as f:
        f.write(f"""# {code} {name} 参数卡

- 分区:{zone};定位:{desc}
- 尺寸(建议冻结值):宽{wm}m × 深{dm}m × 高{hm}m;人物比例尺1.8m
- 坐标:大区原点(0,0,0)赤道城市带中央枢纽塔基座中心;本元素偏移 X={ox}m Z={oz}m;正面朝南;X东 Z北 Y上;UE5厘米制导入×100
- 子件6件:{'、'.join('S%d %s'%(i+1,s) for i,s in enumerate(SUBS[kind]))},各单独文件夹9图
- 材质:{'、'.join(mats)}(材质包/材质球+五通道1024,程序化非烘焙PBR)
- 面数:LOD0≤{max(8,hm*400)}三角面;LOD1为LOD0的35%(>600m);LOD2为10%(>1500m剪影+发光件);HLOD远景并入分区
- 碰撞:简化凸包/盒体拼通道,净宽≥3m净高≥3.2m,不用渲染网格做碰撞
- 命名:SM_{code}_S01..S06;材质 M_{code}_{{1..3}};贴图 T_{code}_BaseColor/Normal/Roughness/Metallic/Emissive
- UE5导入:FBX/GLB,单位厘米,原点在基座中心地面;Nanite开(玻璃/发光件关);光照UV第二通道自动生成后人工检查
- 灯光:白天环影扫过峡谷+数据带面光;轨道阴影期靠数据带照明;夜间发光件Emissive强度3.0
- 边界:效果/白膜/拓扑为程序工程示意渲染,拓扑/UV/碰撞/LOD示意非真实网格禁止照描,建模后回填真数据;尺寸坐标建议冻结值
- 验收:同机位对照设计原图,剪影/配色/标志细节≥80%过关
""")
    with open(os.path.join(base_dir,f"{code}-照书施工步骤.md"),"w") as f:
        f.write(f"# {code} {name} 照书施工步骤\n\n")
        steps=[f"新建场景,单位设为米,原点置于基座中心地面,正面朝南(+Z北)",
        f"按参数卡建包围盒 {wm}×{dm}×{hm}m,锁定尺寸不改",
        "依次建S01-S06子件,每件对照子件文件夹效果-正面定剪影",
        "每子件切侧面视图核对深度,背面视图补检修面,三视图对齐再细化",
        "套材质包三材质,BaseColor/Normal/Roughness/Metallic/Emissive五通道逐一挂载",
        "发光件Emissive强度填3.0,玻璃件透明度填0.55",
        "做LOD1(减面至35%)、LOD2(10%剪影),距离阈值600m/1500m",
        "建碰撞凸包,通道净宽≥3m净高≥3.2m,人物1.8m胶囊体走通验证",
        "UV展开第二通道做光照UV,检查无重叠拉伸",
        "导出FBX/GLB厘米制,命名SM_"+code+"_S01..S06,导入UE5核对朝向与比例尺",
        "同机位叠图对照设计原图,剪影/配色/标志细节≥80%交付,不足返工第3步"]
        for i,st in enumerate(steps,1): f.write(f"{i}. {st}。做完对照样板图{i:02d}号检查。\n")
        f.write("\n边界:本包图为程序工程示意,拓扑/UV/碰撞/LOD示意非真实网格;最后仅光影/材质/棱角手感由建模师微调。\n")
    with open(os.path.join(base_dir,f"{code}-边角规格.md"),"w") as f:
        f.write(f"""# {code} {name} 边角规格

- 倒角:主结构边倒角0.15m,次结构0.05m,发光槽边0.02m
- 板厚:外壳0.3m,隔热层0.12m,检修盖0.06m
- 缝隙:子件接缝0.04m,幕墙分格1.5×3.0m,门缝0.02m
- 耐热:临高温/等离子面材质耐温≥1200°C标注,隔热层朝高温侧
- 排水/积尘:顶面坡度≥3%排尘,檐口滴水线外挑0.2m
- 栏杆:高1.1m,立杆间距≤1.5m;楼梯踏步0.28×0.17m
- 边界:数值建议冻结值,示意非真实网格
""")
    return code
if __name__=="__main__":
    from multiprocessing import Pool
    only=sys.argv[1] if len(sys.argv)>1 else None
    items=[e for e in E if not only or e[0] in only.split(",")]
    with Pool(2) as p:
        for code in p.imap_unordered(element_images,items): print("done",code,flush=True)
