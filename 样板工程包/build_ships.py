#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""余烬太空样板:同模代码渲染(单物件单图,非拼图裁切)。AI定版图为造型基准,本渲染为工程示意。"""
import math, os, random, json, time
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=os.path.expanduser("~/workspace/proactivity/yujin-space/样板工程包")
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONTB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def F(s,b=False): return ImageFont.truetype(FONTB if b else FONT,s)

# colors
HULL=(52,57,64); HULL2=(38,42,48); HULL3=(70,76,84); DARK=(22,25,30)
ORANGE=(232,106,26); ORANGE2=(255,150,50); GLASS=(16,34,48); STEEL=(96,104,114)
GLOW=(255,140,40); GLOW2=(255,210,130); RED=(200,50,40)

faces=[]  # (verts,color,emissive,glow_r)
def add(verts,color,em=False,glow=0): faces.append((verts,color,em,glow))
def quad(a,b,c,d,color,em=False): add([a,b,c,d],color,em)

def box(cx,cy,cz,sx,sy,sz,color=HULL,ry=0,rz=0):
    pts=[]
    for dx in(-.5,.5):
        for dy in(-.5,.5):
            for dz in(-.5,.5):
                x,y,z=dx*sx,dy*sy,dz*sz
                if ry:
                    c,s=math.cos(ry),math.sin(ry); x,z=x*c-z*s,x*s+z*c
                if rz:
                    c,s=math.cos(rz),math.sin(rz); x,y=x*c-y*s,x*s+y*c
                pts.append((cx+x,cy+y,cz+z))
    # index dx,dy,dz bits: build explicit corners
    c={}
    i=0
    for dx in(-1,1):
        for dy in(-1,1):
            for dz in(-1,1):
                c[(dx,dy,dz)]=pts[i]; i+=1
    quads=[[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],   # +x
           [(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)], # -x
           [(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)],   # +y
           [(1,-1,-1),(-1,-1,-1),(-1,-1,1),(1,-1,1)], # -y
           [(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],   # +z
           [(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)]] # -z
    for q in quads: quad(*[c[k] for k in q],color)

def frustum_x(x1,w1,z1,h1,x2,w2,z2,h2,color=HULL):
    # section1 at x1, section2 at x2 ; corners (y,z): (-,-),(+,-),(+,+),(-,+)
    def sec(x,w,zc,h): return [(x,-w/2,zc-h/2),(x,w/2,zc-h/2),(x,w/2,zc+h/2),(x,-w/2,zc+h/2)]
    a,b=sec(x1,w1,z1,h1),sec(x2,w2,z2,h2)
    for i in range(4):
        j=(i+1)%4; quad(a[i],a[j],b[j],b[i],color)
    quad(a[3],a[2],a[1],a[0],color); quad(b[0],b[1],b[2],b[3],color)

def cyl(p1,p2,r,color=STEEL,n=14,cap=True):
    ax=tuple(p2[i]-p1[i] for i in range(3)); L=math.sqrt(sum(v*v for v in ax)) or 1
    ax=tuple(v/L for v in ax)
    ref=(0,0,1) if abs(ax[2])<0.9 else (0,1,0)
    u=tuple(ax[i]*0 for i in range(3))
    # u = normalize(cross(ax,ref)); v=cross(ax,u)
    cr=(ax[1]*ref[2]-ax[2]*ref[1],ax[2]*ref[0]-ax[0]*ref[2],ax[0]*ref[1]-ax[1]*ref[0])
    cl=math.sqrt(sum(v*v for v in cr)); u=tuple(v/cl for v in cr)
    v=(ax[1]*u[2]-ax[2]*u[1],ax[2]*u[0]-ax[0]*u[2],ax[0]*u[1]-ax[1]*u[0])
    ring1=[];ring2=[]
    for i in range(n):
        t=2*math.pi*i/n; d=tuple(u[k]*math.cos(t)+v[k]*math.sin(t) for k in range(3))
        ring1.append(tuple(p1[k]+d[k]*r for k in range(3)))
        ring2.append(tuple(p2[k]+d[k]*r for k in range(3)))
    for i in range(n):
        j=(i+1)%n; quad(ring1[i],ring1[j],ring2[j],ring2[i],color)
    if cap:
        add(list(reversed(ring1)),color); add(ring2,color)

def disc_x(x,cy,cz,r,color=GLOW,glow=1.0,n=20):
    pts=[(x,cy+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    add(list(reversed(pts)),color,True,glow*r)
    pts2=[(x-0.01,cy+r*0.55*math.cos(2*math.pi*i/n),cz+r*0.55*math.sin(2*math.pi*i/n)) for i in range(n)]
    add(list(reversed(pts2)),GLOW2,True,0)

def stripe_x(cx,cy,cz,sx,sz,color=ORANGE,side=1):
    box(cx,cy,cz,sx,0.18,sz,color)
def panels_top(x0,x1,y0,y1,z,n,seed=1,sz=0.25):
    rnd=random.Random(seed)
    for i in range(n):
        cx=rnd.uniform(x0,x1); cy=rnd.uniform(y0,y1)
        box(cx,cy,z,rnd.uniform(2,6),rnd.uniform(1.5,4),sz,rnd.choice([HULL2,HULL3,DARK]))
def panels_side(x0,x1,z0,z1,y,n,seed=2):
    rnd=random.Random(seed)
    for i in range(n):
        box(rnd.uniform(x0,x1),y,rnd.uniform(z0,z1),rnd.uniform(2,6),0.25,rnd.uniform(1,3),rnd.choice([HULL2,HULL3,DARK]))
def vents(cx,cy,cz,sx,sz,side=1,n=5):
    for i in range(n):
        box(cx,cy,cz-sz/2+sz*(i+0.5)/n,sx,0.3,sz/n*0.45,DARK)

# ---------- module builders: each returns via global faces ----------
def build_s05():
    M={}
    def mod(name,fn): 
        global faces; faces=[]; fn(); M[name]=list(faces)
    # M01 舰桥驾驶舱
    def m01():
        frustum_x(16,19,2.5,11, 30,13,1.5,8,HULL)
        frustum_x(30,13,1.5,8, 34,6,0.5,4.5,HULL2)
        # glass sloped front panels
        box(29.5,0,5.2,7,10.5,0.4,GLASS,ry=math.radians(28))
        box(26,6.8,4.6,8,0.35,3.2,GLASS); box(26,-6.8,4.6,8,0.35,3.2,GLASS)
        box(20,0,8.4,10,12,1.2,HULL3)
        stripe_x(24,8.2,-1.5,14,0.7); stripe_x(24,-8.2,-1.5,14,0.7)
        for s in(1,-1):
            for i in range(4): box(19+i*1.6,s*8.6,-3.2,0.9,0.2,1.6,ORANGE,rz=0)
        panels_side(18,28,-3,6,8.05,8,11); panels_side(18,28,-3,6,-8.05,8,12)
    mod("M01",m01)
    def m02():
        box(-6,0,2,46,20,12,HULL)
        box(-6,0,8.6,42,17,1.4,HULL3)
        box(-8,0,-4.8,36,15,2.2,HULL2)
        frustum_x(17,20,2,12, 20,19,2.5,11,HULL2)
        panels_top(-26,14,-7,7,9.45,26,21)
        panels_side(-26,14,-2,7,10.1,22,22); panels_side(-26,14,-2,7,-10.1,22,23)
        for s in(1,-1):
            stripe_x(-6,s*10.15,6.8,40,0.55)
            vents(-16,s*10.15,3.5,7,4); vents(8,s*10.15,-1,6,3.4)
            for i in range(6): box(-22+i*7,s*10.2,-3.4,1.1,0.25,0.7,GLOW)
    mod("M02",m02)
    def m03():
        box(-30.5,0,2,7,24,15,HULL2)
        box(-27.5,0,9.8,6,20,1.2,HULL3)
        for cy in(-7.5,7.5):
            for cz in(6,-2):
                cyl((-34.5,cy,cz),(-30,cy,cz),3.1,DARK,18)
                cyl((-34.8,cy,cz),(-34.2,cy,cz),3.45,STEEL,18)
                disc_x(-34.85,cy,cz,2.7)
        panels_side(-33,-28,-4,8,12.1,8,31); panels_side(-33,-28,-4,8,-12.1,8,32)
        for s in(1,-1): stripe_x(-30.5,s*12.15,8.6,6,0.6)
    mod("M03",m03)
    def m04():
        cyl((10,0,9.3),(10,0,10.6),3.4,HULL2,18)
        box(10.5,0,11.4,6.5,4.6,1.9,HULL3)
        box(12.5,0,11.9,3,3.4,1.2,HULL2)
        for s in(1,-1):
            cyl((13,s*1.1,11.9),(19.5,s*1.1,12.3),0.42,DARK,10)
            cyl((17.8,s*1.1,12.18),(19.5,s*1.1,12.3),0.58,STEEL,10)
        box(8,2.6,11.6,2.4,0.8,1.0,GLASS)
        stripe_x(10.5,2.4,10.9,5,0.45)
    mod("M04",m04)
    def m05():
        # rear ramp door between engines, closed
        box(-34.2,0,1.2,0.9,11,11.5,HULL3)
        for i in range(5): box(-34.75,0,-3.4+i*2.3,0.25,10.4,0.35,DARK)
        for i in range(6): box(-34.8,-4.5+i*1.8,-4.2,0.25,1.0,0.8,ORANGE)
        for s in(1,-1):
            cyl((-34.4,s*5.8,-4.6),(-34.4,s*5.8,6.8),0.45,STEEL,10)
            box(-34.7,s*3.5,5.6,0.3,1.6,0.9,GLOW)
    mod("M05",m05)
    def m06():
        # armor plate group: side+top plates slightly proud
        for s in(1,-1):
            for i in range(5):
                box(-22+i*9.5,s*10.45,4.6,8.2,0.7,3.6,HULL3 if i%2 else HULL2)
                box(-22+i*9.5,s*10.45,0.2,8.2,0.7,3.6,HULL2 if i%2 else HULL3)
                box(-22+i*9.5,s*10.85,6.2,8.2,0.25,0.5,ORANGE if i%2 else DARK)
        for i in range(4): box(-20+i*11,0,9.75,9.5,13,0.6,HULL2 if i%2 else HULL3)
        frustum_x(16,20.6,2,12.6,19,19.6,2.5,11.6,HULL3)
    mod("M06",m06)
    def m07():
        cyl((-2,0,9.3),(-2,0,11.2),2.6,HULL2,16)
        box(-2,0,12.2,3.4,3.4,2.0,HULL3)
        box(-0.8,0,13.6,0.35,4.6,2.6,DARK,ry=math.radians(-18))
        cyl((-2,0,13.2),(-2,0,15.4),0.16,STEEL,8)
        box(-2,0,15.5,2.6,0.18,0.18,STEEL); box(-2,0,14.6,0.18,2.2,0.18,STEEL)
        for dx,dy in[(6,5),(6,-5),(-12,6),(-12,-6),(-20,0)]:
            cyl((dx,dy,9.3),(dx,dy,12.6),0.09,STEEL,6)
        box(-2,1.85,12.2,2.2,0.25,1.1,GLASS)
    mod("M07",m07)
    def m08():
        for (cx,cy,cz) in[(24,8.6,6),(24,-8.6,6),(-24,11,7),(-24,-11,7),(24,8.6,-3),(24,-8.6,-3),(-24,11,-3.5),(-24,-11,-3.5)]:
            box(cx,cy,cz,3.2,1.6,2.6,HULL2)
            s=1 if cy>0 else -1
            cyl((cx,cy+s*0.8,cz),(cx,cy+s*1.7,cz),0.75,DARK,12)
            disc_x(cx,cy,cz,0.01,GLOW,0)  # placeholder tiny
            # glow disc facing outward: use small emissive box
            box(cx,cy+s*1.72,cz,1.0,0.12,1.0,GLOW)
    mod("M08",m08)
    def m09():
        for cx in(8,-16):
            for s in(1,-1):
                cyl((cx,s*6,-4.5),(cx+1.5,s*10.5,-10.5),1.15,HULL3,12)
                cyl((cx-3.5,s*5,-4.5),(cx+1.2,s*10.2,-10.2),0.55,STEEL,10)
                cyl((cx+1.5,s*10.5,-11.3),(cx+1.5,s*10.5,-10.4),3.0,DARK,18)
                box(cx+1.5,s*10.5,-9.6,2.2,2.2,1.4,HULL2)
                stripe_x(cx+0.8,s*9.2,-7.5,0.7,0.5)
    mod("M09",m09)
    def m10():
        for s in(1,-1):
            box(-12,s*12.2,2.5,20,4.4,7.5,HULL2)
            frustum_x(-22,4.4,2.5,7.5,-24.5,3.4,2.5,6,HULL3) if False else None
            box(-1.5,s*12.2,2.5,1.2,4.0,6.8,HULL3)
            vents(-4,s*14.5,3.5,5,4.5)
            stripe_x(-12,s*14.5,5.6,18,0.6)
            panels_side(-20,-4,0,5,s*14.45,8,41 if s>0 else 42)
            cyl((-22.5,s*12.2,2.5),(-24,s*12.2,2.5),1.7,DARK,14)
            disc_x(-24.05,s*12.2,2.5,1.35)
    mod("M10",m10)
    def m11():
        # A类: decal stripes / hazard / hull number plates (surface bound)
        for s in(1,-1):
            stripe_x(-2,s*10.95,0.2,34,0.9)
            for i in range(8): box(16+i*1.7,s*8.35,-2.6,1.0,0.2,1.8,ORANGE)
            box(22,s*9.05,1.8,3.4,0.2,2.6,ORANGE)
            box(22,s*9.18,1.8,2.2,0.12,1.5,DARK)
        for i in range(6): box(-34.85,-4.5+i*1.8,-4.2,0.2,1.0,0.8,ORANGE)
    mod("M11",m11)
    def m12():
        box(29.6,0,5.35,7.2,10.8,0.3,GLASS,ry=math.radians(28))
        for s in(1,-1):
            box(26,s*7.0,4.6,8,0.3,3.2,GLASS)
            for i in range(7): box(-22+i*6.5,s*10.95,-3.4,1.3,0.2,0.8,GLOW)
            box(-34.8,s*3.5,5.6,0.25,1.7,1.0,RED)
        box(10,2.65,11.6,2.4,0.25,1.0,GLASS)
    mod("M12",m12)
    return M

def build_s01():
    M={}
    def mod(name,fn):
        global faces; faces=[]; fn(); M[name]=list(faces)
    def m02():
        frustum_x(60,62,0,44, 170,34,-2,26,HULL)
        frustum_x(170,34,-2,26, 210,8,-4,10,HULL2)
        box(-40,0,0,210,64,46,HULL)
        box(-40,0,24.5,190,52,5,HULL3)
        box(-30,0,-25.5,170,44,6,HULL2)
        frustum_x(-145,64,0,46,-160,56,0,42,HULL2)
        panels_top(-130,150,-20,20,27.3,60,51,sz=0.8)
        panels_side(-130,150,-14,16,32.2,55,52); panels_side(-130,150,-14,16,-32.2,55,53)
        for s in(1,-1):
            stripe_x(40,s*32.3,14,240,1.4)
            vents(-90,s*32.3,-6,26,14); vents(90,s*26,-8,20,10)
            for i in range(14): box(-120+i*18,s*32.35,-16,2.4,0.5,1.4,GLOW)
    mod("M02",m02)
    def m01():
        box(-95,0,34,74,58,14,HULL2)
        frustum_x(-62,58,41,14,-128,40,41,14,HULL)  # sloped tower (x1 front)
        box(-98,0,50,52,40,10,HULL3)
        frustum_x(-74,40,58,8,-122,26,58,8,HULL2)
        box(-100,0,64,34,24,5,HULL3)
        # ring glass
        box(-64,0,43,2.2,50,5.5,GLASS)
        for s in(1,-1): box(-95,s*26.5,43,58,1.2,5.5,GLASS)
        box(-127,0,43,2,42,5.5,GLASS)
        for s in(1,-1): stripe_x(-95,s*29.3,31,66,1.2)
        panels_top(-118,-76,-14,14,66.8,16,61,sz=0.6)
        for i in range(10): box(-122+i*5.5,20.5,52,1.6,0.5,1.2,GLOW)
    mod("M01",m01)
    def m03():
        box(-178,0,0,42,86,52,HULL2)
        box(-160,0,27,36,70,4,HULL3)
        for cy in(-22,22):
            for cz in(13,-13):
                cyl((-206,cy,cz),(-196,cy,cz),11,DARK,22)
                cyl((-207,cy,cz),(-205,cy,cz),12,STEEL,22)
                disc_x(-207.2,cy,cz,9.5)
        # auxiliary side engines
        for s in(1,-1):
            cyl((-168,s*46,2),(-156,s*46,2),6.5,DARK,18)
            disc_x(-168.2,s*46,2,5.2)
            box(-158,s*42,2,26,10,26,HULL3)
        panels_side(-195,-162,-18,18,43.2,20,71); panels_side(-195,-162,-18,18,-43.2,20,72)
        for s in(1,-1): stripe_x(-178,s*43.3,20,38,1.4)
    mod("M03",m03)
    def turret(cx,cz=27):
        cyl((cx,0,cz),(cx,0,cz+4),13,HULL2,20)
        box(cx+2,0,cz+8,30,20,8,HULL3)
        box(cx+13,0,cz+9,12,15,6,HULL2)
        for s in(1,-1):
            cyl((cx+17,s*4.5,cz+9),(cx+52,s*4.5,cz+10.5),1.7,DARK,12)
            cyl((cx+44,s*4.5,cz+10.2),(cx+52,s*4.5,cz+10.5),2.2,STEEL,12)
        stripe_x(cx+2,10.2,cz+6,24,1.1); stripe_x(cx+2,-10.2,cz+6,24,1.1)
    def m04():
        turret(118); turret(48); turret(-22)
    mod("M04",m04)
    def m05():
        for s in(1,-1):
            box(-55,s*44,0,110,24,34,HULL2)
            box(-55,s*57,2,86,2.5,22,DARK)          # hangar opening dark
            box(-55,s*58.4,2,80,0.8,18,(58,44,30))  # lit interior
            for i in range(6): box(-88+i*13,s*58.9,-4,7,0.6,3.2,STEEL)
            box(-55,s*44,18.5,100,20,3.5,HULL3)
            stripe_x(-55,s*56.3,15,96,1.3)
            panels_side(-100,-12,-12,12,s*56.2,18,81 if s>0 else 82)
            for i in range(8): box(-92+i*11,s*56.3,-13.5,2,0.5,1.2,GLOW)
    mod("M05",m05)
    def m06():
        box(30,0,-33,150,20,10,HULL2)
        frustum_x(105,20,-33,10,150,10,-34,7,HULL3)
        cyl((120,0,-34),(172,0,-35),3.2,DARK,14)
        cyl((160,0,-34.8),(172,0,-35),4.0,STEEL,14)
        for s in(1,-1):
            stripe_x(30,s*10.3,-30,130,1.1)
            vents(0,s*10.3,-36,40,5)
        panels_side(-30,90,-37,-29,10.2,16,91)
    mod("M06",m06)
    def m07():
        for s in(1,-1):
            for i in range(6):
                box(-125+i*42,s*33.2,10,38,2.2,15,HULL3 if i%2 else HULL2)
                box(-125+i*42,s*33.2,-7,38,2.2,15,HULL2 if i%2 else HULL3)
                box(-125+i*42,s*34.5,16,38,0.6,1.2,ORANGE if i%2 else DARK)
            for i in range(3):
                box(95+i*38,s*24,2,34,2,24,HULL2 if i%2 else HULL3)
        for i in range(5): box(-120+i*55,0,27.8,48,44,1.6,HULL2 if i%2 else HULL3)
    mod("M07",m07)
    def m08():
        cyl((-100,0,66),(-100,0,76),1.1,STEEL,10)
        box(-100,0,78,16,1,1,STEEL); box(-100,0,74,1,13,1,STEEL)
        for dx,dy,h in[(-112,8,16),(-88,-9,14),(-116,-7,11),(-84,10,12),(-140,18,18),(-140,-18,18),(-152,0,15)]:
            cyl((dx,dy,52),(dx,dy,52+h),0.45,STEEL,8)
        for s in(1,-1):
            box(-72,s*20,56,10,6,7,HULL3)  # sensor domes base
            cyl((-72,s*20,59.5),(-72,s*20,63),3.4,GLASS,14)
            box(150,s*12,12,14,1.2,6,DARK) # bow sensor plate
        box(-100,0,70,7,7,4,HULL3)
        box(-96.3,0,70,0.8,5,2.6,GLASS)
    mod("M08",m08)
    def m09():
        for (cx,cy,cz) in[(180,16,8),(180,-16,8),(180,16,-14),(180,-16,-14),(-140,34,18),(-140,-34,18),(-140,34,-18),(-140,-34,-18),(60,34,18),(60,-34,18)]:
            box(cx,cy,cz,12,6,9,HULL2)
            s=1 if cy>0 else -1
            cyl((cx,cy+s*3,cz),(cx,cy+s*6.5,cz),2.7,DARK,14)
            box(cx,cy+s*6.6,cz,3.6,0.5,3.6,GLOW)
    mod("M09",m09)
    def m10():
        for (cx,cy,cz) in[(150,18,16),(150,-18,16),(-10,30,20),(-10,-30,20),(-150,30,24),(-150,-30,24),(80,0,-22)]:
            cyl((cx,cy,cz),(cx,cy,cz+3),4.6,HULL2,14)
            box(cx+1,cy,cz+5,9,6.5,3.6,HULL3)
            for s in(1,-1): cyl((cx+5,cy+s*1.6,cz+5.4),(cx+16,cy+s*1.6,cz+6.2),0.65,DARK,8)
    mod("M10",m10)
    def m11():
        for s in(1,-1):
            stripe_x(30,s*34.6,-2,300,2.0)
            for i in range(10): box(140+i*5.5,s*18.5,-9,3,0.6,5,ORANGE)
            box(120,s*28.5,6,12,0.6,8,ORANGE); box(120,s*28.9,6,8,0.4,5,DARK)
        for i in range(8): box(-199.5,-28+i*8,-21,0.6,4.5,2.4,ORANGE)
    mod("M11",m11)
    def m12():
        box(-63.8,0,43,1.6,51,5.8,GLASS)
        for s in(1,-1):
            box(-95,s*27.2,43,59,0.9,5.8,GLASS)
            for i in range(16): box(-130+i*17,s*34.7,-16,2.6,0.5,1.5,GLOW)
            for i in range(8): box(-92+i*11,s*59.2,10,2.2,0.5,1.3,GLOW2)
            box(-199.6,s*14,20,0.6,5,2.6,RED)
    mod("M12",m12)
    return M

# ---------- renderer ----------
VIEWS={
 "iso":   dict(u=(-0.85,0.45,0), v=(0.30,0.24,-1.0)),
 "front": dict(u=(0,1,0), v=(0,0,-1)),
 "back":  dict(u=(0,-1,0), v=(0,0,-1)),
 "side":  dict(u=(-1,0,0), v=(0,0,-1)),
 "top":   dict(u=(-1,0,0), v=(0,1,0)),
}
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):
    l=math.sqrt(sum(v*v for v in a)) or 1; return tuple(v/l for v in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))

def render(flist,view,mode,caption,path,W=2048,H=1152,stars=False,offset=None):
    if os.path.exists(path) and os.path.getsize(path)>20000: return path
    SS=1
    u=norm(VIEWS[view]["u"]); v=norm(VIEWS[view]["v"])
    to_cam=norm(tuple(-c for c in cross(u,v)))
    if view=="iso": to_cam=norm((0.42,0.78,0.46))
    items=[]
    for verts,color,em,glow in flist:
        if offset: verts=[tuple(p[k]+offset[k] for k in range(3)) for p in verts]
        # normal
        n=norm(cross(tuple(verts[1][k]-verts[0][k] for k in range(3)),
                     tuple(verts[2][k]-verts[0][k] for k in range(3))))
        if dot(n,to_cam)<=0.005 and not em: continue
        if em and dot(n,to_cam)<=-0.2: continue
        proj=[(dot(p,u),dot(p,v)) for p in verts]
        depth=dot(tuple(sum(p[k] for p in verts)/len(verts) for k in range(3)),to_cam)
        items.append((depth,proj,color,em,glow,n))
    if not items: raise ValueError("empty render "+path)
    xs=[p[0] for _,pr,_,_,_,_ in items for p in pr]; ys=[p[1] for _,pr,_,_,_,_ in items for p in pr]
    minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
    pad=0.07
    scale=min(W*(1-2*pad)/(maxx-minx or 1), H*(1-2*pad-0.06)/(maxy-miny or 1))
    cx=(minx+maxx)/2; cy=(miny+maxy)/2
    def S(p): return ((p[0]-cx)*scale+W/2)*SS, ((p[1]-cy)*scale+H*0.47)*SS
    img=Image.new("RGB",(W*SS,H*SS),(8,11,18) if stars else (16,19,24))
    d=ImageDraw.Draw(img)
    # vertical gradient
    for y in range(0,H*SS,8):
        t=y/(H*SS); c=(int(6+14*t),int(9+16*t),int(16+20*t)) if stars else (int(14+10*t),int(17+11*t),int(22+13*t))
        d.rectangle([0,y,W*SS,y+8],fill=c)
    if stars:
        rnd=random.Random(7)
        for i in range(450):
            x,y=rnd.uniform(0,W*SS),rnd.uniform(0,H*SS); r=rnd.choice([1,1,1,2,2,3])
            a=rnd.randint(60,220); d.ellipse([x-r,y-r,x+r,y+r],fill=(a,a,255))
    light=norm((0.45,0.75,0.85))
    items.sort(key=lambda t:t[0])
    glow_pts=[]
    for depth,proj,color,em,glow,n in items:
        pts=[S(p) for p in proj]
        if mode=="white":
            inten=0.55+0.45*max(0,dot(n,light)); g=int(225*inten)
            d.polygon(pts,fill=(g,g,g+4),outline=(90,95,102),width=2)
        elif mode=="topo":
            d.polygon(pts,fill=(34,40,48),outline=(70,200,220),width=2)
            if len(pts)==4:
                mids=[((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2,(pts[3][0]+pts[2][0])/2,(pts[3][1]+pts[2][1])/2),
                      ((pts[0][0]+pts[3][0])/2,(pts[0][1]+pts[3][1])/2,(pts[1][0]+pts[2][0])/2,(pts[1][1]+pts[2][1])/2)]
                for a in mids:
                    d.line([a[0],a[1],a[2],a[3]],fill=(160,95,45),width=1)
        else:
            if em: c=color
            else:
                inten=0.38+0.72*max(0,dot(n,light))
                # rim from top
                inten+=0.12*max(0,n[2])
                c=tuple(min(255,int(ch*inten)) for ch in color)
            d.polygon(pts,fill=c,outline=(5,6,8),width=2)
            if glow>0:
                gx=sum(p[0] for p in pts)/len(pts); gy=sum(p[1] for p in pts)/len(pts)
                glow_pts.append((gx,gy,glow*scale*SS))
    if glow_pts and mode=="effect":
        gl=Image.new("RGBA",img.size,(0,0,0,0)); gd=ImageDraw.Draw(gl)
        for gx,gy,gr in glow_pts:
            for k in range(5,0,-1):
                r=gr*(0.7+0.55*k); gd.ellipse([gx-r,gy-r,gx+r,gy+r],fill=(255,120,30,11))
        gl=gl.filter(ImageFilter.GaussianBlur(10))
        img=Image.alpha_composite(img.convert("RGBA"),gl).convert("RGB")
        d=ImageDraw.Draw(img)
    img=img.resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(img)
    d.rectangle([0,H-52,W,H],fill=(5,5,8))
    d.rectangle([0,H-52,6,H],fill=ORANGE)
    d.text((22,H-40),caption,font=F(25,True),fill=(240,240,240))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    save_retry(img,path,quality=92)
    return path

def caption_ai(src,path,caption):
    img=Image.open(src).convert("RGB").resize((2048,1152),Image.LANCZOS)
    d=ImageDraw.Draw(img)
    d.rectangle([0,1152-52,2048,1152],fill=(5,5,8)); d.rectangle([0,1152-52,6,1152],fill=ORANGE)
    d.text((22,1152-40),caption,font=F(25,True),fill=(240,240,240))
    save_retry(img,path,quality=92)

# ---------- layout plan ----------
def layout(ship,path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    W,H=2048,1152; img=Image.new("RGB",(W,H),(13,17,23)); d=ImageDraw.Draw(img)
    code,name,L,Wd=ship["code"],ship["name"],ship["L"],ship["W"]
    d.text((40,28),f"{code} {name} · 内部舱室布局俯视图(代码绘制)",font=F(38,True),fill=(245,245,245))
    d.text((40,82),f"舰长 {L}m · 舰宽 {Wd}m · 艏←→艉 · 岗位站位为冻结建议值,施工按参数卡坐标",font=F(24),fill=(180,190,200))
    # hull outline: bow left
    x0,x1,y0,y1=110,1938,300,860
    bow=[(x0,(y0+y1)/2),(x0+330,y0+40),(x1-160,y0),(x1,y0+70),(x1,y1-70),(x1-160,y1),(x0+330,y1-40)]
    d.polygon(bow,fill=(30,36,44),outline=(120,200,220),width=4)
    rooms=ship["rooms"]  # (label, fx0,fx1,fy0,fy1,color)
    for label,fx0,fx1,fy0,fy1,col in rooms:
        rx0=x0+(x1-x0)*fx0; rx1=x0+(x1-x0)*fx1; ry0=y0+(y1-y0)*fy0; ry1=y0+(y1-y0)*fy1
        d.rectangle([rx0,ry0,rx1,ry1],fill=col,outline=(10,12,16),width=3)
        tw=d.textlength(label,font=F(25,True))
        if rx1-rx0>tw+8 and ry1-ry0>44:
            d.text(((rx0+rx1-tw)/2,ry0+14),label,font=F(25,True),fill=(245,245,245))
    # central corridor
    cy=(y0+y1)/2; d.rectangle([x0+180,cy-16,x1-60,cy+16],fill=(90,55,30),outline=(232,140,60),width=2)
    d.text((x0+200,cy-42),"中央主通道",font=F(22,True),fill=(255,180,110))
    for label,fx,fy in ship["stations"]:
        px=x0+(x1-x0)*fx; py=y0+(y1-y0)*fy
        d.ellipse([px-13,py-13,px+13,py+13],fill=ORANGE,outline=(255,255,255),width=3)
        d.text((px+18,py-14),label,font=F(24,True),fill=(255,220,180))
    # dimension line
    d.line([x0,940,x1,940],fill=(160,180,200),width=3)
    for x in(x0,x1): d.line([x,925,x,955],fill=(160,180,200),width=3)
    t=f"{L} m"; d.text(((x0+x1-d.textlength(t,font=F(28,True)))/2,955),t,font=F(28,True),fill=(220,230,240))
    d.text((40,H-46),"橙点=岗位站位 · 逃生舱沿舷侧均布 · 本图为布局示意,舱壁/管线以施工步骤数值冻结",font=F(23),fill=(170,180,190))
    save_retry(img,path,quality=92)

# ---------- materials ----------
MATS=[
 ("MAT-01-舰体装甲","深灰黑装甲",(52,57,64),0.62,0.85,"面板线/铆钉/划痕走Normal+AO,边缘掉漆露金属"),
 ("MAT-02-余烬橙涂装","余烬橙条纹",(232,106,26),0.48,0.35,"条纹/舷号/警示带,磨损遮罩边缘"),
 ("MAT-03-引擎发光","引擎辉光",(255,140,40),0.25,0.0,"Emissive强度8,中心近白外圈橙,随油门曲线"),
 ("MAT-04-舰桥玻璃","深色玻璃",(16,34,48),0.08,0.9,"不透明深色+高光,不做真实透射省性能"),
 ("MAT-05-散热格栅","格栅暗金属",(22,25,30),0.78,0.7,"格栅凹凸Normal,热区微橙Emissive"),
 ("MAT-06-警示涂装","警示斜纹",(240,170,30),0.55,0.2,"坡道/舱门/起落架警示带,45度斜纹"),
]
def material_pack(base,code):
    rnd=random.Random(99)
    for mid,name,rgb,rough,metal,note in MATS:
        folder=os.path.join(base,"03-材质包",mid); os.makedirs(folder,exist_ok=True)
        chans={}
        # BaseColor with panel noise
        img=Image.new("RGB",(1024,1024),rgb); d=ImageDraw.Draw(img)
        for i in range(260):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); w,h=rnd.uniform(30,180),rnd.uniform(20,120)
            f=rnd.uniform(0.82,1.18); c=tuple(min(255,int(ch*f)) for ch in rgb)
            d.rectangle([x,y,x+w,y+h],fill=c,outline=tuple(int(ch*0.55) for ch in rgb),width=2)
        if "警示" in name:
            for i in range(-8,16): d.polygon([(i*128,1024),(i*128+512,0),(i*128+640,0),(i*128+128,1024)],fill=(25,25,28))
        chans["BaseColor"]=img
        g=int(rough*255); img=Image.new("RGB",(1024,1024),(g,g,g)); d=ImageDraw.Draw(img)
        for i in range(200):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); gg=max(0,min(255,g+rnd.randint(-45,45)))
            d.rectangle([x,y,x+rnd.uniform(30,160),y+rnd.uniform(20,110)],fill=(gg,gg,gg))
        chans["Roughness"]=img
        g=int(metal*255); img=Image.new("RGB",(1024,1024),(g,g,g)); d=ImageDraw.Draw(img)
        for i in range(120):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); gg=max(0,min(255,g+rnd.randint(-30,30)))
            d.rectangle([x,y,x+rnd.uniform(30,160),y+rnd.uniform(20,110)],fill=(gg,gg,gg))
        chans["Metallic"]=img
        img=Image.new("RGB",(1024,1024),(128,128,255)); d=ImageDraw.Draw(img)
        for i in range(16):
            d.line([i*64,0,i*64,1024],fill=(90,128,255),width=5); d.line([0,i*64,1024,i*64],fill=(128,90,255),width=5)
        for i in range(300):
            x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); d.ellipse([x-4,y-4,x+4,y+4],fill=(160,160,255))
        chans["Normal"]=img
        if "发光" in name or "格栅" in name:
            img=Image.new("RGB",(1024,1024),(0,0,0)); d=ImageDraw.Draw(img)
            for i in range(60):
                x,y=rnd.uniform(0,1024),rnd.uniform(0,1024)
                d.ellipse([x-40,y-40,x+40,y+40],fill=(255,140,40) if "发光" in name else (90,35,8))
            chans["Emissive"]=img
        for ch,im in chans.items():
            save_retry(im,os.path.join(folder,f"{mid}_{ch}.png"))
        with open(os.path.join(folder,"材质说明.md"),"w",encoding="utf-8") as f:
            f.write(f"# {mid} {name}\n\n- 归属:{code}\n- BaseColor RGB:{rgb}\n- Roughness 冻结值:{rough}\n- Metallic 冻结值:{metal}\n- 贴图:2048x2048(本示意通道图1024,正式烘焙升2048),sRGB仅BaseColor/Emissive,其余Linear\n- 要点:{note}\n- 标注:程序化生成示意通道,非烘焙PBR;正式版须高模烘焙Normal/AO后替换,数值不变。\n")


def save_retry(img,path,**kw):
    for i in range(8):
        try:
            img.save(path,**kw); return
        except OSError:
            time.sleep(5*(i+1))
    img.save(path,**kw)

print("module loaded")
