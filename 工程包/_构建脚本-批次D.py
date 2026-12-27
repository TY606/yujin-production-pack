#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""余烬太空线工程包量产批次D:V-03防空车 / V-04补给车 / SP-01太空战场。
仿样板工程包(build_ships.py+main_build.py):同模代码渲染,单物件单图,非拼图裁切。
AI定版图为造型基准;本渲染为工程示意,细节密度低于AI定版图,如实标注。
拓扑/UV为代码低模示意,非真实网格导出,禁止照描。
输出根目录默认 ~/workspace/proactivity/yujin-space/工程包,可用环境变量 YUJIN_OUT 覆盖(暂存构建)。"""
import math, os, random, sys, html
SPACE = os.path.expanduser("~/workspace/proactivity/yujin-space")
sys.path.insert(0, os.path.join(SPACE, "样板工程包"))
from build_ships import *  # box/frustum_x/cyl/disc_x/render/caption_ai/layout原语与配色
import build_ships as bs
from PIL import Image, ImageDraw

OUT = os.environ.get("YUJIN_OUT", os.path.join(SPACE, "工程包"))
TIRE=(18,19,21); TIRE2=(30,31,34); ROCK=(96,84,72); ROCK2=(74,64,56); ROCK3=(122,108,90)
BLUE=(46,110,170); RUST=(170,74,44); CRATE=(58,62,58); CRATE2=(70,66,54)

# 快速渲染(批次B验证):polygon fill/outline分开画,否则PIL逐面全图paste极慢
import random as _rnd
from PIL import Image as _Image, ImageDraw as _Draw, ImageFilter as _Filter
def fast_render(flist,view,mode,caption,path,W=2048,H=1152,stars=False,offset=None):
    if os.path.exists(path) and os.path.getsize(path)>20000: return path
    u=bs.norm(bs.VIEWS[view]["u"]); v=bs.norm(bs.VIEWS[view]["v"])
    to_cam=bs.norm(tuple(-c for c in bs.cross(u,v)))
    if view=="iso": to_cam=bs.norm((0.42,0.78,0.46))
    items=[]
    for verts,color,em,glow in flist:
        if offset: verts=[tuple(p[k]+offset[k] for k in range(3)) for p in verts]
        n=bs.norm(bs.cross(tuple(verts[1][k]-verts[0][k] for k in range(3)),
                         tuple(verts[2][k]-verts[0][k] for k in range(3))))
        if bs.dot(n,to_cam)<=0.005 and not em: continue
        if em and bs.dot(n,to_cam)<=-0.2: continue
        proj=[(bs.dot(p,u),bs.dot(p,v)) for p in verts]
        depth=bs.dot(tuple(sum(p[k] for p in verts)/len(verts) for k in range(3)),to_cam)
        items.append((depth,proj,color,em,glow,n))
    if not items: raise ValueError("empty render "+path)
    xs=[p[0] for _,pr,_,_,_,_ in items for p in pr]; ys=[p[1] for _,pr,_,_,_,_ in items for p in pr]
    minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
    pad=0.07
    scale=min(W*(1-2*pad)/(maxx-minx or 1), H*(1-2*pad-0.06)/(maxy-miny or 1))
    cx=(minx+maxx)/2; cy=(miny+maxy)/2
    def S(p): return ((p[0]-cx)*scale+W/2, (p[1]-cy)*scale+H*0.47)
    # 渐变背景:小图拉伸
    bg=_Image.new("RGB",(1,256))
    for y in range(256):
        t=y/255
        bg.putpixel((0,y),(int(6+14*t),int(9+16*t),int(16+20*t)) if stars else (int(14+10*t),int(17+11*t),int(22+13*t)))
    img=bg.resize((W,H))
    d=_Draw.Draw(img)
    if stars:
        rnd=_rnd.Random(7)
        for i in range(450):
            x,y=rnd.uniform(0,W),rnd.uniform(0,H); r=rnd.choice([1,1,1,2,2,3])
            a=rnd.randint(60,220); d.ellipse([x-r,y-r,x+r,y+r],fill=(a,a,255))
    light=bs.norm((0.45,0.75,0.85))
    items.sort(key=lambda t:t[0])
    glow_pts=[]
    for depth,proj,color,em,glow,n in items:
        pts=[S(p) for p in proj]
        if mode=="white":
            inten=0.55+0.45*max(0,bs.dot(n,light)); g=int(225*inten)
            d.polygon(pts,fill=(g,g,g+4)); d.line(pts+[pts[0]],fill=(90,95,102),width=2)
        elif mode=="topo":
            d.polygon(pts,fill=(34,40,48)); d.line(pts+[pts[0]],fill=(70,200,220),width=2)
            if len(pts)==4:
                d.line([((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2),((pts[3][0]+pts[2][0])/2,(pts[3][1]+pts[2][1])/2)],fill=(160,95,45),width=1)
                d.line([((pts[0][0]+pts[3][0])/2,(pts[0][1]+pts[3][1])/2),((pts[1][0]+pts[2][0])/2,(pts[1][1]+pts[2][1])/2)],fill=(160,95,45),width=1)
        else:
            if em: c=color
            else:
                inten=0.38+0.72*max(0,bs.dot(n,light))+0.12*max(0,n[2])
                c=tuple(min(255,int(ch*inten)) for ch in color)
            d.polygon(pts,fill=c); d.line(pts+[pts[0]],fill=(5,6,8),width=2)
            if glow>0:
                glow_pts.append((sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts),glow*scale))
    if glow_pts and mode=="effect":
        gl=_Image.new("RGBA",img.size,(0,0,0,0)); gd=_Draw.Draw(gl)
        for gx,gy,gr in glow_pts:
            for k in range(5,0,-1):
                r=gr*(0.7+0.55*k); gd.ellipse([gx-r,gy-r,gx+r,gy+r],fill=(255,120,30,11))
        gl=gl.filter(_Filter.GaussianBlur(10))
        img=_Image.alpha_composite(img.convert("RGBA"),gl).convert("RGB")
        d=_Draw.Draw(img)
    d.rectangle([0,H-52,W,H],fill=(5,5,8)); d.rectangle([0,H-52,6,H],fill=ORANGE)
    d.text((22,H-40),caption,font=bs.F(25,True),fill=(240,240,240))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    bs.save_retry(img,path,quality=92)
    return path
render=fast_render


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

# ---------- 通用细节件 ----------
def wheel(cx, cy, cz, r=0.62, w=0.52):
    cyl((cx,cy-w/2,cz),(cx,cy+w/2,cz),r,TIRE,26)
    cyl((cx,cy-w/2-0.03,cz),(cx,cy+w/2+0.03,cz),r*0.54,HULL2,20)
    cyl((cx,cy-w/2-0.07,cz),(cx,cy+w/2+0.07,cz),r*0.22,STEEL,14)
    s = 1 if cy>0 else -1
    for i in range(8):
        a=2*math.pi*i/8
        cyl((cx+r*0.38*math.cos(a),cy+s*(w/2+0.02),cz+r*0.38*math.sin(a)),
            (cx+r*0.38*math.cos(a),cy+s*(w/2+0.10),cz+r*0.38*math.sin(a)),0.045,DARK,8)
    for i in range(18):
        a=2*math.pi*i/18
        box(cx+(r+0.015)*math.cos(a),cy,cz+(r+0.015)*math.sin(a),0.11,w+0.05,0.24,TIRE2,ry=a)
def mudguard(cx, cy, cz, r=0.78):
    for i in range(7):
        a=math.radians(15+i*25)
        box(cx+r*math.cos(a),cy,cz+r*math.sin(a),0.42,0.66,0.07,HULL2,ry=-a+math.pi/2)
def rivets(x0,x1,y,z,n):
    for i in range(n):
        x=x0+(x1-x0)*(i/(n-1) if n>1 else 0)
        box(x,y,z,0.05,0.04,0.05,STEEL)
def plates_side(x0,x1,z0,z1,y,nx,nz,seed=3):
    rnd=random.Random(seed)
    for i in range(nx):
        for j in range(nz):
            cx=x0+(x1-x0)*(i+0.5)/nx; cz=z0+(z1-z0)*(j+0.5)/nz
            box(cx,y,cz,(x1-x0)/nx-0.06,0.05,(z1-z0)/nz-0.06,rnd.choice([HULL,HULL2,HULL3]))
def antenna(x,y,z0,h,r=0.022,tip=True):
    cyl((x,y,z0),(x,y,z0+h),r,STEEL,6)
    box(x,y,z0+0.09,0.16,0.16,0.18,DARK)
    if tip: box(x,y,z0+h+0.03,0.07,0.07,0.07,RED)
def dish(cx,cy,cz,r,tilt_deg=22,color=HULL3):
    t=math.radians(tilt_deg); n=(math.cos(t),0,math.sin(t))
    for rr,off,col in [(r,0,color),(r*0.78,0.05,HULL2),(r*0.55,0.10,HULL3),(r*0.30,0.15,DARK)]:
        p1=tuple((cx,cy,cz)[k]+n[k]*(off-0.07) for k in range(3))
        p2=tuple((cx,cy,cz)[k]+n[k]*(off+0.07) for k in range(3))
        cyl(p1,p2,rr,col,30)
    for i in range(12):  # radial spokes on face
        a=2*math.pi*i/12
        # spoke direction in disc plane: u=( -sin t,0,cos t ), v=(0,1,0)
        u=(-math.sin(t),0,math.cos(t)); v=(0,1,0)
        d=tuple(u[k]*math.cos(a)+v[k]*math.sin(a) for k in range(3))
        c=tuple((cx,cy,cz)[k]+n[k]*0.17 for k in range(3))
        cyl(tuple(c[k]+d[k]*r*0.12 for k in range(3)),tuple(c[k]+d[k]*r*0.96 for k in range(3)),0.028,STEEL,6)
    feed=tuple((cx,cy,cz)[k]+n[k]*(r*0.55) for k in range(3))
    cyl(tuple((cx,cy,cz)[k]+n[k]*0.15 for k in range(3)),feed,0.05,STEEL,8)
    box(feed[0],feed[1],feed[2],0.30,0.30,0.30,DARK)
    box(feed[0]+n[0]*0.18,feed[1],feed[2]+n[2]*0.18,0.12,0.12,0.12,GLOW)
def crate(cx,cy,cz,sx=1.02,sy=1.45,sz=1.25,tag=ORANGE):
    box(cx,cy,cz,sx,sy,sz,CRATE)
    box(cx,cy,cz+sz/2+0.04,sx+0.06,sy+0.06,0.09,CRATE2)          # lid
    for s in(1,-1):
        box(cx,cy+s*(sy/2+0.02),cz-0.18,sx-0.14,0.05,0.10,tag)   # category stripe
        for dx in(-sx/2+0.16,sx/2-0.16):
            box(cx+dx,cy+s*(sy/2+0.03),cz+0.28,0.14,0.06,0.30,DARK)  # latches
            box(cx+dx,cy+s*(sy/2+0.03),cz-sz/2+0.16,0.16,0.06,0.16,STEEL)
        plates_side(cx-sx/2+0.1,cx+sx/2-0.1,cz-0.05,cz+0.42,cy+s*(sy/2+0.015),3,1,seed=int(cx*10)+s)
    for dx in(-sx/2+0.08,sx/2-0.08):
        for dy in(-sy/2+0.08,sy/2-0.08):
            box(cx+dx,cy+dy,cz-sz/2-0.05,0.16,0.16,0.10,DARK)    # feet / twistlock

# ================= V-03 防空车「听雷」 9.4x3.8x4.8 =================
def build_v03():
    M={}
    def mod(name,fn):
        bs.faces=[]; fn(); M[name]=list(bs.faces)
    def m01():  # 驾驶舱与前车体
        frustum_x(2.0,3.0,1.85,2.1, 4.7,2.55,1.45,1.35,HULL)       # nose wedge
        box(2.55,0,2.68,1.7,2.9,0.5,HULL3)                          # cab roof band
        box(3.62,0,2.42,1.25,2.45,0.10,GLASS,ry=math.radians(38))   # windshield
        box(3.62,0,2.42,1.25,0.10,0.13,DARK,ry=math.radians(38))    # center pillar
        for s in(1,-1):
            box(3.05,s*1.47,2.38,1.15,0.07,0.62,GLASS)              # side window
            box(2.35,s*1.47,1.95,0.95,0.06,1.55,HULL2)              # door
            box(2.72,s*1.52,2.02,0.34,0.06,0.07,STEEL)              # handle
            box(4.18,s*1.30,1.62,0.55,0.30,0.34,DARK)               # headlight housing
            box(4.47,s*1.30,1.62,0.06,0.22,0.24,GLOW2)
            box(4.47,s*1.02,1.62,0.06,0.14,0.24,ORANGE)
            cyl((3.85,s*1.45,2.35),(3.95,s*1.85,2.45),0.035,STEEL,6)  # mirror arm
            box(3.95,s*1.90,2.42,0.10,0.07,0.52,DARK)
            box(2.0,s*1.55,0.95,0.85,0.34,0.10,STEEL)               # step
            box(2.0,s*1.55,1.32,0.85,0.30,0.10,STEEL)
            plates_side(1.9,4.3,1.15,1.75,s*1.52,4,1,seed=11+s)
            rivets(2.0,4.4,s*1.53,2.78,9)
        for i in range(4): box(4.72,0,1.05+i*0.20,0.07,1.5,0.11,DARK)  # grille
        box(4.62,0,0.72,0.42,2.5,0.42,HULL2)                        # bumper
        box(4.86,0,0.72,0.08,0.5,0.22,STEEL)                        # tow eye
        box(2.9,0,2.98,1.7,2.2,0.12,HULL2)                          # roof plate
        box(2.2,0.8,3.12,0.55,0.55,0.18,DARK)                       # roof sensor box
        box(2.48,0.8,3.12,0.05,0.34,0.12,GLASS)
    mod("M01",m01)
    def m02():  # 轮式底盘车架
        box(0,0,1.02,9.0,2.5,0.42,HULL2)                            # frame deck
        box(-0.6,0,1.42,6.6,2.95,0.85,HULL)                         # rear hull tub
        box(-0.6,0,1.92,6.6,3.0,0.16,HULL3)                         # deck plate
        for s in(1,-1):
            box(0,s*0.95,0.72,8.6,0.28,0.34,DARK)                   # frame rails
            plates_side(-3.8,2.6,1.15,1.80,s*1.50,7,1,seed=21+s)
            vents(-3.9,s*1.52,1.5,1.1,0.62,n=4)
            box(0.4,s*1.30,0.62,1.7,0.55,0.62,HULL2)                # battery/fuel tank
            cyl((-1.6,s*1.32,0.66),(0.9,s*1.32,0.66),0.30,STEEL,14)
        for x in(3.4,1.6,-2.0,-3.6):                                # axles+suspension
            cyl((x,-1.62,0.62),(x,1.62,0.62),0.17,DARK,12)
            for s in(1,-1):
                box(x,s*1.18,0.95,0.55,0.5,0.55,HULL2)
                cyl((x-0.35,s*0.9,1.15),(x,s*1.45,0.68),0.07,STEEL,8)
        box(-4.55,0,1.35,0.3,2.7,1.15,HULL2)                        # rear plate
        for s in(1,-1):
            box(-4.72,s*1.05,1.55,0.07,0.42,0.26,RED)
            box(-4.72,s*1.05,1.18,0.07,0.42,0.18,ORANGE)
    mod("M02",m02)
    def m03():  # 车轮组 8轮
        for x in(3.4,1.6,-2.0,-3.6):
            for s in(1,-1):
                wheel(x,s*1.62,0.62,0.62,0.52)
                mudguard(x,s*1.62,0.62)
    mod("M03",m03)
    def m04():  # 折叠雷达盘
        dish(-1.85,0,3.62,1.32,22)
        cyl((-2.35,0,3.28),(-2.05,0,3.42),0.34,DARK,16)            # back hub
        for s in(1,-1):
            cyl((-2.30,s*0.55,3.15),(-2.05,s*0.95,3.85),0.07,STEEL,8)  # back braces
            box(-2.42,s*0.72,3.55,0.42,0.30,0.55,HULL2)             # drive boxes
    mod("M04",m04)
    def m05():  # 雷达折叠臂与转台
        cyl((-1.85,0,1.95),(-1.85,0,2.30),0.95,HULL2,22)           # turntable
        cyl((-1.85,0,2.30),(-1.85,0,2.48),0.80,STEEL,22)
        for s in(1,-1):
            box(-2.05,s*0.52,2.95,0.55,0.24,1.15,HULL3,ry=math.radians(-14))  # folding arms
            cyl((-2.18,s*0.66,3.42),(-2.18,s*0.38,3.42),0.17,DARK,14)  # hinge pin
            cyl((-1.55,s*0.40,2.30),(-2.05,s*0.52,3.05),0.085,STEEL,10) # hydraulic ram
            cyl((-1.55,s*0.40,2.30),(-1.80,s*0.47,2.72),0.13,HULL2,10)
        box(-1.85,0,2.62,0.8,0.85,0.5,HULL2)                        # gearbox
        for i in range(8):
            a=2*math.pi*i/8
            box(-1.85+0.88*math.cos(a),0.88*math.sin(a),2.12,0.14,0.14,0.2,ORANGE)
    mod("M05",m05)
    def m06():  # 四联防空炮塔
        cyl((0.75,0,1.95),(0.75,0,2.28),0.92,HULL2,22)
        box(0.75,0,2.62,1.85,1.85,0.72,HULL3)
        box(1.45,0,2.72,0.75,1.5,0.62,HULL2)
        box(0.05,0,2.55,0.7,1.6,0.85,HULL2)                         # ammo box rear
        for i,yy in enumerate((-0.54,-0.18,0.18,0.54)):
            e=math.radians(52)
            p1=(1.55,yy,2.85); p2=(1.55+2.55*math.cos(e),yy,2.85+2.55*math.sin(e))
            cyl(p1,p2,0.075,DARK,12)
            cyl((p1[0]+0.5*math.cos(e),yy,p1[2]+0.5*math.sin(e)),
                (p1[0]+1.05*math.cos(e),yy,p1[2]+1.05*math.sin(e)),0.115,STEEL,12)  # recoil sleeve
            cyl((p2[0]-0.34*math.cos(e),yy,p2[2]-0.34*math.sin(e)),p2,0.105,HULL2,12)  # muzzle brake
            box(1.62,yy,2.80,0.4,0.26,0.4,DARK)                     # breech
        box(1.15,0.78,3.12,0.55,0.34,0.34,DARK)                     # electro-optic sight
        box(1.45,0.78,3.12,0.05,0.22,0.22,GLASS)
        box(0.75,0.96,2.62,1.2,0.05,0.22,ORANGE); box(0.75,-0.96,2.62,1.2,0.05,0.22,ORANGE)
        for s in(1,-1): vents(0.1,s*0.83,2.55,0.55,0.6,n=4)
    mod("M06",m06)
    def m07():  # 导弹箱组 8联(两侧各4)
        for s in(1,-1):
            box(-3.55,s*1.68,2.18,1.95,0.42,1.05,HULL2)
            for i in range(4):
                dx=-4.22+(i%2)*1.05; dz=1.93+(i//2)*0.52
                cyl((dx,s*1.86,dz),(dx,s*1.97,dz),0.215,DARK,18)   # tube cap
                cyl((dx,s*1.90,dz),(dx,s*1.99,dz),0.13,HULL3,14)
                box(dx,s*2.0,dz,0.12,0.03,0.12,ORANGE)
            box(-3.55,s*1.91,2.62,1.8,0.05,0.14,ORANGE)
            for dx in(-4.3,-2.8): box(dx,s*1.55,1.55,0.18,0.3,0.35,STEEL)  # mounts
    mod("M07",m07)
    def m08():  # 天线阵列 8天线
        specs=[(3.9,1.05,2.95,2.5),(3.9,-1.05,2.95,1.9),(2.55,1.25,2.95,1.55),(2.55,-1.25,2.95,2.15),
               (1.75,1.30,1.95,1.35),(1.75,-1.30,1.95,1.7),(-4.25,1.15,1.95,1.45),(-4.25,-1.15,1.95,1.15)]
        for x,y,z,h in specs: antenna(x,y,z,h)
        # small IFF radar bar on mast (cab rear)
        cyl((1.95,0,1.95),(1.95,0,3.05),0.06,STEEL,8)
        box(1.95,0,3.18,0.16,1.15,0.30,DARK)
        box(2.04,0,3.18,0.04,0.95,0.18,GLASS)
        for s in(1,-1):
            cyl((1.95,s*0.4,2.1),(1.55,s*0.95,1.95),0.03,STEEL,6)
            box(-4.35,s*0.55,2.05,0.4,0.4,0.28,DARK)                # decoy launcher
            for i in range(3):
                cyl((-4.48,s*0.55-0.11+i*0.11,2.16),(-4.62,s*0.55-0.11+i*0.11,2.30),0.045,STEEL,8)
    mod("M08",m08)
    def m09():  # 再装填货箱位x2+侧储物
        for s in(1,-1):
            crate(-1.15,s*1.18,1.62,1.35,0.62,0.95,tag=ORANGE)     # reload crate x2 (one per side)
            box(0.15,s*1.58,1.45,1.15,0.34,0.85,HULL2)              # tool box
            box(0.15,s*1.77,1.62,0.9,0.04,0.10,STEEL)
            cyl((1.05,s*1.62,1.35),(1.05,s*1.62,1.95),0.11,RED,12) # extinguisher
            box(-2.95,s*1.58,1.30,0.75,0.34,0.55,HULL3)             # jerry cans rack
            for i in range(3): box(-3.18+i*0.24,s*1.62,1.30,0.18,0.26,0.48,CRATE2)
            # shovel / tool silhouette on side
            cyl((-0.55,s*1.78,1.15),(-0.30,s*1.78,1.80),0.03,STEEL,6)
            box(-0.60,s*1.78,1.08,0.20,0.04,0.26,DARK)
    mod("M09",m09)
    def m10():  # 装甲板与裙板组
        for s in(1,-1):
            for i in range(5):
                box(-3.6+i*1.55,s*1.56,1.62,1.42,0.09,0.72,HULL3 if i%2 else HULL2)
            box(0,s*1.72,1.28,8.4,0.10,0.34,HULL2)                  # side skirt
            box(3.9,s*1.35,1.15,1.3,0.10,0.9,HULL3,ry=math.radians(18))
            for x in(3.4,1.6,-2.0,-3.6): mudguard(x,s*1.66,0.62,0.84)
        box(-0.6,0,2.02,5.6,2.7,0.10,HULL2)                         # deck armor
        box(2.9,0,3.02,2.3,2.6,0.09,HULL3)                          # cab roof armor
    mod("M10",m10)
    def m11():  # A 警示涂装贴图组
        for s in(1,-1):
            box(3.55,s*1.56,1.85,1.5,0.04,0.16,ORANGE,ry=math.radians(-32))  # cab chevron
            box(3.15,s*1.56,1.45,1.1,0.04,0.16,ORANGE,ry=math.radians(32))
            box(-0.6,s*1.63,1.95,6.2,0.04,0.14,ORANGE)
            box(0.75,s*0.99,2.62,0.5,0.04,0.5,ORANGE)               # turret insignia plate
            box(0.75,s*1.02,2.62,0.28,0.03,0.28,DARK)
            for i in range(6): box(-4.35+i*0.34,s*1.79,1.28,0.18,0.04,0.30,ORANGE)
    mod("M11",m11)
    def m12():  # A 玻璃灯光贴图组
        box(3.63,0,2.43,1.27,2.47,0.06,GLASS,ry=math.radians(38))
        for s in(1,-1):
            box(3.05,s*1.52,2.38,1.17,0.05,0.64,GLASS)
            box(4.50,s*1.30,1.62,0.05,0.24,0.26,GLOW2)
            box(4.50,s*1.02,1.62,0.05,0.16,0.26,ORANGE)
            box(-4.74,s*1.05,1.55,0.05,0.44,0.28,RED)
            for i in range(5): box(-3.4+i*1.7,s*1.80,1.28,0.22,0.04,0.12,GLOW)
            box(1.46,s*0.78,3.12,0.05,0.24,0.24,GLASS)
    mod("M12",m12)
    return M

# ================= V-04 补给车「粮道」 11.5x3.4x3.6 =================
def build_v04():
    M={}
    def mod(name,fn):
        bs.faces=[]; fn(); M[name]=list(bs.faces)
    def m01():  # 装甲驾驶舱
        frustum_x(3.1,3.05,1.95,2.25, 5.75,2.7,1.55,1.5,HULL)
        box(3.7,0,2.92,1.8,2.95,0.42,HULL3)
        box(4.95,0,2.58,1.3,2.5,0.10,GLASS,ry=math.radians(40))
        box(4.95,0,2.58,1.3,0.10,0.13,DARK,ry=math.radians(40))
        for s in(1,-1):
            box(4.35,s*1.50,2.52,1.2,0.07,0.66,GLASS)
            for i in range(4): box(3.95+i*0.28,s*1.56,2.52,0.05,0.04,0.66,STEEL)  # window guard bars
            box(3.55,s*1.50,2.05,0.95,0.06,1.6,HULL2)               # door
            box(3.88,s*1.55,2.12,0.34,0.06,0.07,STEEL)
            box(5.42,s*1.22,1.72,0.5,0.42,0.36,DARK)
            box(5.68,s*1.22,1.72,0.06,0.32,0.26,GLOW2)
            box(5.68,s*0.88,1.72,0.06,0.16,0.26,ORANGE)
            cyl((5.05,s*1.48,2.5),(5.15,s*1.88,2.6),0.035,STEEL,6)
            box(5.15,s*1.93,2.56,0.10,0.07,0.55,DARK)
            box(3.35,s*1.58,0.92,0.9,0.36,0.10,STEEL)
            box(3.35,s*1.58,1.30,0.9,0.32,0.10,STEEL)
            box(3.35,s*1.58,1.68,0.9,0.28,0.10,STEEL)
            plates_side(3.2,5.5,1.2,1.85,s*1.55,4,1,seed=31+s)
            rivets(3.3,5.6,s*1.56,2.95,9)
            box(4.05,s*1.05,3.18,0.5,0.4,0.16,DARK)                 # roof work light
            box(4.32,s*1.05,3.18,0.05,0.3,0.11,GLOW2)
        for i in range(5): box(5.77,0,1.12+i*0.19,0.07,1.35,0.11,DARK)
        box(4.05,0,3.16,2.2,2.5,0.12,HULL2)
    mod("M01",m01)
    def m02():  # 长车体车架底盘
        box(-0.4,0,1.18,10.6,2.6,0.40,HULL2)                        # main frame deck
        box(4.2,0,1.02,3.2,2.9,0.75,HULL)                           # cab underbody
        for s in(1,-1):
            box(-0.4,s*0.95,0.82,10.4,0.28,0.36,DARK)
            box(-2.2,s*1.45,1.30,6.9,0.22,0.55,HULL3)               # cargo side rail beam
        for i in range(9): box(-5.3+i*0.85,0,1.42,0.18,2.9,0.14,STEEL)  # cross members
        for x in(4.3,2.55,-3.15,-4.75):
            cyl((x,-1.42,0.65),(x,1.42,0.65),0.18,DARK,12)
            for s in(1,-1):
                box(x,s*1.05,1.0,0.6,0.55,0.6,HULL2)
                cyl((x-0.4,s*0.8,1.25),(x,s*1.3,0.72),0.075,STEEL,8)
                cyl((x+0.4,s*0.8,1.25),(x,s*1.3,0.72),0.06,HULL3,8)
        cyl((-4.9,0,0.85),(2.2,0,0.85),0.14,STEEL,10)               # driveshaft
        box(0.6,0,0.78,1.4,1.1,0.65,HULL2)                          # transfer case
        box(-5.62,0,1.45,0.26,2.9,1.5,HULL2)                        # rear frame
        for s in(1,-1):
            box(-5.77,s*1.15,1.85,0.07,0.4,0.5,RED)
            box(-5.77,s*1.15,1.30,0.07,0.4,0.24,ORANGE)
    mod("M02",m02)
    def m03():
        for x in(4.3,2.55,-3.15,-4.75):
            for s in(1,-1):
                wheel(x,s*1.42,0.65,0.65,0.52)
                mudguard(x,s*1.42,0.65,0.82)
    mod("M03",m03)
    def m04():  # 货台与货箱位框架
        box(-2.15,0,1.52,6.9,3.15,0.16,HULL3)                       # cargo deck
        for s in(1,-1):
            box(-2.15,s*1.60,1.78,6.9,0.10,0.42,HULL2)              # side guard rail
            for i in range(7):
                x=-5.35+i*1.07
                box(x,s*1.60,2.05,0.12,0.12,0.95,STEEL)             # stanchions
                box(x,s*1.38,1.66,0.20,0.20,0.14,ORANGE)            # twistlocks
            box(1.18,s*1.30,2.35,0.16,0.5,1.85,HULL2)               # front bulkhead posts
        box(1.18,0,3.22,0.16,3.1,0.18,HULL2)                        # bulkhead top bar
        for i in range(5): box(1.18,-1.2+i*0.6,2.35,0.10,0.14,1.7,STEEL)
        for i in range(6): box(-4.82+i*1.07,0,1.63,0.9,2.9,0.05,DARK)  # deck slots
    mod("M04",m04)
    def m05():  # 标准货箱x12 (6排x2列)
        tags=[ORANGE,(70,150,220),(200,60,50),(90,180,110)]  # 弹药/燃料/医疗/维修
        for i in range(6):
            for j,s in enumerate((1,-1)):
                crate(-4.82+i*1.07, s*0.78, 2.32, 1.02,1.48,1.28, tag=tags[(i+j)%4])
    mod("M05",m05)
    def m06():  # 遥控机枪站
        cyl((4.05,0,3.16),(4.05,0,3.38),0.42,HULL2,18)
        box(4.05,0,3.52,0.85,0.62,0.34,HULL3)
        box(3.68,0.38,3.55,0.55,0.30,0.42,DARK)                     # ammo box
        box(4.42,-0.36,3.58,0.42,0.26,0.30,DARK)                    # sight unit
        box(4.65,-0.36,3.58,0.05,0.17,0.19,GLASS)
        cyl((4.45,0,3.56),(5.95,0,3.60),0.045,DARK,10)             # barrel
        cyl((4.45,0,3.56),(4.95,0,3.57),0.085,HULL2,10)
        cyl((5.72,0,3.595),(5.95,0,3.60),0.065,STEEL,10)
        for s in(1,-1):
            box(4.05,s*0.38,3.38,0.6,0.14,0.3,HULL2)
            cyl((3.75,s*0.30,3.30),(4.30,s*0.30,3.48),0.04,STEEL,8)
        box(4.05,0.34,3.52,0.6,0.04,0.14,ORANGE)
    mod("M06",m06)
    def m07():  # 尾部装卸坡道
        box(-5.95,0,1.05,1.15,2.75,0.14,HULL3,ry=math.radians(24))  # ramp plate lowered
        for i in range(6):
            t=i/5; box(-5.55-t*0.95,0,1.42-t*0.72,0.16,2.55,0.06,DARK,ry=math.radians(24))
        for s in(1,-1):
            box(-5.95,s*1.42,1.12,1.15,0.10,0.30,HULL2,ry=math.radians(24))
            cyl((-5.45,s*1.35,1.52),(-5.45,s*0.95,1.52),0.11,STEEL,12)  # hinge
            cyl((-5.35,s*1.45,2.45),(-6.15,s*1.45,1.30),0.045,STEEL,8)  # lift cable
            box(-5.68,s*1.30,2.15,0.14,0.30,1.35,HULL2)             # rear posts
            for i in range(4): box(-5.77,s*1.30,1.70+i*0.32,0.05,0.22,0.18,ORANGE)
        box(-5.68,0,2.86,0.14,2.9,0.16,HULL2)
    mod("M07",m07)
    def m08():  # 侧储物/油箱/工具箱组
        for s in(1,-1):
            cyl((-0.55,s*1.28,0.78),(1.15,s*1.28,0.78),0.34,STEEL,16)  # fuel tank
            box(0.3,s*1.58,0.78,1.5,0.08,0.5,HULL2)
            box(-1.85,s*1.32,0.82,1.25,0.55,0.72,HULL2)             # tool box
            box(-1.85,s*1.62,1.02,1.0,0.04,0.10,STEEL)
            box(1.75,s*1.32,0.85,0.8,0.55,0.8,HULL3)                # battery box
            cyl((2.55,s*1.55,1.55),(2.55,s*1.55,2.1),0.10,RED,12)   # extinguisher
            for i in range(7): box(-2.6+i*0.62,s*1.66,0.48,0.34,0.05,0.22,ORANGE)  # hazard skirt
            box(-0.4,s*1.64,0.48,4.6,0.06,0.30,DARK)
    mod("M08",m08)
    def m09():  # 装甲板与裙板组
        for s in(1,-1):
            for i in range(3): box(3.6+i*0.95,s*1.58,2.0,0.86,0.09,1.5,HULL3 if i%2 else HULL2)
            box(-2.15,s*1.66,1.30,6.8,0.09,0.42,HULL2)
            for x in(4.3,2.55,-3.15,-4.75): mudguard(x,s*1.46,0.65,0.88)
            box(5.35,s*1.30,1.05,0.9,0.10,0.95,HULL3,ry=math.radians(16))
        box(4.05,0,3.24,2.4,2.7,0.09,HULL2)
        box(1.05,0,2.5,0.12,3.0,1.9,HULL3)                          # cab rear armor
    mod("M09",m09)
    def m10():  # 天线传感器与排气散热组
        antenna(3.35,1.25,3.16,1.5); antenna(3.35,-1.25,3.16,1.1)
        antenna(1.35,1.45,1.95,1.25); antenna(-5.45,-1.35,1.95,0.95)
        box(4.75,0.9,3.28,0.42,0.42,0.20,DARK)                      # GPS/sensor dome base
        cyl((4.75,0.9,3.38),(4.75,0.9,3.55),0.17,HULL3,14)
        cyl((1.45,-1.35,1.4),(1.45,-1.35,3.05),0.11,STEEL,12)       # exhaust stack
        cyl((1.45,-1.35,3.05),(1.30,-1.35,3.22),0.12,DARK,12)
        for i in range(4): box(1.45,-1.35,1.75+i*0.32,0.30,0.30,0.07,HULL2)
        for s in(1,-1):
            vents(2.05,s*1.58,1.95,0.85,0.95,n=5)                   # radiator vents
            box(-5.55,s*0.7,2.95,0.3,0.35,0.22,DARK)                # rear work light
            box(-5.72,s*0.7,2.95,0.05,0.26,0.15,GLOW2)
    mod("M10",m10)
    def m11():  # A 警示涂装
        for s in(1,-1):
            box(4.55,s*1.63,1.95,1.9,0.04,0.15,ORANGE)
            box(4.55,s*1.63,1.78,1.9,0.04,0.08,ORANGE)
            box(-2.15,s*1.72,1.52,6.7,0.04,0.16,ORANGE)
            for i in range(8): box(5.15+i*0.001,s*1.35,0.95,0.01,0.01,0.01,ORANGE)
            for i in range(5): box(5.55,s*(0.55+i*0.28),0.92,0.28,0.16,0.30,ORANGE,rz=0)
            box(3.55,s*1.66,2.45,0.5,0.04,0.5,ORANGE)
            box(3.55,s*1.69,2.45,0.28,0.03,0.28,DARK)
    mod("M11",m11)
    def m12():  # A 玻璃灯光
        box(4.96,0,2.59,1.32,2.52,0.06,GLASS,ry=math.radians(40))
        for s in(1,-1):
            box(4.35,s*1.56,2.52,1.22,0.05,0.68,GLASS)
            box(5.71,s*1.22,1.72,0.05,0.34,0.28,GLOW2)
            box(5.71,s*0.88,1.72,0.05,0.18,0.28,ORANGE)
            box(-5.80,s*1.15,1.85,0.05,0.42,0.52,RED)
            for i in range(6): box(-5.0+i*1.15,s*1.73,1.30,0.24,0.04,0.12,GLOW)
            box(4.66,s*0.36,3.58,0.05,0.19,0.21,GLASS)
    mod("M12",m12)
    return M

# ================= SP-01 太空战场 12元素组 =================
def rock(cx,cy,cz,r,seed=1):
    rnd=random.Random(seed)
    for i in range(7):
        dx,dy,dz=[rnd.uniform(-0.45,0.45)*r for _ in range(3)]
        s=r*rnd.uniform(0.75,1.25)
        box(cx+dx,cy+dy,cz+dz,s,s*rnd.uniform(0.7,1.0),s*rnd.uniform(0.65,0.95),
            rnd.choice([ROCK,ROCK2,ROCK3]),ry=rnd.uniform(-0.6,0.6),rz=rnd.uniform(-0.6,0.6))
    for i in range(5):  # crater / ore glints
        box(cx+rnd.uniform(-.5,.5)*r,cy+rnd.uniform(-.5,.5)*r,cz+r*0.48,0.16*r,0.16*r,0.08*r,
            rnd.choice([DARK,ORANGE,STEEL]),ry=rnd.uniform(-.5,.5))
def mini_fighter(cx,cy,cz,scale=1.0,team=BLUE,rz=0):
    # simplified space fighter, nose +x (rz rotation applied approx via offset only for rz=0 use)
    frustum_x(cx-6*scale,4.5*scale,cz,2.2*scale,cx+7*scale,1.2*scale,cz,1.2*scale,HULL)
    box(cx-1*scale,cy,cz+0.4*scale,6*scale,11*scale,0.5*scale,HULL2)
    box(cx-1*scale,cy+5.2*scale,cz+0.4*scale,3.5*scale,0.8*scale,0.6*scale,team)
    box(cx-1*scale,cy-5.2*scale,cz+0.4*scale,3.5*scale,0.8*scale,0.6*scale,team)
    box(cx+2.5*scale,cy,cz+1.1*scale,3.2*scale,2.0*scale,1.0*scale,GLASS)
    for s in(1,-1):
        cyl((cx-7*scale,cy+s*1.6*scale,cz),(cx-4.5*scale,cy+s*1.6*scale,cz),0.85*scale,DARK,12)
        disc_x(cx-7.1*scale,cy+s*1.6*scale,cz,0.65*scale)
        cyl((cx+3*scale,cy+s*4.6*scale,cz+0.2*scale),(cx+6.5*scale,cy+s*4.6*scale,cz+0.2*scale),0.22*scale,DARK,8)
        box(cx-5*scale,cy+s*2.8*scale,cz+1.6*scale,2.6*scale,0.4*scale,2.4*scale,team)
def mini_capital(cx,cy,cz,scale=1.0,team=BLUE):
    frustum_x(cx-40*scale,26*scale,cz,18*scale,cx+55*scale,7*scale,cz-2*scale,8*scale,HULL)
    box(cx-18*scale,cy,cz+14*scale,26*scale,20*scale,9*scale,HULL2)
    box(cx-2*scale,cy,cz+12.5*scale,10*scale,24*scale,3*scale,team)
    for dx in(28,8,-12):
        cyl((cx+dx*scale,cy,cz+9*scale),(cx+dx*scale,cy,cz+12*scale),5*scale,HULL2,14)
        for s in(1,-1):
            cyl((cx+(dx+4)*scale,cy+s*2*scale,cz+12.5*scale),(cx+(dx+17)*scale,cy+s*2*scale,cz+13*scale),0.7*scale,DARK,8)
    for s in(1,-1):
        box(cx-8*scale,cy+s*19*scale,cz,42*scale,9*scale,13*scale,HULL2)
        box(cx-8*scale,cy+s*24*scale,cz+1*scale,34*scale,1.2*scale,8*scale,(58,44,30))
        for cz2 in(5,-5):
            cyl((cx-46*scale,cy+s*8*scale,cz+cz2*scale),(cx-40*scale,cy+s*8*scale,cz+cz2*scale),4.2*scale,DARK,16)
            disc_x(cx-46.2*scale,cy+s*8*scale,cz+cz2*scale,3.4*scale)
    antenna(cx-18*scale,cy,cz+18*scale,12*scale,0.25*scale)

def build_sp():
    M={}
    def mod(name,fn):
        bs.faces=[]; fn(); M[name]=list(bs.faces)
    def e01():  # A 采矿站
        cyl((0,0,-4),(0,0,2),46,HULL2,28)                          # platform
        cyl((0,0,2),(0,0,4),40,HULL3,28)
        for i in range(16):
            a=2*math.pi*i/16
            box(43*math.cos(a),43*math.sin(a),3,5,2,2.2,ORANGE if i%2 else DARK,rz=a)
            box(34*math.cos(a),34*math.sin(a),5,2.2,2.2,1.2,GLOW)
        # drill tower truss
        for dx,dy in[(-9,-9),(9,-9),(9,9),(-9,9)]:
            cyl((-18+dx,dy,4),(-18+dx*0.35,dy*0.35,52),1.1,STEEL,8)
        for z in(16,30,44):
            t=1-(z-4)/48*0.65
            for s in(1,-1):
                box(-18,s*9*t,z,18*t,0.8,0.8,HULL3); box(-18+9*t*s,0,z,0.8,18*t,0.8,HULL3)
        box(-18,0,55,11,11,6,HULL2)
        cyl((-18,0,52),(-18,0,14),2.6,DARK,14)                      # drill string
        cyl((-18,0,14),(-18,0,6),3.6,STEEL,10)
        box(-18,0,4.5,7,7,2.5,ORANGE)
        # conveyor to ore tanks
        box(8,14,20,52,5,3.5,HULL2,ry=math.radians(-16))
        for i in range(7): box(-12+i*7.5,14,14.5+i*2.05,3.2,4.2,1.6,ROCK3)
        for i,(tx,ty) in enumerate([(28,-16),(28,2),(28,20)]):
            cyl((tx,ty,4),(tx,ty,26),8.5,HULL3,20)
            cyl((tx,ty,26),(tx,ty,29),6.5,HULL2,20)
            box(tx,ty+8.7,16,9,0.8,2.2,ORANGE)
            cyl((tx-8,ty,10),(tx-16,ty,10),1.2,STEEL,10)
        box(2,-26,10,30,14,12,HULL)                                 # control / habitat
        for i in range(6): box(-8+i*4.2,-33.3,12,2.4,0.7,1.8,GLOW2)
        box(2,-26,17.5,24,10,3,HULL2)
        antenna(2,-26,19,17,0.3)
        # repair pad + crane
        cyl((-2,30,4),(-2,30,6),15,DARK,24)
        cyl((-2,30,6),(-2,30,6.6),12,HULL3,24)
        cyl((14,32,4),(14,32,34),1.5,STEEL,10)
        box(2,32,34,30,2.2,2.2,HULL3); box(-8,32,29,3,3,8,DARK)
        rock(-38,-30,-12,15,seed=41); rock(40,34,-16,11,seed=42)
    mod("E01",e01)
    def e02():  # B 通信中继
        box(0,0,-16,44,30,12,HULL2)                                 # base hull
        box(0,0,-8,36,24,5,HULL3)
        for i in range(8): box(-16+i*4.6,15.4,-14,2.6,0.7,2,GLOW2)
        for dx,dy in[(-8,-8),(8,-8),(8,8),(-8,8)]:                  # truss mast
            cyl((dx,dy,-6),(dx*0.22,dy*0.22,58),0.95,STEEL,8)
        for z in(8,24,40,54):
            t=1-(z+6)/64*0.78
            for s in(1,-1):
                box(0,s*8*t,z,16*t,0.7,0.7,HULL3); box(8*t*s,0,z,0.7,16*t,0.7,HULL3)
        dish(10,0,66,17,26)
        cyl((0,0,58),(4,0,63),2.2,DARK,12)
        for i,(dx,dy,h) in enumerate([(-14,-10,30),(-14,10,24),(14,-12,26),(16,12,34),(-20,0,20)]):
            antenna(dx,dy,-6,h,0.28)
        box(0,0,34,9,9,7,HULL)                                      # relay cabin on mast
        box(4.8,0,34,0.7,6,3,GLASS)
        for s in(1,-1):                                             # solar wings
            box(-26,s*30,-2,34,26,0.9,(24,44,84))
            for i in range(5): box(-40+i*7,s*30,-1.4,0.6,25,0.5,STEEL)
            cyl((-12,s*12,-4),(-20,s*20,-3),1.0,STEEL,8)
            box(20,s*17,-12,12,7,9,HULL3)                           # equipment pods
            vents(20,s*20.8,-12,8,5,n=4)
        box(0,0,78,1.2,1.2,7,STEEL); box(0,0,82,3,3,3,RED)
        for i in range(6): box(-18+i*7.2,-15.4,-10,3,0.7,1.6,ORANGE)
    mod("E02",e02)
    def e03():  # C 中央轨道站 环径480m
        R=240
        for i in range(28):
            a=2*math.pi*i/28
            cx,cy=R*math.cos(a),R*math.sin(a)
            box(cx,cy,0,58,34,30,HULL if i%2 else HULL2,rz=a+math.pi/2)
            box(cx*1.075,cy*1.075,10,50,3,7,ORANGE if i%3==0 else HULL3,rz=a+math.pi/2)
            for j in range(3):
                aa=a+(j-1)*0.055
                box((R+17.5)*math.cos(aa),(R+17.5)*math.sin(aa),-6,4.5,1.2,3,GLOW2,rz=aa+math.pi/2)
        cyl((0,0,-95),(0,0,95),26,HULL2,24)                         # axis tower
        cyl((0,0,95),(0,0,125),15,HULL3,20)
        box(0,0,132,34,34,13,HULL)                                  # command deck
        for s in(1,-1):
            box(17.4*s,0,132,1.2,26,6,GLASS); box(0,17.4*s,132,26,1.2,6,GLASS)
        antenna(0,0,139,42,0.8)
        for i in range(4):
            a=math.pi/4+i*math.pi/2
            box(125*math.cos(a),125*math.sin(a),0,205,11,11,HULL3,rz=a)   # spokes
            box(125*math.cos(a),125*math.sin(a),8,190,3,3,ORANGE,rz=a)
        for s in(1,-1):                                             # solar wings on axis
            box(0,s*88,-72,95,62,2,(24,44,84))
            for i in range(6): box(-40+i*16,s*88,-70.8,1,60,1,STEEL)
            cyl((0,s*26,-72),(0,s*58,-72),3,STEEL,10)
        for i in range(6):                                          # dock arms + hangar mouths
            a=i*math.pi/3+0.3
            box((R+38)*math.cos(a),(R+38)*math.sin(a),0,58,9,9,HULL3,rz=a)
            box((R+68)*math.cos(a),(R+68)*math.sin(a),0,10,20,16,DARK,rz=a)
            box((R+73)*math.cos(a),(R+73)*math.sin(a),0,2,15,11,(120,80,40),rz=a)
        for i in range(10):                                         # radiator fins
            a=2*math.pi*i/10+0.15
            box(52*math.cos(a),52*math.sin(a),-58,44,1.6,34,(70,36,28),rz=a)
        mini_capital(R+118,40,0,0.85,BLUE)                          # docked ship scale ref
        for i in range(8):
            a=2*math.pi*i/8
            box((R-24)*math.cos(a),(R-24)*math.sin(a),22,14,14,12,HULL2,rz=a)  # PD turrets base
    mod("E03",e03)
    def e04():  # D 小行星要塞
        rock(0,0,0,58,seed=71); rock(-42,26,-14,34,seed=72); rock(44,-24,-10,30,seed=73)
        rock(18,38,22,24,seed=74); rock(-30,-38,16,22,seed=75)
        # embedded turret clusters
        for (tx,ty,tz,ang) in [(46,18,26,-0.5),(30,-44,18,0.7),(-50,-8,30,2.6),(-14,50,34,1.4),(8,6,58,0.2)]:
            cyl((tx,ty,tz-6),(tx,ty,tz+2),10,HULL2,16)
            box(tx,ty,tz+6,20,15,8,HULL3,rz=ang)
            for s in(1,-1):
                dx,dy=math.cos(ang),math.sin(ang)
                cyl((tx+8*dx-s*3.5*dy,ty+8*dy+s*3.5*dx,tz+7),
                    (tx+34*dx-s*3.5*dy,ty+34*dy+s*3.5*dx,tz+11),1.25,DARK,10)
            box(tx,ty,tz+11,8,9,3,ORANGE,rz=ang)
        box(52,34,-18,34,22,18,HULL2)                               # hangar slit block
        box(69.5,34,-18,2,17,11,(120,80,40))
        for i in range(5): box(70.8,28+i*3.2,-11,1,1.8,1.8,GLOW)
        cyl((-56,30,6),(-72,42,12),7,DARK,16)                       # airlock tunnel
        cyl((-72,42,12),(-76,45,13),8.5,STEEL,16)
        antenna(-6,-14,52,36,0.45); antenna(24,20,48,26,0.35)
        dish(-38,44,38,11,30)
        for i in range(9):
            a=2*math.pi*i/9
            box(62*math.cos(a),62*math.sin(a),-34,7,7,5,GLOW if i%3 else RED,rz=a)
        for i in range(6): crate(-24+i*9,-52,-30,7.5,7.5,7,tag=ORANGE)
    mod("E04",e04)
    def e05():  # E 燃料补给坞
        box(0,0,-14,96,34,14,HULL2)
        box(0,0,-5,84,28,5,HULL3)
        for i,(tx,ty) in enumerate([(-32,-26),(-10,-28),(12,-26),(-32,26),(-10,28),(12,26)]):
            cyl((tx-13,ty,8),(tx+13,ty,8),9.5,HULL3,20)             # horizontal fuel tanks
            cyl((tx-14.5,ty,8),(tx-13,ty,8),7.5,ORANGE,18)
            cyl((tx+13,ty,8),(tx+14.5,ty,8),7.5,HULL2,18)
            box(tx,ty,18.2,16,3,1.6,ORANGE)
            cyl((tx,ty,0),(tx,ty,-6),1.6,STEEL,10)
        for s in(1,-1):                                             # docking arms
            box(52,s*22,4,42,7,7,HULL3)
            box(74,s*22,4,9,15,15,DARK)
            box(79,s*22,4,2,11,10,(120,80,40))
            for i in range(4): box(40+i*10,s*26.2,8,3,1,2.4,GLOW)
            cyl((30,s*14,-2),(44,s*20,2),1.5,STEEL,10)              # fuel pipes
            cyl((-38,s*14,-2),(-24,s*22,4),1.5,STEEL,10)
        box(-42,0,6,20,20,17,HULL)                                  # control tower
        box(-42,0,16.5,15,15,4,HULL2)
        for s in(1,-1): box(-42,s*10.3,9,13,0.8,4.5,GLASS)
        antenna(-42,0,18.5,24,0.4)
        for i in range(8): box(-38+i*10.5,17.4,-10,4,0.8,2.2,GLOW2)
        for i in range(6): crate(-30+i*11,0,-24,9,9,8,tag=(70,150,220))
        mini_capital(96,-34,10,0.55,RUST)                           # tanker/ship ref
        for i in range(10):
            box(-44+i*9.6,-17.4,-18,4.4,0.8,2.6,ORANGE if i%2 else DARK)
    mod("E05",e05)
    def e06():  # 小行星带掩体
        rnd=random.Random(606)
        for i in range(16):
            x=-190+i*25+rnd.uniform(-7,7)
            y=rnd.uniform(-46,46); z=rnd.uniform(-34,34)
            if abs(x)<26: y+= 62 if y>=0 else -62                   # central gap / tunnel
            r=rnd.choice([13,17,22,28,36])
            rock(x,y,z,r,seed=600+i)
        for i in range(46):                                         # dust / small fragments
            x=rnd.uniform(-205,205); y=rnd.uniform(-70,70); z=rnd.uniform(-48,48)
            s=rnd.uniform(1.6,4.6)
            box(x,y,z,s,s*0.8,s*0.7,rnd.choice([ROCK,ROCK2,ROCK3]),
                ry=rnd.uniform(-.7,.7),rz=rnd.uniform(-.7,.7))
        for gx in(-24,24):                                          # gap edge marker lights
            for gz in(-26,0,26):
                box(gx,58,gz,3.4,3.4,3.4,GLOW); box(gx,-58,gz,3.4,3.4,3.4,GLOW)
    mod("E06",e06)
    def e07():  # 残骸带
        # broken capital hull segments
        frustum_x(-120,34,-6,24,-52,26,-2,18,HULL2)
        box(-88,18.5,2,56,2,13,DARK); box(-88,19.8,2,48,1,9,(86,58,36))
        for i in range(6): box(-108+i*9,20.6,-3,3,0.8,2.2,GLOW if i%2 else RED)
        frustum_x(-30,22,14,16,26,12,20,10,HULL)
        box(30,0,22,16,15,9,HULL3,ry=math.radians(24))
        cyl((44,0,24),(58,0,27),6.5,DARK,16)                        # engine bell wreck
        cyl((58,0,27),(62,0,28),8,STEEL,16)
        box(86,-16,4,44,20,15,HULL2,rz=math.radians(18))
        box(86,-16,13,36,15,3,ORANGE,rz=math.radians(18))
        cyl((112,-30,-8),(132,-38,-4),5,DARK,14)
        dish(64,30,30,10,40)
        rnd=random.Random(707)
        for i in range(38):
            x=rnd.uniform(-150,150); y=rnd.uniform(-58,58); z=rnd.uniform(-38,42)
            s=rnd.uniform(2.5,9)
            box(x,y,z,s,s*rnd.uniform(.25,.6),s*rnd.uniform(.4,.9),
                rnd.choice([HULL,HULL2,HULL3,DARK,ORANGE]),ry=rnd.uniform(-.8,.8),rz=rnd.uniform(-.8,.8))
        for i in range(7): crate(-96+i*30,44-(i%3)*38,-26+(i%2)*16,8,8,7.5,tag=RED)
        for i in range(12):
            x=-132+i*24; box(x,52 if i%2 else -52,34 if i%3 else -30,2.6,2.6,2.6,RED if i%2 else GLOW)
    mod("E07",e07)
    def e08():  # 登陆航线浮标
        pts=[(-150,-70,-26),(-78,-36,-12),(0,0,2),(78,36,16),(150,70,30)]
        for i,(x,y,z) in enumerate(pts):
            box(x,y,z,11,11,11,HULL3,ry=math.radians(24),rz=math.radians(18))
            box(x,y,z,13.5,3.2,3.2,ORANGE,rz=math.radians(45))
            box(x,y,z,3.2,13.5,3.2,ORANGE,rz=math.radians(45))
            cyl((x,y,z+5),(x,y,z+17),0.7,STEEL,8)
            box(x,y,z+19,4.2,4.2,4.2,GLOW if i%2 else RED)
            cyl((x,y,z-5),(x,y,z-14),0.55,STEEL,8)
            box(x,y,z-16,3,3,3,GLASS)
            for s in(1,-1):
                box(x+s*9,y,z,5,1.4,7,(24,44,84))
        for i in range(len(pts)-1):                                 # dashed route line
            a,b=pts[i],pts[i+1]
            for j in range(1,7):
                t=j/7
                box(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,
                    5.5,1.5,1.5,GLOW2,rz=math.atan2(b[1]-a[1],b[0]-a[0]))
        # landing ship silhouette on route
        frustum_x(-16,17,26,11,16,8,24,7,HULL)
        box(0,0,33.5,20,13,3,HULL3)
        for s in(1,-1):
            cyl((-19,s*5,26),(-15,s*5,26),3.4,DARK,14); disc_x(-19.2,s*5,26,2.7)
            box(-2,s*11,24,17,4,7,HULL2)
    mod("E08",e08)
    def e09():  # 旗舰部署区
        mini_capital(0,0,0,1.0,BLUE)
        mini_capital(-95,86,-16,0.52,BLUE)
        mini_capital(-95,-86,14,0.52,BLUE)
        mini_fighter(86,52,26,1.15,BLUE); mini_fighter(86,-52,26,1.15,BLUE)
        mini_fighter(112,0,-24,1.15,BLUE)
        # deployment boundary: corner pylons + dashed perimeter
        for dx,dy in[(-150,-120),(150,-120),(150,120),(-150,120)]:
            cyl((dx,dy,-30),(dx,dy,34),1.6,STEEL,10)
            box(dx,dy,38,6,6,6,BLUE); box(dx,dy,-34,5,5,5,GLOW)
        for i in range(13):
            x=-150+i*25
            box(x,-120,2,10,2,2,BLUE); box(x,120,2,10,2,2,BLUE)
        for i in range(10):
            y=-120+i*26.7
            box(-150,y,2,2,10,2,BLUE); box(150,y,2,2,10,2,BLUE)
        for i in range(5):                                          # spawn point markers
            box(-118+i*8,0,-42,4.5,4.5,4.5,GLOW2)
    mod("E09",e09)
    def e10():  # 战机航线
        # S-curve route chevrons
        for i in range(15):
            x=-175+i*25; y=58*math.sin(i/14*math.pi*1.5); z=20*math.sin(i/14*math.pi*2)
            ang=math.atan2(58*math.cos(i/14*math.pi*1.5)*0.34,25)
            box(x,y,z,13,3.4,2.2,GLOW2,rz=ang)
            box(x-4,y-5.5,z,9,3,2,ORANGE,rz=ang+0.62)
            box(x-4,y+5.5,z,9,3,2,ORANGE,rz=ang-0.62)
        mini_fighter(-118,34,12,1.25,BLUE); mini_fighter(-86,-6,-8,1.25,BLUE)
        mini_fighter(22,-52,-14,1.25,RUST); mini_fighter(58,-24,8,1.25,RUST)
        mini_fighter(128,40,16,1.25,BLUE)
        # north / south gap gate frames
        for gx,gy in[(-40,86),(70,-92)]:
            for s in(1,-1):
                cyl((gx,gy+s*26,-24),(gx,gy+s*26,30),1.4,STEEL,10)
                box(gx,gy+s*26,34,5,5,5,RED)
            box(gx,gy,30,3,55,3,HULL3)
            for i in range(5): box(gx,gy-20+i*10,26,3.4,4.5,2,GLOW)
        rock(-150,-88,-30,26,seed=91); rock(150,92,-24,30,seed=92); rock(6,104,30,18,seed=93)
    mod("E10",e10)
    def e11():  # 登舰桥
        box(72,0,0,44,92,74,HULL2)                                  # station hull wall
        plates_side(54,54,-30,30,0,1,1) if False else None
        for i in range(6):
            for j in range(4):
                box(49.6,-36+i*14.5,-27+j*18,1.6,12.5,15.5,HULL if (i+j)%2 else HULL3)
        box(48.6,0,0,2.2,30,30,DARK)                                # cut / airlock frame
        box(47.4,0,0,1.4,24,24,(120,80,40))
        for i in range(8):
            a=2*math.pi*i/8
            box(46.8,16.5*math.cos(a),16.5*math.sin(a),2.4,4.4,4.4,RED,rz=a)
        # telescopic bridge tube
        for i,(x,r) in enumerate([(-34,11.5),(-16,10.6),(2,9.7),(20,8.9),(38,8.2)]):
            cyl((x-8,0,0),(x+8,0,0),r,HULL3 if i%2 else HULL2,22)
            cyl((x+8,0,0),(x+10,0,0),r+0.9,STEEL,22)
            for j in range(6):
                a=2*math.pi*j/6
                box(x,(r+0.6)*math.cos(a),(r+0.6)*math.sin(a),7,2,2,ORANGE if j%2 else DARK)
        box(2,0,10.6,64,4.5,2.2,HULL2)                              # top spine / cable tray
        for i in range(9): box(-28+i*7.5,0,12.2,3,3,1.6,GLOW)
        # landing ship stub
        frustum_x(-108,34,0,26,-46,24,0,20,HULL)
        box(-66,0,16,34,22,7,HULL3)
        box(-44,0,0,7,25,21,DARK)
        for s in(1,-1):
            box(-72,s*20,-2,40,7,15,HULL2)
            cyl((-112,s*8,6),(-106,s*8,6),4.6,DARK,16); disc_x(-112.2,s*8,6,3.7)
            cyl((-40,s*13,12),(34,s*10,10),0.55,STEEL,8)            # guide cables
            box(42,s*12,9,9,5,7,HULL3,rz=s*0.4)                     # clamp claws
            box(42,s*12,-9,9,5,7,HULL3,rz=-s*0.4)
        for i in range(5):                                          # infantry silhouettes in bridge mouth
            box(44,-6+i*3,-7.5,1.7,1.5,4.6,DARK)
            box(44,-6+i*3,-4.6,1.25,1.25,1.25,HULL3)
    mod("E11",e11)
    def e12():  # 站内步兵区
        box(0,0,-3,150,86,6,HULL2)                                  # deck floor
        for i in range(10): box(-67+i*15,0,0.4,1.2,82,0.8,DARK)
        for i in range(6): box(0,-35+i*14,0.4,146,1.0,0.8,STEEL)
        for s in(1,-1):                                             # walls with door gaps
            box(-38,s*43,17,72,4,34,HULL)
            box(42,s*43,17,62,4,34,HULL2)
            box(2,s*43,29,20,4,12,HULL3)                            # lintel over door
            for i in range(7): box(-66+i*20,s*40.6,25,7,1,3.4,GLOW2)
            box(2,s*40.4,10,11,1.2,19,DARK)                         # airlock door
            box(2,s*39.6,10,8,0.8,15,(120,80,40))
            for i in range(4): box(-3.5+i*2.4,s*39.0,18.6,1.5,0.7,1.5,RED)
        box(-75,0,17,4,86,34,HULL2); box(75,0,17,4,86,34,HULL)
        box(-72.6,0,11,1.2,24,21,DARK); box(72.6,0,11,1.2,24,21,DARK)
        for i in range(5): box(-60+i*30,0,35.5,18,70,2.4,HULL3)     # ceiling beams
        for i in range(8): box(-58+i*16.5,0,33.8,8,3,1.2,GLOW2)
        # cover: crates, barriers, hangar equipment
        for i in range(6): crate(-56+i*11,-26,4.6,9.5,9.5,8.6,tag=ORANGE)
        for i in range(4): crate(24+i*12,27,4.6,10,10,8.6,tag=(70,150,220))
        for (bx,by) in [(-20,8),(6,-12),(34,6),(-44,-6),(52,-22)]:
            box(bx,by,4.2,15,3.2,8.4,HULL3)
            box(bx,by,8.9,15,3.6,1.1,ORANGE)
        cyl((-58,26,0),(-58,26,20),6.5,HULL3,18)                    # fuel / O2 tanks
        cyl((-42,28,0),(-42,28,16),5.5,STEEL,18)
        box(58,24,7,20,14,14,HULL2)                                 # command console block
        box(47.6,24,10,1.2,11,6,GLASS)
        for i in range(4): box(47.4,19.5+i*3,6,1,2,2,GLOW)
        box(0,0,1.1,44,10,0.7,ORANGE)                               # capture zone floor mark
        box(0,0,1.5,38,5,0.5,DARK)
        antenna(64,-32,0,24,0.35)
        for i in range(6):                                          # infantry scale figures
            x=-30+i*13; y=16 if i%2 else -20
            box(x,y,3.1,1.8,1.6,5.4,DARK); box(x,y,6.6,1.35,1.35,1.35,HULL3)
            box(x+1.6,y,4.4,3.4,0.55,0.55,DARK)
    mod("E12",e12)
    return M

# ---------- 材质包(仿样板material_pack,名称按资产) ----------
def material_pack2(base, code, mats):
    rnd=random.Random(99)
    for mid,name,rgb,rough,metal,note,emissive in mats:
        folder=os.path.join(base,"03-材质包",mid); os.makedirs(folder,exist_ok=True)
        chans={}
        img=Image.new("RGB",(1024,1024),rgb); d=ImageDraw.Draw(img)
        for i in range(260):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); w,h=rnd.uniform(30,180),rnd.uniform(20,120)
            f=rnd.uniform(0.82,1.18); c=tuple(min(255,int(ch*f)) for ch in rgb)
            d.rectangle([x,y,x+w,y+h],fill=c,outline=tuple(int(ch*0.55) for ch in rgb),width=2)
        if "警示" in name:
            for i in range(-8,16): d.polygon([(i*128,1024),(i*128+512,0),(i*128+640,0),(i*128+128,1024)],fill=(25,25,28))
        if "轮胎" in name:
            for i in range(24): d.rectangle([i*44,0,i*44+20,1024],fill=(26,27,30))
        if "岩体" in name:
            for i in range(420):
                x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); r=rnd.uniform(6,52)
                f=rnd.uniform(0.6,1.35); c=tuple(min(255,int(ch*f)) for ch in rgb)
                d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=c)
        chans["BaseColor"]=img
        for ch,val,spread in [("Roughness",rough,45),("Metallic",metal,30)]:
            g=int(val*255); img=Image.new("RGB",(1024,1024),(g,g,g)); d=ImageDraw.Draw(img)
            for i in range(200):
                x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); gg=max(0,min(255,g+rnd.randint(-spread,spread)))
                d.rectangle([x,y,x+rnd.uniform(30,160),y+rnd.uniform(20,110)],fill=(gg,gg,gg))
            chans[ch]=img
        img=Image.new("RGB",(1024,1024),(128,128,255)); d=ImageDraw.Draw(img)
        for i in range(16):
            d.line([i*64,0,i*64,1024],fill=(90,128,255),width=5); d.line([0,i*64,1024,i*64],fill=(128,90,255),width=5)
        for i in range(300):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); d.ellipse([x-4,y-4,x+4,y+4],fill=(160,160,255))
        chans["Normal"]=img
        if emissive:
            img=Image.new("RGB",(1024,1024),(0,0,0)); d=ImageDraw.Draw(img)
            for i in range(60):
                x,y=rnd.uniform(0,1024),rnd.uniform(0,1024)
                d.ellipse([x-40,y-40,x+40,y+40],fill=emissive)
            chans["Emissive"]=img
        for ch,im in chans.items():
            save_retry(im,os.path.join(folder,f"{mid}_{ch}.png"))
        write(os.path.join(folder,"材质说明.md"),
f"""# {mid} {name}

- 归属:{code}
- BaseColor RGB:{rgb}
- Roughness 冻结值:{rough}
- Metallic 冻结值:{metal}
- 贴图:正式2048x2048(本示意通道图1024,正式烘焙升2048),sRGB仅BaseColor/Emissive,其余Linear
- 要点:{note}
- 标注:程序化生成示意通道,非烘焙PBR;正式版须高模烘焙Normal/AO后替换,数值不变。
""")

VEH_MATS=[
 ("MAT-01-车体装甲","深灰黑装甲",(43,47,51),0.62,0.85,"面板线/铆钉/划痕走Normal+AO,边缘掉漆露金属,下部泥尘渐变",None),
 ("MAT-02-余烬橙涂装","余烬橙条纹",(255,106,26),0.48,0.35,"条纹/编号/警示带,磨损遮罩边缘;攻方队色#FF5A1F守方#2EA8FF仅换识别条",None),
 ("MAT-03-轮胎橡胶","轮胎橡胶",(18,19,21),0.94,0.0,"胎面花纹Normal+泥尘,轮毂用MAT-01,胎侧字样贴图绑定",(8,8,8)),
 ("MAT-04-驾驶舱玻璃","深色玻璃",(14,42,51),0.08,0.9,"不透明深色+高光,不做真实透射省性能;灯光件Emissive强度3",(255,179,71)),
 ("MAT-05-散热格栅","格栅暗金属",(23,25,28),0.78,0.7,"格栅凹凸Normal,热区微橙Emissive",(90,35,8)),
 ("MAT-06-警示涂装","警示斜纹",(240,170,30),0.55,0.2,"保险杠/坡道/货台边缘警示带,45度斜纹",None),
]
SP_MATS=[
 ("MAT-01-站体装甲","深灰黑装甲",(52,57,64),0.62,0.85,"面板线/铆钉/划痕走Normal+AO,边缘掉漆露金属",None),
 ("MAT-02-余烬橙涂装","余烬橙条纹",(232,106,26),0.48,0.35,"条纹/编号/警示带;蓝方冷蓝#2EA8FF红方锈红#AA4A2C队色两套",None),
 ("MAT-03-引擎发光","引擎辉光",(255,140,40),0.25,0.0,"Emissive强度8,中心近白外圈橙,随油门曲线",(255,140,40)),
 ("MAT-04-站体玻璃","深色玻璃",(16,34,48),0.08,0.9,"不透明深色+高光,不做真实透射;舷窗灯Emissive强度3",(255,210,130)),
 ("MAT-05-小行星岩体","小行星岩体",(96,84,72),0.95,0.05,"程序化岩面+陨石坑Normal,矿脉微橙点缀;三型岩体共用母材质调色",None),
 ("MAT-06-警示涂装","警示斜纹",(240,170,30),0.55,0.2,"气闸/登舰桥/机库口警示带,45度斜纹",None),
]

# ---------- 车辆内部布局俯视图 ----------
def veh_layout(v,path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    W,H=2048,1152; img=Image.new("RGB",(W,H),(13,17,23)); d=ImageDraw.Draw(img)
    d.text((40,28),f"{v['code']} {v['name']} · 内部布局与岗位站位俯视图(代码绘制)",font=F(38,True),fill=(245,245,245))
    d.text((40,82),f"长 {v['L']}m · 宽 {v['W']}m · 高 {v['H']}m · 车尾←→车头 · 岗位站位为冻结建议值,施工按参数卡坐标",font=F(24),fill=(180,190,200))
    x0,x1,y0,y1=110,1938,290,850
    bow=[(x0,(y0+y1)/2),(x0+300,y0+50),(x1-120,y0),(x1,y0+60),(x1,y1-60),(x1-120,y1),(x0+300,y1-50)]
    d.polygon(bow,fill=(30,36,44),outline=(120,200,220),width=4)
    for label,fx0,fx1,fy0,fy1,col in v["rooms"]:
        rx0=x0+(x1-x0)*fx0; rx1=x0+(x1-x0)*fx1; ry0=y0+(y1-y0)*fy0; ry1=y0+(y1-y0)*fy1
        d.rectangle([rx0,ry0,rx1,ry1],fill=col,outline=(10,12,16),width=3)
        tw=d.textlength(label,font=F(25,True))
        if rx1-rx0>tw+8 and ry1-ry0>44:
            d.text(((rx0+rx1-tw)/2,ry0+14),label,font=F(25,True),fill=(245,245,245))
    # wheels top view
    for fx in v["axles"]:
        for fy in(0.035,0.965):
            px=x0+(x1-x0)*fx; py=y0+(y1-y0)*fy
            d.rounded_rectangle([px-52,py-30,px+52,py+30],radius=22,fill=(16,17,19),outline=(150,160,170),width=3)
    for label,fx,fy in v["stations"]:
        px=x0+(x1-x0)*fx; py=y0+(y1-y0)*fy
        d.ellipse([px-13,py-13,px+13,py+13],fill=ORANGE,outline=(255,255,255),width=3)
        d.text((px+18,py-14),label,font=F(24,True),fill=(255,220,180))
    d.line([x0,930,x1,930],fill=(160,180,200),width=3)
    for x in(x0,x1): d.line([x,915,x,945],fill=(160,180,200),width=3)
    t=f"{v['L']} m"; d.text(((x0+x1-d.textlength(t,font=F(28,True)))/2,948),t,font=F(28,True),fill=(220,230,240))
    d.text((40,H-46),"橙点=岗位站位 · 黑圆角=车轮俯视 · 本图为布局示意,舱壁/线缆以施工步骤数值冻结",font=F(23),fill=(170,180,190))
    save_retry(img,path,quality=92)

def viewer(base,code,name,rows,sections,note):
    def imgs(lst):
        return "\n".join(f'<figure><img src="{html.escape(p)}" loading="lazy"><figcaption>{html.escape(os.path.basename(p))}</figcaption></figure>' for p in lst)
    trs="\n".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k,v in rows)
    secs="\n".join(f"<h2>{t}</h2><div class=\"grid\">{imgs(lst)}</div>" for t,lst in sections)
    write(os.path.join(base,"查看版.html"),
f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{code} {name} 查看版</title>
<style>body{{background:#0d1117;color:#e6edf3;font-family:sans-serif;margin:24px}}
h1{{color:#ff8c3a}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px}}
figure{{margin:0}} img{{width:100%;border:1px solid #30363d;border-radius:8px}} figcaption{{color:#9aa7b4;font-size:13px;margin-top:4px}}
table{{border-collapse:collapse}} td,th{{border:1px solid #30363d;padding:6px 12px;text-align:left}}</style></head><body>
<h1>{code} {name} 工程包</h1>
<table>{trs}</table>
{secs}
<p>{note}</p>
</body></html>""")

V03_MODS=[
 ("M01","驾驶舱与前车体","B实体建模","2.8x3.0x2.2m","(3.3,0,1.9)","(2.2,0,1.2)","楔形车头,双片斜风挡,侧窗/车门/后视镜/踏步","风挡倾角38度,风挡宽2.45m,车门0.95x1.55m"),
 ("M02","轮式底盘车架","B实体建模","9.0x3.0x1.3m","(-0.4,0,1.35)","(0,0,-1.6)","车架纵梁/后车体舱/四轴悬挂/油箱电池","轴距位置x=3.4/1.6/-2.0/-3.6,离地间隙0.42m"),
 ("M03","车轮组8轮","B实体建模","8轮 Ø1.24m","(0,±1.62,0.62)","(0,0,-2.6)","8x8全轮,胎面花纹块18/轮,轮毂螺栓8/轮,轮拱","轮径1.24m,胎宽0.52m,轮心高0.62m"),
 ("M04","折叠雷达盘","B实体建模","Ø2.64m盘","(-1.85,0,3.62)","(-1.2,0,2.6)","大型圆盘雷达,同心环/径向辐条12/馈源,展开倾角22度","盘径2.64m,展开顶高4.8m,行军折叠贴顶高3.4m"),
 ("M05","雷达折叠臂与转台","B实体建模","Ø1.9m转台","(-1.85,0,2.45)","(-0.6,0,1.4)","回转座/双折叠臂/液压杆/铰链销,部署收起动画件","转台直径1.9m,折叠臂长1.15m,部署12s收起8s(玩法冻结)"),
 ("M06","四联防空炮塔","B实体建模","炮管2.55m x4","(0.85,0,2.75)","(0.8,0,2.2)","四联速射炮,后坐套筒/炮口制退器/光电瞄具/弹药箱","炮管长2.55m,仰角-5~85度,炮塔回转360度"),
 ("M07","导弹箱组8联","B实体建模","1.95x0.42x1.05m x2","(-3.55,±1.68,2.18)","(0,2.4,0.6)","两侧导弹箱各4管,管盖/橙标,防空导弹x8","管径0.43m,每侧2x2排列,发射后空管盖状态切换"),
 ("M08","天线阵列8天线","B实体建模","8天线+IFF杆","(0.6,0,3.0)","(1.6,0,2.8)","鞭状天线8根高1.15~2.5m,IFF识别杆,诱饵发射器x2","天线根部坐标见模块卡施工步,最高天线顶5.45m(可弯折)"),
 ("M09","再装填货箱与侧储物","B实体建模","货箱1.35x0.62x0.95m x2","(-0.4,±1.45,1.5)","(0,-2.4,0.4)","导弹再装填货箱2个,工具箱/灭火器/油桶架/随车工具","货箱物理搬运补弹,单箱补4发导弹"),
 ("M10","装甲板与裙板组","B实体建模","全车覆板","(0,0,1.7)","(0,0,1.0)","侧装甲覆板/侧裙/轮拱/顶甲板,板厚0.09m","单板1.42x0.72m,缝宽0.06m,轻装甲抗破片"),
 ("M11","警示涂装贴图组","A贴图绑定","展开2048","(0.8,±1.6,1.8)","(0,2.3,1.0)","车头橙V纹/侧条纹/炮塔徽标/警示带,贴图绑定","UV展开后贴MAT-02/MAT-06,队色仅换识别条"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(2.2,0,2.2)","(0,-2.3,1.0)","风挡/侧窗玻璃,车头灯/尾灯/侧标志灯","Emissive强度3,尾灯红,侧灯橙"),
]
V04_MODS=[
 ("M01","装甲驾驶舱","B实体建模","2.9x3.05x2.3m","(4.35,0,2.0)","(2.4,0,1.2)","低矮偏前驾驶舱,双片风挡+防护格栅,车门/后视镜/三级踏步","风挡倾角40度,风挡宽2.5m,舱顶高3.11m"),
 ("M02","长车体车架底盘","B实体建模","10.6x2.9x1.2m","(-0.4,0,1.15)","(0,0,-1.6)","长车架纵梁/横梁9根/四轴悬挂/传动轴/分动箱","轴位置x=4.3/2.55/-3.15/-4.75,离地间隙0.45m"),
 ("M03","车轮组8轮","B实体建模","8轮 Ø1.30m","(0,±1.42,0.65)","(0,0,-2.6)","8x8重载轮,胎面花纹块18/轮,轮毂螺栓8/轮,轮拱","轮径1.30m,胎宽0.52m,轮心高0.65m"),
 ("M04","货台与货箱位框架","B实体建模","6.9x3.15m货台","(-2.15,0,1.85)","(0,0,0.9)","货台甲板/侧栏/立柱14/扭锁/前挡货架","货箱位6排x2列=12位,单格1.07x1.56m"),
 ("M05","标准货箱12个","B实体建模","1.02x1.48x1.28m x12","(-2.15,±0.78,2.32)","(0,0,2.4)","标准货箱12个,箱盖/锁扣/分类色条(弹药橙燃料蓝医疗红维修绿)","单箱实体搬运,可散落抢夺回收,满载顶高3.0m"),
 ("M06","遥控机枪站","B实体建模","枪管1.5m","(4.35,0,3.45)","(1.2,0,2.0)","舱顶遥控机枪,弹药箱/光电瞄具,车内遥控","回转360度,俯仰-15~60度,顶高3.6m"),
 ("M07","尾部装卸坡道","B实体建模","坡道1.15x2.75m","(-5.8,0,1.35)","(-2.2,0,0.8)","尾坡道放下角24度,防滑横条/铰链/吊索/尾柱警示带","净宽2.55m,放下后车长延至12.5m,货箱滑卸"),
 ("M08","侧储物油箱工具箱组","B实体建模","两侧布置","(-0.2,±1.45,0.8)","(0,2.4,-0.6)","油箱/工具箱/电池箱/灭火器/侧裙警示带","油箱长1.7m直径0.68m,警示斜纹45度"),
 ("M09","装甲板与裙板组","B实体建模","驾驶舱+货台覆板","(1.2,0,1.9)","(0,0,1.5)","驾驶舱装甲覆板/货台侧裙/轮拱/舱后装甲墙","板厚0.09m,驾驶舱加强,货舱段轻装甲"),
 ("M10","天线传感器与排气散热组","B实体建模","4天线+排气筒","(2.2,0,2.4)","(2.0,0,2.6)","鞭状天线4根/GPS传感器/排气筒/散热格栅/尾工作灯","最高天线顶4.66m,排气筒顶3.22m"),
 ("M11","警示涂装贴图组","A贴图绑定","展开2048","(1.0,±1.65,1.7)","(0,2.3,1.0)","橙双条纹/货台警示带/保险杠斜纹/车门徽标","UV展开后贴MAT-02/MAT-06,队色仅换识别条"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(3.2,0,2.3)","(0,-2.3,1.0)","风挡/侧窗玻璃,车头灯/尾灯/货台侧标志灯","Emissive强度3,尾灯红,侧灯橙"),
]
VEHICLES=[
 dict(code="V-03",name="防空车「听雷」",folder="V-03-防空车",L=9.4,W=3.8,H=4.8,mods=V03_MODS,build=build_v03,
   src="V-03-防空车",ai45="V-03-防空车-效果45.webp",aiside="V-03-防空车-侧面.webp",
   crew="车长/雷达员1(索敌/敌我识别) 驾驶员1 炮手1(防空炮/导弹) =满编3人;无载员舱",
   weapons="四联防空速射炮1座(炮管2.55m,仰角-5~85度);防空导弹x8(两侧箱各4);干扰/诱饵发射器x2;对地自卫弱需护卫",
   armor="轻装甲(抗破片)覆板厚0.09m;雷达展开时不可移动,部署12s/收起8s为脆弱窗口",
   power="电驱8x8轮式;公路机动快,行军高3.4m(雷达折叠),展开高4.8m",
   cargo="导弹再装填货箱2个(物理搬运补弹,单箱补4发);侧工具箱/油桶架",
   flaw="45°定版图背景含海面舰船(滩头氛围),车体本身合格;代码渲染与AI定版差:铆钉/泥尘/线缆密度低于定版图",
   axles=[0.86,0.67,0.29,0.12],
   rooms=[("驾驶舱",0.62,0.86,0.24,0.76,(70,90,110)),("雷达/炮手舱",0.40,0.62,0.20,0.80,(60,80,95)),
          ("四联炮塔座",0.46,0.62,0.34,0.66,(110,70,45)),("雷达转台",0.24,0.42,0.30,0.70,(95,75,55)),
          ("导弹箱x4",0.04,0.24,0.02,0.22,(150,60,50)),("导弹箱x4",0.04,0.24,0.78,0.98,(150,60,50)),
          ("再装填货箱",0.30,0.44,0.03,0.20,(85,70,50)),("再装填货箱",0.30,0.44,0.80,0.97,(85,70,50)),
          ("动力/电池舱",0.06,0.24,0.30,0.70,(55,85,70))],
   stations=[("驾驶员",0.78,0.36),("车长/雷达员",0.72,0.62),("炮手",0.52,0.50)]),
 dict(code="V-04",name="补给车「粮道」",folder="V-04-补给车",L=11.5,W=3.4,H=3.6,mods=V04_MODS,build=build_v04,
   src="V-04-补给车",ai45="V-04-补给车-效果45.webp",aiside="V-04-补给车-侧面.webp",
   crew="驾驶员1 车长/押运员1(货箱管理/通信) 机枪手1(遥控机枪) =满编3人;装卸需下车物理搬运",
   weapons="遥控机枪1挺(舱顶,枪管1.5m);烟雾弹;无重武器靠护卫车队",
   armor="驾驶舱装甲覆板厚0.09m+舱后装甲墙;货舱段轻装甲;货箱独立固定,翻车/击毁散落可抢夺回收",
   power="电驱8x8重载轮式;满载加速慢爬坡弱,路线规划重要",
   cargo="标准货箱12个(6排x2列,弹药/燃料/维修/医疗分类色条,实体搬运);尾坡道净宽2.55m滑卸",
   flaw="货箱形态两图略异(45°大箱/侧面小箱分层),工程统一标准货箱12个;代码渲染与AI定版差:泥尘/锁扣细节密度低于定版图",
   axles=[0.87,0.72,0.23,0.09],
   rooms=[("装甲驾驶舱",0.72,0.90,0.22,0.78,(70,90,110)),("遥控机枪站(舱顶)",0.76,0.88,0.38,0.62,(110,70,45)),
          ("货箱区 6排x2列=12箱",0.10,0.68,0.08,0.92,(85,70,50)),("前挡货架",0.68,0.72,0.10,0.90,(95,75,55)),
          ("油箱/工具箱",0.42,0.66,0.01,0.09,(55,85,70)),("油箱/工具箱",0.42,0.66,0.91,0.99,(55,85,70)),
          ("尾坡道",0.015,0.10,0.18,0.82,(150,60,50))],
   stations=[("驾驶员",0.84,0.36),("车长/押运员",0.84,0.64),("机枪手(遥控位)",0.76,0.50)]),
]

def build_vehicle(v):
    base=os.path.join(OUT,v["folder"]); code=v["code"]
    mods=v["build"]()
    all_faces=[]
    for mid,*_ in v["mods"]: all_faces+=mods[mid]
    d0=os.path.join(base,"00-设计原图"); os.makedirs(d0,exist_ok=True)
    srcdir=os.path.join(SPACE,"设计原图",v["src"])
    caption_ai(os.path.join(srcdir,v["ai45"]),os.path.join(d0,"01-效果45度-定版.jpg"),
               f"{code} {v['name']} · 效果45°定版(AI原图) · {v['L']}x{v['W']}x{v['H']}m")
    caption_ai(os.path.join(srcdir,v["aiside"]),os.path.join(d0,"03-效果侧视.jpg"),
               f"{code} {v['name']} · 效果侧视(AI,以45°定版为参考)")
    render(all_faces,"front","effect",f"{code} {v['name']} · 效果正视(同模工程渲染)",os.path.join(d0,"02-效果正视.jpg"))
    render(all_faces,"back","effect",f"{code} {v['name']} · 效果背视(同模工程渲染)",os.path.join(d0,"04-效果背视.jpg"))
    render(all_faces,"top","effect",f"{code} {v['name']} · 效果顶视(同模工程渲染)",os.path.join(d0,"05-效果顶视.jpg"))
    render(all_faces,"front","white",f"{code} {v['name']} · 白膜正视",os.path.join(d0,"06-白膜正视.jpg"))
    render(all_faces,"side","white",f"{code} {v['name']} · 白膜侧视",os.path.join(d0,"07-白膜侧视.jpg"))
    exploded=[]
    for mid,name,cls,dims,center,off,desc,extra in v["mods"]:
        o=tuple(float(x) for x in off.strip("()").split(","))
        for verts,color,em,glow in mods[mid]:
            exploded.append(([tuple(p[k]+o[k] for k in range(3)) for p in verts],color,em,glow))
    render(exploded,"iso","effect",f"{code} {v['name']} · 爆炸拆解(12模块)",os.path.join(d0,"08-爆炸拆解.jpg"))
    for mid,name,cls,dims,center,off,desc,extra in v["mods"]:
        mf=os.path.join(base,"01-模块",f"{mid}-{name}")
        cap=f"{code} {mid} {name} · {cls} · {dims}"
        render(mods[mid],"iso","effect",cap+" · 效果图",os.path.join(mf,f"{mid}-{name}-效果图.jpg"))
        render(mods[mid],"iso","white",cap+" · 白膜图",os.path.join(mf,f"{mid}-{name}-白膜图.jpg"))
        render(mods[mid],"iso","topo",cap+" · 拓扑示意图(禁止照描)",os.path.join(mf,f"{mid}-{name}-拓扑示意图.jpg"))
        write(os.path.join(mf,"模块卡.md"),
f"""# {code} {mid} {name}

- 分类:{cls}({'表面细节:展开UV+贴图通道+绑定参数,不单独建实体' if cls.startswith('A') else '轮廓细节:逐件单独建模'})
- 外形尺寸:{dims}
- 装配中心坐标(m,原点=车体中心地面投影,x车头+ y右侧+ z上+):{center}
- 爆炸偏移(m):{off}
- 说明:{desc}
- 冻结参数:{extra}
- 材质:{'MAT-02/MAT-06/MAT-04(见03-材质包)' if cls.startswith('A') else 'MAT-01车体装甲为主,橙件MAT-02,轮胎MAT-03,玻璃/灯MAT-04,格栅MAT-05,警示MAT-06'}
- 图:效果图/白膜图/拓扑示意图各1张,单物件单图。
- 标注:拓扑图为代码低模示意,非真实网格导出,禁止照描;正式建模按施工步骤数值重拓扑,四边面为主,硬边倒角0.01~0.03m。
""")
    veh_layout(v,os.path.join(base,"02-内部布局",f"{code}-内部布局与岗位站位图.jpg"))
    material_pack2(base,code,VEH_MATS)
    doc=os.path.join(base,"04-文档")
    write(os.path.join(doc,"01-参数卡.md"),
f"""# {code} {v['name']} 参数卡(冻结值)

| 项 | 数值 |
|---|---|
| 长x宽x高 | {v['L']}m x {v['W']}m x {v['H']}m |
| 乘员岗位 | {v['crew']} |
| 武器 | {v['weapons']} |
| 装甲 | {v['armor']} |
| 动力 | {v['power']} |
| 货舱/载荷 | {v['cargo']} |
| 配色 | 主装甲深灰 #2B2F33 / 结构黑 #17191C / 次级灰 #4A5058 / 余烬橙 #FF6A1A / 发光橙 #FFB347 / 玻璃 #0E2A33 |
| 队色 | 攻方 #FF5A1F、守方 #2EA8FF,仅识别条/灯光/编号底色/尖端色块 |
| 坐标系 | 原点车体中心地面投影,x车头+ y右侧+ z上+,单位m;UE5导入缩放100(1m=100cm) |
| 瑕疵标注 | {v['flaw']} |

造型基准:00-设计原图/01-效果45度-定版.jpg(AI原图);其余视角/模块图为同模代码工程渲染,轮廓与尺寸按本卡冻结,细节密度低于AI定版图,建模时以定版图补细节、以本卡数值定尺寸。AI与代码差如实标注,不冒充定版照片级。
""")
    rows="\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[6]} |" for m in v["mods"])
    write(os.path.join(doc,"02-模块清单.md"),
f"""# {code} {v['name']} 模块清单(12模块:A贴图绑定2 + B实体建模10)

顺序:模块→其拓扑→其材质包紧随;每模块单独文件夹,效果/白膜/拓扑各1张单图。

| 编号 | 模块 | A/B分类 | 尺寸 | 装配中心(m) | 说明 |
|---|---|---|---|---|---|
{rows}

A类=贴图绑定件(细节在表面:展开图+贴图通道+绑定参数);B类=实体建模型(细节在轮廓:逐件单独建模)。
""")
    steps=[f"# {code} {v['name']} 照书施工步骤(Blender 4.x,单位m)\n",
"通用冻结规则:场景单位Metric,Unit Scale=1;原点车体中心地面投影,x车头+ y右侧+ z上+(Blender建模x车头+、y左侧、z上,导出UE5勾选X Forward/Y Right转换,数值不变)。每步做完对照对应模块效果图;禁止改数值,禁止二选一。最后仅光影/材质粗糙度±0.05/棱角手感可微调。\n"]
    n=1
    for mid,name,cls,dims,center,off,desc,extra in v["mods"]:
        steps.append(f"\n## {mid} {name}({cls})\n")
        if cls.startswith("B"):
            seq=[
             f"新建集合 {code}_{mid};主体Shift+A→Mesh→Cube,尺寸填{dims}主体值,位置填{center}。",
             f"冻结参数照填:{extra}。圆柱件Shift+A→Mesh→Cylinder,Vertices=24(轮胎/雷达盘32),半径/深度按模块卡。",
             "硬边:全选边Ctrl+B倒角,Width=0.02m,Segments=2;曲面件Shade Smooth+Auto Smooth 35度。",
             "面板线:Knife(K)切线或薄盒凹槽,槽宽0.03m,深度0.015m,间距按效果图均布;铆钉用Array沿边均布,间距0.28m。",
             "UV:U→Smart UV Project,Island Margin=0.003;车体大面Texel Density统一1024px/m。",
             f"材质槽按模块卡分配MAT编号;命名 {code}_{mid}_LOD0;原点设到装配中心{center}(游标Shift+S吸附后右键Set Origin)。",
             f"验收:与01-模块/{mid}-{name}效果图同角度截图比对,轮廓偏差≤2%,尺寸偏差≤0.5%。",
            ]
        else:
            seq=[
             "本件不建实体:在对应B类模块UV展开图上绘制,贴图尺寸2048x2048。",
             f"冻结参数照填:{extra}。条纹色#FF6A1A,警示斜纹45度,条宽按模块卡。",
             "通道:BaseColor画条纹/编号,Roughness=0.48,Metallic=0.35,Emissive仅灯光件强度3。",
             "绑定:贴图与宿主模块同UV集,命名后缀_Decal;队色做材质实例参数TeamColor开关。",
             f"验收:与01-模块/{mid}-{name}效果图比对,条纹位置偏差≤1%车长。",
            ]
        for s in seq:
            steps.append(f"{n}. {s}"); n+=1
    write(os.path.join(doc,"03-照书施工步骤.md"),"\n".join(steps)+"\n")
    write(os.path.join(doc,"04-组装顺序与验收清单.md"),
f"""# {code} {v['name']} 组装顺序与验收

## 组装顺序(照此序,每步锁定上一模块)
1. 底盘车架(M02)置于原点,轮心高按模块卡,锁定位置。
2. 车轮组(M03)逐轴装配,轮拱与车轮同心,间隙0.10m。
3. 车体/驾驶舱(M01)→功能模块({'雷达转台M05→雷达盘M04→炮塔M06→导弹箱M07→天线M08' if code=='V-03' else '货台框架M04→货箱M05→机枪站M06→尾坡道M07→天线排气M10'})→储物(M09/M08)→装甲板(M10/M09),坐标按模块清单装配中心填入。
4. A类贴图组最后绑定(M11/M12),检查条纹跨模块连续、队色开关。
5. 全车对照01-效果45度-定版与08-爆炸拆解,爆炸偏移按模块卡数值验证可拆;活动件({'雷达折叠/炮塔回转俯仰/导弹箱盖' if code=='V-03' else '机枪回转俯仰/尾坡道开合/货箱装卸'})全行程无穿插。

## 验收清单(逐项打勾,任一不合格返工)
- [ ] 全长{v['L']}m/宽{v['W']}m/高{v['H']}m,偏差≤0.5%
- [ ] 12模块齐全(A2+B10),命名{code}_M01~M12,无融合单体、无拼图裁切件
- [ ] 45°/正/侧/背/顶五视角轮廓与设计原图一致,偏差≤2%
- [ ] {'雷达盘Ø2.64m展开倾角22度、四联炮管2.55m、导弹8管、天线8根数量位置与参数卡一致' if code=='V-03' else '货箱12个6排x2列、机枪站顶高3.6m、尾坡道净宽2.55m与参数卡一致'}
- [ ] 橙条纹连续,警示带位置正确,玻璃不透明深色,队色仅识别部位
- [ ] 白膜无破面/法线翻转,拓扑四边面≥95%,无n-gon残留
- [ ] LOD0/1/2面数达标(见05),碰撞体为凸包组合,车轮独立碰撞
- [ ] UE5导入缩放100,前向+X,材质实例参数齐全
""")
    write(os.path.join(doc,"05-LOD碰撞与UE5导入.md"),
f"""# {code} {v['name']} LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤120k | ≤45k | ≤16k |
| 切换距离(m) | 0~120 | 120~350 | >350 |
| 贴图 | 2048 | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_{code}_Mxx),整车另加1个包围盒;8车轮各1个圆柱碰撞随悬挂行程独立;{'雷达盘/炮塔/导弹箱盖碰撞随活动骨骼' if code=='V-03' else '货箱12个各独立碰撞可散落,尾坡道碰撞随开合'}。
- 活动件枢轴:{'雷达转台z轴回转,折叠臂铰链y轴;炮塔z轴回转,炮管俯仰y轴;车轮y轴滚动+悬挂z行程0.28m' if code=='V-03' else '机枪站z轴回转,枪管俯仰y轴;尾坡道铰链y轴开合0~24度;车轮y轴滚动+悬挂z行程0.30m'}。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换材质实例;Nanite关(可动载具);载具用Chaos Vehicle,8轮驱动/转向角前两轴±28度。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity灯光3,TeamColor攻#FF5A1F/守#2EA8FF。
- 标注:本包拓扑/UV图为代码示意,非真实网格导出,禁止照描;LOD面数为预算规格,须建模后实测回填。
""")
    write(os.path.join(base,"README.md"),
f"""# {code} {v['name']} 工程包(批次D)

- 00-设计原图:8张(效果45°定版/正/侧/背/顶、白膜正/侧、爆炸拆解)
- 01-模块:12模块(A贴图绑定2+B实体建模10)x3图(效果/白膜/拓扑)+模块卡
- 02-内部布局:内部布局与岗位站位图1张
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/模块清单/照书施工步骤/组装验收/LOD碰撞UE5
- 查看版.html:一页总览

标准:单物件单图,模块→拓扑→材质包紧随,A贴图绑定/B实体建模分类,数值写死。AI定版与代码渲染差如实标注,拓扑UV禁止照描。未上传GitHub,等用户查看确认。
""")
    design=[f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    mod_imgs=[f"01-模块/{m[0]}-{m[1]}/{m[0]}-{m[1]}-效果图.jpg" for m in v["mods"]]
    viewer(base,code,v["name"],
      [("尺寸",f"{v['L']}x{v['W']}x{v['H']}m"),("岗位",v["crew"]),("武器",v["weapons"]),
       ("装甲",v["armor"]),("动力",v["power"]),("货舱/载荷",v["cargo"]),("瑕疵标注",v["flaw"])],
      [("设计原图(8张)",design),
       ("内部布局与岗位站位",[f"02-内部布局/{code}-内部布局与岗位站位图.jpg"]),
       ("模块效果图(12模块,每模块另有白膜+拓扑)",mod_imgs)],
      "文档:04-文档/01-参数卡.md 起五份;材质:03-材质包。拓扑/UV为代码示意,禁止照描;AI定版与代码渲染差见参数卡。")
    print(code,"done")

SP_ELEMS=[
 ("E01","A采矿站","Ø92m平台,钻探塔高59m","(-1000,+900,0)","矿石资源+舰船维修坪;钻探塔/传送带/储罐x3/维修坪/吊车","占领:登陆舰投送步兵占钻探平台;产出维修"),
 ("E02","B通信中继","基座44x30m,桅杆高82m","(-1000,-900,0)","全图雷达+指挥官呼叫;桅杆/雷达盘Ø34m/太阳能翼/设备舱","占领:步兵占中继塔控制舱;产出情报与轨道打击/补给舱呼叫"),
 ("E03","C中央轨道站","环径480m,轴塔高±139m","(0,0,0)","核心据点;环段28/轴塔/辐条4/对接臂6/太阳能翼/散热片/近防炮塔8","占领:登舰后占指挥轴塔+居住环两点,权重双倍计分"),
 ("E04","D小行星要塞","岩体群约Ø150m","(+1000,+900,0)","岩体内炮台群5座封锁北缺口;机库口/气闸隧道/雷达盘","占领:步兵清炮台舱/舰炮压制后登陆"),
 ("E05","E燃料补给坞","坞体96x34m,油罐6具","(+1000,-900,0)","燃料/弹药补给+复活舰停靠;油罐/对接臂2/控制塔/货柜","占领:步兵占补给坞控制室"),
 ("E06","小行星带掩体","带长约420m示意段,全带横贯中部","(0,0,0)南北向弯曲带","大/中/小行星16+碎片46,中央隧道+北/南缺口断直射视线","缺口为咽喉;带内碰撞与伏击风险,缺口边缘标志灯"),
 ("E07","残骸带","示意段约300x116m","偏南中部(见布局图)","舰体残段/引擎残骸/货柜/碎片38,掩体与打捞点","残骸可作掩体,部分货柜可回收补给"),
 ("E08","登陆航线浮标","浮标5枚,间距约170m","三条登陆航线(北/南/中央隧道)","导航浮标/航线虚线/登陆舰参照,航线引导与雷达标记","登陆舰沿航线穿越缺口,浮标可被击毁致航线标记丢失"),
 ("E09","旗舰部署区","部署框300x240m","蓝西(-1600,0)/红东(+1600,0)","旗舰+护航舰2+战机3+部署边界桩/复活标记","旗舰指挥/复活母舰不可占;击沉+300分并限补给"),
 ("E10","战机航线","S形航线长约350m示意","南北缺口航线","航线箭标/蓝红战机/缺口门框/小行星参照","战机护航/截击登陆舰,常驻12-16架轮换"),
 ("E11","登舰桥","桥长约92m,管径Ø16.4~23m","登陆舰贴靠C站/据点外壳","伸缩登舰桥5节/切割气闸/磁吸爪/引导索/步兵冲入","贴靠切割约20-30s脆弱窗口,需烟雾/护盾掩护"),
 ("E12","站内步兵区","150x86m三层之一层示意","C站内:机库层/居住环层/指挥轴塔层","气闸门/掩体/货柜巷道/控制台/占点区/步兵比例人","不压缩1:1人体尺度;气闸开闭改路线,低重力区跳跃增强"),
]
def caption_keep(src,path,caption):
    img=Image.open(src).convert("RGB")
    W,H=img.size
    out=Image.new("RGB",(W,H+52),(5,5,8)); out.paste(img,(0,0))
    d=ImageDraw.Draw(out); d.rectangle([0,H,6,H+52],fill=ORANGE)
    d.text((22,H+12),caption,font=F(25,True),fill=(240,240,240))
    os.makedirs(os.path.dirname(path),exist_ok=True); save_retry(out,path,quality=92)

def sp_route_map(path):
    W,H=2048,1536; img=Image.new("RGB",(W,H),(7,10,17)); d=ImageDraw.Draw(img)
    rnd=random.Random(31)
    for i in range(500):
        x,y=rnd.uniform(0,W),rnd.uniform(0,H); r=rnd.choice([1,1,2])
        a=rnd.randint(50,200); d.ellipse([x-r,y-r,x+r,y+r],fill=(a,a,255))
    d.text((40,30),"SP-01 太空战场 · 据点坐标与航线图(代码绘制,游戏内4000x4000m,1:5压缩)",font=F(36,True),fill=(245,245,245))
    d.text((40,82),"原点=C中央轨道站 · +X东(红方) -X西(蓝方) +Y北 · 纵深±1500m · 设定20x20km压缩1:5",font=F(24),fill=(180,190,200))
    x0,x1,y0,y1=150,1898,170,1330
    def P(gx,gy):  # game meters -> px ; gy north up
        return (x0+(gx+2000)/4000*(x1-x0), y1-(gy+2000)/4000*(y1-y0))
    d.rectangle([x0,y0,x1,y1],outline=(90,120,150),width=3)
    for g in range(-2000,2001,500):
        px,_=P(g,0); _,py=P(0,g)
        d.line([px,y0,px,y1],fill=(28,38,52),width=1); d.line([x0,py,x1,py],fill=(28,38,52),width=1)
        d.text((px-30,y1+12),str(g),font=F(20),fill=(140,160,180))
        d.text((x0-72,py-12),str(g),font=F(20),fill=(140,160,180))
    # asteroid belt curved band
    for i in range(90):
        t=i/89; gy=-1900+t*3800; gx=260*math.sin(t*math.pi*1.15-0.4)
        if abs(gy)<260 or abs(gy-1150)<200 or abs(gy+1150)<200: continue
        px,py=P(gx+rnd.uniform(-130,130),gy+rnd.uniform(-70,70)); r=rnd.uniform(7,24)
        d.ellipse([px-r,py-r*0.75,px+r,py+r*0.75],fill=(96,84,72),outline=(140,122,100))
    d.text(P(330,1620),"小行星带",font=F(26,True),fill=(220,200,170))
    for label,gy in [("北缺口",1150),("中央隧道",0),("南缺口",-1150)]:
        px,py=P(0,gy); d.ellipse([px-16,py-16,px+16,py+16],outline=(255,200,90),width=4)
        d.text((px+24,py-15) if gy!=0 else (px-52,py-58),label,font=F(24,True),fill=(255,210,130))
    # debris band
    for i in range(36):
        px,py=P(rnd.uniform(-700,900),-1560+rnd.uniform(-130,130)); r=rnd.uniform(4,13)
        d.rectangle([px-r,py-r/2,px+r,py+r/2],fill=(110,100,92),outline=(160,150,140))
    d.text(P(-680,-1760),"残骸带",font=F(24,True),fill=(200,190,175))
    # deployment zones
    for gx,col,label in [(-1600,(46,140,220),"蓝方旗舰部署区"),(1600,(220,90,60),"红方旗舰部署区")]:
        px,py=P(gx,0); d.rectangle([px-105,py-190,px+105,py+190],outline=col,width=4)
        d.polygon([(px+52,py),(px-52,py-34),(px-52,py+34)],fill=col)
        d.text((px-95,py+205),label,font=F(24,True),fill=col)
    # routes: landing (orange), fighter (cyan), capital (purple)
    def route(pts,col,width=5,dash=False):
        pp=[P(*p) for p in pts]
        for i in range(len(pp)-1):
            if dash:
                for j in range(8):
                    t0,t1=j/8,(j+0.55)/8
                    d.line([pp[i][0]+(pp[i+1][0]-pp[i][0])*t0,pp[i][1]+(pp[i+1][1]-pp[i][1])*t0,
                            pp[i][0]+(pp[i+1][0]-pp[i][0])*t1,pp[i][1]+(pp[i+1][1]-pp[i][1])*t1],fill=col,width=width)
            else:
                d.line([pp[i],pp[i+1]],fill=col,width=width)
    route([(-1600,0),(-1000,900),(0,1150),(1000,900)],(255,150,50),5,True)     # landing north
    route([(-1600,0),(-1000,-900),(0,-1150),(1000,-900)],(255,150,50),5,True)  # landing south
    route([(-1600,0),(0,0),(1600,0)],(255,90,60),6,True)                        # central tunnel
    route([(-1600,500),(-600,1150),(600,1150),(1600,500)],(80,210,230),4)       # fighter north
    route([(-1600,-500),(-600,-1150),(600,-1150),(1600,-500)],(80,210,230),4)   # fighter south
    route([(-1600,900),(-500,1500),(500,1500),(1600,900)],(180,130,255),4)      # capital outer
    route([(-1600,-900),(-500,-1500),(500,-1500),(1600,-900)],(180,130,255),4)
    # points A-E
    pts=[("A 采矿站",-1000,900),("B 通信中继",-1000,-900),("C 中央轨道站",0,0),
         ("D 小行星要塞",1000,900),("E 燃料补给坞",1000,-900)]
    for label,gx,gy in pts:
        px,py=P(gx,gy); r=58 if label.startswith("C") else 40
        d.ellipse([px-r,py-r,px+r,py+r],fill=(24,32,44),outline=(255,170,70),width=5)
        if label.startswith("C"): d.ellipse([px-24,py-24,px+24,py+24],outline=(255,170,70),width=4)
        d.text((px-r,py+r+10),label,font=F(27,True),fill=(255,220,180))
        d.text((px-r,py+r+44),f"({gx},{gy})",font=F(21),fill=(170,190,210))
    d.text((40,H-96),"橙虚线=登陆航线 · 红虚线=中央隧道 · 青线=战机航线 · 紫线=主力舰外圈航线",font=F(24,True),fill=(230,230,230))
    d.text((40,H-56),"南缘下降航线通往星球第六大区轨道港 · 本图为布局示意,坐标冻结值见据点坐标表.md",font=F(23),fill=(170,180,190))
    os.makedirs(os.path.dirname(path),exist_ok=True); save_retry(img,path,quality=92)

def build_sp_pack():
    base=os.path.join(OUT,"SP-01-太空战场"); code="SP-01"
    mods=build_sp()
    d0=os.path.join(base,"00-设计原图"); os.makedirs(d0,exist_ok=True)
    srcdir=os.path.join(SPACE,"太空战场")
    orig=[("01-鸟瞰全战场.png","01-鸟瞰全战场-原图加注.jpg","SP-01 太空战场 · 鸟瞰全战场(AI概念原图加注) · 20x20km压缩1:5"),
          ("02-轨道站据点.png","02-轨道站据点-原图加注.jpg","SP-01 C中央轨道站据点(AI概念原图加注) · 环径游戏内约480m"),
          ("03-小行星带航线.png","03-小行星带航线-原图加注.jpg","SP-01 小行星带航线(AI概念原图加注) · 采矿站+导航浮标"),
          ("04-舰队对轰.png","04-舰队对轰-原图加注.jpg","SP-01 舰队对轰(AI概念原图加注) · 瑕疵:前景战机偏大气层造型,量产改太空战机"),
          ("05-登陆舰突破登舰口.png","05-登陆舰突破登舰口-原图加注.jpg","SP-01 登陆舰突破登舰口(AI概念原图加注) · 人物为概念示意")]
    for src,dst,cap in orig:
        caption_ai(os.path.join(srcdir,src),os.path.join(d0,dst),cap)
    caption_keep(os.path.join(srcdir,"06-平面布局图.png"),os.path.join(d0,"06-平面布局图-归位.jpg"),
                 "SP-01 太空战场 · 平面布局图归位(代码绘制原图2400x1800,加注不裁切) · A-E据点/航线/1:5压缩")
    for eid,name,dims,center,desc,rule in SP_ELEMS:
        mf=os.path.join(base,"01-元素",f"{eid}-{name}")
        cap=f"SP-01 {eid} {name} · {dims}"
        render(mods[eid],"iso","effect",cap+" · 效果图(代码渲染示意)",os.path.join(mf,f"{eid}-{name}-效果图.jpg"),stars=True)
        render(mods[eid],"iso","white",cap+" · 白膜图",os.path.join(mf,f"{eid}-{name}-白膜图.jpg"))
        render(mods[eid],"iso","topo",cap+" · 拓扑示意图(禁止照描)",os.path.join(mf,f"{eid}-{name}-拓扑示意图.jpg"))
        write(os.path.join(mf,"元素卡.md"),
f"""# SP-01 {eid} {name}

- 尺寸(游戏内,1:5压缩后):{dims}
- 坐标(m,原点=C中央轨道站,+X东/红方 -X西/蓝方 +Y北 Z上):{center}
- 构成:{desc}
- 玩法规则:{rule}
- 材质:MAT-01站体装甲为主,橙件MAT-02,发光MAT-03,玻璃MAT-04,岩体MAT-05,警示MAT-06(见03-材质包)
- 图:效果图/白膜图/拓扑示意图各1张,单组单图,代码渲染示意。
- 标注:本组为元素组示意渲染,非逐元素量产成品;拓扑/UV为代码低模示意,非真实网格导出,禁止照描。量产按04-文档/02-元素清单210元素逐件拆分,每元素单独文件夹单图。
""")
    sp_route_map(os.path.join(base,"02-布局","SP-01-据点坐标与航线图.jpg"))
    write(os.path.join(base,"02-布局","据点坐标表.md"),
"""# SP-01 太空战场 据点坐标表(冻结建议值)

坐标系:原点=C中央轨道站中心,+X东(红方),-X西(蓝方),+Y北,Z上;单位m(游戏内)。
设定尺度20x20km,压缩1:5,可玩平面4000x4000m,纵深±1500m。设计说明网格坐标换算:游戏坐标=(网格-10)x200m。

| 据点 | 设计网格 | 游戏坐标(X,Y,Z)m | 功能 | 占领方式 |
|---|---|---|---|---|
| A 采矿站 | (5,14.5) | (-1000,+900,0) | 矿石资源+舰船维修坪 | 登陆舰投送步兵占钻探平台 |
| B 通信中继 | (5,5.5) | (-1000,-900,0) | 全图雷达+指挥官呼叫(轨道打击/补给舱) | 步兵占中继塔控制舱 |
| C 中央轨道站 | (10,10) | (0,0,0) | 登舰争夺核心,双倍计分,站内三层步兵战 | 登舰后占指挥轴塔+居住环两点 |
| D 小行星要塞 | (15,14.5) | (+1000,+900,0) | 岩体内炮台群封锁北缺口 | 步兵清炮台舱/舰炮压制后登陆 |
| E 燃料补给坞 | (15,5.5) | (+1000,-900,0) | 燃料/弹药补给+复活舰停靠 | 步兵占补给坞控制室 |
| 蓝方旗舰部署区 | 西缘 | (-1600,0,0) 框300x240m | 指挥/复活母舰,不可占 | - |
| 红方旗舰部署区 | 东缘 | (+1600,0,0) 框300x240m | 指挥/复活母舰,不可占 | - |
| 北缺口 | 小行星带 | (0,+1150,0) | 战机/登陆咽喉 | - |
| 中央隧道 | 小行星带 | (0,0,0)对C | 登陆直达C咽喉 | - |
| 南缺口 | 小行星带 | (0,-1150,0) | 战机/登陆咽喉 | - |

规则冻结:舰船压制+登舰/登陆步兵占领,纯舰炮不能夺点;占领进度被敌方步兵在圈内打断。
A/B偏蓝、D/E偏红、C居中对开;开局中立但近方先到。
胜负:先到1000分胜(C双倍),或时限分高胜;击沉旗舰+300分并限补给;全占A-E触发轨道封锁加速产分。
航线:登陆航线北/南/中央隧道三选(浮标引导),战机航线走南北缺口,主力舰外圈航线对轰。
南缘下降航线通往星球第六大区轨道港(补给/撤离通道)。
""")
    material_pack2(base,code,SP_MATS)
    doc=os.path.join(base,"04-文档")
    write(os.path.join(doc,"01-参数卡.md"),
"""# SP-01 太空战场「碎环带轨道站」 参数卡(冻结建议值)

| 项 | 数值 |
|---|---|
| 设定尺度 | 20x20km,纵深±7.5km(设定) |
| 游戏内压缩 | 1:5,可玩平面4000x4000m,纵深±1500m;舰速/射程按压缩尺度调 |
| 中央轨道站 | 环径设定约2.4km/游戏内约480m;站内步兵区不压缩1:1,三层:机库/居住环/指挥轴塔 |
| 据点 | A采矿站/B通信中继/C中央轨道站/D小行星要塞/E燃料补给坞,坐标见02-布局/据点坐标表.md |
| 占领规则 | 舰船压制+登舰/登陆步兵占领;纯舰炮不能夺点;C双倍分需占两点 |
| 每方编制 | 旗舰1/巡洋2/驱逐3/航母机库舰1/登陆舰4/补给舰1;战机常驻12-16架轮换 |
| AI填线 | 每方AI舰船6-8艘/AI战机20-28架/AI步兵60-80;真人占舰长/小队长/飞行员/指挥官关键位,AI让位 |
| 胜负 | 先到1000分或时限分高胜;击沉旗舰+300分限补给;全占A-E轨道封锁加速产分;复活票池耗尽且无据点复活则败 |
| 三层战斗 | 主力舰对轰(外圈)/战机缠斗(南北缺口)/登陆登舰站内步兵(FPS本体)同场 |
| 配色 | 蓝方冷蓝#2EA8FF,红方锈红#AA4A2C,余烬橙#FF6A1A点缀;恒星侧光+行星弧光(南缘)方位参照 |
| 衔接 | 星球第六大区轨道港上空碎环带;轨道港货舱区→本图夺C→登陆打星球大区;C归属定下场轨道支援 |

造型基准:00-设计原图5张AI概念图+平面布局图;01-元素12组为同模代码工程渲染示意,细节密度低于AI概念图,建模以概念图补细节、以本卡与坐标表定尺寸位置。AI与代码差如实标注:04舰队对轰前景战机偏大气层造型须改太空战机;02环体局部结构为AI示意须重构可拆解结构;05人物为概念示意非定版人物。
""")
    rows="\n".join(f"| {e[0]} | {e[1]} | {e[2]} | {e[3]} | {e[4]} |" for e in SP_ELEMS)
    write(os.path.join(doc,"02-元素清单.md"),
f"""# SP-01 太空战场 元素清单(12元素组 + 210元素预估拆分)

本包01-元素为12组示意渲染;量产须按约210元素逐件拆分,每元素单独文件夹、单物件单图
(效果/白膜多方位、拓扑、材质PBR、爆炸、尺寸/坐标/面数/骨骼插槽、构建步骤与验收)。
210为设计预估,非已量产;AI/代码示意拓扑UV不得冒充真实网格。

## 12元素组(本包已出示意图)
| 编号 | 元素组 | 尺寸(游戏内) | 坐标(m) | 构成 |
|---|---|---|---|---|
{rows}

## 210元素预估拆分(按类别)
| 类别 | 数量 | 拆分要点 |
|---|---|---|
| 轨道设施 | 46 | 中央轨道站(环段/轴塔/对接臂/机库/太阳能翼/近防炮塔/散热片/货柜阵列/燃料罐群拆件)、采矿站(钻探塔/传送带/储罐/维修坪)、通信中继塔、燃料补给坞、小行星要塞(岩体/炮台舱/气闸)、导航浮标、雷达浮标 |
| 舰船 | 38 | 蓝/红旗舰、巡洋、驱逐、航母、登陆舰、补给舰(各含舰桥/主炮/近防/引擎/机库/登舰桥拆件,队色涂装两套);与S-01~S-07工程包复用须逐件核尺度 |
| 战机与小艇 | 18 | 蓝/红战机、截击机、维修艇、逃生舱、补给舱 |
| 小行星与残骸 | 72 | 大/中/小行星多型(掩体与碰撞)、残骸带舰体残段、碎片群、尘埃带体积件 |
| 站内步兵区 | 36 | 机库、居住环走廊、指挥舱、气闸门、掩体工事、货柜巷道、维修机器人轨道等 |
| 合计 | 210 | 46+38+18+72+36=210 |

## 210元素预估拆分(按本包12组归口)
| 归口 | 预估元素数 |
|---|---|
| E01 A采矿站 | 18 |
| E02 B通信中继 | 12 |
| E03 C中央轨道站 | 42 |
| E04 D小行星要塞 | 20 |
| E05 E燃料补给坞 | 18 |
| E06 小行星带掩体 | 34 |
| E07 残骸带 | 22 |
| E08 登陆航线浮标 | 10 |
| E09 旗舰部署区 | 8 |
| E10 战机航线 | 8 |
| E11 登舰桥 | 6 |
| E12 站内步兵区 | 12 |
| 合计 | 210 |
""")
    steps=["# SP-01 太空战场 照书施工步骤(Blender 4.x + UE5,单位m)\n",
"通用冻结规则:场景单位Metric,Unit Scale=1;原点=C站中心,+X东/红方,-X西/蓝方,+Y北,Z上;游戏内1:5压缩坐标,站内步兵区1:1单独子关卡原点对齐C站轴塔。每组做完对照01-元素效果图与02-布局航线图;禁止改坐标,禁止二选一。最后仅光影/材质粗糙度±0.05/岩体随机种子可微调。\n"]
    n=1
    for eid,name,dims,center,desc,rule in SP_ELEMS:
        steps.append(f"\n## {eid} {name}\n")
        seq=[
         f"新建集合 SP01_{eid};按尺寸{dims}建主体,集合原点置于坐标{center}。",
         f"构成照单逐件建:{desc}。圆柱件Vertices=24(环段/油罐32),岩体用IcoSphere细分2+Displace随机种子冻结后烘焙。",
         "硬边Ctrl+B倒角Width=构件厚0.03倍Segments=2;曲面Shade Smooth+Auto Smooth 35度;岩体Shade Flat保留棱面。",
         "面板线Knife(K)切线或薄盒凹槽,槽宽按构件尺度0.5%冻结;舷窗灯用Emissive贴图绑定不建实体。",
         "UV:U→Smart UV Project,Island Margin=0.003;站体大面Texel Density统一64px/m,站内步兵区1024px/m。",
         f"材质槽按元素卡分配MAT编号;命名 SP01_{eid}_LOD0;玩法规则挂点照填:{rule}。",
         f"验收:与01-元素/{eid}-{name}效果图同角度比对轮廓偏差≤3%,坐标偏差≤1m(站内≤0.05m)。",
        ]
        for s in seq:
            steps.append(f"{n}. {s}"); n+=1
    write(os.path.join(doc,"03-照书施工步骤.md"),"\n".join(steps)+"\n")
    write(os.path.join(doc,"04-组装顺序与验收清单.md"),
"""# SP-01 太空战场 组装顺序与验收

## 组装顺序(照此序)
1. C中央轨道站(E03)置于原点,环径480m,锁定;站内步兵区(E12)子关卡对齐轴塔。
2. A/B/D/E四据点(E01/E02/E04/E05)按坐标表落位,校验与C距离及对开关系。
3. 小行星带(E06)南北向弯曲带落位,留中央隧道/北缺口/南缺口三咽喉,缺口标志灯齐。
4. 残骸带(E07)偏南落位;登陆航线浮标(E08)三航线布点;战机航线(E10)门框对齐南北缺口。
5. 双方旗舰部署区(E09)西/东缘落位,部署框与复活标记校验;登舰桥(E11)挂登陆舰与C站气闸双端枢轴。
6. 全图对照00-设计原图01鸟瞰与06平面布局、02-布局航线图,逐据点核坐标。

## 验收清单(逐项打勾,任一不合格返工)
- [ ] 可玩平面4000x4000m/纵深±1500m,C环径480m,坐标表五据点偏差≤1m
- [ ] 12元素组齐全,每组效果/白膜/拓扑各1张+元素卡,无拼图裁切
- [ ] 三缺口通航净空:中央隧道对C,北/南缺口对战机航线,主力舰直射被带体遮断
- [ ] 占领规则挂点齐:舰船只能压制,步兵占点,C两点双倍,旗舰不可占
- [ ] 蓝/红队色贯穿舰船战机登陆舰,南缘行星方向参照一致
- [ ] 站内步兵区1:1三层连通,气闸开闭路线/低重力区标记齐
- [ ] LOD/HLOD与流关卡分区达标(见05),碰撞凸包齐,小行星碰撞与掩体一致
- [ ] AI填线刷点/航线样条齐:舰船巡逻线/战机航线/步兵守点登舰波次
""")
    write(os.path.join(doc,"05-LOD碰撞与UE5流关卡.md"),
"""# SP-01 太空战场 LOD/碰撞/UE5流关卡规格

| 对象 | LOD0面预算 | LOD1 | LOD2/HLOD | 切换距离(m) |
|---|---|---|---|---|
| C中央轨道站 | ≤900k | ≤380k | ≤120k | 0~1800/1800~3500/>3500 |
| A/B/D/E据点(每座) | ≤260k | ≤110k | ≤36k | 0~1200/1200~2800/>2800 |
| 小行星(单颗大/中/小) | ≤18k/8k/3k | ≤7k/3k/1.2k | ≤2k/900/400 | 按屏占比LOD |
| 残骸件(单件) | ≤12k | ≤5k | ≤1.6k | 按屏占比LOD |
| 站内步兵区 | ≤650k | ≤280k | 不做远LOD(室内流送) | 子关卡流送 |
| 浮标/登舰桥 | ≤20k/60k | ≤8k/25k | ≤3k/9k | 0~800/800~2000/>2000 |

- 碰撞:站体/据点每拆件1个凸包(UCX_SP01_Exx),环段逐段凸包;小行星用简化凸包与视觉掩体偏差≤5%;残骸大件凸包小碎片无碰撞;站内步兵区用简单盒体碰撞+气闸门动态碰撞。
- UE5流关卡:World Partition网格4000x4000m,Cell 500m;分区:C站核心常驻层,A/B/D/E四据点各一流送层,小行星带/残骸带HLOD层,站内步兵区独立子关卡(进入气闸触发流送),部署区常驻。
- HLOD:远景据点/带体合并HLOD代理,材质合并MAT-01/02/05三母材质;舰船/战机为动态Actor不进HLOD。
- 导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保拆件);Nanite:静态站体/岩体开,活动件(登舰桥/气闸/炮塔)关。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity引擎8/灯光3,TeamColor蓝#2EA8FF/红#AA4A2C。
- 性能冻结:同屏AI舰船≤16/战机≤56/步兵≤160为填线上限,超限先降AI战机数不降据点精度。
- 标注:本包拓扑/UV图为代码示意,非真实网格导出,禁止照描;LOD面数为预算规格,须建模后实测回填;210元素为预估拆分非已量产。
""")
    write(os.path.join(base,"README.md"),
"""# SP-01 太空战场「碎环带轨道站」工程包(批次D)

- 00-设计原图:5张AI概念原图加注+平面布局图归位,共6张
- 01-元素:12元素组(A/B/C/D/E据点/小行星带掩体/残骸带/登陆航线浮标/旗舰部署区/战机航线/登舰桥/站内步兵区)x3图(效果/白膜/拓扑)+元素卡
- 02-布局:据点坐标与航线图1张+据点坐标表.md
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/元素清单(含210元素预估拆分)/照书施工/组装验收/LOD碰撞UE5流关卡
- 查看版.html:一页总览

标准:单组单图,元素→拓扑→材质包紧随,坐标数值写死。20x20km压缩1:5,5据点A-E,舰船压制步兵占领,AI填线。AI概念与代码渲染差如实标注,拓扑UV禁止照描,210元素为预估非已量产。未上传GitHub,等用户查看确认。
""")
    design=[f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    elem_imgs=[f"01-元素/{e[0]}-{e[1]}/{e[0]}-{e[1]}-效果图.jpg" for e in SP_ELEMS]
    viewer(base,code,"太空战场「碎环带轨道站」",
      [("尺度","设定20x20km,压缩1:5,游戏内4000x4000m,纵深±1500m"),
       ("据点","A采矿站/B通信中继/C中央轨道站(双倍)/D小行星要塞/E燃料补给坞"),
       ("规则","舰船压制+登舰/登陆步兵占领,纯舰炮不能夺点;先到1000分胜"),
       ("AI填线","每方AI舰船6-8/战机20-28/步兵60-80,真人占关键位AI让位"),
       ("元素","12元素组示意+210元素预估拆分(非已量产)")],
      [("设计原图(5原图加注+平面布局归位)",design),
       ("布局(据点坐标与航线图)",["02-布局/SP-01-据点坐标与航线图.jpg"]),
       ("元素组效果图(12组,每组另有白膜+拓扑)",elem_imgs)],
      "文档:04-文档/01-参数卡.md 起五份;坐标表:02-布局/据点坐标表.md;材质:03-材质包。拓扑/UV为代码示意,禁止照描。")
    print(code,"done")

if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    only=sys.argv[1] if len(sys.argv)>1 else ""
    for v in VEHICLES:
        if not only or only==v["code"]: build_vehicle(v)
    if not only or only=="SP-01": build_sp_pack()
    print("ALL DONE ->",OUT,only)
