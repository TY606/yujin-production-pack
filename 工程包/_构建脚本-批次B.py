#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""余烬太空线批次B:S-06运输补给舰/S-07采矿舰/S-08战机。
复用样板渲染引擎 build_ships.py(同模代码渲染,单物件单图)。
AI定版图为造型基准;代码渲染细节密度低于AI图,拓扑/UV为示意,材质程序化,如实标注。
OUT默认 ~/workspace/proactivity/yujin-space/工程包,可用环境变量 BATCHB_OUT 覆盖(配额满时先建/tmp)。"""
import os, sys, math, shutil, html
sys.path.insert(0, os.path.expanduser("~/workspace/proactivity/yujin-space/样板工程包"))
import build_ships as B
from build_ships import (box, frustum_x, cyl, disc_x, stripe_x, panels_top, panels_side,
                         vents, render, caption_ai, layout, material_pack, add, quad,
                         HULL, HULL2, HULL3, DARK, ORANGE, ORANGE2, GLASS, STEEL, GLOW, GLOW2, RED)
YELLOW=(240,170,30); WHITE=(225,228,232); BLUE=(46,168,255)

OUT=os.environ.get("BATCHB_OUT") or os.path.expanduser("~/workspace/proactivity/yujin-space/工程包")
SRC=os.path.expanduser("~/workspace/proactivity/yujin-space/设计原图")

def collector():
    M={}
    def mod(name,fn):
        B.faces=[]; fn(); M[name]=list(B.faces)
    return M,mod

def prism_xy(pts,z0,z1,color=HULL):
    top=[(x,y,z1) for x,y in pts]; bot=[(x,y,z0) for x,y in pts]
    add(top,color); add(list(reversed(bot)),color)
    for i in range(len(pts)):
        j=(i+1)%len(pts); quad(bot[i],bot[j],top[j],top[i],color)
def prism_xz(pts,y0,y1,color=HULL):
    a=[(x,y0,z) for x,z in pts]; b=[(x,y1,z) for x,z in pts]
    add(list(reversed(a)),color); add(b,color)
    for i in range(len(pts)):
        j=(i+1)%len(pts); quad(a[i],a[j],b[j],b[i],color)
def cone_x(x1,x2,cy,cz,r1,r2,color=STEEL,n=16):
    ring=[]
    for x,r in ((x1,r1),(x2,r2)):
        ring.append([(x,cy+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)])
    for i in range(n):
        j=(i+1)%n; quad(ring[0][i],ring[0][j],ring[1][j],ring[1][i],color)
    add(list(reversed(ring[0])),color); add(ring[1],color)
def beam(p1,p2,r,color=STEEL,n=8): cyl(p1,p2,r,color,n)

# 快速渲染:与样板render同视觉,但polygon fill/outline分开画(PIL合画会逐面全图paste,极慢)
import random as _rnd
from PIL import Image as _Image, ImageDraw as _Draw, ImageFilter as _Filter
def fast_render(flist,view,mode,caption,path,W=2048,H=1152,stars=False,offset=None):
    if os.path.exists(path) and os.path.getsize(path)>20000: return path
    u=B.norm(B.VIEWS[view]["u"]); v=B.norm(B.VIEWS[view]["v"])
    to_cam=B.norm(tuple(-c for c in B.cross(u,v)))
    if view=="iso": to_cam=B.norm((0.42,0.78,0.46))
    items=[]
    for verts,color,em,glow in flist:
        if offset: verts=[tuple(p[k]+offset[k] for k in range(3)) for p in verts]
        n=B.norm(B.cross(tuple(verts[1][k]-verts[0][k] for k in range(3)),
                         tuple(verts[2][k]-verts[0][k] for k in range(3))))
        if B.dot(n,to_cam)<=0.005 and not em: continue
        if em and B.dot(n,to_cam)<=-0.2: continue
        proj=[(B.dot(p,u),B.dot(p,v)) for p in verts]
        depth=B.dot(tuple(sum(p[k] for p in verts)/len(verts) for k in range(3)),to_cam)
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
    light=B.norm((0.45,0.75,0.85))
    items.sort(key=lambda t:t[0])
    glow_pts=[]
    for depth,proj,color,em,glow,n in items:
        pts=[S(p) for p in proj]
        if mode=="white":
            inten=0.55+0.45*max(0,B.dot(n,light)); g=int(225*inten)
            d.polygon(pts,fill=(g,g,g+4)); d.line(pts+[pts[0]],fill=(90,95,102),width=2)
        elif mode=="topo":
            d.polygon(pts,fill=(34,40,48)); d.line(pts+[pts[0]],fill=(70,200,220),width=2)
            if len(pts)==4:
                d.line([((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2),((pts[3][0]+pts[2][0])/2,(pts[3][1]+pts[2][1])/2)],fill=(160,95,45),width=1)
                d.line([((pts[0][0]+pts[3][0])/2,(pts[0][1]+pts[3][1])/2),((pts[1][0]+pts[2][0])/2,(pts[1][1]+pts[2][1])/2)],fill=(160,95,45),width=1)
        else:
            if em: c=color
            else:
                inten=0.38+0.72*max(0,B.dot(n,light))+0.12*max(0,n[2])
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
    d.text((22,H-40),caption,font=B.F(25,True),fill=(240,240,240))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    B.save_retry(img,path,quality=92)
    return path
render=fast_render
def hazard_row_x(x0,n,dx,y,z,sx=1.0,sz=1.8):
    for i in range(n): box(x0+i*dx,y,z,sx,0.22,sz,ORANGE if i%2==0 else DARK)
def lamp(cx,cy,cz,s=1.0):
    box(cx,cy,cz,1.6*s,1.6*s,1.6*s,HULL2); box(cx+0.85*s,cy,cz,0.25*s,1.25*s,1.25*s,GLOW2)
def ciws(cx,cy,cz,sc=1.0,up=1):
    cyl((cx,cy,cz),(cx,cy,cz+up*1.6*sc),2.2*sc,HULL2,16)
    box(cx+0.4*sc,cy,cz+up*2.6*sc,5.2*sc,3.4*sc,2.0*sc,HULL3)
    box(cx+2.6*sc,cy,cz+up*2.9*sc,2.2*sc,2.4*sc,1.4*sc,HULL2)
    for s in(1,-1):
        cyl((cx+3.4*sc,cy+s*0.8*sc,cz+up*2.9*sc),(cx+9*sc,cy+s*0.8*sc,cz+up*3.6*sc),0.32*sc,DARK,8)
        cyl((cx+7.6*sc,cy+s*0.8*sc,cz+up*3.45*sc),(cx+9*sc,cy+s*0.8*sc,cz+up*3.6*sc),0.48*sc,STEEL,8)
    box(cx-1.2*sc,cy+1.75*sc,cz+up*2.8*sc,1.8*sc,0.25*sc,1.0*sc,GLASS)
    stripe_x(cx+0.4*sc,cy+1.78*sc,cz+up*1.9*sc,4.4*sc,0.45*sc)

# ================= S-06 运输补给舰 210x58x46,货箱48+燃料罐12,尾舰桥,无炮塔 =================
def build_s06():
    M,mod=collector()
    XS=[-50+i*13.6 for i in range(12)]  # 12货位站 x=-50..99.6
    def m01():  # 尾部舰桥塔 x-92..-64,z6..23
        box(-78,0,9,30,26,7,HULL2)
        frustum_x(-64,24,15,13,-92,18,15,13,HULL)
        box(-76,0,21.8,26,20,2.4,HULL3)
        box(-63.4,0,17.5,1.6,19,5.2,GLASS)
        for s in(1,-1):
            box(-77,s*11.2,17.5,24,1.0,5.2,GLASS)
            stripe_x(-78,s*13.2,8.5,28,0.9)
            panels_side(-90,-66,10,20,s*12.15,12,601 if s>0 else 602)
            for i in range(6): box(-88+i*4.2,s*13.25,12.4,1.6,0.3,1.0,GLOW)
            hazard_row_x(-90,7,4.0,s*13.25,5.8,1.8,1.6)
        box(-92.4,0,17.5,1.2,15,5.0,GLASS)
        panels_top(-88,-66,-8,8,23.1,14,603,sz=0.5)
        cyl((-84,0,23),(-84,0,27.5),0.35,STEEL,8); box(-84,0,27.8,7,0.4,0.4,STEEL)
        for dx,dy in[(-70,8),(-70,-8),(-88,7),(-88,-7)]:
            cyl((dx,dy,23),(dx,dy,26.5),0.16,STEEL,6)
    mod("M01",m01)
    def m02():  # 脊柱龙骨外露桁架
        box(2,0,0,196,7,7,HULL2)
        for s in(1,-1):
            for zz in(8.5,-8.5):
                box(4,s*9.5,zz,192,1.6,1.6,STEEL)
            for i in range(25):
                x=-90+i*8
                beam((x,s*9.5,-8.5),(x,s*9.5,8.5),0.55,HULL3,6)
                if i<24: beam((x,s*9.5,-8.5),(x+8,s*9.5,8.5),0.42,STEEL,6)
            stripe_x(4,s*3.7,2.6,190,0.8)
            for i in range(16): box(-84+i*12,s*3.75,-2.4,2.0,0.3,1.1,GLOW)
        for i in range(13):
            x=-88+i*16
            box(x,0,9.3,1.8,21,1.8,HULL3); box(x,0,-9.3,1.8,21,1.8,HULL3)
        frustum_x(100,15,0,15,105,6,0,7,HULL3)
        box(105.2,0,0,0.8,4.5,4.5,ORANGE)
        cyl((96,0,7.5),(96,0,11),1.6,HULL2,12); box(96,0,12,3.4,3.4,2.0,GLASS)
        panels_top(-80,90,-2.5,2.5,3.7,26,611,sz=0.4)
        vents(-70,3.7,-0.5,16,4); vents(-70,-3.7,-0.5,16,4); vents(60,3.7,-0.5,16,4); vents(60,-3.7,-0.5,16,4)
    mod("M02",m02)
    def m03():  # 双主引擎
        box(-94,0,-9,18,34,20,HULL2)
        box(-88,0,-0.5,10,28,3,HULL3)
        for cy in(-10.5,10.5):
            cyl((-108,cy,-10),(-99,cy,-10),6.8,DARK,22)
            cyl((-108.6,cy,-10),(-107.4,cy,-10),7.5,STEEL,22)
            disc_x(-108.7,cy,-10,5.9)
            for k in range(8):
                a=2*math.pi*k/8
                box(-104,cy+7.3*math.cos(a),-10+7.3*math.sin(a),7,1.1,1.1,HULL3)
        for s in(1,-1):
            panels_side(-102,-86,-16,-3,s*17.15,10,621 if s>0 else 622)
            stripe_x(-94,s*17.2,0.2,16,0.9)
            vents(-94,s*17.2,-14,9,5)
            hazard_row_x(-101,5,3.6,s*17.25,-18.2,1.7,1.5)
    mod("M03",m03)
    def m04():  # 货箱挂架组
        for x in XS:
            for s in(1,-1):
                for zz in(-4.5,6.5):
                    box(x,s*10.6,zz,13.4,1.4,1.4,STEEL)
                    box(x,s*27.6,zz+(5.2 if zz>0 else -5.2),13.4,1.2,1.2,HULL3)
                    for dx in(-6.2,6.2):
                        beam((x+dx,s*10.6,zz),(x+dx,s*27.6,zz+(5.2 if zz>0 else -5.2)),0.5,STEEL,6)
                        box(x+dx,s*27.6,zz,1.3,1.3,10.6,HULL2)
                        box(x+dx,s*27.6,zz+(5.4 if zz>0 else -5.4),1.7,1.7,1.0,ORANGE)
                beam((x-6.2,s*27.6,-9.7),(x+6.2,s*27.6,11.7),0.4,STEEL,6)
    mod("M04",m04)
    def m05():  # 标准货箱48
        for idx,x in enumerate(XS):
            for s in(1,-1):
                for tier,zz in enumerate((-4.5,6.5)):
                    col=[HULL,HULL3,HULL2][(idx+tier+(0 if s>0 else 1))%3]
                    box(x,s*19,zz,13,16,9,col)
                    for i in range(6):
                        box(x-5.4+i*2.16,s*27.15,zz,0.85,0.35,8.2,DARK)
                    box(x,s*27.2,zz+3.4,12.2,0.3,0.9,ORANGE if (idx+tier)%3==0 else STEEL)
                    box(x-3.2,s*27.25,zz-1.6,4.6,0.28,2.6,WHITE if (idx+tier)%2 else ORANGE)
                    box(x+4.4,s*27.25,zz-2.8,1.5,0.28,1.5,GLOW)
                    for dx in(-6.1,6.1):
                        for dz in(-4.1,4.1): box(x+dx,s*26.6,zz+dz,0.9,1.2,0.9,STEEL)
                    box(x,s*19,zz+4.65,11,14,0.35,HULL2)
    mod("M05",m05)
    def m06():  # 燃料罐12
        for i in range(6):
            x=-44+i*27.2
            for s in(1,-1):
                cyl((x-8,s*19,-15.5),(x+8,s*19,-15.5),4.5,HULL3,20)
                cone_x(x+8,x+10.2,s*19,-15.5,4.5,2.2,HULL2,20)
                cone_x(x-10.2,x-8,s*19,-15.5,2.2,4.5,HULL2,20)
                for dx in(-5.5,0,5.5):
                    cyl((x+dx-0.55,s*19,-15.5),(x+dx+0.55,s*19,-15.5),4.78,ORANGE if dx==0 else STEEL,20)
                beam((x-4,s*19,-11.2),(x-4,s*10.5,-8.5),0.6,STEEL,8)
                beam((x+4,s*19,-11.2),(x+4,s*10.5,-8.5),0.6,STEEL,8)
                cyl((x,s*19,-11),(x,s*19,-9.2),0.9,DARK,10)
                box(x+2.5,s*23.6,-15.5,3.6,0.3,1.6,WHITE)
                hazard_row_x(x-6,5,3.0,s*23.55,-18.6,1.4,1.3)
    mod("M06",m06)
    def m07():  # 货运机械臂x2
        box(10,0,12.6,150,3.2,1.6,HULL2)
        for i in range(16): box(-58+i*9.4,0,13.6,1.4,4.4,0.7,STEEL)
        for bx,s in((34,1),(-24,-1)):
            cyl((bx,0,13.4),(bx,0,16.4),2.6,HULL3,16)
            box(bx,0,17.2,6,6,2.2,HULL2)
            beam((bx,0,18),(bx+10,s*13,20.5),1.15,HULL3,10)
            cyl((bx+10,s*13,20.5),(bx+10,s*13,22.2),1.7,DARK,12)
            beam((bx+10,s*13,20.5),(bx+19,s*21,14.5),0.9,HULL3,10)
            cyl((bx+19,s*21,14.5),(bx+19,s*21,16.2),1.4,DARK,12)
            beam((bx+19,s*21,14.5),(bx+19,s*21,9.5),0.45,STEEL,8)
            box(bx+19,s*21,8.6,4.6,4.6,1.4,ORANGE)
            for dx in(-1.8,1.8):
                for dy in(-1.8,1.8): box(bx+19+dx,s*21+dy,7.4,0.8,0.8,1.6,STEEL)
            stripe_x(bx,s*3.1,17.2,5,0.6)
    mod("M07",m07)
    def m08():  # 近防炮x4
        ciws(88,0,10.5,0.95); ciws(-58,0,10.5,0.95)
        ciws(16,12.5,-12.5,0.9,up=-1); ciws(16,-12.5,-12.5,0.9,up=-1)
    mod("M08",m08)
    def m09():
        cyl((70,0,9.3),(70,0,14.5),0.5,STEEL,8)
        box(70,0,15.8,1.0,9,3.6,DARK)
        box(70.6,0,15.8,0.35,7.6,2.6,GLASS)
        for dx,dy,h in[(52,8,7),(52,-8,7),(-38,9,8),(-38,-9,8),(92,6,5),(92,-6,5)]:
            cyl((dx,dy,9.3),(dx,dy,9.3+h),0.22,STEEL,6)
            box(dx,dy,9.6+h,1.1,1.1,0.8,GLOW)
        for s in(1,-1):
            cyl((-66,s*15,14),(-66,s*15,17.6),2.4,GLASS,14)
            box(100,s*7,4,6,0.8,4,DARK)
    mod("M09",m09)
    def m10():
        for cx in(92,-60):
            for s in(1,-1):
                for cz in(9,-9):
                    box(cx,s*11.5,cz,4.4,3.4,3.6,HULL2)
                    cyl((cx,s*13.2,cz),(cx,s*15.4,cz),1.15,DARK,12)
                    box(cx,s*15.55,cz,1.5,0.25,1.5,GLOW)
        for s in(1,-1):
            box(-76,s*15.5,-4,20,1.2,12,HULL2)
            vents(-76,s*16.2,-4,17,10,n=8)
            box(30,s*10.8,-11.8,60,0.9,2.6,HULL2)
            vents(30,s*11.35,-11.8,56,2.0,n=4)
    mod("M10",m10)
    def m11():
        for s in(1,-1):
            stripe_x(4,s*10.35,8.5,186,1.1)
            hazard_row_x(-56,26,6.4,s*28.35,-10.6,3.0,1.7)
            box(-78,s*13.3,13.2,9,0.3,4.2,ORANGE); box(-78,s*13.5,13.2,6,0.25,2.6,DARK)
            for i in range(10): box(-48+i*15,s*28.35,12.6,4.5,0.3,1.2,ORANGE if i%2 else WHITE)
    mod("M11",m11)
    def m12():
        box(-63.1,0,17.5,0.7,19.4,5.5,GLASS)
        for s in(1,-1):
            box(-77,s*11.85,17.5,24.4,0.5,5.5,GLASS)
            for i in range(18): box(-84+i*10.5,s*10.4,10.6,1.9,0.35,0.95,GLOW)
            box(-103.2,s*10.5,-2.2,0.5,4.2,1.8,RED)
            box(101,s*8.2,6.5,2.2,0.4,1.2,GLOW2)
    mod("M12",m12)
    return M

S06_MODS=[
 ("M01","尾部舰桥塔","B实体建模","30x26x17m","(-78,0,14)","(-18,0,26)","尾部高舰桥,前向环形玻璃俯瞰货串","玻璃高5.2m,塔顶z=23,桅杆顶27.8"),
 ("M02","脊柱龙骨桁架","B实体建模","200x21x20m","(2,0,0)","(0,0,34)","外露龙骨:箱梁+四纵梁+斜撑+环框","纵梁y=±9.5,z=±8.5;环框间距16m;艏鼻x=105"),
 ("M03","双主引擎组","B实体建模","24x34x20m","(-96,0,-9)","(-34,0,-6)","双主引擎,喷口直径13.6m","喷口中心y=±10.5,z=-10,尾端x=-108.7"),
 ("M04","货箱挂架组","B实体建模","12站x2舷x2层","(25,±19,1)","(0,0,-30)","挂梁/护栏/外角立柱/橙锁具","货位站x=-50起步距13.6共12站"),
 ("M05","标准货箱组48","B实体建模","单箱13x16x9m x48","(25,±19,1)","(0,44,0)","48标准货箱外挂成串,竖肋/编号牌/角件","12站x2舷x2层=48;层中心z=-4.5/6.5,y=±19"),
 ("M06","燃料罐组12","B实体建模","单罐长20.4直径9m x12","(24,±19,-15.5)","(0,-44,-18)","12燃料罐腹侧外挂,隔离环带/注入口","6站x2舷=12;站x=-44起步距27.2,z=-15.5"),
 ("M07","货运机械臂组","B实体建模","滑轨150m+双臂","(10,0,16)","(0,0,52)","顶滑轨双机械臂,三关节+抓具","滑轨z=12.6,臂座x=34/-24,抓具4.6x4.6m"),
 ("M08","近防炮组","B实体建模","4座双联","(30,0,0)","(36,0,30)","近防炮x4,无主炮无大炮塔","顶2座x=88/-58,腹侧2座x=16,y=±12.5"),
 ("M09","传感器通信阵列","B实体建模","雷达板9x3.6m","(30,0,13)","(52,0,44)","雷达板/天线群/光电球","雷达x=70,z=15.8;天线6根"),
 ("M10","姿态推进散热组","B实体建模","8组喷口+散热板","(0,±13,0)","(0,0,-52)","姿态喷口8组,散热格栅板","喷口x=92/-60,y=±15.4,z=±9"),
 ("M11","警示涂装贴图组","A贴图绑定","展开4096","(0,±28,0)","(0,72,10)","橙条纹/警示斜纹/舷号牌","UV展开贴MAT-02/MAT-06,斜纹45度"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开4096","(-40,0,12)","(0,-72,16)","舰桥玻璃/航行灯带/尾灯","Emissive强度3,尾灯红,灯带步距10.5m"),
]

# ================= S-07 采矿舰 156x68x44 =================
def build_s07():
    M,mod=collector()
    def m01():  # 巨型环形钻探架
        cx,R=64,26
        pts=[(cx,R*math.cos(2*math.pi*i/28),R*math.sin(2*math.pi*i/28)) for i in range(28)]
        for i in range(28):
            beam(pts[i],pts[(i+1)%28],2.3,HULL2,10)
            q=(cx,(R-4.2)*math.cos(2*math.pi*i/28),(R-4.2)*math.sin(2*math.pi*i/28))
            beam(pts[i],q,0.85,STEEL,8)
            if i%2==0: box(q[0]+1.2,q[1],q[2],3.6,2.4,2.4,ORANGE if i%4==0 else DARK)
        pts2=[(cx-6,(R-5)*math.cos(2*math.pi*i/20),(R-5)*math.sin(2*math.pi*i/20)) for i in range(20)]
        for i in range(20): beam(pts2[i],pts2[(i+1)%20],1.15,HULL3,8)
        for a in(0.5,1.35,2.2,3.64,4.49,5.34):
            beam((cx,R*math.cos(a),R*math.sin(a)),(34,17*math.cos(a),12*math.sin(a)),1.5,HULL3,10)
        for i in range(12):
            a=2*math.pi*i/12; y,z=(R+1.8)*math.cos(a),(R+1.8)*math.sin(a)
            box(cx+1.5,y,z,2.2,2.2,2.2,HULL2); box(cx+2.8,y,z,0.4,1.6,1.6,GLOW2 if i%2 else YELLOW)
    mod("M01",m01)
    def m02():
        box(-8,0,2,104,36,26,HULL)
        frustum_x(44,36,2,26,58,24,1,18,HULL2)
        box(-14,0,16.2,92,30,3,HULL3)
        box(-16,0,-12.2,84,28,3,HULL2)
        frustum_x(-60,36,2,26,-70,30,1,22,HULL2)
        panels_top(-56,38,-12,12,17.9,42,701,sz=0.6)
        panels_side(-56,40,-7,11,18.15,38,702); panels_side(-56,40,-7,11,-18.15,38,703)
        for s in(1,-1):
            stripe_x(-8,s*18.25,12.5,98,1.1)
            vents(-40,s*18.25,2,20,10,n=7); vents(24,s*18.25,-4,16,8,n=6)
            for i in range(10): box(-52+i*10.5,s*18.3,-9.5,2.2,0.4,1.2,GLOW)
            hazard_row_x(-54,14,7.2,s*18.3,-12.8,3.4,1.8)
    mod("M02",m02)
    def m03():  # 多节切割臂x2
        for s in(1,-1):
            cyl((30,s*18,4),(30,s*21,4),3.4,HULL2,16)
            beam((30,s*20,4),(48,s*30,10),1.9,HULL3,12)
            cyl((48,s*30,10),(48,s*30,13.4),2.5,DARK,14)
            beam((48,s*30,11.5),(62,s*24,2),1.55,HULL3,12)
            cyl((62,s*24,2),(62,s*24,5),2.0,DARK,14)
            beam((62,s*24,3.5),(70,s*15,-4),1.2,STEEL,10)
            cone_x(70,76,s*15,-4,2.6,0.5,DARK,16)
            cyl((68.6,s*15,-4),(70,s*15,-4),3.4,ORANGE,16)
            beam((34,s*19,8),(52,s*27,13),0.55,STEEL,8)
            beam((52,s*29,8),(64,s*22,0),0.45,STEEL,8)
            stripe_x(39,s*26.5,8.6,14,0.7)
            lamp(56,s*28,14,0.9)
    mod("M03",m03)
    def m04():  # 矿石舱鼓包
        box(-8,0,-18.5,72,30,11,HULL2)
        for x in(-44,28):
            cyl((x,0,-24),(x,0,-13),15,HULL2,20)
        box(-8,0,-24.6,66,26,1.6,HULL3)
        for s in(1,-1):
            for i in range(6):
                for j in range(3):
                    box(-36+i*11.5,s*15.2,-21.5+j*3.6,9.6,0.45,2.9,HULL3 if (i+j)%2 else HULL)
                    box(-36+i*11.5,s*15.5,-21.5+j*3.6,1.6,0.3,1.0,GLOW if (i+j)%3==0 else DARK)
            hazard_row_x(-42,12,6.2,s*15.45,-12.6,3.0,1.7)
            stripe_x(-8,s*15.3,-24.2,64,0.8)
        for i in range(8): box(-38+i*8.6,0,-25.6,5.5,18,0.7,DARK)
    mod("M04",m04)
    def m05():
        box(-66,0,1,16,40,30,HULL2)
        box(-60,0,17.5,14,34,3,HULL3)
        for cy in(-9,9):
            cyl((-80,cy,3),(-73,cy,3),6.2,DARK,20)
            cyl((-80.6,cy,3),(-79.4,cy,3),6.9,STEEL,20)
            disc_x(-80.7,cy,3,5.3)
        for s in(1,-1):
            for cz in(12,-8):
                box(-68,s*21.5,cz,12,4.5,7,HULL3)
                cyl((-76,s*21.5,cz),(-73,s*21.5,cz),2.6,DARK,14)
                disc_x(-76.1,s*21.5,cz,2.1)
            panels_side(-73,-59,-10,12,s*20.15,12,711 if s>0 else 712)
            stripe_x(-66,s*20.25,13.5,15,0.95)
            vents(-66,s*20.25,-9,10,7,n=6)
    mod("M05",m05)
    def m06():
        frustum_x(6,26,20,10,-24,20,20,10,HULL)
        box(-8,0,25.8,30,21,2.2,HULL3)
        box(6.6,0,21.5,1.5,20,4.6,GLASS)
        for s in(1,-1):
            box(-9,s*11.6,21.5,26,0.9,4.6,GLASS)
            stripe_x(-9,s*13.2,16.8,28,0.8)
            panels_side(-22,4,17,24,s*12.4,8,721 if s>0 else 722)
            for i in range(5): box(-20+i*5.5,s*13.25,19.2,1.5,0.3,0.95,GLOW)
        cyl((-14,0,27),(-14,0,31.5),0.35,STEEL,8); box(-14,0,31.8,8,0.4,0.4,STEEL)
        box(-2,0,28.6,4.5,4.5,2.6,HULL2); box(0.4,0,28.6,0.4,3.2,1.7,GLASS)
        panels_top(-20,2,-7,7,27.1,10,723,sz=0.45)
    mod("M06",m06)
    def m07():  # 探照灯阵列29盏
        for s in(1,-1):
            for i in range(6): lamp(46-i*3.2,s*19.6,13.5-(i%2)*3.4,1.05)
            for i in range(4): lamp(-30+i*16,s*19.4,-11.5,0.95)
            lamp(58,s*10,12,1.15); lamp(58,s*10,-10,1.15)
        for i in range(5): lamp(40,(-16+i*8),17.5,0.9)
    mod("M07",m07)
    def m08():  # 锚定装置x4
        for cx in(26,-38):
            for s in(1,-1):
                cyl((cx,s*14,-12),(cx+3,s*24,-24),1.5,HULL3,12)
                cyl((cx-6,s*13,-12),(cx+2.6,s*23.4,-23),0.7,STEEL,8)
                box(cx+3,s*24,-25.2,7,7,2.0,DARK)
                box(cx+3,s*24,-27.4,5.6,5.6,2.6,STEEL)
                stripe_x(cx+1.5,s*19.5,-18,1.0,0.8)
    mod("M08",m08)
    def m09():
        ciws(-34,0,18.6,0.9); ciws(14,0,-25.8,0.85,up=-1)
        for s in(1,-1):
            box(52,s*16,16.5,7,4.5,3.4,HULL2)
            cyl((55.5,s*16,16.5),(62,s*16,16.5),1.15,DARK,12)
            cyl((61.4,s*16,16.5),(62.4,s*16,16.5),0.8,RED,12)
            box(52,s*18.4,18.6,4.5,0.3,0.8,RED)
    mod("M09",m09)
    def m10():
        box(30,0,13.8,52,7,2.2,HULL2)
        for i in range(13):
            cyl((6+i*4.2,-3.2,15.2),(6+i*4.2,3.2,15.2),0.85,STEEL,10)
        for s in(1,-1):
            box(30,s*4.2,15.6,52,0.9,3.2,HULL3)
            hazard_row_x(8,12,4.4,s*4.75,17.4,2.2,1.3)
            box(-34,s*18.6,6,34,1.1,13,HULL2)
            vents(-34,s*19.25,6,30,11,n=8)
    mod("M10",m10)
    def m11():
        for s in(1,-1):
            for i in range(16): box(-56+i*6.6,s*18.4,-13.9,3.3,0.3,2.2,YELLOW if i%2 else DARK)
            stripe_x(-8,s*18.4,14.6,100,1.0)
            box(-30,s*18.45,7.5,10,0.3,5.2,ORANGE); box(-30,s*18.65,7.5,7,0.25,3.4,DARK)
            for i in range(8): box(-44+i*11.5,s*15.7,-11.2,5.5,0.3,1.3,YELLOW if i%2 else DARK)
    mod("M11",m11)
    def m12():
        box(7.5,0,21.5,0.7,20.5,5.0,GLASS)
        for s in(1,-1):
            box(-9,s*12.2,21.5,26.5,0.5,5.0,GLASS)
            for i in range(14): box(-54+i*7.8,s*18.45,-6.2,1.9,0.35,1.0,GLOW)
            box(-74.4,s*9,12.5,0.5,4.0,1.7,RED)
            box(57,s*12.6,5.5,2.0,0.4,1.1,GLOW2)
    mod("M12",m12)
    return M

S07_MODS=[
 ("M01","环形钻探架","B实体建模","直径57m环管径4.6m","(64,0,0)","(34,0,0)","艏巨型闭合环+内环+钻齿+6支撑臂","环心x=64,R=26;钻齿14;以45°闭合环为准"),
 ("M02","主舰体脊柱","B实体建模","128x36x32m","(-6,0,2)","(0,0,0)","工业主舰体,顶甲板/腹甲板","艏收分x=44..58,艉x=-70"),
 ("M03","多节切割臂组","B实体建模","双臂三节","(52,±24,4)","(16,40,14)","双切割臂:大臂/小臂/钻头+液压杆","臂座x=30,y=±20;钻头尖x=76"),
 ("M04","矿石舱鼓包","B实体建模","87x30x14m","(-8,0,-18.5)","(0,0,-34)","腹矿石舱鼓包,舱门格,卸料格栅","载矿石箱30;门格6列x3层x2舷;舱底z=-25.9"),
 ("M05","引擎舱组","B实体建模","22x47x33m","(-68,0,1)","(-36,0,0)","双主引擎+四联姿态引擎","主喷口直径12.4,y=±9;姿态喷口4"),
 ("M06","舰桥指挥舱","B实体建模","32x26x12m","(-9,0,21)","(-6,0,36)","中部高舰桥,前向玻璃","玻璃高4.6m,舱顶z=26.9,桅杆顶31.8"),
 ("M07","探照灯阵列","B实体建模","29盏","(20,±19,4)","(30,-40,26)","工业探照灯阵列,发光面朝艏/舷","舷侧20+艏4+顶5=29盏"),
 ("M08","锚定装置组","B实体建模","4腿","(-6,±24,-19)","(0,0,-58)","4锚定腿+锚盘,采矿静止锚定","锚盘7x7m,盘底z=-28.7"),
 ("M09","近防炮切割激光组","B实体建模","近防2座+激光2","(0,0,0)","(44,0,-30)","近防炮x2,切割激光x2近距自卫","顶炮x=-34,腹炮x=14,激光x=52,y=±16"),
 ("M10","传送带散热组","B实体建模","传送带52m","(0,±10,10)","(-20,44,20)","矿石传送带滚筒+散热格栅板","滚筒13根步距4.2,带宽7m"),
 ("M11","黄黑警示涂装组","A贴图绑定","展开4096","(-8,±18,0)","(0,64,-8)","黄黑警示带/橙条纹/舷号","斜纹45度,黄RGB(240,170,30)"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开4096","(-10,0,10)","(0,-64,12)","舰桥玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红"),
]

# ================= S-08 战机 18.5x13.2x4.6 =================
def build_s08():
    M,mod=collector()
    def m01():
        frustum_x(4.2,2.5,0.1,2.2, 9.25,0.7,-0.15,0.9,HULL)
        frustum_x(-1.5,3.4,0.15,2.7, 4.2,2.5,0.1,2.2,HULL)
        frustum_x(-7.6,3.9,0.1,2.9, -1.5,3.4,0.15,2.7,HULL2)
        frustum_x(-9.25,3.3,0,2.5, -7.6,3.9,0.1,2.9,HULL2)
        prism_xy([(-9.1,-1.15),(-9.1,1.15),(-1.2,1.45),(1.6,0.8),(1.6,-0.8),(-1.2,-1.45)],1.28,1.82,HULL3)
        box(-2.5,0,-1.5,10.5,2.6,0.5,HULL2)
        for s in(1,-1):
            stripe_x(-1,s*1.86,0.55,13.5,0.34)
            panels_side(-7,3.5,-0.9,1.0,s*1.92,16,801 if s>0 else 802)
            vents(-6.2,s*1.95,-0.55,2.6,1.15,n=5)
            for i in range(5): box(-6.5+i*2.6,s*1.97,-1.05,0.85,0.18,0.42,GLOW)
        panels_top(-7,1,-0.8,0.8,1.9,10,803,sz=0.18)
        box(8.9,0,-0.15,0.75,0.55,0.55,ORANGE)
    mod("M01",m01)
    def m02():  # 前掠翼
        for s in(1,-1):
            prism_xy([(-3.4,s*1.2),(1.8,s*6.6),(3.6,s*6.6),(-0.6,s*1.2)],-0.28,0.08,HULL)
            prism_xy([(1.8,s*6.6),(3.6,s*6.6),(3.35,s*5.55),(1.35,s*5.55)],-0.34,0.14,ORANGE)
            prism_xy([(-2.6,s*1.7),(0.9,s*5.2),(1.7,s*5.2),(-0.9,s*1.7)],0.1,0.24,HULL3)
            for i in range(4):
                y=s*(2.4+i*1.05); x=-1.7+i*0.95
                box(x,y,0.17,2.6,0.16,0.1,DARK,rz=s*math.radians(38))
            box(2.75,s*6.35,-0.1,1.15,0.5,0.62,GLOW2 if s>0 else RED)
    mod("M02",m02)
    def m03():  # 双垂尾
        for s in(1,-1):
            prism_xz([(-8.9,0.7),(-5.6,0.9),(-6.7,3.15),(-8.6,3.15)],s*1.55-0.16,s*1.55+0.16,HULL2)
            prism_xz([(-8.55,2.35),(-6.95,2.35),(-6.7,3.15),(-8.6,3.15)],s*1.55-0.2,s*1.55+0.2,ORANGE)
            box(-7.7,s*1.78,1.6,1.9,0.14,1.15,DARK)
            box(-7.7,s*1.86,1.6,1.15,0.1,0.65,WHITE)
            prism_xy([(-9.0,s*0.9),(-6.2,s*3.1),(-5.2,s*3.1),(-7.2,s*0.9)],0.28,0.52,HULL3)
    mod("M03",m03)
    def m04():  # 大座舱
        frustum_x(1.4,2.15,1.35,1.5, 4.6,1.15,0.95,0.95,GLASS)
        frustum_x(-1.2,2.0,1.45,1.65, 1.4,2.15,1.35,1.5,GLASS)
        box(1.35,0,2.18,0.32,2.2,0.28,HULL2)
        box(-1.25,0,2.3,0.34,2.05,0.3,HULL2)
        box(4.55,0,1.42,0.3,1.2,0.26,HULL2)
        for s in(1,-1):
            beam((-1.2,s*1.0,1.7),(4.5,s*0.58,1.35),0.13,HULL2,6)
            box(0.2,s*1.13,1.15,4.6,0.22,0.5,HULL3)
        box(-0.4,0,1.15,1.1,1.15,1.3,DARK)
        box(2.4,0,1.05,1.1,1.15,1.2,DARK)
    mod("M04",m04)
    def m05():  # 双引擎
        for s in(1,-1):
            cyl((-9.3,s*1.05,0),(-6.4,s*1.05,0),1.02,DARK,18)
            cyl((-9.55,s*1.05,0),(-9.15,s*1.05,0),1.14,STEEL,18)
            disc_x(-9.6,s*1.05,0,0.86)
            for k in range(8):
                a=2*math.pi*k/8
                box(-9.05,s*1.05+1.1*math.cos(a),1.1*math.sin(a),1.15,0.34,0.34,HULL3)
            stripe_x(-7.4,s*2.12,0.75,3.4,0.3)
    mod("M05",m05)
    def m06():  # 双联机炮
        box(5.2,0,-1.15,3.6,1.7,0.85,HULL2)
        for s in(1,-1):
            cyl((6.6,s*0.42,-1.2),(9.7,s*0.42,-1.05),0.17,DARK,10)
            cyl((8.7,s*0.42,-1.09),(9.7,s*0.42,-1.05),0.25,STEEL,10)
            cyl((6.2,s*0.42,-1.2),(6.9,s*0.42,-1.18),0.34,HULL3,10)
        box(4.1,0,-1.62,2.2,1.3,0.35,ORANGE)
        vents(5.2,0.9,-1.15,2.4,0.6,n=4); vents(5.2,-0.9,-1.15,2.4,0.6,n=4)
    mod("M06",m06)
    def m07():  # 导弹6
        for s in(1,-1):
            for i,y in enumerate((2.7,4.15,5.55)):
                x=0.9-i*0.55
                box(x,s*y,-0.62,2.3,0.42,0.55,HULL2)
                cyl((x-2.15,s*y,-1.28),(x+1.55,s*y,-1.28),0.34,WHITE,14)
                cone_x(x+1.55,x+2.55,s*y,-1.28,0.34,0.03,ORANGE,14)
                cyl((x+0.9,s*y,-1.28),(x+1.25,s*y,-1.28),0.38,ORANGE,14)
                for a in(0.6,2.2,3.8,5.4):
                    box(x-1.95,s*y+0.4*math.cos(a),-1.28+0.4*math.sin(a),0.8,0.34,0.07,HULL3)
                box(x+0.2,s*y+0.36,-1.28,1.3,0.1,0.34,DARK)
    mod("M07",m07)
    def m08():
        for s in(1,-1):
            box(-3.2,s*1.95,-0.32,4.9,0.75,1.62,HULL2)
            box(-0.72,s*1.95,-0.32,0.35,0.6,1.25,DARK)
            vents(-4.6,s*2.36,-0.3,2.8,1.25,n=6)
            stripe_x(-3.2,s*2.38,0.62,4.6,0.3)
            panels_side(-5.2,-1.4,-0.95,0.3,s*2.34,7,811 if s>0 else 812)
    mod("M08",m08)
    def m09():
        box(7.6,0,0.62,1.9,0.95,0.62,HULL2)
        box(8.6,0,0.62,0.3,0.7,0.45,GLASS)
        cyl((-3.4,0,1.85),(-3.4,0,2.85),0.09,STEEL,6)
        box(-3.4,0,2.95,1.25,0.14,0.14,STEEL)
        for dx,dy in[(-5.8,0.8),(-5.8,-0.8),(0.6,1.5),(0.6,-1.5)]:
            cyl((dx,dy,1.55),(dx,dy,2.35),0.06,STEEL,6)
        for s in(1,-1):
            box(-8.7,s*1.55,2.0,0.85,0.42,0.62,DARK)
            box(3.1,s*1.72,0.95,1.5,0.22,0.55,GLASS)
    mod("M09",m09)
    def m10():
        cyl((5.6,0,-1.2),(6.1,0,-2.85),0.21,STEEL,10)
        cyl((6.1,-0.42,-3.05),(6.1,0.42,-3.05),0.52,DARK,16)
        cyl((6.1,-0.46,-3.05),(6.1,0.46,-3.05),0.24,STEEL,12)
        box(5.35,0,-1.95,1.15,0.12,1.5,HULL3)
        for s in(1,-1):
            cyl((-3.6,s*1.35,-1.25),(-3.1,s*1.95,-2.8),0.26,STEEL,10)
            cyl((-4.7,s*1.2,-1.25),(-3.25,s*1.9,-2.72),0.15,HULL3,8)
            cyl((-3.1,s*1.95-0.34,-3.08),(-3.1,s*1.95+0.34,-3.08),0.66,DARK,16)
            cyl((-3.1,s*1.95-0.38,-3.08),(-3.1,s*1.95+0.38,-3.08),0.3,STEEL,12)
            box(-3.85,s*1.72,-1.95,1.5,0.12,1.45,HULL3)
            stripe_x(-3.5,s*2.05,-2.2,0.5,0.32)
    mod("M10",m10)
    def m11():
        for s in(1,-1):
            stripe_x(-0.8,s*2.0,0.98,12.5,0.42)
            prism_xy([(1.95,s*6.62),(3.55,s*6.62),(3.32,s*5.72),(1.5,s*5.72)],0.16,0.3,ORANGE)
            box(-7.7,s*1.94,2.75,1.75,0.14,0.72,ORANGE)
            hazard_row_x(-6.4,6,1.15,s*2.02,-1.32,0.62,0.52)
            box(2.2,s*1.88,0.18,1.7,0.16,0.95,ORANGE); box(2.2,s*1.98,0.18,1.05,0.12,0.58,DARK)
    mod("M11",m11)
    def m12():
        frustum_x(1.42,2.22,1.38,1.56, 4.58,1.2,0.98,1.0,GLASS)
        frustum_x(-1.18,2.06,1.48,1.7, 1.42,2.22,1.38,1.56,GLASS)
        for s in(1,-1):
            for i in range(7): box(-7+i*2.0,s*2.02,-0.72,0.8,0.16,0.36,GLOW)
            box(-9.35,s*1.05,1.28,0.3,0.85,0.42,RED)
            box(2.75,s*6.68,-0.1,1.0,0.22,0.5,GLOW2 if s>0 else RED)
    mod("M12",m12)
    return M

S08_MODS=[
 ("M01","主机身","B实体建模","18.5x3.9x2.9m","(0,0,0)","(0,0,0)","楔形机鼻+背脊+腹板,面板格栅灯光","机鼻尖x=9.25,机身宽3.9,橙鼻尖"),
 ("M02","前掠翼组","B实体建模","翼展13.2m","(0.4,±3.9,-0.1)","(-1,0,6.8)","前掠翼(翼尖在翼根前方)+翼尖队色块","根弦x=-3.4..-0.6,尖弦x=1.8..3.6,y=±6.6"),
 ("M03","双垂尾组","B实体建模","双垂尾高3.15m","(-7.4,±1.55,1.9)","(-2.4,0,3.6)","双垂尾+平尾,尾翼橙顶","垂尾y=±1.55,顶z=3.15"),
 ("M04","大座舱玻璃组","B实体建模","座舱长5.8m","(1.7,0,1.45)","(1.2,0,4.4)","大座舱双座玻璃+中框+座椅背","玻璃x=-1.2..4.6,顶z=2.28"),
 ("M05","双引擎组","B实体建模","喷口直径2.28m x2","(-8,±1.05,0)","(-3.6,0,-1.2)","双引擎尾喷,导流片8片/具","喷口中心y=±1.05,尾端x=-9.6"),
 ("M06","双联机炮组","B实体建模","双管长3.1m","(7.4,0,-1.15)","(3.4,0,-2.6)","机鼻腹双联机炮(冻结双管,非AI三管)","炮管y=±0.42,炮口x=9.7"),
 ("M07","导弹挂架组6","B实体建模","导弹6枚长4.7m","(0,±4.1,-1.1)","(0,0,-4.6)","每翼3枚导弹+挂架,橙弹头","挂点y=±2.7/4.15/5.55,弹径0.68"),
 ("M08","进气散热舱组","B实体建模","侧舱4.9m x2","(-3.2,±1.95,-0.3)","(0,4.2,-1.6)","舷侧散热舱,弱化进气口(非现代复刻)","进气口0.6x1.25m,格栅6层"),
 ("M09","传感器电子战组","B实体建模","机鼻光电+天线","(1,0,1.4)","(2.6,0,5.6)","机鼻光电窗/桅杆/告警器","光电窗x=8.6,桅杆顶z=2.95"),
 ("M10","起落架组","B实体建模","3腿","(0,0,-2.2)","(0,-4.4,-3.4)","前1主2起落架,轮径1.04/1.32m","轮底z=-3.74,前轮x=6.1,主轮x=-3.1"),
 ("M11","队色警示涂装组","A贴图绑定","展开2048","(0,±2,0.4)","(0,6.4,1.6)","翼尖队色块/橙条纹/警示带/编号","攻橙RGB(232,106,26),守蓝换色仅识别件"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(0,0,1)","(0,-6.4,2.4)","座舱玻璃罩面/航行灯/尾灯","Emissive强度3,右白左红翼尖灯"),
]

SHIPS=[
 dict(code="S-06",name="运输补给舰「驮峰级」",folder="S-06-运输补给舰",L=210,W=58,H=46,mods=S06_MODS,build=build_s06,
      src=("S-06-运输补给舰-效果45.webp","S-06-运输补给舰-侧面.webp"),
      crew="舰长1 舵手1 近防炮手1 工程1 货舱管理员1 =满编5人,最低3人;舰员舱16人",
      weapons="近防炮x4+干扰弹;无主炮、无大炮塔,依赖护航",
      armor="货舱段轻装甲;货罐独立隔离,单罐爆炸不殉爆;基础护盾",
      power="双主引擎(喷口直径13.6m)+8组姿态推进器;满载加速慢,配平影响姿态",
      cargo="外挂标准货箱48个+燃料罐12个,实体可搬运/转移/抢夺;货运机械臂装卸",
      note="货箱48+燃料罐12按冻结数建模(AI图数量为示意)",
      rooms=[("尾舰桥",0.76,0.90,0.32,0.68,(70,90,110)),("舰员舱16人",0.66,0.76,0.20,0.80,(55,85,70)),
             ("工程舱",0.86,0.95,0.18,0.82,(95,75,55)),("货箱串左24箱",0.10,0.64,0.04,0.34,(85,70,50)),
             ("货箱串右24箱",0.10,0.64,0.66,0.96,(85,70,50)),("燃料罐12",0.14,0.60,0.38,0.62,(110,60,45)),
             ("逃生舱x4",0.30,0.70,0.01,0.07,(150,60,50)),("逃生舱x4",0.30,0.70,0.93,0.99,(150,60,50))],
      stations=[("舰长",0.81,0.58),("舵手",0.78,0.44),("近防炮手",0.70,0.64),("工程",0.90,0.44),("货舱管理员",0.40,0.50)]),
 dict(code="S-07",name="采矿舰「掘烬级」",folder="S-07-采矿舰",L=156,W=68,H=44,mods=S07_MODS,build=build_s07,
      src=("S-07-采矿舰-效果45.webp","S-07-采矿舰-侧面.webp"),
      crew="舰长1 舵手1 钻探操作员2 工程1 货舱管理员1 =满编6人,最低3人;舰员舱14人",
      weapons="近防炮x2+切割激光x2(近距自卫);无军用武器",
      armor="工业装甲抗撞击/碎片;矿石舱鼓包为弱点;基础护盾",
      power="双主引擎(喷口直径12.4m)+四联姿态引擎;低速悬停,采矿须静止锚定",
      cargo="矿石舱载标准矿石货箱30个;传送带入舱;回港卸货兑换补给",
      note="钻探环以45°闭合环为准(AI侧面开口环不采纳)",
      rooms=[("环形钻探架",0.02,0.14,0.18,0.82,(110,70,45)),("切割臂作业区",0.14,0.30,0.06,0.94,(95,75,55)),
             ("传送带/分选舱",0.30,0.46,0.34,0.66,(85,70,50)),("舰桥指挥舱",0.46,0.60,0.30,0.70,(70,90,110)),
             ("矿石舱30箱",0.34,0.72,0.10,0.90,(60,80,95)),("舰员舱14人",0.60,0.72,0.22,0.78,(55,85,70)),
             ("动力舱",0.78,0.94,0.16,0.84,(110,60,45)),
             ("逃生舱x4",0.36,0.76,0.01,0.07,(150,60,50)),("逃生舱x4",0.36,0.76,0.93,0.99,(150,60,50))],
      stations=[("舰长",0.53,0.50),("舵手",0.50,0.38),("钻探x2",0.38,0.50),("工程",0.86,0.50),("货舱管理员",0.66,0.50)]),
 dict(code="S-08",name="战机「烬隼」",folder="S-08-战机",L=18.5,W=13.2,H=4.6,mods=S08_MODS,build=build_s08,
      src=("S-08-战机-效果45.webp","S-08-战机-侧面.webp"),
      crew="飞行员1 武器官1 =双座2人;单座型1人(导弹锁定更慢)",
      weapons="双联机炮+导弹x6+干扰弹;对地型可换火箭巢",
      armor="轻装甲+短时护盾(手动开启,冷却长)",
      power="双引擎(喷口直径2.28m),大气层/太空两用;回舰补弹加油",
      cargo="无货舱;弹射座椅x2,被击毁可弹射等待救援",
      note="机炮冻结双联(AI图三管不采纳);进气口弱化,非现代战机套壳",
      rooms=[("前座飞行员",0.30,0.42,0.38,0.62,(70,90,110)),("后座武器官",0.42,0.54,0.38,0.62,(60,80,95)),
             ("航电舱",0.16,0.30,0.36,0.64,(95,75,55)),("弹药舱",0.54,0.66,0.34,0.66,(110,70,45)),
             ("引擎舱",0.78,0.96,0.28,0.72,(110,60,45)),("导弹左3",0.38,0.62,0.04,0.30,(85,70,50)),
             ("导弹右3",0.38,0.62,0.70,0.96,(85,70,50))],
      stations=[("飞行员",0.36,0.50),("武器官",0.48,0.50)]),
]

def write(path,text):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,"w",encoding="utf-8") as f: f.write(text)

for ship in SHIPS:
    base=os.path.join(OUT,ship["folder"]); code=ship["code"]
    mods=ship["build"]()
    all_faces=[]
    for mid,*_ in ship["mods"]: all_faces+=mods[mid]
    d0=os.path.join(base,"00-设计原图"); os.makedirs(d0,exist_ok=True)
    os.makedirs(os.path.join(base,"_源文件"),exist_ok=True)
    ai45,aiside=ship["src"]
    for fn in ship["src"]:
        shutil.copyfile(os.path.join(SRC,ship["folder"],fn),os.path.join(base,"_源文件",fn))
    caption_ai(os.path.join(base,"_源文件",ai45),os.path.join(d0,"01-效果45度-定版.jpg"),
               f"{code} {ship['name']} · 效果45°定版(AI原图) · {ship['L']}x{ship['W']}x{ship['H']}m")
    caption_ai(os.path.join(base,"_源文件",aiside),os.path.join(d0,"03-效果侧视.jpg"),
               f"{code} {ship['name']} · 效果侧视(AI,以45°定版为参考;{ship['note']})")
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
- 标注:拓扑图为代码低模示意,非真实网格导出,禁止照描;正式建模按施工步骤数值重拓扑,四边面为主,硬边倒角0.03~0.08倍板厚。代码渲染细节密度低于AI定版图,建模以定版图补细节、以本卡数值定尺寸。
""")
    layout(ship,os.path.join(base,"02-内部布局",f"{code}-内部舱室布局图.jpg"))
    material_pack(base,code)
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
| 货舱/载荷 | {ship['cargo']} |
| 配色 | 主装甲深灰#2B2F33/结构黑#17191C/次级灰#4A5058/余烬橙#FF6A1A/发光橙#FFB347/玻璃#0E2A33;攻方队色#FF5A1F、守方#2EA8FF(仅识别条/灯光/编号底色/尖端色块) |
| 坐标系 | 原点舰体中心,x艏+ y右舷+ z上+,单位m;UE5导入缩放100(1m=100cm) |
| 冻结修正 | {ship['note']} |

造型基准:00-设计原图/01-效果45度-定版.jpg(AI原图);其余视角/模块图为同模代码工程渲染,轮廓与尺寸按本卡冻结,细节密度低于AI定版图(面板/格栅/条纹/灯光已按代码密度拉满,仍非照片级),建模时以定版图补细节、以本卡数值定尺寸。拓扑/UV为示意禁止照描,材质为程序化通道非烘焙PBR。
""")
    rows="\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[6]} |" for m in ship["mods"])
    write(os.path.join(doc,"02-模块清单.md"),
f"""# {code} {ship['name']} 模块清单(12模块,A2+B10)

顺序:模块→其拓扑→其材质包紧随;每模块单独文件夹,效果/白膜/拓扑各1张单图。

| 编号 | 模块 | A/B分类 | 尺寸 | 装配中心(m) | 说明 |
|---|---|---|---|---|---|
{rows}

A类=贴图绑定件(细节在表面:展开图+贴图通道+绑定参数);B类=实体建模型(细节在轮廓:逐件单独建模)。
""")
    small = code=="S-08"
    steps=[f"# {code} {ship['name']} 照书施工步骤(Blender 4.x,单位m)\n",
"通用冻结规则:场景单位Metric,Unit Scale=1;原点舰体中心,x艏+ y右舷+ z上+(Blender中建模时x艏+、y左舷、z上,导出UE5时勾选X Forward/Y Right转换,数值不变)。每步做完对照对应模块效果图;禁止改数值,禁止二选一。最后仅光影/材质粗糙度±0.05/棱角手感可微调。\n"]
    n=1
    for mid,name,cls,dims,center,off,desc,extra in ship["mods"]:
        steps.append(f"\n## {mid} {name}({cls})\n")
        if cls.startswith("B"):
            seq=[
             f"新建集合 {code}_{mid};在集合内按Shift+A→Mesh→Cube建主体,尺寸填{dims}中的主体值,位置填{center}。",
             f"冻结参数照填:{extra}。圆柱件Shift+A→Mesh→Cylinder,Vertices={'16(小件)/24(大件)' if small else '24(大喷口/环管32)'},半径/深度按模块卡;桁架/臂杆用圆柱对齐两端点坐标。",
             "硬边:全选边Ctrl+B倒角,Width=板厚0.05倍,Segments=2;曲面件Shade Smooth+Auto Smooth 35度。",
             f"面板线:用Knife(K)切线或薄盒凹槽,槽宽{'0.02m,深度0.01m' if small else '0.12m,深度0.06m'},间距按效果图均布;格栅/条纹/灯光件逐件建模,禁止贴图冒充轮廓件。",
             f"UV:U→Smart UV Project,Island Margin=0.003;装甲大面Texel Density统一{'1024px/m' if small else '256px/m'}。",
             f"材质槽按模块卡分配MAT编号;命名 {code}_{mid}_LOD0;原点设到装配中心{center}(右键→Set Origin→Origin to 3D Cursor,游标先Shift+S吸附)。",
             f"验收:与01-模块/{mid}-{name}效果图同角度截图比对,轮廓偏差≤2%,尺寸偏差≤0.5%。",
            ]
        else:
            seq=[
             f"本件不建实体:在对应B类模块UV展开图上绘制,贴图尺寸{'2048' if small else '4096'}x同高。",
             f"冻结参数照填:{extra}。条纹色RGB(232,106,26),警示斜纹45度,条宽按模块卡。",
             "通道:BaseColor画条纹/舷号/队色块,Roughness=0.48,Metallic=0.35,Emissive仅灯光件强度3。",
             "绑定:贴图与宿主模块同UV集,命名后缀_Decal;导出时与宿主同材质实例参数开关(攻/守队色切换)。",
             f"验收:与01-模块/{mid}-{name}效果图比对,条纹位置偏差≤1%舰长。",
            ]
        for s in seq:
            steps.append(f"{n}. {s}"); n+=1
    write(os.path.join(doc,"03-照书施工步骤.md"),"\n".join(steps)+"\n")
    write(os.path.join(doc,"04-组装顺序与验收清单.md"),
f"""# {code} {ship['name']} 组装顺序与验收

## 组装顺序(照此序,每步锁定上一模块)
1. 主体模块(M02)置于原点,锁定位置(0,0,0)。
2. 按编号顺序装M01→M10全部B类模块,坐标按模块清单装配中心填入,逐件吸附对齐。
3. A类贴图组最后绑定(M11/M12),检查条纹/队色跨模块连续。
4. 全舰对照01-效果45度-定版与08-爆炸拆解,爆炸偏移按模块卡数值验证可拆。

## 验收清单(逐项打勾,任一不合格返工)
- [ ] 全长{ship['L']}m/宽{ship['W']}m/高{ship['H']}m,偏差≤0.5%
- [ ] 12模块齐全(A2+B10),命名{code}_M01~M12,无融合单体、无拼图裁切件
- [ ] 剪影识别件齐全且数量冻结:{ship['note']}
- [ ] 45°/正/侧/背/顶五视角轮廓与设计原图一致,偏差≤2%
- [ ] 引擎喷口数量/位置与参数卡一致,Emissive强度8
- [ ] 橙条纹/警示带连续,玻璃不透明深色,队色仅识别件
- [ ] 白膜无破面/法线翻转,拓扑四边面≥95%,无n-gon残留
- [ ] LOD0/1/2面数达标(见05),碰撞体为凸包组合
- [ ] UE5导入缩放100,前向+X,材质实例参数齐全
""")
    lod={"S-06":("420k","170k","60k","1200","1200~3200",">3200"),
         "S-07":("380k","150k","55k","1000","1000~2800",">2800"),
         "S-08":("90k","36k","12k","250","250~800",">800")}[code]
    write(os.path.join(doc,"05-LOD碰撞与UE5导入.md"),
f"""# {code} {ship['name']} LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤{lod[0]} | ≤{lod[1]} | ≤{lod[2]} |
| 切换距离(m) | 0~{lod[3]} | {lod[4]} | {lod[5]} |
| 贴图 | {'2048' if small else '4096'} | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_{code}_Mxx),全舰另加1个整体包围盒;活动件碰撞随骨骼/Actor独立。
- 活动件枢轴:{'机械臂三关节轴z/y交替,货箱为独立物理Actor可搬运,近防炮回转轴z向' if code=='S-06' else '切割臂三关节,锚定腿收放轴y向,钻探环可绕x轴旋转' if code=='S-07' else '座舱盖铰链轴y向,起落架收放轴y向,导弹为独立Actor'}。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换为材质实例;Nanite={'关(可动件多)' if small else '开(静态舰体),活动件关'}。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity引擎8/灯光3;队色参数攻#FF5A1F/守#2EA8FF。
- 标注:本包拓扑/UV图为代码示意,非真实网格导出,禁止照描;材质程序化非烘焙PBR;LOD面数为预算规格,须建模后实测回填。
""")
    write(os.path.join(base,"README.md"),
f"""# {code} {ship['name']} 工程包(批次B)

- 00-设计原图:8张(效果45°定版AI/正/侧AI/背/顶、白膜正/侧、爆炸拆解)
- 01-模块:12模块(A2+B10)x3图(效果/白膜/拓扑)+模块卡
- 02-内部布局:舱室布局图1张(岗位站位)
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/模块清单/照书施工步骤/组装验收/LOD碰撞UE5
- 查看版.html:一页总览;_源文件:AI原图2张

标准:单物件单图,模块→拓扑→材质包紧随,A贴图绑定/B实体建模分类,数值写死。AI定版图与代码渲染存在细节差(代码图轮廓/尺寸冻结,细节密度低于AI图),拓扑UV示意禁止照描,材质程序化非烘焙,如实标注。
""")
    def imgs(rel_list):
        return "\n".join(f'<figure><img src="{html.escape(p)}" loading="lazy"><figcaption>{html.escape(os.path.basename(p))}</figcaption></figure>' for p in rel_list)
    design=[f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    mod_imgs=[f"01-模块/{mid}-{name}/{mid}-{name}-效果图.jpg" for mid,name,*_ in ship["mods"]]
    page=f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{code} {ship['name']} 查看版</title>
<style>body{{background:#0d1117;color:#e6edf3;font-family:sans-serif;margin:24px}}
h1{{color:#ff8c3a}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px}}
figure{{margin:0}} img{{width:100%;border:1px solid #30363d;border-radius:8px}} figcaption{{color:#9aa7b4;font-size:13px;margin-top:4px}}
table{{border-collapse:collapse}} td,th{{border:1px solid #30363d;padding:6px 12px}}</style></head><body>
<h1>{code} {ship['name']} 工程包(批次B)</h1>
<table><tr><th>尺寸</th><td>{ship['L']}x{ship['W']}x{ship['H']}m</td><th>岗位</th><td>{ship['crew']}</td></tr>
<tr><th>武器</th><td>{ship['weapons']}</td><th>动力</th><td>{ship['power']}</td></tr>
<tr><th>装甲</th><td>{ship['armor']}</td><th>载荷</th><td>{ship['cargo']}</td></tr></table>
<p>标注:01/03为AI原图加注,其余为同模代码工程渲染,细节密度低于AI定版图;拓扑/UV示意禁止照描;材质程序化非烘焙。{ship['note']}。</p>
<h2>设计原图(8张)</h2><div class="grid">{imgs(design)}</div>
<h2>内部舱室布局</h2><div class="grid">{imgs([f"02-内部布局/{code}-内部舱室布局图.jpg"])}</div>
<h2>模块效果图(12模块,每模块另有白膜+拓扑)</h2><div class="grid">{imgs(mod_imgs)}</div>
<p>文档:04-文档/01-参数卡.md 起五份;材质:03-材质包。</p>
</body></html>"""
    write(os.path.join(base,"查看版.html"),page)
    cnt=sum(len(fs) for _,_,fs in os.walk(base))
    print(code,"done files=",cnt,flush=True)
print("ALL DONE")
