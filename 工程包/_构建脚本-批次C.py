#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""余烬太空线量产批次C:ST-01/ST-02/V-01/V-02 工程包。
仿样板工程包 build_ships.py+main_build.py:同模代码渲染,单物件单图,非拼图裁切。
AI定版图(01/03)为造型基准并加注;其余视角/模块图为代码工程渲染,细节密度低于AI图,如实标注。
拓扑/UV为示意,禁止照描;材质为程序化通道,非烘焙PBR。
顺序:ST-01 -> ST-02 -> V-01 -> V-02。每项97文件(对齐样板S-01/S-05)。
输出目录默认 ~/workspace/proactivity/yujin-space/工程包,可用环境变量 BATCHC_OUT 覆盖。
"""
import math, os, random, shutil, sys, html
sys.path.insert(0, os.path.expanduser("~/workspace/proactivity/yujin-space/样板工程包"))
import build_ships as bs
from PIL import Image, ImageDraw

BASE = os.path.expanduser("~/workspace/proactivity/yujin-space")
OUT = os.environ.get("BATCHC_OUT", os.path.join(BASE, "工程包"))
DESIGN = os.path.join(BASE, "设计原图")

HULL, HULL2, HULL3, DARK = bs.HULL, bs.HULL2, bs.HULL3, bs.DARK
ORANGE, ORANGE2, GLASS, STEEL = bs.ORANGE, bs.ORANGE2, bs.GLASS, bs.STEEL
GLOW, GLOW2, RED = bs.GLOW, bs.GLOW2, bs.RED
WARM = (255, 196, 105); WARM2 = (255, 224, 160)
RUBBER = (20, 20, 23); TRACK = (34, 33, 32); DUST = (96, 88, 76)
CONT = [(86, 92, 100), (64, 70, 78), (120, 74, 40), (52, 66, 76), (96, 96, 92)]

def mod_dict(builders):
    M = {}
    for name, fn in builders:
        bs.faces = []; fn(); M[name] = list(bs.faces)
    return M

def rbox(r, th, z, rl, tw, h, color=HULL):
    bs.box(r*math.cos(th), r*math.sin(th), z, rl, tw, h, color, rz=th)

def rcyl(r1, r2, th, z1, z2, rad, color=STEEL, n=14):
    bs.cyl((r1*math.cos(th), r1*math.sin(th), z1), (r2*math.cos(th), r2*math.sin(th), z2), rad, color, n)

def pt(r, th, z): return (r*math.cos(th), r*math.sin(th), z)

def ring(rmid, width, height, z, nseg, seed=1, greeble=90):
    rnd = random.Random(seed)
    seg_len = 2*math.pi*rmid/nseg
    for i in range(nseg):
        th = 2*math.pi*i/nseg
        rbox(rmid, th, z, width, seg_len*1.02, height, HULL if i % 2 else HULL2)
        rbox(rmid, th, z+height/2+2.5, width*0.94, seg_len*0.96, 5, HULL3 if i % 3 else HULL2)
        rbox(rmid, th, z-height/2-2.5, width*0.9, seg_len*0.96, 5, HULL2)
        rbox(rmid+width/2+1.2, th, z+height*0.18, 2.4, seg_len*0.82, height*0.52, HULL3 if i % 2 else HULL)
        rbox(rmid+width/2+1.2, th, z-height*0.28, 2.4, seg_len*0.82, height*0.34, HULL2 if i % 2 else HULL3)
        rbox(rmid-width/2-1.2, th, z, 2.4, seg_len*0.82, height*0.7, HULL2 if i % 2 else HULL)
        rbox(rmid+width/2+2.2, th+math.pi/nseg, z, 4.5, 5, height*0.92, DARK)
        rbox(rmid-width/2-2.2, th+math.pi/nseg, z, 4.5, 5, height*0.92, DARK)
    for i in range(greeble):
        th = rnd.uniform(0, 2*math.pi); r = rmid + rnd.uniform(-width*0.36, width*0.36)
        rbox(r, th, z+height/2+5+rnd.uniform(1.5, 5), rnd.uniform(10, 34), rnd.uniform(8, 26),
             rnd.uniform(3, 10), rnd.choice([HULL2, HULL3, DARK, STEEL]))
    for i in range(greeble//2):
        th = rnd.uniform(0, 2*math.pi); r = rmid + rnd.uniform(-width*0.3, width*0.3)
        rbox(r, th, z-height/2-5-rnd.uniform(1, 4), rnd.uniform(8, 26), rnd.uniform(8, 20),
             rnd.uniform(3, 8), rnd.choice([HULL2, DARK]))

def window_ring(r, z, n, w=7, h=5, color=WARM, skip=0.0, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        if skip and rnd.random() < skip: continue
        rbox(r, 2*math.pi*i/n, z, 2.2, w, h, color)

def stripe_ring(r, z, n, h=4, color=ORANGE):
    seg = 2*math.pi*r/n
    for i in range(n):
        rbox(r, 2*math.pi*i/n, z, 2.4, seg*0.94, h, color)

def tower_stack(sections, glass_z=(), seed=5):
    for z0, z1, r, c in sections:
        bs.cyl((0, 0, z0), (0, 0, z1), r, c, 28)
        bs.cyl((0, 0, z1-3), (0, 0, z1+3), r*1.04, HULL3, 28)
    for z, r, h in glass_z:
        bs.cyl((0, 0, z-h/2), (0, 0, z+h/2), r, GLASS, 28)
    rnd = random.Random(seed)
    for (z0, z1, r, c) in sections:
        for i in range(26):
            th = rnd.uniform(0, 2*math.pi); zz = rnd.uniform(z0+6, z1-6)
            rbox(r+1.5, th, zz, 3, rnd.uniform(8, 22), rnd.uniform(5, 14),
                 rnd.choice([HULL2, HULL3, DARK]))

def antenna(x, y, z0, z1, cross=0):
    bs.cyl((x, y, z0), (x, y, z1), max(0.5, (z1-z0)*0.012), STEEL, 8)
    if cross:
        bs.box(x, y, z1-4, cross, 1.2, 1.2, STEEL)
        bs.box(x, y, z1-12, 1.2, cross*0.8, 1.2, STEEL)
    bs.box(x, y, z1+1.5, 3, 3, 3, RED)

def dish(x, y, z, th, r=14):
    bs.cyl((x, y, z-8), (x, y, z), 2.2, STEEL, 10)
    p2 = (x+math.cos(th)*6, y+math.sin(th)*6, z+7)
    bs.cyl((x, y, z), p2, r, HULL3, 20)
    bs.cyl(p2, (p2[0]+math.cos(th)*10, p2[1]+math.sin(th)*10, p2[2]+11), 0.8, STEEL, 6)

def turret_at(r, th, z, scale=1.0, blen=95, up=10):
    cx, cy = r*math.cos(th), r*math.sin(th)
    bs.cyl((cx, cy, z), (cx, cy, z+16*scale), 34*scale, HULL2, 20)
    rbox(r, th, z+24*scale, 62*scale, 48*scale, 17*scale, HULL3)
    rbox(r+18*scale, th, z+27*scale, 30*scale, 36*scale, 12*scale, HULL2)
    rbox(r-24*scale, th, z+26*scale, 22*scale, 40*scale, 13*scale, HULL)
    for o in (-11*scale, 11*scale):
        a = th + o/max(r, 1)
        rcyl(r+26*scale, r+26*scale+blen, a, z+28*scale, z+28*scale+up, 4.6*scale, DARK, 12)
        rcyl(r+26*scale+blen*0.72, r+26*scale+blen*0.86, a,
             z+28*scale+up*0.72, z+28*scale+up*0.86, 6.2*scale, STEEL, 12)
    rbox(r-8*scale, th+16*scale/max(r, 1), z+36*scale, 16*scale, 12*scale, 8*scale, GLASS)
    rbox(r+31*scale, th, z+19*scale, 2.5, 40*scale, 4*scale, ORANGE)

def pd_at(r, th, z, flip=1):
    cx, cy = r*math.cos(th), r*math.sin(th)
    bs.cyl((cx, cy, z), (cx, cy, z+9*flip), 13, HULL2, 14)
    rbox(r, th, z+13*flip, 24, 19, 9, HULL3)
    for o in (-5, 5):
        a = th + o/max(r, 1)
        rcyl(r+10, r+46, a, z+14*flip, z+14*flip+9*flip, 2.1, DARK, 8)

def container(cx, cy, cz, th, color, L=42, W=18, H=18):
    bs.box(cx, cy, cz, L, W, H, color, rz=th)
    for i in range(5):
        off = -L/2 + L*(i+0.5)/5
        bs.box(cx+off*math.cos(th), cy+off*math.sin(th), cz, 2.2, W+0.8, H*0.92, DARK, rz=th)
    bs.box(cx, cy, cz+H/2+0.8, L*0.96, W*0.9, 1.6, HULL3, rz=th)

def crane(bx, by, bz, th, h=85, reach=95):
    bs.cyl((bx, by, bz), (bx, by, bz+h*0.55), 7, HULL2, 14)
    bs.box(bx, by, bz+h*0.58, 20, 18, 13, HULL3, rz=th)
    jx, jy = bx+math.cos(th)*reach, by+math.sin(th)*reach
    bs.cyl((bx, by, bz+h*0.62), (jx, jy, bz+h), 3.6, ORANGE, 10)
    bs.cyl((bx, by, bz+h*0.62), (bx-math.cos(th)*34, by-math.sin(th)*34, bz+h*0.8), 3, STEEL, 10)
    bs.box(bx-math.cos(th)*38, by-math.sin(th)*38, bz+h*0.72, 16, 15, 15, DARK, rz=th)
    bs.cyl((jx, jy, bz+h), (jx, jy, bz+h*0.42), 0.9, STEEL, 6)
    bs.box(jx, jy, bz+h*0.38, 13, 11, 8, DARK, rz=th)
    bs.box(bx+8*math.cos(th+1.57), by+8*math.sin(th+1.57), bz+h*0.62, 9, 2, 7, GLASS, rz=th)

# ---------- ST-01 军用轨道港 ----------
def build_st01():
    B = []
    def m01():
        tower_stack([(-210, -150, 118, HULL2), (-150, -70, 152, HULL), (-70, 30, 168, HULL2),
                     (30, 95, 128, HULL), (95, 152, 92, HULL2), (152, 190, 58, HULL)],
                    glass_z=[(72, 130, 15), (128, 94, 12), (-38, 170, 13)], seed=11)
        bs.cyl((0, 0, 188), (0, 0, 198), 66, HULL3, 28)
        bs.cyl((0, 0, -212), (0, 0, -196), 92, DARK, 24)
        for i in range(8):
            th = i*math.pi/4
            bs.cyl(pt(72, th, -196), pt(72, th, -212), 13, DARK, 14)
            rbox(72, th, -213, 16, 16, 2.5, GLOW)
        antenna(0, 0, 196, 210, cross=44)
        for th, rr, zz in [(0.6, 52, 190), (2.4, 52, 190), (4.2, 52, 190), (1.5, 84, 150), (5.3, 84, 150)]:
            antenna(rr*math.cos(th), rr*math.sin(th), zz, zz+34)
        for th in (0.3, 2.4, 4.5):
            dish(112*math.cos(th), 112*math.sin(th), 96, th, 17)
        for i in range(12):
            rbox(170, i*math.pi/6, -8, 5, 30, 44, DARK if i % 2 else HULL3)
        stripe_ring(171, 18, 48, 5)
    B.append(("M01", m01))
    def m02():
        ring(475, 250, 105, -10, 48, seed=21, greeble=150)
    B.append(("M02", m02))
    def m03():
        for k in range(4):
            th = k*math.pi/2
            for i in range(5):
                r = 600 + i*38
                rbox(r, th, 6, 40, 56-3*i, 46-3*i, HULL if i % 2 else HULL2)
                rbox(r, th, 32-1.5*i, 38, 30, 6, HULL3)
                rbox(r, th, -20+1.5*i, 38, 34, 6, HULL2)
            for i in range(6):
                r1, r2 = 585+i*32, 617+i*32
                for s in (1, -1):
                    a1, a2 = th+s*26/r1, th-s*22/r2
                    bs.cyl(pt(r1, a1, -16), pt(r2, a2, 26), 2.6, STEEL, 8)
                    bs.cyl(pt(r1, a1, 26), pt(r2, a2, -16), 2.6, STEEL, 8)
            rbox(792, th, 4, 34, 66, 58, HULL3)
            rcyl(806, 838, th, 4, 4, 24, DARK, 20)
            rcyl(836, 842, th, 4, 4, 27, STEEL, 20)
            rcyl(841, 846, th, 4, 4, 20, DARK, 20)
            for s in (1, -1):
                rbox(772, th+s*44/780, 4, 96, 11, 13, HULL2)
                rbox(816, th+s*44/780, 4, 16, 15, 30, DARK)
                rbox(700, th+s*30/700, 34, 150, 4, 4, STEEL)
            for i in range(7):
                rbox(600+i*30, th, 36, 9, 9, 4, GLOW)
            crane(*pt(640, th+30/640, 34), th+0.5, h=62, reach=70)
    B.append(("M03", m03))
    def m04():
        for k in range(12):
            th = math.radians(15+30*k)
            rbox(602, th, -10, 10, 74, 66, HULL3)
            rcyl(604, 642, th, -10, -10, 27, DARK, 20)
            rcyl(640, 647, th, -10, -10, 30, STEEL, 20)
            rcyl(646, 650, th, -10, -10, 24, (8, 10, 14), 20)
            for s in (1, -1):
                bs.cyl(pt(596, th+s*34/596, 18), pt(636, th+s*20/636, 6), 3, STEEL, 8)
                bs.cyl(pt(596, th+s*34/596, -38), pt(636, th+s*20/636, -26), 3, STEEL, 8)
                rbox(650, th+s*30/650, -10, 5, 7, 7, GLOW)
            rbox(608, th, 27, 8, 44, 7, ORANGE)
    B.append(("M04", m04))
    def m05():
        for k in range(6):
            th = math.radians(30+60*k)
            rbox(600, th, -12, 12, 168, 72, DARK)
            rbox(594, th, -12, 6, 152, 60, (74, 52, 34))
            rbox(604, th, 27, 14, 178, 9, HULL3)
            rbox(604, th, -51, 14, 178, 9, HULL3)
            for s in (1, -1):
                rbox(604, th+s*87/604, -12, 14, 10, 82, HULL2)
                for i in range(4):
                    a = th+s*(24+i*38)/600
                    rbox(592, a, -34, 30, 15, 7, STEEL)
                    rbox(600, a, -34, 14, 26, 4, HULL3)
            for i in range(6):
                rbox(606, th+(i-2.5)*28/606, -45, 4, 15, 5, GLOW)
    B.append(("M05", m05))
    def m06():
        for k in range(8):
            turret_at(475, math.radians(22.5+45*k), 45, scale=1.15, blen=112, up=14)
    B.append(("M06", m06))
    def m07():
        for k in range(12):
            pd_at(552, math.radians(30*k), 45, flip=1)
            pd_at(552, math.radians(15+30*k), -65, flip=-1)
    B.append(("M07", m07))
    def m08():
        for row, r in enumerate((392, 432)):
            for k in range(16):
                th = math.radians(11.25+22.5*k + row*11.25)
                rbox(r, th, 48, 34, 34, 9, HULL2)
                cx, cy = pt(r, th, 0)[:2]
                bs.cyl((cx, cy, 52), (cx, cy, 56), 13, DARK, 18)
                bs.cyl((cx, cy, 55), (cx, cy, 57), 9, ORANGE if k % 4 == 0 else STEEL, 18)
                rbox(r, th+19/r, 50, 30, 3.5, 5, DARK)
    B.append(("M08", m08))
    def m09():
        for k in range(6):
            th = math.radians(60*k)
            rbox(268, th, -6, 210, 42, 34, HULL)
            rbox(268, th, 14, 200, 30, 6, HULL3)
            rbox(268, th, -26, 200, 34, 6, HULL2)
            for i in range(6):
                r = 185+i*34
                for s in (1, -1):
                    bs.cyl(pt(r, th+s*20/r, -22), pt(r+34, th-s*20/(r+34), 10), 2.4, STEEL, 8)
                    rbox(r, th+s*22/r, -6, 8, 3, 20, GLASS)
            rcyl(170, 368, th+26/268, 20, 20, 4.5, STEEL, 10)
            rcyl(170, 368, th-26/268, -32, -32, 4.5, DARK, 10)
            rbox(268, th, 20, 120, 10, 4, ORANGE)
    B.append(("M09", m09))
    def m10():
        for k in range(24):
            th = math.radians(7.5+15*k)
            rbox(500, th, 50, 150, 118, 7, HULL3 if k % 2 else HULL2)
            rbox(603, th, 8, 7, 118, 44, HULL2 if k % 2 else HULL3)
            rbox(603, th, -38, 7, 118, 30, HULL3 if k % 2 else HULL)
        for k in range(12):
            th = math.radians(30*k)
            cx, cy = pt(372, th, 0)[:2]
            bs.cyl((cx, cy, 42), (cx, cy, 78), 11, HULL2, 14)
            bs.cyl((cx, cy, 78), (cx, cy, 92), 6, GLASS, 12)
            rbox(372, th, 94, 9, 9, 5, GLOW)
        for k in range(8):
            th = math.radians(22.5+45*k)
            rbox(475, th, -82, 90, 64, 34, HULL2)
            cx, cy = pt(475, th, 0)[:2]
            bs.cyl((cx, cy, -98), (cx, cy, -114), 20, DARK, 16)
            rbox(475, th, -116, 26, 26, 3, GLOW)
            for s in (1, -1):
                rbox(475+s*30, th, -88, 26, 40, 20, DARK)
    B.append(("M10", m10))
    def m11():
        stripe_ring(604, 34, 72, 6); stripe_ring(604, -56, 72, 5); stripe_ring(346, 30, 60, 5)
        for k in range(8):
            th = math.radians(45*k)
            rbox(605, th, -8, 4, 52, 34, ORANGE)
            rbox(608, th, -8, 3, 36, 22, DARK)
        for k in range(48):
            if k % 2: continue
            rbox(605, math.radians(7.5*k), -60, 4, 22, 9, ORANGE if (k//2) % 2 else DARK)
    B.append(("M11", m11))
    def m12():
        window_ring(604, 16, 96, 8, 6, WARM, skip=0.18, seed=31)
        window_ring(604, -30, 96, 8, 6, WARM2, skip=0.3, seed=32)
        window_ring(346, 8, 72, 8, 6, WARM, skip=0.22, seed=33)
        stripe_ring(350, -34, 60, 4, GLOW)
        bs.cyl((0, 0, 64), (0, 0, 80), 132, GLASS, 28)
        bs.cyl((0, 0, 122), (0, 0, 134), 96, GLASS, 28)
        for k in range(16):
            rbox(560, math.radians(22.5*k), 58, 8, 8, 6, RED)
    B.append(("M12", m12))
    return mod_dict(B)

# ---------- ST-02 民用轨道港 ----------
def build_st02():
    B = []
    def m01():
        tower_stack([(-150, -95, 96, HULL2), (-95, -20, 128, HULL), (-20, 45, 142, HULL2),
                     (45, 98, 104, HULL), (98, 132, 72, HULL2)],
                    glass_z=[(72, 106, 14), (114, 74, 11), (8, 144, 12)], seed=41)
        bs.cyl((0, 0, 130), (0, 0, 140), 84, HULL3, 28)
        bs.cyl((0, 0, 140), (0, 0, 150), 34, GLASS, 20)
        bs.cyl((0, 0, -152), (0, 0, -138), 74, DARK, 24)
        for i in range(6):
            th = i*math.pi/3
            bs.cyl(pt(56, th, -136), pt(56, th, -150), 11, DARK, 14)
            rbox(56, th, -151, 14, 14, 2.5, GLOW)
        antenna(0, 0, 148, 150, cross=36)
        for th, rr, zz in [(0.8, 66, 136), (2.9, 66, 136), (5.0, 66, 136), (1.9, 92, 96), (4.4, 92, 96)]:
            antenna(rr*math.cos(th), rr*math.sin(th), zz, zz+26)
        for th in (1.1, 3.6, 5.7):
            dish(92*math.cos(th), 92*math.sin(th), 100, th, 14)
        for i in range(10):
            rbox(144, i*math.pi/5, -52, 5, 26, 38, DARK if i % 2 else HULL3)
        stripe_ring(145, 30, 44, 5)
    B.append(("M01", m01))
    def m02():
        ring(277, 126, 68, 68, 40, seed=42, greeble=80)
        for k in range(20):
            rbox(277, math.radians(18*k), 106, 70, 34, 5, GLASS)
    B.append(("M02", m02))
    def m03():
        ring(375, 150, 80, -55, 48, seed=43, greeble=110)
    B.append(("M03", m03))
    def m04():
        th = math.radians(-35)
        cx, cy = pt(640, th, 0)[:2]
        bs.box(cx, cy, -78, 380, 330, 20, HULL2, rz=th)
        bs.box(cx, cy, -66, 366, 316, 5, HULL3, rz=th)
        for s in (1, -1):
            ex, ey = cx+s*162*math.cos(th+math.pi/2), cy+s*162*math.sin(th+math.pi/2)
            bs.box(ex, ey, -92, 380, 10, 34, DARK, rz=th)
            for i in range(9):
                off = -170+i*42
                px, py = ex+off*math.cos(th), ey+off*math.sin(th)
                bs.cyl((px, py, -108), (px+21*math.cos(th), py+21*math.sin(th), -76), 2.4, STEEL, 8)
        for i in range(7):
            off = -150+i*50
            px, py = cx+off*math.cos(th), cy+off*math.sin(th)
            bs.box(px, py, -62, 7, 300, 2.5, ORANGE if i % 2 else DARK, rz=th)
        for s in (1, -1):
            a = th+s*0.16
            rbox(500, a, -72, 170, 26, 30, HULL)
            for i in range(5):
                r = 440+i*32
                bs.cyl(pt(r, a, -88), pt(r+32, a, -56), 2.4, STEEL, 8)
        rbox(478, th, -40, 120, 90, 26, HULL3)
        rbox(478, th, -24, 90, 70, 8, GLASS)
        for (rr, oo, hh, reach, aa) in [(560, -120, 96, 110, th+0.7), (660, 118, 84, 96, th-0.8), (760, -40, 74, 84, th+2.6)]:
            bx = cx+(rr-640)*math.cos(th)+oo*math.cos(th+math.pi/2)
            by = cy+(rr-640)*math.sin(th)+oo*math.sin(th+math.pi/2)
            crane(bx, by, -63, aa, h=hh, reach=reach)
    B.append(("M04", m04))
    def m05():
        for k in range(16):
            th = math.radians(11.25+22.5*k)
            rbox(452, th, -55, 10, 56, 52, HULL3)
            rcyl(454, 490, th, -55, -55, 21, DARK, 18)
            rcyl(488, 494, th, -55, -55, 24, STEEL, 18)
            for s in (1, -1):
                bs.cyl(pt(448, th+s*26/448, -34), pt(484, th+s*16/484, -44), 2.6, STEEL, 8)
                rbox(496, th+s*24/496, -55, 5, 6, 6, GLOW)
            rbox(456, th, -24, 8, 36, 6, ORANGE)
    B.append(("M05", m05))
    def m06():
        for k in range(8):
            th = math.radians(22.5+45*k)
            rbox(342, th, 68, 10, 48, 44, HULL3)
            rcyl(344, 382, th, 68, 68, 18, DARK, 18)
            rcyl(380, 386, th, 68, 68, 21, STEEL, 18)
            rcyl(385, 389, th, 68, 68, 15, DARK, 18)
            rbox(362, th+26/362, 62, 44, 12, 20, GLASS)
            rbox(362, th-26/362, 62, 44, 12, 20, GLASS)
            for i in range(4):
                rbox(348+i*11, th+26/362, 74, 6, 13, 4, WARM)
    B.append(("M06", m06))
    def m07():
        th0 = math.radians(140)
        for i in range(5):
            th = th0 + (i-2)*0.115
            rbox(392, th, -48, 196, 92, 96, HULL if i % 2 else HULL2)
            rbox(492, th, -30, 6, 80, 46, GLASS)
            rbox(392, th, 4, 180, 86, 8, HULL3)
            rbox(392, th, 12, 120, 60, 9, GLASS)
        for i in range(9):
            th = th0 + (i-4)*0.058
            rbox(497, th, -30, 4, 10, 50, WARM if i % 2 else DARK)
        rbox(500, th0, -82, 26, 90, 12, ORANGE)
        _ax, _ay, _ = pt(392, th0, 16); antenna(_ax, _ay, 16, 58, cross=30)
    B.append(("M07", m07))
    def m08():
        for k in range(6):
            th = math.radians(60*k)
            rbox(196, th, 68, 130, 34, 28, HULL)
            rbox(196, th, 84, 120, 24, 5, HULL3)
            for i in range(4):
                r = 150+i*30
                for s in (1, -1):
                    rbox(r, th+s*18/r, 68, 7, 3, 16, GLASS)
            th2 = th+math.radians(30)
            rbox(228, th2, -55, 190, 38, 30, HULL)
            rbox(228, th2, -37, 180, 28, 5, HULL3)
            for i in range(5):
                r = 155+i*36
                for s in (1, -1):
                    bs.cyl(pt(r, th2+s*18/r, -68), pt(r+36, th2-s*18/(r+36), -42), 2.2, STEEL, 8)
                    rbox(r, th2+s*20/r, -55, 7, 3, 17, GLASS)
            rcyl(140, 318, th2+24/228, -32, -32, 4, STEEL, 10)
    B.append(("M08", m08))
    def m09():
        for k in range(8):
            pd_at(318, math.radians(45*k), 104, flip=1)
    B.append(("M09", m09))
    def m10():
        th = math.radians(-35); cx, cy = pt(640, th, 0)[:2]
        idx = 0
        for row, oo in enumerate((-118, -78, 82, 122)):
            for col in range(6):
                if (row*6+col) % 7 == 3: continue
                off = -155+col*56
                px = cx+off*math.cos(th)+oo*math.cos(th+math.pi/2)
                py = cy+off*math.sin(th)+oo*math.sin(th+math.pi/2)
                container(px, py, -54, th, CONT[idx % len(CONT)], L=48, W=20, H=19); idx += 1
                if (row+col) % 3 == 0:
                    container(px, py, -35, th, CONT[(idx+2) % len(CONT)], L=48, W=20, H=19); idx += 1
        for k in range(8):
            a = math.radians(22.5+45*k)
            rcyl(300, 368, a, -112, -112, 17, STEEL if k % 2 else CONT[2], 16)
            rbox(334, a, -96, 40, 8, 10, DARK)
        for (off, oo) in [(-60, 0), (70, -30), (20, 40)]:
            px = cx+off*math.cos(th)+oo*math.cos(th+math.pi/2)
            py = cy+off*math.sin(th)+oo*math.sin(th+math.pi/2)
            bs.box(px, py, -56, 22, 12, 9, ORANGE, rz=th+0.4)
            bs.box(px, py, -49, 10, 10, 7, GLASS, rz=th+0.4)
    B.append(("M10", m10))
    def m11():
        stripe_ring(453, -24, 64, 6); stripe_ring(453, -86, 64, 5)
        stripe_ring(343, 94, 56, 5); stripe_ring(343, 42, 56, 4)
        stripe_ring(297, -28, 52, 4)
        for k in range(8):
            th = math.radians(45*k)
            rbox(454, th, -55, 4, 44, 30, ORANGE)
            rbox(457, th, -55, 3, 30, 19, DARK)
        th = math.radians(-35); cx, cy = pt(640, th, 0)[:2]
        for s in (1, -1):
            ex, ey = cx+s*166*math.cos(th+math.pi/2), cy+s*166*math.sin(th+math.pi/2)
            bs.box(ex, ey, -70, 384, 6, 7, ORANGE, rz=th)
    B.append(("M11", m11))
    def m12():
        window_ring(453, -40, 120, 7, 6, WARM, skip=0.08, seed=61)
        window_ring(453, -58, 120, 7, 6, WARM2, skip=0.14, seed=62)
        window_ring(453, -74, 120, 7, 5, WARM, skip=0.2, seed=63)
        window_ring(343, 80, 96, 7, 6, WARM, skip=0.08, seed=64)
        window_ring(343, 60, 96, 7, 6, WARM2, skip=0.16, seed=65)
        window_ring(297, -48, 88, 7, 6, WARM, skip=0.18, seed=66)
        window_ring(211, 70, 72, 7, 6, WARM2, skip=0.18, seed=67)
        bs.cyl((0, 0, 65), (0, 0, 79), 108, GLASS, 28)
        bs.cyl((0, 0, 1), (0, 0, 15), 146, GLASS, 28)
        for k in range(12):
            rbox(430, math.radians(30*k), -8, 7, 7, 5, RED)
    B.append(("M12", m12))
    return mod_dict(B)

# ---------- 地面载具助手 ----------
def vents_side(cx, y, cz, sx, sz, n=6, color=DARK):
    for i in range(n):
        bs.box(cx, y, cz-sz/2+sz*(i+0.5)/n, sx, 0.06, sz/n*0.45, color)

def handle(cx, y, cz, L=0.5):
    bs.cyl((cx-L/2, y, cz), (cx+L/2, y, cz), 0.025, STEEL, 8)
    bs.cyl((cx-L/2, y, cz-0.09), (cx-L/2, y, cz), 0.02, STEEL, 6)
    bs.cyl((cx+L/2, y, cz-0.09), (cx+L/2, y, cz), 0.02, STEEL, 6)

def smoke_cluster(cx, cy, cz, s=1):
    for i in range(4):
        bs.cyl((cx, cy+s*(i%2)*0.16, cz+(i//2)*0.17),
               (cx+0.42, cy+s*(0.14+(i%2)*0.16), cz+0.22+(i//2)*0.17), 0.055, DARK, 10)

# ---------- V-01 主战坦克「熔核」 车体8.2x4.2,含炮10.8,高3.1 ----------
def build_v01():
    B = []
    def m01():  # 车体底盘
        bs.box(-0.3, 0, 1.02, 7.0, 2.9, 1.06, HULL)                    # 主车体
        bs.frustum_x(3.2, 2.9, 1.02, 1.06, 4.1, 2.5, 0.82, 0.72, HULL2)  # 车头楔形
        bs.frustum_x(-4.1, 2.7, 0.95, 0.9, -3.8, 2.9, 1.02, 1.06, HULL2)
        bs.box(-0.2, 0, 1.58, 7.6, 3.1, 0.1, HULL3)                    # 车顶甲板
        bs.box(2.6, 0, 1.5, 2.6, 2.7, 0.22, HULL2)                     # 前甲板斜面基
        for s in (1, -1):                                               # 挡泥板/翼子板
            bs.box(0, s*1.83, 1.42, 8.0, 0.78, 0.09, HULL2)
            bs.box(3.95, s*1.7, 1.18, 0.7, 0.95, 0.08, HULL3, ry=math.radians(-24))
            bs.box(-3.95, s*1.7, 1.2, 0.7, 0.95, 0.08, HULL3, ry=math.radians(24))
            for i in range(9):                                          # 翼子板储物盒
                bs.box(-3.4+i*0.85, s*1.86, 1.55, 0.72, 0.62, 0.18, HULL3 if i % 2 else HULL)
            bs.box(2.2, s*1.48, 1.28, 1.5, 0.08, 0.5, DARK)            # 侧进气口
        bs.box(3.55, -0.55, 1.66, 0.85, 0.95, 0.09, HULL2)             # 驾驶员舱盖
        for i in range(3):
            bs.box(3.9, -0.85+i*0.3, 1.72, 0.3, 0.2, 0.1, GLASS)       # 驾驶潜望镜
        rnd = random.Random(71)
        for i in range(46):                                             # 车顶面板/螺栓细节
            bs.box(rnd.uniform(-3.7, 3.6), rnd.uniform(-1.35, 1.35), 1.65,
                   rnd.uniform(0.25, 0.8), rnd.uniform(0.2, 0.6), 0.045,
                   rnd.choice([HULL2, HULL3, DARK]))
        bs.box(-4.12, 0, 1.05, 0.08, 2.2, 0.8, HULL3)                  # 车尾板
        for s in (1, -1):
            bs.box(-4.18, s*0.85, 1.28, 0.06, 0.42, 0.2, RED)
            bs.cyl((4.05, s*0.95, 0.62), (4.3, s*0.95, 0.62), 0.07, STEEL, 8)  # 拖车钩
    B.append(("M01", m01))
    def m02():  # 楔形炮塔(偏后)
        bs.cyl((-0.55, 0, 1.55), (-0.55, 0, 1.78), 1.28, HULL2, 24)    # 炮塔座圈
        bs.frustum_x(-2.75, 2.45, 2.12, 0.78, -0.4, 2.85, 2.1, 0.92, HULL)
        bs.frustum_x(-0.4, 2.85, 2.1, 0.92, 1.55, 1.75, 2.02, 0.72, HULL2)
        bs.frustum_x(1.55, 1.75, 2.02, 0.72, 1.95, 1.15, 1.95, 0.55, HULL3)  # 炮盾楔面
        bs.box(-0.7, 0, 2.58, 3.6, 2.35, 0.1, HULL3)                   # 炮塔顶
        bs.box(-2.85, 0, 2.08, 0.5, 2.3, 0.72, HULL2)                  # 尾舱
        for s in (1, -1):
            bs.box(0.75, s*1.28, 2.12, 2.5, 0.34, 0.8, HULL3, rz=s*math.radians(-13))  # 楔形颊甲
            bs.box(-1.9, s*1.3, 2.05, 1.5, 0.3, 0.72, HULL2, rz=s*math.radians(9))
            bs.box(-0.55, s*1.47, 2.38, 3.1, 0.07, 0.16, ORANGE)       # 识别条(炮塔侧)
            smoke_cluster(0.15, s*1.42, 1.95, s)
            handle(-1.6, s*1.5, 2.45, 0.55); handle(0.4, s*1.52, 2.3, 0.45)
            for i in range(5):                                          # 炮塔侧储物/装甲块
                bs.box(-2.3+i*0.78, s*1.44, 1.82, 0.62, 0.14, 0.34, HULL3 if i % 2 else DARK)
        bs.cyl((-1.45, 0.62, 2.6), (-1.45, 0.62, 2.72), 0.34, HULL2, 18)  # 车长舱盖
        bs.cyl((-0.35, -0.68, 2.6), (-0.35, -0.68, 2.7), 0.3, HULL2, 18)  # 炮手舱盖
        for i in range(5):
            a = math.radians(-50+i*25)
            bs.box(-1.45+0.4*math.cos(a), 0.62+0.4*math.sin(a), 2.76, 0.2, 0.15, 0.1, GLASS)
        rnd = random.Random(72)
        for i in range(30):
            bs.box(rnd.uniform(-2.5, 1.4), rnd.uniform(-1.05, 1.05), 2.65,
                   rnd.uniform(0.2, 0.55), rnd.uniform(0.18, 0.45), 0.04,
                   rnd.choice([HULL2, DARK, STEEL]))
    B.append(("M02", m02))
    def m03():  # 电磁主炮+散热套
        bs.box(1.78, 0, 2.05, 0.62, 0.78, 0.62, HULL2)                 # 炮盾/摇架
        bs.cyl((1.95, 0, 2.08), (6.7, 0, 2.14), 0.135, DARK, 18)       # 炮管(炮口x=6.7)
        for (x0, x1, r, c) in [(2.15, 3.05, 0.24, HULL3), (3.12, 3.95, 0.255, HULL2),
                               (4.02, 4.8, 0.24, HULL3), (4.88, 5.55, 0.21, STEEL)]:
            z0 = 2.08+(x0-1.95)*0.0126; z1 = 2.08+(x1-1.95)*0.0126
            bs.cyl((x0, 0, z0), (x1, 0, z1), r, c, 20)                 # 散热套分段
            for i in range(6):                                          # 散热环肋
                xx = x0+(x1-x0)*(i+0.5)/6; zz = 2.08+(xx-1.95)*0.0126
                bs.cyl((xx-0.035, 0, zz), (xx+0.035, 0, zz), r+0.035, DARK, 20)
        for i in range(8):                                              # 电磁加速线圈指示环
            xx = 2.35+i*0.42; zz = 2.08+(xx-1.95)*0.0126
            bs.cyl((xx-0.03, 0, zz), (xx+0.03, 0, zz), 0.285, GLOW if i % 2 else ORANGE, 20)
        bs.cyl((6.28, 0, 2.135), (6.7, 0, 2.14), 0.19, STEEL, 18)      # 炮口制退/校准环
        bs.cyl((6.68, 0, 2.14), (6.72, 0, 2.14), 0.145, (5, 5, 6), 18)
        bs.cyl((1.9, 0.42, 2.22), (3.1, 0.42, 2.25), 0.045, DARK, 10)  # 同轴机枪
        bs.box(1.82, 0.42, 2.22, 0.3, 0.22, 0.26, HULL3)
        bs.cyl((2.0, -0.3, 1.82), (3.4, -0.3, 1.86), 0.035, STEEL, 8)  # 炮管下传感器杆
        bs.box(3.45, -0.3, 1.86, 0.22, 0.16, 0.16, GLASS)
    B.append(("M03", m03))
    def m04():  # 履带+负重轮组(7对)
        for s in (1, -1):
            y = s*1.78
            bs.box(0, y, 0.52, 7.5, 0.62, 0.92, TRACK)                  # 履带主体
            bs.box(3.78, y, 0.72, 0.95, 0.62, 0.72, TRACK, ry=math.radians(-32))
            bs.box(-3.78, y, 0.72, 0.95, 0.62, 0.72, TRACK, ry=math.radians(32))
            for i in range(34):                                         # 履带板(外侧)
                x = -3.85+i*0.235
                z = 0.1 if abs(x) < 3.45 else 0.1+(abs(x)-3.45)*0.85
                bs.box(x, s*2.11, z, 0.19, 0.05, 0.16, DARK if i % 2 else TRACK)
                bs.box(x, s*2.11, 0.98 if abs(x) < 3.45 else 0.98-(abs(x)-3.45)*0.5,
                       0.19, 0.05, 0.14, TRACK if i % 2 else DARK)
            for i in range(7):                                          # 负重轮
                x = -3.15+i*1.05
                bs.cyl((x, s*1.98, 0.42), (x, s*2.12, 0.42), 0.36, HULL2, 22)
                bs.cyl((x, s*2.1, 0.42), (x, s*2.16, 0.42), 0.2, HULL3, 18)
                bs.cyl((x, s*2.14, 0.42), (x, s*2.19, 0.42), 0.09, STEEL, 12)
                for j in range(6):
                    a = j*math.pi/3
                    bs.cyl((x+0.14*math.cos(a), s*2.15, 0.42+0.14*math.sin(a)),
                           (x+0.14*math.cos(a), s*2.19, 0.42+0.14*math.sin(a)), 0.028, DARK, 6)
            bs.cyl((3.72, s*1.98, 0.78), (3.72, s*2.12, 0.78), 0.34, STEEL, 18)   # 诱导轮
            bs.cyl((-3.72, s*1.98, 0.78), (-3.72, s*2.12, 0.78), 0.36, DARK, 18)   # 主动轮
            for i in range(4):                                          # 托带轮
                x = -2.6+i*1.75
                bs.cyl((x, s*2.02, 0.92), (x, s*2.12, 0.92), 0.13, HULL3, 14)
    B.append(("M04", m04))
    def m05():  # 侧裙板组
        for s in (1, -1):
            for i in range(6):
                x = -3.25+i*1.3
                bs.box(x, s*2.08, 1.02, 1.22, 0.09, 0.86, HULL2 if i % 2 else HULL3)
                bs.box(x, s*2.14, 1.4, 1.22, 0.05, 0.1, ORANGE if i == 4 else DARK)
                for j in range(4):
                    bs.cyl((x-0.45+j*0.3, s*2.13, 0.68), (x-0.45+j*0.3, s*2.17, 0.68), 0.03, STEEL, 6)
            bs.box(3.95, s*2.02, 1.0, 0.75, 0.09, 0.8, HULL3, ry=math.radians(-20))
            bs.box(-3.95, s*2.02, 1.0, 0.75, 0.09, 0.8, HULL2, ry=math.radians(20))
            vents_side(-2.9, s*2.14, 1.05, 0.8, 0.55, 5)
    B.append(("M05", m05))
    def m06():  # 车长遥控武器站
        bs.cyl((-1.15, 0.55, 2.62), (-1.15, 0.55, 2.8), 0.3, HULL2, 18)
        bs.box(-1.05, 0.55, 2.92, 0.85, 0.52, 0.3, HULL3)
        bs.box(-0.78, 0.55, 3.02, 0.5, 0.4, 0.18, HULL2)
        bs.cyl((-0.55, 0.48, 3.0), (0.45, 0.48, 3.06), 0.04, DARK, 10)  # 遥控机枪
        bs.cyl((0.28, 0.48, 3.05), (0.45, 0.48, 3.06), 0.06, STEEL, 10)
        bs.box(-1.28, 0.92, 2.95, 0.42, 0.24, 0.34, DARK)               # 弹药箱
        bs.box(-0.72, 0.22, 2.9, 0.34, 0.2, 0.26, GLASS)                # 光电瞄具
        bs.box(-0.52, 0.22, 2.9, 0.06, 0.14, 0.16, GLOW)
        bs.cyl((-1.5, 0.55, 2.8), (-1.5, 0.55, 3.1), 0.035, STEEL, 8)
        bs.box(-1.05, 0.83, 2.78, 0.55, 0.05, 0.05, ORANGE)
    B.append(("M06", m06))
    def m07():  # 装甲板组(前楔/顶格栅/反应装甲块)
        bs.box(3.62, 0, 1.28, 1.15, 2.55, 0.16, HULL3, ry=math.radians(-27))
        for i in range(4):
            bs.box(3.45, -0.95+i*0.63, 1.42, 0.85, 0.52, 0.12, HULL2 if i % 2 else HULL, ry=math.radians(-27))
        for s in (1, -1):
            for i in range(5):
                bs.box(1.2+i*0.02, s*(1.52-i*0.02), 1.62, 0.0+0.001, 0.001, 0.001, HULL) if False else None
                bs.box(-0.2+i*0.72, s*1.56, 1.34, 0.62, 0.12, 0.42, HULL3 if i % 2 else HULL2, rz=s*math.radians(-6))
        for i in range(7):                                              # 炮塔顶防攻顶格栅
            bs.box(-2.2+i*0.52, 0, 2.72, 0.09, 2.2, 0.07, DARK)
        for s in (1, -1):
            bs.box(-0.65, s*1.08, 2.72, 3.4, 0.09, 0.07, STEEL)
        bs.box(-3.35, 0, 1.66, 1.3, 2.5, 0.09, DARK)                    # 尾甲板格栅基
        for i in range(8):
            bs.box(-3.85+i*0.15, 0, 1.72, 0.07, 2.35, 0.06, STEEL)
    B.append(("M07", m07))
    def m08():  # 传感器观瞄组
        bs.box(0.55, -0.72, 2.78, 0.62, 0.5, 0.34, HULL2)               # 炮手主瞄
        bs.box(0.88, -0.72, 2.8, 0.08, 0.34, 0.22, GLASS)
        bs.box(0.93, -0.8, 2.8, 0.04, 0.12, 0.12, GLOW)
        bs.cyl((-1.95, -0.75, 2.62), (-1.95, -0.75, 2.92), 0.17, HULL3, 16)  # 车长周视镜
        bs.box(-1.8, -0.75, 2.92, 0.26, 0.24, 0.16, GLASS)
        for (x, y) in [(-2.45, 1.0), (-2.45, -1.0)]:                    # 天线
            bs.cyl((x, y, 2.6), (x-0.08, y, 4.05), 0.016, DARK, 6)
            bs.box(x, y, 2.66, 0.14, 0.14, 0.16, HULL2)
        for s in (1, -1):                                               # 主动防护拦截器
            for i in range(3):
                bs.cyl((-0.2+i*0.5, s*1.5, 2.52), (-0.05+i*0.5, s*1.72, 2.72), 0.06, STEEL, 10)
            bs.box(3.85, s*1.25, 1.32, 0.3, 0.42, 0.3, HULL2)           # 车头传感器
            bs.box(4.02, s*1.25, 1.32, 0.06, 0.28, 0.18, GLASS)
        bs.box(-3.1, 0, 2.45, 0.35, 0.9, 0.3, DARK)                     # 尾部告警雷达
        bs.box(-3.3, 0, 2.45, 0.06, 0.7, 0.2, GLASS)
    B.append(("M08", m08))
    def m09():  # 动力散热舱组(车尾)
        bs.box(-3.15, 0, 1.52, 1.75, 2.85, 0.24, HULL2)
        for s in (1, -1):
            vents_side(-3.15, s*1.5, 1.18, 1.35, 0.62, 6)
            bs.cyl((-4.0, s*0.95, 0.82), (-4.32, s*0.95, 0.82), 0.15, DARK, 14)  # 排气
            bs.cyl((-4.3, s*0.95, 0.82), (-4.36, s*0.95, 0.82), 0.11, (8, 8, 8), 14)
            bs.box(-2.45, s*1.28, 1.72, 0.65, 0.5, 0.16, HULL3)
        for i in range(6):
            bs.box(-3.8+i*0.27, 0, 1.66, 0.14, 2.5, 0.05, DARK)
        bs.cyl((-2.35, 0, 1.64), (-2.35, 0, 1.78), 0.22, STEEL, 16)     # 加油口
    B.append(("M09", m09))
    def m10():  # 尾舱货箱位x2+工具组
        for s in (1, -1):
            bs.box(-4.32, s*0.62, 1.55, 0.42, 1.05, 0.72, CONT[2] if s > 0 else CONT[0])
            for i in range(3):
                bs.box(-4.55, s*0.62-0.34+i*0.34, 1.55, 0.05, 0.2, 0.62, DARK)
            bs.box(-4.32, s*0.62, 1.95, 0.46, 1.1, 0.08, HULL3)
            bs.cyl((-1.2, s*1.92, 1.62), (1.6, s*1.92, 1.62), 0.045, STEEL, 10)  # 牵引钢缆
            bs.box(2.4, s*1.9, 1.6, 1.1, 0.3, 0.14, DUST)               # 工具箱
            handle(2.4, s*2.06, 1.72, 0.5)
        bs.box(-3.0, 0, 2.18, 0.28, 2.15, 0.5, HULL3)                   # 炮塔尾篮
        for i in range(6):
            bs.box(-3.16, -0.9+i*0.36, 2.18, 0.05, 0.22, 0.42, DARK)
    B.append(("M10", m10))
    def m11():  # A 涂装
        for s in (1, -1):
            bs.box(-0.55, s*1.52, 2.38, 3.2, 0.05, 0.17, ORANGE)
            bs.box(0.9, s*1.56, 2.02, 1.7, 0.05, 0.13, ORANGE, rz=s*math.radians(-16))
            bs.box(0, s*2.15, 1.44, 6.4, 0.04, 0.1, ORANGE)
            bs.box(-2.2, s*1.56, 2.18, 0.72, 0.05, 0.5, ORANGE)
            bs.box(-2.2, s*1.6, 2.18, 0.48, 0.04, 0.32, DARK)
            for i in range(6):
                bs.box(3.1+i*0.16, s*2.15, 0.82, 0.1, 0.04, 0.3, ORANGE if i % 2 else DARK)
    B.append(("M11", m11))
    def m12():  # A 玻璃灯光
        for s in (1, -1):
            bs.box(4.08, s*1.02, 1.12, 0.1, 0.52, 0.3, HULL2)           # 大灯座
            bs.box(4.14, s*1.02, 1.12, 0.05, 0.4, 0.2, WARM2)
            for i in range(3):
                bs.cyl((4.16, s*1.02-0.14+i*0.14, 0.94), (4.16, s*1.02-0.14+i*0.14, 1.3), 0.018, STEEL, 6)
            bs.box(-4.2, s*0.85, 1.28, 0.05, 0.4, 0.18, RED)
            bs.box(0.55, s*1.53, 2.62, 0.5, 0.05, 0.12, GLOW)
        bs.box(3.92, -0.55, 1.74, 0.34, 0.8, 0.06, GLASS)
        bs.box(0.9, -0.72, 2.8, 0.05, 0.3, 0.18, GLASS)
        bs.box(-0.5, 0.22, 2.9, 0.05, 0.13, 0.14, GLOW)
    B.append(("M12", m12))
    return mod_dict(B)

# ---------- V-02 步战车「驮兵」 8.6x3.6x2.9,8x8 ----------
def build_v02():
    B = []
    def m01():  # 方盒车体
        bs.box(-0.35, 0, 1.55, 7.3, 3.35, 1.55, HULL)                   # 主车体(顶2.32)
        bs.frustum_x(3.3, 3.35, 1.55, 1.55, 4.3, 2.95, 1.18, 1.05, HULL2)  # 车头楔形
        bs.frustum_x(-4.3, 3.1, 1.45, 1.4, -4.0, 3.35, 1.55, 1.55, HULL2)
        bs.box(-0.35, 0, 2.36, 7.5, 3.45, 0.1, HULL3)                   # 车顶
        bs.box(3.62, 0, 1.98, 1.25, 2.9, 0.14, HULL2, ry=math.radians(-26))  # 前风挡下斜面基
        bs.box(4.18, 0, 0.72, 0.35, 2.7, 0.55, HULL3, ry=math.radians(18))   # 车头下装甲
        for s in (1, -1):
            bs.box(-0.3, s*1.72, 1.18, 7.9, 0.22, 0.34, HULL2)          # 侧腰梁/轮拱上沿
            for x in (3.0, 1.55, -1.7, -3.05):                          # 轮拱
                bs.box(x, s*1.74, 1.32, 1.42, 0.26, 0.3, HULL3)
                bs.box(x-0.72, s*1.74, 1.05, 0.24, 0.26, 0.62, HULL2, ry=math.radians(28))
                bs.box(x+0.72, s*1.74, 1.05, 0.24, 0.26, 0.62, HULL2, ry=math.radians(-28))
            bs.box(3.95, s*1.45, 1.62, 0.55, 0.5, 0.42, HULL2)          # 车头灯座基
            handle(2.55, s*1.74, 1.95, 0.45)
        rnd = random.Random(81)
        for i in range(40):
            bs.box(rnd.uniform(-3.9, 3.2), rnd.uniform(-1.5, 1.5), 2.43,
                   rnd.uniform(0.25, 0.7), rnd.uniform(0.2, 0.55), 0.04,
                   rnd.choice([HULL2, HULL3, DARK]))
        bs.box(-4.32, 0, 0.62, 0.14, 2.9, 0.5, HULL3)                   # 车尾下梁
    B.append(("M01", m01))
    def m02():  # 8轮轮组(四轴)
        for s in (1, -1):
            for x in (3.0, 1.55, -1.7, -3.05):
                y0, y1 = s*1.38, s*1.8
                bs.cyl((x, y0, 0.58), (x, y1, 0.58), 0.58, RUBBER, 26)  # 轮胎
                bs.cyl((x, s*1.74, 0.58), (x, s*1.84, 0.58), 0.34, HULL2, 22)  # 轮毂
                bs.cyl((x, s*1.82, 0.58), (x, s*1.88, 0.58), 0.17, HULL3, 16)
                bs.cyl((x, s*1.86, 0.58), (x, s*1.91, 0.58), 0.08, STEEL, 12)
                for j in range(8):
                    a = j*math.pi/4
                    bs.cyl((x+0.24*math.cos(a), s*1.83, 0.58+0.24*math.sin(a)),
                           (x+0.24*math.cos(a), s*1.88, 0.58+0.24*math.sin(a)), 0.032, DARK, 6)
                for j in range(18):                                     # 胎面花纹块
                    a = j*2*math.pi/18
                    bs.box(x+0.58*math.cos(a), s*1.59, 0.58+0.58*math.sin(a),
                           0.17, 0.44, 0.1, TRACK, ry=-a)
                bs.cyl((x, s*1.05, 0.58), (x, s*1.42, 0.58), 0.13, STEEL, 12)  # 半轴
                bs.cyl((x-0.25, s*1.25, 1.12), (x+0.08, s*1.45, 0.66), 0.07, HULL3, 10)  # 减震
    B.append(("M02", m02))
    def m03():  # 小炮塔+双联速射炮(偏前)
        bs.cyl((1.55, 0, 2.38), (1.55, 0, 2.52), 0.72, HULL2, 22)
        bs.frustum_x(0.85, 1.35, 2.68, 0.42, 2.15, 1.05, 2.66, 0.4, HULL3)
        bs.frustum_x(2.15, 1.05, 2.66, 0.4, 2.5, 0.72, 2.62, 0.34, HULL2)
        bs.box(1.5, 0, 2.92, 1.15, 1.05, 0.08, HULL2)
        for s in (1, -1):
            bs.cyl((2.42, s*0.19, 2.7), (4.25, s*0.19, 2.78), 0.05, DARK, 12)  # 双联炮管
            bs.cyl((3.55, s*0.19, 2.755), (3.95, s*0.19, 2.77), 0.075, STEEL, 12)
            bs.cyl((4.12, s*0.19, 2.775), (4.25, s*0.19, 2.78), 0.07, DARK, 12)
            bs.box(1.35, s*0.72, 2.66, 1.05, 0.16, 0.36, HULL2, rz=s*math.radians(-8))
            smoke_cluster(2.05, s*0.58, 2.52, s)
        bs.box(2.42, 0, 2.7, 0.34, 0.62, 0.4, HULL2)                    # 炮盾
        bs.box(1.95, -0.45, 2.98, 0.42, 0.34, 0.2, DARK)                # 瞄具
        bs.box(2.18, -0.45, 2.98, 0.06, 0.22, 0.13, GLASS)
        bs.cyl((1.05, 0.42, 2.92), (1.05, 0.42, 3.02), 0.2, HULL2, 16)  # 车长舱盖(盖顶3.02,车高冻结2.9以炮塔顶计,舱盖/天线为附加件)
        bs.box(1.5, 0.56, 2.78, 0.9, 0.05, 0.1, ORANGE)
    B.append(("M03", m03))
    def m04():  # 反坦克导弹箱x4管
        bs.box(0.05, -0.82, 2.48, 0.9, 0.8, 0.2, HULL2)                 # 回转座
        bs.box(0.12, -0.82, 2.72, 1.55, 0.88, 0.4, HULL3)               # 导弹箱(顶2.92,车高冻结2.9)
        for dy in (-0.21, 0.21):
            for dz in (-0.13, 0.13):
                bs.cyl((0.88, -0.82+dy, 2.72+dz), (0.94, -0.82+dy, 2.72+dz), 0.145, DARK, 16)
                bs.cyl((0.93, -0.82+dy, 2.72+dz), (0.96, -0.82+dy, 2.72+dz), 0.105, (8, 8, 10), 16)
        for i in range(4):
            bs.box(-0.45+i*0.38, -1.28, 2.72, 0.08, 0.05, 0.44, DARK)
        bs.box(0.12, -0.36, 2.72, 1.2, 0.05, 0.06, ORANGE)
        for i in range(4):
            bs.box(-0.45+i*0.38, -0.82, 2.94, 0.09, 0.8, 0.05, DARK)
        bs.cyl((-0.55, -0.82, 2.5), (-0.55, -0.82, 2.72), 0.09, STEEL, 10)  # 俯仰液压
    B.append(("M04", m04))
    def m05():  # 载员舱侧门+射击口带
        for s in (1, -1):
            bs.box(-0.15, s*1.7, 1.62, 1.05, 0.09, 1.42, HULL3)         # 侧门
            bs.box(-0.15, s*1.76, 2.02, 0.62, 0.05, 0.42, GLASS)        # 门窗
            handle(0.28, s*1.78, 1.62, 0.4)
            for z in (1.05, 1.62, 2.18):
                bs.box(-0.7, s*1.76, z, 0.12, 0.07, 0.2, DARK)          # 门铰链
            for i in range(5):                                          # 射击口/小窗带
                x = -3.55+i*0.78
                bs.box(x, s*1.7, 2.02, 0.52, 0.09, 0.4, HULL2)
                bs.box(x, s*1.76, 2.02, 0.36, 0.05, 0.26, GLASS)
                bs.cyl((x, s*1.74, 1.72), (x, s*1.8, 1.72), 0.055, DARK, 10)  # 射击孔
            bs.box(2.35, s*1.7, 1.95, 0.78, 0.09, 0.62, HULL2)         # 驾驶/车长侧窗框
            bs.box(2.35, s*1.76, 1.98, 0.6, 0.05, 0.44, GLASS)
            for i in range(4):
                handle(-2.9+i*1.15, s*1.76, 1.42, 0.42)
            bs.box(-2.35, s*1.78, 1.28, 1.5, 0.16, 0.3, DARK)          # 侧储物筒
            bs.cyl((-3.12, s*1.78, 1.28), (-1.58, s*1.78, 1.28), 0.17, HULL2, 14)
    B.append(("M05", m05))
    def m06():  # 尾坡道门
        bs.box(-4.34, 0, 1.52, 0.14, 2.35, 1.62, HULL3)
        for i in range(6):
            bs.box(-4.43, 0, 0.88+i*0.26, 0.06, 2.15, 0.1, DARK)        # 坡道防滑横条
        for i in range(5):
            bs.box(-4.43, -0.95+i*0.48, 2.18, 0.06, 0.3, 0.16, ORANGE if i % 2 else DARK)
        bs.box(-4.44, 0, 1.95, 0.06, 0.72, 0.42, GLASS)                 # 尾门窗
        for s in (1, -1):
            bs.cyl((-4.3, s*1.05, 0.72), (-4.3, s*1.05, 2.3), 0.06, STEEL, 10)  # 铰链轴
            bs.cyl((-4.05, s*1.35, 2.15), (-4.38, s*1.12, 1.55), 0.045, STEEL, 8)  # 液压杆
            bs.box(-4.42, s*1.32, 1.05, 0.07, 0.34, 0.24, RED)
            handle(-4.46, s*0.55, 1.55, 0.4)
    B.append(("M06", m06))
    def m07():  # 装甲板组
        bs.box(4.02, 0, 1.05, 0.72, 2.8, 0.14, HULL3, ry=math.radians(24))
        for i in range(4):
            bs.box(3.95, -1.05+i*0.7, 1.22, 0.6, 0.56, 0.1, HULL2 if i % 2 else HULL, ry=math.radians(24))
        for s in (1, -1):
            for i in range(6):
                bs.box(-3.3+i*1.22, s*1.73, 0.92, 1.08, 0.1, 0.52, HULL3 if i % 2 else HULL2)
            bs.box(2.9, s*1.66, 2.28, 1.7, 0.14, 0.3, HULL2, rz=s*math.radians(-5))
        bs.box(-0.4, 0, 2.46, 6.8, 2.9, 0.07, HULL2)                    # 车顶附加装甲
        for i in range(9):
            bs.box(-3.5+i*0.78, 0, 2.52, 0.09, 2.7, 0.06, DARK)
    B.append(("M07", m07))
    def m08():  # 传感器天线组
        bs.cyl((-2.9, 0.95, 2.42), (-2.9, 0.95, 2.78), 0.16, HULL2, 14)  # 后部光电桅
        bs.box(-2.82, 0.95, 2.86, 0.42, 0.34, 0.3, DARK)
        bs.box(-2.59, 0.95, 2.86, 0.06, 0.22, 0.18, GLASS)
        bs.box(-2.55, 0.88, 2.86, 0.04, 0.1, 0.1, GLOW)
        for (x, y) in [(-3.85, -1.25), (-3.85, 1.25), (0.6, 1.3)]:
            bs.cyl((x, y, 2.42), (x-0.07, y, 3.85), 0.015, DARK, 6)
            bs.box(x, y, 2.5, 0.15, 0.15, 0.18, HULL2)
        for s in (1, -1):
            bs.box(4.22, s*1.28, 1.78, 0.24, 0.4, 0.3, HULL2)
            bs.box(4.36, s*1.28, 1.78, 0.06, 0.28, 0.18, GLASS)
            bs.cyl((3.35, s*1.86, 2.05), (3.35, s*1.98, 2.05), 0.05, STEEL, 8)  # 后视镜臂
            bs.box(3.35, s*2.02, 2.02, 0.08, 0.1, 0.42, DARK)
            bs.box(3.3, s*2.02, 2.02, 0.04, 0.06, 0.34, GLASS)
        bs.box(-4.4, 0, 2.42, 0.12, 0.9, 0.22, DARK)                    # 尾部告警
        bs.box(-4.47, 0, 2.42, 0.05, 0.66, 0.14, GLASS)
    B.append(("M08", m08))
    def m09():  # 动力散热组(车头格栅+侧排气)
        bs.box(4.34, 0, 1.28, 0.12, 1.55, 0.72, DARK)                   # 前格栅
        for i in range(7):
            bs.box(4.42, -0.66+i*0.22, 1.28, 0.05, 0.1, 0.62, STEEL)
        for i in range(4):
            bs.box(4.42, 0, 1.02+i*0.18, 0.05, 1.45, 0.07, HULL3)
        bs.box(4.3, 0, 0.58, 0.3, 1.9, 0.34, HULL2)                     # 前保险杠/绞盘
        bs.cyl((4.42, -0.4, 0.58), (4.42, 0.4, 0.58), 0.13, DARK, 14)
        for s in (1, -1):
            vents_side(3.15, s*1.72, 1.35, 1.15, 0.6, 6)
            bs.cyl((-3.9, s*1.55, 0.78), (-4.45, s*1.55, 0.78), 0.11, DARK, 12)  # 排气管
            bs.box(2.15, s*1.35, 2.48, 0.9, 0.62, 0.12, HULL3)          # 车顶散热盖
            for i in range(4):
                bs.box(1.85+i*0.2, s*1.35, 2.56, 0.09, 0.52, 0.05, DARK)
    B.append(("M09", m09))
    def m10():  # 车顶行李架+工具组
        for s in (1, -1):
            bs.cyl((-3.9, s*1.32, 2.62), (-1.15, s*1.32, 2.62), 0.035, STEEL, 8)
            for i in range(5):
                x = -3.85+i*0.68
                bs.cyl((x, s*1.32, 2.46), (x, s*1.32, 2.62), 0.03, STEEL, 6)
        for i in range(5):
            x = -3.85+i*0.68
            bs.cyl((x, -1.32, 2.62), (x, 1.32, 2.62), 0.03, STEEL, 6)
        bs.box(-3.35, -0.55, 2.56, 1.15, 0.95, 0.22, CONT[3])           # 车顶货箱
        bs.box(-2.05, 0.6, 2.54, 0.95, 0.8, 0.18, DUST)
        bs.cyl((-1.55, -0.95, 2.55), (-1.55, -0.95, 2.78), 0.34, RUBBER, 20)  # 备胎(平放)
        bs.cyl((-1.55, -0.95, 2.76), (-1.55, -0.95, 2.82), 0.17, HULL2, 16)
        for s in (1, -1):
            bs.cyl((-0.6, s*1.78, 1.5), (1.9, s*1.78, 1.5), 0.04, STEEL, 8)  # 牵引缆
            bs.box(-3.6, s*1.76, 1.72, 0.85, 0.14, 0.4, HULL3)
    B.append(("M10", m10))
    def m11():  # A 涂装
        for s in (1, -1):
            bs.box(-0.9, s*1.78, 1.68, 3.4, 0.05, 0.13, ORANGE)
            bs.box(-0.9, s*1.78, 1.5, 3.4, 0.05, 0.07, ORANGE)
            bs.box(2.75, s*1.72, 1.62, 1.35, 0.05, 0.11, ORANGE, rz=s*math.radians(-18))
            bs.box(1.5, s*0.78, 2.78, 0.95, 0.05, 0.1, ORANGE)
            bs.box(-3.15, s*1.78, 2.02, 0.66, 0.05, 0.44, ORANGE)
            bs.box(-3.15, s*1.82, 2.02, 0.44, 0.04, 0.28, DARK)
            for i in range(5):
                bs.box(-4.05+i*0.17, s*1.78, 0.95, 0.1, 0.04, 0.28, ORANGE if i % 2 else DARK)
    B.append(("M11", m11))
    def m12():  # A 玻璃灯光
        for s in (1, -1):
            bs.box(3.78, s*0.72, 2.12, 0.72, 1.18, 0.07, GLASS, ry=math.radians(-26))  # 前风挡
            bs.box(4.28, s*1.28, 1.5, 0.1, 0.44, 0.3, HULL2)
            bs.box(4.34, s*1.28, 1.5, 0.05, 0.34, 0.2, WARM2)           # 大灯
            bs.box(-4.44, s*1.32, 1.05, 0.05, 0.32, 0.22, RED)
            bs.box(2.35, s*1.78, 1.98, 0.58, 0.04, 0.42, GLASS)
            for i in range(5):
                bs.box(-3.55+i*0.78, s*1.78, 2.02, 0.34, 0.04, 0.24, GLASS)
        bs.box(3.72, 0, 2.16, 0.7, 0.14, 0.09, HULL2, ry=math.radians(-26))  # 风挡中柱
        bs.box(2.2, -0.45, 2.98, 0.05, 0.2, 0.12, GLASS)
    B.append(("M12", m12))
    return mod_dict(B)

# ---------- 内部布局图 ----------
def _canvas(title, sub):
    W, H = 2048, 1152
    img = Image.new("RGB", (W, H), (13, 17, 23)); d = ImageDraw.Draw(img)
    d.text((40, 26), title, font=bs.F(38, True), fill=(245, 245, 245))
    d.text((40, 80), sub, font=bs.F(24), fill=(180, 190, 200))
    d.text((40, H-46), "橙点=岗位站位 · 本图为布局示意,舱壁/管线/座椅坐标以参数卡与施工步骤数值冻结",
           font=bs.F(23), fill=(170, 180, 190))
    return img, d

def _station_dot(d, x, y, label, dx=18, dy=-14):
    d.ellipse([x-13, y-13, x+13, y+13], fill=ORANGE, outline=(255, 255, 255), width=3)
    d.text((x+dx, y+dy), label, font=bs.F(24, True), fill=(255, 220, 180))

def layout_st01(path):
    img, d = _canvas("ST-01 军用轨道港「铁锚港」 · 内部布局俯视图(代码绘制)",
                     "环外径1200m · 内径700m · 高420m · 重型泊位臂x4外伸至半径842m · 满编岗位11人")
    cx, cy, sc = 1024, 600, 0.60
    def P(x, y): return (cx+x*sc, cy-y*sc)
    for k in range(4):  # 泊位臂
        th = k*math.pi/2
        pts = [P(560*math.cos(th)-30*math.sin(th), 560*math.sin(th)+30*math.cos(th)),
               P(845*math.cos(th)-24*math.sin(th), 845*math.sin(th)+24*math.cos(th)),
               P(845*math.cos(th)+24*math.sin(th), 845*math.sin(th)-24*math.cos(th)),
               P(560*math.cos(th)+30*math.sin(th), 560*math.sin(th)-30*math.cos(th))]
        d.polygon(pts, fill=(70, 58, 44), outline=(200, 150, 90), width=3)
    d.ellipse([cx-600*sc, cy-600*sc, cx+600*sc, cy+600*sc], fill=(34, 42, 52), outline=(120, 200, 220), width=4)
    sectors = [("机库x6(48架)", -25, 55, (85, 70, 50)), ("货舱200箱", 65, 125, (95, 78, 52)),
               ("驻员舱500人", 135, 195, (55, 85, 70)), ("维修舱", 205, 255, (70, 90, 110)),
               ("弹药舱", 265, 315, (110, 70, 45)), ("工程/护盾舱", 325, 355, (95, 75, 55))]
    for label, a0, a1, col in sectors:
        d.pieslice([cx-595*sc, cy-595*sc, cx+595*sc, cy+595*sc], -a1, -a0, fill=col, outline=(10, 12, 16), width=3)
    d.ellipse([cx-350*sc, cy-350*sc, cx+350*sc, cy+350*sc], fill=(13, 17, 23), outline=(120, 200, 220), width=3)
    for k in range(6):  # 连接桥
        th = math.radians(60*k)
        d.line([P(150*math.cos(th), 150*math.sin(th)), P(355*math.cos(th), 355*math.sin(th))],
               fill=(232, 140, 60), width=14)
    d.ellipse([cx-168*sc, cy-168*sc, cx+168*sc, cy+168*sc], fill=(70, 90, 110), outline=(160, 200, 230), width=4)
    d.ellipse([cx-92*sc, cy-92*sc, cx+92*sc, cy+92*sc], fill=(52, 68, 88), outline=(200, 220, 240), width=3)
    for label, a0, a1, col in sectors:
        th = math.radians((a0+a1)/2); x, y = P(472*math.cos(th), 472*math.sin(th))
        tw = d.textlength(label, font=bs.F(25, True))
        d.text((x-tw/2, y-15), label, font=bs.F(25, True), fill=(245, 245, 245))
    d.text((cx-58, cy-64), "中央指挥塔", font=bs.F(25, True), fill=(255, 255, 255))
    d.text((cx-44, cy+34), "反应堆", font=bs.F(22, True), fill=(255, 200, 150))
    for label, ang, r in [("港务指挥", 90, 60), ("泊位调度", 30, 130), ("泊位调度", 210, 130),
                          ("防御炮手x4", 45, 475), ("工程", 330, 475), ("雷达/通信", 150, 120)]:
        th = math.radians(ang); x, y = P(r*math.cos(th), r*math.sin(th))
        _station_dot(d, x, y, label)
    d.text((cx+430*sc, cy-18), "重型泊位臂x4", font=bs.F(24, True), fill=(255, 210, 160))
    d.text((cx-640*sc, cy+618*sc), "标准泊位x12沿环外侧均布 · 防御炮塔x8/近防x24/导弹井x32环布(见模块图)",
           font=bs.F(23), fill=(180, 200, 215))
    os.makedirs(os.path.dirname(path), exist_ok=True); bs.save_retry(img, path, quality=92)

def layout_st02(path):
    img, d = _canvas("ST-02 民用轨道港「驿站港」 · 内部布局俯视图(代码绘制)",
                     "下环外径900m · 上环外径680m · 高300m · 货运堆场平台外伸 · 满编岗位8人 · 无主炮")
    cx, cy, sc = 850, 600, 0.78
    def P(x, y): return (cx+x*sc, cy-y*sc)
    th = math.radians(-35)  # 货运平台
    ccx, ccy = 640*math.cos(th), 640*math.sin(th)
    pts = []
    for (a, b) in [(-190, -165), (190, -165), (190, 165), (-190, 165)]:
        pts.append(P(ccx+a*math.cos(th)-b*math.sin(th), ccy+a*math.sin(th)+b*math.cos(th)))
    d.polygon(pts, fill=(85, 70, 50), outline=(220, 170, 100), width=4)
    for i in range(4):
        for j in range(3):
            a, b = -130+i*80, -100+j*95
            x, y = P(ccx+a*math.cos(th)-b*math.sin(th), ccy+a*math.sin(th)+b*math.cos(th))
            d.rectangle([x-26, y-15, x+26, y+15], fill=(110, 92, 64), outline=(20, 20, 20), width=2)
    d.text(P(ccx-70, ccy+10), "货箱堆场400箱", font=bs.F(25, True), fill=(255, 240, 220))
    d.ellipse([cx-450*sc, cy-450*sc, cx+450*sc, cy+450*sc], fill=(34, 42, 52), outline=(120, 200, 220), width=4)
    sectors = [("生活环驻员1000人", -60, 40, (55, 85, 70)), ("市场/任务大厅", 105, 175, (110, 88, 58)),
               ("客运候船", 185, 245, (70, 90, 110)), ("货舱/熔炼中转", 255, 320, (95, 78, 52))]
    for label, a0, a1, col in sectors:
        d.pieslice([cx-445*sc, cy-445*sc, cx+445*sc, cy+445*sc], -a1, -a0, fill=col, outline=(10, 12, 16), width=3)
    d.ellipse([cx-300*sc, cy-300*sc, cx+300*sc, cy+300*sc], fill=(13, 17, 23), outline=(120, 200, 220), width=3)
    d.ellipse([cx-340*sc, cy-340*sc, cx+340*sc, cy+340*sc], outline=(255, 190, 110), width=10)
    d.ellipse([cx-214*sc, cy-214*sc, cx+214*sc, cy+214*sc], outline=(255, 190, 110), width=6)
    for k in range(6):
        a = math.radians(60*k)
        d.line([P(135*math.cos(a), 135*math.sin(a)), P(305*math.cos(a), 305*math.sin(a))],
               fill=(232, 140, 60), width=12)
    d.ellipse([cx-142*sc, cy-142*sc, cx+142*sc, cy+142*sc], fill=(70, 90, 110), outline=(160, 200, 230), width=4)
    for label, a0, a1, col in sectors:
        a = math.radians((a0+a1)/2); x, y = P(375*math.cos(a), 375*math.sin(a))
        tw = d.textlength(label, font=bs.F(24, True))
        d.text((x-tw/2, y-14), label, font=bs.F(24, True), fill=(245, 245, 245))
    d.text((cx-58, cy-15), "中央生活塔", font=bs.F(25, True), fill=(255, 255, 255))
    d.text((cx+205*sc, cy-330*sc), "上层生活环(暖窗带)", font=bs.F(24, True), fill=(255, 214, 150))
    for label, ang, r in [("港务指挥", 90, 55), ("泊位调度", 20, 375), ("货运管理员", -35, 560),
                          ("工程", 300, 375), ("安保炮手x2", 140, 318)]:
        a = math.radians(ang); x, y = P(r*math.cos(a), r*math.sin(a))
        _station_dot(d, x, y, label)
    d.text((60, 1005), "货运泊位x16(下环) · 客运泊位x8(上环) · 近防炮x8 · 破坏民用设施扣声望/收益",
           font=bs.F(23), fill=(180, 200, 215))
    os.makedirs(os.path.dirname(path), exist_ok=True); bs.save_retry(img, path, quality=92)

def layout_v01(path):
    img, d = _canvas("V-01 主战坦克「熔核」 · 内部布局俯视图(代码绘制)",
                     "车体8.2x4.2m · 含炮全长10.8m · 高3.1m · 乘员3人(车长/驾驶员/炮手) · 车头在左")
    cx, cy, sc = 1080, 585, 148
    def P(x, y): return (cx-x*sc, cy+y*sc)
    d.polygon([P(4.1, -1.25), P(3.2, -2.1), P(-4.1, -2.1), P(-4.1, 2.1), P(3.2, 2.1), P(4.1, 1.25)],
              fill=(34, 42, 52), outline=(120, 200, 220), width=4)
    for s in (1, -1):
        _x0, _y0 = P(3.95, s*1.45); _x1, _y1 = P(-3.95, s*2.08)
        d.rectangle([min(_x0, _x1), min(_y0, _y1), max(_x0, _x1), max(_y0, _y1)],
                    fill=(52, 48, 44), outline=(10, 12, 16), width=2)
        for i in range(7):
            x, y = P(-3.15+i*1.05, s*1.78)
            d.ellipse([x-30, y-30, x+30, y+30], fill=(70, 76, 84), outline=(15, 15, 18), width=3)
    rooms = [("驾驶舱", 3.35, -0.55, 1.15, 1.15, (70, 90, 110)), ("弹药舱", 2.1, 0.75, 1.5, 1.5, (110, 70, 45)),
             ("动力舱", -3.25, 0, 1.6, 2.7, (110, 60, 45)), ("尾货箱位x2", -4.32, 0, 0.42, 2.3, (95, 78, 52))]
    for label, x, y, w, h, col in rooms:
        x0, y0 = P(x+w/2, y-h/2); x1, y1 = P(x-w/2, y+h/2)
        d.rectangle([x0, y0, x1, y1], fill=col, outline=(10, 12, 16), width=3)
        tw = d.textlength(label, font=bs.F(24, True))
        d.text(((x0+x1-tw)/2, (y0+y1)/2-14), label, font=bs.F(24, True), fill=(245, 245, 245))
    tx, ty = P(-0.55, 0)
    d.ellipse([tx-150, ty-150, tx+150, ty+150], fill=(58, 66, 76), outline=(255, 170, 90), width=4)
    d.polygon([P(1.95, -0.55), P(1.55, -1.35), P(-2.75, -1.22), P(-2.75, 1.22), P(1.55, 1.35), P(1.95, 0.55)],
              outline=(255, 200, 140), width=3)
    d.line([P(1.95, 0), P(6.7, 0)], fill=(200, 210, 220), width=13)
    d.line([P(2.2, 0), P(5.55, 0)], fill=(232, 140, 60), width=22)
    d.text(P(5.0, -0.55), "电磁主炮(散热套)", font=bs.F(24, True), fill=(255, 214, 150))
    d.text((tx-52, ty+108), "楔形炮塔", font=bs.F(24, True), fill=(255, 255, 255))
    for label, x, y in [("驾驶员", 3.45, -0.55), ("炮手", -0.35, -0.68), ("车长", -1.45, 0.62)]:
        px, py = P(x, y); _station_dot(d, px, py, label)
    d.line([P(6.7, 0)[0], 985, P(-4.1, 0)[0], 985], fill=(160, 180, 200), width=3)
    for xx in (6.7, -4.1):
        d.line([P(xx, 0)[0], 970, P(xx, 0)[0], 1000], fill=(160, 180, 200), width=3)
    d.text(((P(6.7, 0)[0]+P(-4.1, 0)[0])/2-70, 1005), "10.8 m(含炮)", font=bs.F(27, True), fill=(220, 230, 240))
    os.makedirs(os.path.dirname(path), exist_ok=True); bs.save_retry(img, path, quality=92)

def layout_v02(path):
    img, d = _canvas("V-02 步战车「驮兵」 · 内部布局俯视图(代码绘制)",
                     "8.6x3.6x2.9m · 8x8轮式 · 乘员3人+载员步兵8人 · 尾坡道快速下车 · 车头在左")
    cx, cy, sc = 1024, 585, 180
    def P(x, y): return (cx-x*sc, cy+y*sc)
    d.polygon([P(4.3, -1.45), P(3.3, -1.8), P(-4.3, -1.8), P(-4.3, 1.8), P(3.3, 1.8), P(4.3, 1.45)],
              fill=(34, 42, 52), outline=(120, 200, 220), width=4)
    for s in (1, -1):
        for x in (3.0, 1.55, -1.7, -3.05):
            px, py = P(x, s*1.59)
            d.rounded_rectangle([px-52, py-34, px+52, py+34], 16, fill=(28, 28, 30), outline=(90, 95, 102), width=3)
            d.ellipse([px-20, py-20, px+20, py+20], fill=(70, 76, 84))
    rooms = [("驾驶舱", 3.15, -0.8, 1.5, 1.45, (70, 90, 110)), ("动力舱", 3.15, 0.85, 1.5, 1.35, (110, 60, 45)),
             ("载员舱8席", -1.85, 0, 3.9, 2.75, (55, 85, 70)), ("货箱位x4(减载员)", -3.85, 0, 0.75, 2.4, (95, 78, 52))]
    for label, x, y, w, h, col in rooms:
        x0, y0 = P(x+w/2, y-h/2); x1, y1 = P(x-w/2, y+h/2)
        d.rectangle([x0, y0, x1, y1], fill=col, outline=(10, 12, 16), width=3)
        tw = d.textlength(label, font=bs.F(24, True))
        if x1-x0 > tw+10:
            d.text(((x0+x1-tw)/2, y0+16), label, font=bs.F(24, True), fill=(245, 245, 245))
    for i in range(4):  # 载员座椅8席两列
        for s in (1, -1):
            px, py = P(-0.75-i*0.82, s*0.95)
            d.rounded_rectangle([px-30, py-42, px+30, py+42], 10, fill=(80, 110, 92), outline=(15, 20, 16), width=2)
    d.rectangle([P(0.32, -1.38)[0], P(0, -1.38)[1], P(-0.62, -1.38)[0], P(0, -0.55)[1]],
                fill=(58, 66, 76), outline=(255, 170, 90), width=3)
    d.text(P(0.25, -1.62), "侧门", font=bs.F(23, True), fill=(255, 220, 180))
    tx, ty = P(1.55, 0)
    d.ellipse([tx-92, ty-92, tx+92, ty+92], fill=(58, 66, 76), outline=(255, 170, 90), width=4)
    d.line([P(2.45, -0.19), P(4.25, -0.19)], fill=(200, 210, 220), width=7)
    d.line([P(2.45, 0.19), P(4.25, 0.19)], fill=(200, 210, 220), width=7)
    d.text((tx-46, ty+96), "小炮塔", font=bs.F(24, True), fill=(255, 255, 255))
    mx, my = P(0.12, -0.82)
    d.rectangle([mx-78, my-44, mx+78, my+44], fill=(90, 70, 50), outline=(255, 190, 110), width=3)
    d.text((mx-52, my-14), "导弹箱x4", font=bs.F(23, True), fill=(255, 240, 220))
    d.polygon([P(-4.3, -1.18), P(-5.15, -1.18), P(-5.15, 1.18), P(-4.3, 1.18)],
              fill=(70, 58, 44), outline=(220, 170, 100), width=3)
    d.text(P(-4.55, -0.35), "尾坡道", font=bs.F(24, True), fill=(255, 230, 200))
    for label, x, y in [("驾驶员", 3.35, -0.8), ("炮手", 1.55, -0.35), ("车长", 1.05, 0.42)]:
        px, py = P(x, y); _station_dot(d, px, py, label)
    d.line([P(4.3, 0)[0], 985, P(-4.3, 0)[0], 985], fill=(160, 180, 200), width=3)
    for xx in (4.3, -4.3):
        d.line([P(xx, 0)[0], 970, P(xx, 0)[0], 1000], fill=(160, 180, 200), width=3)
    d.text(((P(4.3, 0)[0]+P(-4.3, 0)[0])/2-40, 1005), "8.6 m", font=bs.F(27, True), fill=(220, 230, 240))
    os.makedirs(os.path.dirname(path), exist_ok=True); bs.save_retry(img, path, quality=92)

LAYOUTS = {"ST-01": layout_st01, "ST-02": layout_st02, "V-01": layout_v01, "V-02": layout_v02}

# ---------- 材质包(6材质,程序化通道,非烘焙) ----------
def material_pack(base, code, mats):
    rnd = random.Random(99)
    for mid, name, rgb, rough, metal, note in mats:
        folder = os.path.join(base, "03-材质包", mid); os.makedirs(folder, exist_ok=True)
        chans = {}
        img = Image.new("RGB", (1024, 1024), rgb); d = ImageDraw.Draw(img)
        for i in range(260):
            x, y = rnd.uniform(0, 1024), rnd.uniform(0, 1024)
            w, h = rnd.uniform(30, 180), rnd.uniform(20, 120)
            f = rnd.uniform(0.82, 1.18); c = tuple(min(255, int(ch*f)) for ch in rgb)
            d.rectangle([x, y, x+w, y+h], fill=c, outline=tuple(int(ch*0.55) for ch in rgb), width=2)
        if "警示" in name:
            for i in range(-8, 16):
                d.polygon([(i*128, 1024), (i*128+512, 0), (i*128+640, 0), (i*128+128, 1024)], fill=(25, 25, 28))
        if "橡胶" in name:
            for i in range(26):
                d.rectangle([0, i*40, 1024, i*40+14], fill=tuple(int(ch*0.6) for ch in rgb))
        chans["BaseColor"] = img
        for chname, val in (("Roughness", rough), ("Metallic", metal)):
            g = int(val*255); img = Image.new("RGB", (1024, 1024), (g, g, g)); d = ImageDraw.Draw(img)
            for i in range(200):
                x, y = rnd.uniform(0, 1024), rnd.uniform(0, 1024)
                gg = max(0, min(255, g+rnd.randint(-45, 45)))
                d.rectangle([x, y, x+rnd.uniform(30, 160), y+rnd.uniform(20, 110)], fill=(gg, gg, gg))
            chans[chname] = img
        img = Image.new("RGB", (1024, 1024), (128, 128, 255)); d = ImageDraw.Draw(img)
        for i in range(16):
            d.line([i*64, 0, i*64, 1024], fill=(90, 128, 255), width=5)
            d.line([0, i*64, 1024, i*64], fill=(128, 90, 255), width=5)
        for i in range(300):
            x, y = rnd.uniform(0, 1024), rnd.uniform(0, 1024)
            d.ellipse([x-4, y-4, x+4, y+4], fill=(160, 160, 255))
        chans["Normal"] = img
        if mid.startswith("MAT-03"):
            img = Image.new("RGB", (1024, 1024), (0, 0, 0)); d = ImageDraw.Draw(img)
            for i in range(60):
                x, y = rnd.uniform(0, 1024), rnd.uniform(0, 1024)
                d.ellipse([x-40, y-40, x+40, y+40], fill=rgb)
            chans["Emissive"] = img
        for ch, im in chans.items():
            bs.save_retry(im, os.path.join(folder, f"{mid}_{ch}.png"))
        with open(os.path.join(folder, "材质说明.md"), "w", encoding="utf-8") as f:
            f.write(f"# {mid} {name}\n\n- 归属:{code}\n- BaseColor RGB:{rgb}\n"
                    f"- Roughness 冻结值:{rough}\n- Metallic 冻结值:{metal}\n"
                    "- 贴图:正式2048x2048(本示意通道图1024,正式烘焙升2048),sRGB仅BaseColor/Emissive,其余Linear\n"
                    f"- 要点:{note}\n"
                    "- 标注:程序化生成示意通道,非烘焙PBR;正式版须高模烘焙Normal/AO后替换,数值不变。\n")


# ---------- 快速渲染器(仿build_ships.render,细描边+并行) ----------
from PIL import ImageFilter
def render_fast(job):
    flist, view, mode, caption, path, stars = job
    W, H = 2048, 1152
    u = bs.norm(bs.VIEWS[view]["u"]); v = bs.norm(bs.VIEWS[view]["v"])
    to_cam = bs.norm(tuple(-c for c in bs.cross(u, v)))
    if view == "iso": to_cam = bs.norm((0.42, 0.78, 0.46))
    items = []
    for verts, color, em, glow in flist:
        n = bs.norm(bs.cross(tuple(verts[1][k]-verts[0][k] for k in range(3)),
                             tuple(verts[2][k]-verts[0][k] for k in range(3))))
        dnc = bs.dot(n, to_cam)
        if dnc <= 0.005 and not em: continue
        if em and dnc <= -0.2: continue
        proj = [(bs.dot(p, u), bs.dot(p, v)) for p in verts]
        depth = bs.dot(tuple(sum(p[k] for p in verts)/len(verts) for k in range(3)), to_cam)
        items.append((depth, proj, color, em, glow, n))
    xs = [p[0] for _, pr, _, _, _, _ in items for p in pr]
    ys = [p[1] for _, pr, _, _, _, _ in items for p in pr]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    scale = min(W*0.86/(maxx-minx or 1), H*0.80/(maxy-miny or 1))
    cx, cy = (minx+maxx)/2, (miny+maxy)/2
    strip = Image.new("RGB", (1, 144))
    for y in range(144):
        t = y/144
        strip.putpixel((0, y), (int(6+14*t), int(9+16*t), int(16+20*t)) if stars
                       else (int(14+10*t), int(17+11*t), int(22+13*t)))
    img = strip.resize((W, H))
    d = ImageDraw.Draw(img)
    if stars:
        rnd = random.Random(7)
        for i in range(380):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.choice([1, 1, 1, 2, 2])
            a = rnd.randint(60, 220); d.ellipse([x-r, y-r, x+r, y+r], fill=(a, a, 255))
    light = bs.norm((0.45, 0.75, 0.85))
    items.sort(key=lambda t: t[0])
    glow_pts = []
    for depth, proj, color, em, glow, n in items:
        pts = [((p[0]-cx)*scale+W/2, (p[1]-cy)*scale+H*0.47) for p in proj]
        if mode == "white":
            g = int(225*(0.55+0.45*max(0, bs.dot(n, light))))
            d.polygon(pts, fill=(g, g, g+4), outline=(90, 95, 102))
        elif mode == "topo":
            d.polygon(pts, fill=(34, 40, 48), outline=(70, 200, 220))
            if len(pts) == 4:
                wpx = max(p[0] for p in pts)-min(p[0] for p in pts)
                hpx = max(p[1] for p in pts)-min(p[1] for p in pts)
                if wpx*hpx > 900:
                    d.line([(pts[0][0]+pts[1][0])/2, (pts[0][1]+pts[1][1])/2,
                            (pts[3][0]+pts[2][0])/2, (pts[3][1]+pts[2][1])/2], fill=(160, 95, 45))
                    d.line([(pts[0][0]+pts[3][0])/2, (pts[0][1]+pts[3][1])/2,
                            (pts[1][0]+pts[2][0])/2, (pts[1][1]+pts[2][1])/2], fill=(160, 95, 45))
        else:
            if em: c = color
            else:
                inten = 0.38+0.72*max(0, bs.dot(n, light))+0.12*max(0, n[2])
                c = tuple(min(255, int(ch*inten)) for ch in color)
            d.polygon(pts, fill=c, outline=(5, 6, 8))
            if glow > 0:
                glow_pts.append((sum(p[0] for p in pts)/len(pts),
                                 sum(p[1] for p in pts)/len(pts), glow*scale))
    if glow_pts and mode == "effect":
        gl = Image.new("RGBA", (W//2, H//2), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        for gx, gy, gr in glow_pts:
            for k in range(4, 0, -1):
                r = gr*(0.5+0.4*k)/2
                gd.ellipse([gx/2-r, gy/2-r, gx/2+r, gy/2+r], fill=(255, 120, 30, 13))
        gl = gl.filter(ImageFilter.GaussianBlur(6)).resize((W, H))
        img = Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB")
        d = ImageDraw.Draw(img)
    d.rectangle([0, H-52, W, H], fill=(5, 5, 8))
    d.rectangle([0, H-52, 6, H], fill=ORANGE)
    d.text((22, H-40), caption, font=bs.F(25, True), fill=(240, 240, 240))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bs.save_retry(img, path, quality=92)
    return path

JOBS = []
def queue_render(flist, view, mode, caption, path, stars=False):
    JOBS.append((flist, view, mode, caption, path, stars))
def run_jobs():
    from multiprocessing import Pool
    with Pool(4) as pool:
        for done in pool.imap_unordered(render_fast, JOBS):
            pass
    print("rendered", len(JOBS), "images", flush=True)
    JOBS.clear()

# ---------- 模块元数据:编号,名称,A/B,尺寸,装配中心,爆炸说明,说明,冻结参数 ----------
A, B = "A贴图绑定", "B实体建模"
ST01_MODS = [
 ("M01", "中央指挥塔", B, "Ø336x420m", "(0,0,0)", "上移90m", "多层指挥塔,环形玻璃,底部反应堆与姿态喷口", "塔顶z=198,主桅杆至210,玻璃环带z=72/128/-38"),
 ("M02", "环形主港", B, "外Ø1200内Ø700x高105m", "(0,0,-10)", "不动(基准)", "48段拼环,内外面板,竖肋,顶/底设备箱", "环中心半径475,环宽250,段数48,中心z=-10"),
 ("M03", "重型泊位臂组", B, "4臂,外伸至R842m", "(0,0,4)", "径向放大1.14", "重型泊位臂x4,桁架,抱夹,对接环,维修吊", "臂角0/90/180/270度,对接环直径48,端头z=4"),
 ("M04", "标准泊位组", B, "12座", "(R620,15+30k度,-10)", "径向放大1.1,下移55m", "标准泊位对接环x12,导向灯,支撑杆", "对接环直径54,中心半径620,z=-10"),
 ("M05", "机库舱段组", B, "6段,开口168x72m", "(R600,30+60k度,-12)", "径向放大1.06,上移60m", "机库开口x6,库内战机剪影,门框", "开口净宽152净高60,停机位8/段,共48架"),
 ("M06", "防御炮塔组", B, "8座双联", "(R475,22.5+45k度,45)", "上移115m", "轨道防御炮x8环布,双联炮管长112m", "炮塔座直径78,炮管仰角约7度,朝径向外"),
 ("M07", "近防阵列组", B, "24座双联", "(R552,上下两圈)", "径向放大1.12,下移95m", "近防炮x24,上圈12下圈12错位", "座直径26,炮管长36,上圈z=45下圈z=-65"),
 ("M08", "导弹井组", B, "32井双排", "(R392/432,环顶)", "上移155m", "导弹井x32,井盖直径26,环顶内侧双排", "内排R392外排R432,每排16,错位11.25度"),
 ("M09", "辐射连接桥组", B, "6桥", "(R268,60k度,-6)", "下移135m", "连接桥x6,桁架,玻璃窗带,管线", "桥长210宽42高34,中心半径268,z=-6"),
 ("M10", "装甲护盾推进组", B, "覆板24+发生器12+推进舱8", "(0,0,0)", "径向缩小0.92,下移175m", "装甲覆板,护盾发生器塔,环下姿态推进舱", "发生器R372高至94,推进舱z=-82喷口至-116"),
 ("M11", "警示航道涂装贴图组", A, "展开4096", "(R604环外侧)", "径向放大1.2,上移35m", "橙条纹/编号牌/警示块,贴图绑定", "条纹z=34/-56,编号牌8面52x34"),
 ("M12", "玻璃灯光贴图组", A, "展开4096", "(R604/R346)", "径向放大1.26,下移35m", "舷窗暖光/航道灯带/塔玻璃/信标", "窗格8x6,航道灯带内环R350 z=-34,Emissive强度3"),
]
ST02_MODS = [
 ("M01", "中央生活塔", B, "Ø284x300m", "(0,0,0)", "上移70m", "生活塔,调度平台,玻璃环带,底部喷口", "塔顶平台z=140,玻璃穹顶至150,玻璃带z=72/8"),
 ("M02", "上层生活环", B, "外Ø680内Ø428x高68m", "(0,0,68)", "上移55m", "上环40段,屋顶天窗带,暖窗环", "环中心半径277,环宽126,中心z=68"),
 ("M03", "下层生活环", B, "外Ø900内Ø600x高80m", "(0,0,-55)", "不动(基准)", "下环48段,生活/货运舱段", "环中心半径375,环宽150,中心z=-55"),
 ("M04", "货运臂堆场平台组", B, "平台380x330m", "(R640,-35度,-72)", "径向放大1.12,下移45m", "货运堆场平台,双梁连接臂,旋臂吊x3", "平台方向-35度,甲板z=-66,吊高74~96"),
 ("M05", "货运泊位组", B, "16座", "(R470,11.25+22.5k度,-55)", "径向放大1.1,下移70m", "货运对接环x16,导向灯", "对接环直径42,中心半径470,z=-55"),
 ("M06", "客运泊位组", B, "8座", "(R362,22.5+45k度,68)", "径向放大1.14,上移85m", "客运对接环x8,玻璃廊桥", "对接环直径36,廊桥宽12高20"),
 ("M07", "市场任务大厅舱段", B, "弧段约190m", "(R392,140度,-48)", "径向放大1.08,上移40m", "市场/任务大厅,玻璃幕墙,天窗,招牌带", "5段拼弧,幕墙高46,中心角140度"),
 ("M08", "辐射连接桥组", B, "上6+下6桥", "(R196/228)", "下移110m", "上下连接桥,玻璃窗带,桁架管线", "上桥z=68长130,下桥z=-55长190错位30度"),
 ("M09", "近防安保炮组", B, "8座双联", "(R318,45k度,104)", "上移125m", "近防炮x8(无轨道主炮)", "座直径26,炮管长36,环顶R318"),
 ("M10", "货箱堆场货罐组", B, "货箱约30+货罐8", "(R640平台/-112环下)", "上移65m", "标准货箱堆场,货罐,堆场小车", "货箱48x20x19双层堆,货罐直径34长68"),
 ("M11", "警示涂装贴图组", A, "展开4096", "(R453/R343)", "径向放大1.2,上移30m", "橙条纹/编号牌/堆场边线,贴图绑定", "下环条纹z=-24/-86,上环z=94/42"),
 ("M12", "窗带暖光玻璃贴图组", A, "展开4096", "(双环内外侧)", "径向放大1.26,下移30m", "密集暖窗带(民用港识别),塔玻璃,信标", "下环3排窗,上环2排窗,窗格7x6,Emissive强度3"),
]
V01_MODS = [
 ("M01", "车体底盘", B, "8.2x4.2x1.63m", "(0,0,0.8)", "不动(基准)", "主车体,车头楔形,翼子板储物盒,驾驶舱盖", "车体x=-4.1~4.1,顶甲板z=1.63,驾驶潜望镜x3"),
 ("M02", "楔形炮塔", B, "4.7x3.0x1.1m", "(-0.4,0,2.1)", "上移1.15m", "楔形炮塔偏后,颊甲,尾舱,烟雾弹,橙识别条", "炮塔x=-2.85~1.95,顶z=2.63,座圈直径2.56"),
 ("M03", "电磁主炮组", B, "炮管长4.75m", "(4.3,0,2.1)", "前移1.1m上移1.15m", "电磁炮,四段散热套+环肋,线圈指示环,同轴机枪", "炮口x=6.7,z=2.14,散热套直径0.48~0.51,线圈环x8"),
 ("M04", "履带负重轮组", B, "双侧,7对负重轮", "(0,±1.78,0.52)", "横向放大1.32", "履带,履带板,负重轮x7对,诱导/主动轮,托带轮", "负重轮直径0.72间距1.05,履带宽0.62,外缘y=±2.1"),
 ("M05", "侧裙板组", B, "双侧各6块", "(0,±2.08,1.02)", "横向放大1.55", "侧裙板,螺栓,散热格栅,橙条", "单板1.22x0.86,下缘z=0.59,板厚0.09"),
 ("M06", "遥控武器站", B, "0.85x0.52x0.48m", "(-1.05,0.55,2.9)", "上移2.2m", "车长遥控机枪,弹药箱,光电瞄具", "站顶z=3.11,枪管长1.0,瞄具在右前"),
 ("M07", "装甲板组", B, "前楔+顶格栅", "(0.5,0,1.9)", "上移0.65m", "车头附加装甲,侧装甲块,炮塔顶防攻顶格栅,尾格栅", "前楔倾角27度,顶格栅条距0.52,z=2.72"),
 ("M08", "传感器观瞄组", B, "主瞄/周视镜/天线x2", "(-0.5,0,2.8)", "上移1.75m", "炮手主瞄,车长周视镜,主动防护拦截器,告警雷达", "天线高至4.05(可折叠,不计车高),拦截器双侧各3"),
 ("M09", "动力散热舱组", B, "1.75x2.85m", "(-3.15,0,1.4)", "后移0.85m上移0.85m", "动力舱,侧散热格栅,双排气,加油口", "排气口x=-4.36直径0.3,格栅6条/侧"),
 ("M10", "尾舱货箱工具组", B, "货箱x2+尾篮", "(-3.6,0,1.7)", "后移1.25m", "尾挂补给货箱x2,炮塔尾篮,牵引钢缆,工具箱", "货箱0.42x1.05x0.72,外挂时总长11.27,卸下10.8"),
 ("M11", "警示涂装贴图组", A, "展开2048", "(0,±1.55,2.0)", "横向放大1.8", "炮塔橙识别条/编号牌/裙板警示,贴图绑定", "识别条长3.2高0.17在炮塔侧面,队色仅换此条"),
 ("M12", "玻璃灯光贴图组", A, "展开2048", "(2.0,0,1.6)", "横向放大1.95,上移0.4m", "大灯/尾灯/潜望镜玻璃/瞄具玻璃", "大灯暖白Emissive强度3,尾灯红,灯罩护栏x3"),
]
V02_MODS = [
 ("M01", "方盒车体", B, "8.6x3.6x2.41m", "(0,0,1.55)", "不动(基准)", "方盒车体,车头楔形,轮拱x8,车顶", "车体x=-4.3~4.3,顶z=2.41,轮拱中心x=3.0/1.55/-1.7/-3.05"),
 ("M02", "八轮轮组", B, "四轴8轮", "(0,±1.59,0.58)", "横向放大1.35", "8轮,胎面花纹块,轮毂螺栓,半轴减震", "轮径1.16宽0.42,轴距1.45/3.25/1.35,外缘y=±1.8"),
 ("M03", "小炮塔双联速射炮", B, "炮塔1.65m,炮管长1.83m", "(1.55,0,2.7)", "上移1.05m", "小炮塔偏前,双联速射炮,瞄具,烟雾弹", "炮口x=4.25,z=2.78,炮塔顶z=2.96,双管间距0.38"),
 ("M04", "反坦克导弹箱", B, "1.55x0.88x0.4m,4管", "(0.12,-0.82,2.72)", "上移1.7m", "导弹箱4管,回转座,俯仰液压", "管口直径0.29,2x2布置,箱顶z=2.92"),
 ("M05", "载员舱侧门射击口组", B, "双侧门+窗带", "(-0.8,±1.72,1.8)", "横向放大1.5", "侧门,射击口小窗带x5/侧,侧储物筒,把手", "门1.05x1.42,射击孔直径0.11,窗带z=2.02"),
 ("M06", "尾坡道门", B, "2.35x1.62m", "(-4.34,0,1.52)", "后移1.15m", "尾坡道门,防滑横条,尾门窗,液压杆", "净宽2.15,铰链轴z=0.72~2.3,放下角冻结16度"),
 ("M07", "装甲板组", B, "前楔+侧板+顶板", "(0,0,1.6)", "上移0.6m", "车头附加装甲,侧装甲板,车顶附加装甲", "前楔倾角24度,侧板1.08x0.52双侧各6"),
 ("M08", "传感器天线组", B, "光电桅/天线x3/后视镜", "(-1.0,0,2.8)", "上移1.6m", "后部光电桅,天线,后视镜,尾部告警", "天线高至3.85(可折叠,不计车高),光电桅z=2.86"),
 ("M09", "动力散热组", B, "前格栅1.55x0.72m", "(3.6,0,1.3)", "前移0.9m", "车头格栅,绞盘,侧散热,排气管,顶散热盖", "格栅竖条x7横条x4,绞盘直径0.26"),
 ("M10", "车顶行李架工具组", B, "行李架2.75m", "(-2.5,0,2.6)", "上移1.25m,后移0.5m", "车顶行李架,货箱,备胎,牵引缆", "架面z=2.62,备胎直径0.68平放"),
 ("M11", "警示涂装贴图组", A, "展开2048", "(-0.5,±1.78,1.65)", "横向放大1.75", "侧面双橙条/斜条/编号牌,贴图绑定", "双条长3.4在侧门两侧,队色仅换此条"),
 ("M12", "玻璃灯光贴图组", A, "展开2048", "(1.5,0,1.9)", "横向放大1.9,上移0.35m", "前风挡/侧窗/大灯/尾灯", "风挡倾角26度,大灯暖白Emissive强度3"),
]

def mats_station(kind):
    if kind == "ST-01":
        return [("MAT-01-环体装甲", "深灰黑装甲", (52, 57, 64), 0.62, 0.85, "环段面板线/铆钉/烧蚀痕走Normal+AO"),
                ("MAT-02-余烬橙涂装", "余烬橙条纹", (232, 106, 26), 0.48, 0.35, "航道条/编号牌/泊位标记,磨损遮罩边缘"),
                ("MAT-03-航道灯发光", "航道灯辉光", (255, 140, 40), 0.25, 0.0, "Emissive强度8,泊位导向灯/航道灯带"),
                ("MAT-04-指挥塔玻璃", "深色玻璃", (16, 34, 48), 0.08, 0.9, "不透明深色+高光,不做真实透射"),
                ("MAT-05-散热格栅", "格栅暗金属", (22, 25, 30), 0.78, 0.7, "格栅凹凸Normal,热区微橙"),
                ("MAT-06-警示涂装", "警示斜纹", (240, 170, 30), 0.55, 0.2, "机库门/泊位边警示带,45度斜纹")]
    return [("MAT-01-环体装甲", "深灰黑装甲", (52, 57, 64), 0.62, 0.85, "环段面板线/铆钉走Normal+AO,生活环略浅"),
            ("MAT-02-余烬橙涂装", "余烬橙条纹", (232, 106, 26), 0.48, 0.35, "环带条纹/编号牌/堆场边线"),
            ("MAT-03-窗带暖光", "窗带暖光", (255, 196, 105), 0.3, 0.0, "Emissive强度3,密集暖窗为民用港识别特征"),
            ("MAT-04-生活塔玻璃", "深色玻璃", (16, 34, 48), 0.08, 0.9, "不透明深色+高光,大厅幕墙同材质"),
            ("MAT-05-货运甲板防滑", "甲板暗金属", (38, 42, 48), 0.85, 0.55, "堆场甲板防滑纹Normal,标线走MAT-02"),
            ("MAT-06-警示涂装", "警示斜纹", (240, 170, 30), 0.55, 0.2, "堆场/泊位警示带,45度斜纹")]
def mats_vehicle(code):
    track = ("MAT-05-履带橡胶", "履带暗橡胶", (34, 33, 32), 0.92, 0.25, "履带板金属光泽低,尘土遮罩下缘") if code == "V-01" else \
            ("MAT-05-轮胎橡胶", "轮胎橡胶", (20, 20, 23), 0.95, 0.0, "胎面花纹走Normal,胎侧尘土遮罩")
    return [("MAT-01-车体装甲", "深灰黑装甲", (52, 57, 64), 0.62, 0.85, "面板线/铆钉/划痕/尘土走Normal+AO,边缘掉漆"),
            ("MAT-02-余烬橙涂装", "余烬橙条纹", (232, 106, 26), 0.48, 0.35, "识别条/编号牌,队色仅替换此条(攻橙守冰蓝)"),
            ("MAT-03-灯光发光", "灯光辉光", (255, 210, 130), 0.25, 0.0, "Emissive强度3,大灯暖白/尾灯红分开实例"),
            ("MAT-04-观瞄玻璃", "深色玻璃", (16, 34, 48), 0.08, 0.9, "不透明深色+高光,潜望镜/瞄具/风挡"),
            track,
            ("MAT-06-警示涂装", "警示斜纹", (240, 170, 30), 0.55, 0.2, "车尾/裙板警示块,45度斜纹")]

ITEMS = [
 dict(code="ST-01", name="军用轨道港「铁锚港」", folder="ST-01-军用轨道港", build=build_st01, mods=ST01_MODS,
      design="ST-01-军用轨道港", stars=True, tex=4096, texel="64px/m",
      size="环外径1200m x 高420m(含重型泊位臂总跨1684m,臂外伸至R842m)",
      crew="港务指挥1 泊位调度2 防御炮手4 工程2 雷达/通信2 =满编11人;NPC地勤仅氛围不代打",
      weapons="轨道防御炮x8(双联,环布) 近防阵列x24 导弹井x32,分区需真人炮手",
      armor="环形装甲带+装甲覆板,大型分区护盾(工程调配),泊位隔离门",
      power="轨道保持推进器+姿态控制环(环下推进舱x8/塔底喷口x8),不可移动",
      cargo="重型泊位4 标准泊位12 机库战机48架 货舱200货箱 驻员舱500人(重生/集结)",
      coord="原点环心,x东+ y北+ z上+,单位m;UE5导入缩放100",
      cap45="ST-01 军用轨道港 · 效果45°定版(AI原图) · 环Ø1200x高420m",
      cap03="ST-01 军用轨道港 · 效果侧视(AI;塔尖偏哥特,工程改军事实用塔型)",
      diff="AI图塔尖偏哥特式尖顶,工程版改多层军事实用塔+桅杆;AI泊位臂为单臂特写,工程版按4臂均布冻结。",
      lod=("900k", "360k", "120k", "0~4000", "4000~10000", ">10000"),
      pivot="炮塔回转轴z向/炮管俯仰轴径向切向;泊位抱夹滑移轴径向;机库门滑移轴切向",
      nanite="开(环体/塔体静态),炮塔/抱夹/吊机关",
      assembly=["环形主港(M02)置于原点,环心(0,0,-10),锁定。",
                "中央指挥塔(M01)穿环心装配,塔轴与环轴重合(z轴)。",
                "辐射连接桥(M09)x6连接塔-环,角度0/60/.../300度。",
                "重型泊位臂(M03)x4(0/90/180/270度)→标准泊位(M04)x12→机库舱段(M05)x6。",
                "防御炮塔(M06)→近防(M07)→导弹井(M08)→装甲护盾推进(M10)。",
                "A类贴图组最后绑定(M11/M12),检查条纹/窗带跨段连续。"],
      accept=["环外径1200m/内径700m/高420m,偏差≤0.5%;含臂总跨1684m",
              "重型泊位臂4/标准泊位12/机库6段/防御炮8/近防24/导弹井32,数量与环布角度正确",
              "指挥塔为军事实用多层塔,无哥特尖顶;玻璃环带位置正确",
              "橙航道条连续,编号牌8面,窗带暖光不刺眼(Emissive3)"],
      explode={"M01": (1, 1, 90, 0, 0), "M02": (1, 1, 0, 0, 0), "M03": (1.14, 1.14, 0, 0, 0),
               "M04": (1.1, 1.1, -55, 0, 0), "M05": (1.06, 1.06, 60, 0, 0), "M06": (1, 1, 115, 0, 0),
               "M07": (1.12, 1.12, -95, 0, 0), "M08": (1, 1, 155, 0, 0), "M09": (1, 1, -135, 0, 0),
               "M10": (0.92, 0.92, -175, 0, 0), "M11": (1.2, 1.2, 35, 0, 0), "M12": (1.26, 1.26, -35, 0, 0)}),
 dict(code="ST-02", name="民用轨道港「驿站港」", folder="ST-02-民用轨道港", build=build_st02, mods=ST02_MODS,
      design="ST-02-民用轨道港", stars=True, tex=4096, texel="64px/m",
      size="下环外径900m x 高300m(上环外径680m;含货运堆场平台总跨约1620m)",
      crew="港务指挥1 泊位调度2 货运管理员2 工程1 安保炮手2 =满编8人",
      weapons="近防炮x8+干扰/拦截系统;无轨道主炮(与军用港区分)",
      armor="基础护盾,生活环强化隔离(破损先疏散再维修)",
      power="轨道保持推进器(塔底喷口x6),不可移动",
      cargo="货运泊位16 客运泊位8 货舱400货箱 生活环驻员1000人 市场/任务大厅",
      coord="原点双环轴心,x东+ y北+ z上+,单位m;UE5导入缩放100",
      cap45="ST-02 民用轨道港 · 效果45°定版(AI原图) · 下环Ø900x高300m",
      cap03="ST-02 民用轨道港 · 效果侧视(AI;双环竖置不一致,以45°横置双环为准)",
      diff="AI侧面图双环竖置与45°图横置不一致,工程版以45°横置双环为准,侧面图仅作货运段参考。",
      lod=("700k", "280k", "95k", "0~3500", "3500~9000", ">9000"),
      pivot="近防炮回转轴z向;旋臂吊回转轴z向/吊臂俯仰;廊桥伸缩轴径向",
      nanite="开(双环/塔体静态),吊机/近防炮关",
      assembly=["下层生活环(M03)置于原点,环心(0,0,-55),锁定。",
                "中央生活塔(M01)穿轴装配→上层生活环(M02)z=68。",
                "辐射连接桥(M08)上下各6连接塔-环。",
                "货运臂堆场平台(M04)方向-35度→货箱堆场(M10)上平台。",
                "货运泊位(M05)x16→客运泊位(M06)x8→市场大厅(M07)→近防(M09)。",
                "A类贴图组最后绑定(M11/M12),暖窗带密度按冻结值。"],
      accept=["下环外径900m/上环680m/高300m,偏差≤0.5%;双环横置",
              "货运泊位16/客运泊位8/近防8,无轨道主炮塔",
              "窗带暖光密集(下环3排上环2排),与军用港一眼可分",
              "货运平台/货箱/旋臂吊齐全,市场大厅玻璃幕墙位置正确"],
      explode={"M01": (1, 1, 70, 0, 0), "M02": (1, 1, 55, 0, 0), "M03": (1, 1, 0, 0, 0),
               "M04": (1.12, 1.12, -45, 0, 0), "M05": (1.1, 1.1, -70, 0, 0), "M06": (1.14, 1.14, 85, 0, 0),
               "M07": (1.08, 1.08, 40, 0, 0), "M08": (1, 1, -110, 0, 0), "M09": (1, 1, 125, 0, 0),
               "M10": (1, 1, 65, 0, 0), "M11": (1.2, 1.2, 30, 0, 0), "M12": (1.26, 1.26, -30, 0, 0)}),
 dict(code="V-01", name="主战坦克「熔核」", folder="V-01-主战坦克", build=build_v01, mods=V01_MODS,
      design="V-01-主战坦克", stars=False, tex=2048, texel="512px/m",
      size="含炮全长10.8m(车体8.2m) x 宽4.2m x 高3.1m(尾挂货箱时总长11.27m,天线可折叠不计高)",
      crew="车长1 驾驶员1 炮手1 =满编3人;单人驾驶炮塔锁定朝前",
      weapons="电磁加速主炮1(散热套+线圈环,穿甲/高爆双弹种) 同轴机枪 车长遥控机枪 烟雾弹x8",
      armor="正面复合装甲最厚,楔形炮塔,侧裙板,顶部防攻顶格栅,主动防护(次数有限)",
      power="电驱履带双侧独立电机;越野强,深水熄火需工程救援",
      cargo="乘员3人;尾挂补给货箱2个(物理搬运装卸)",
      coord="原点车体中心地面投影,x车头+ y右+ z上+,单位m;UE5导入缩放100",
      cap45="V-01 主战坦克 · 效果45°定版(AI原图) · 含炮10.8x4.2x3.1m",
      cap03="V-01 主战坦克 · 效果侧视(AI;工程强化电磁炮散热套与炮塔楔形)",
      diff="AI图接近现代主战坦克轮廓,工程版强化电磁炮散热套/线圈环与炮塔楔形颊甲以拉开科幻度,非现代套壳。",
      lod=("220k", "90k", "32k", "0~120", "120~400", ">400"),
      pivot="炮塔回转轴z向(座圈中心-0.55,0);炮管俯仰轴y向;负重轮转动轴y向;遥控站回转轴z向",
      nanite="关(可动件多,履带/炮塔动画)",
      assembly=["车体底盘(M01)置于原点,锁定;履带负重轮组(M04)双侧装配。",
                "侧裙板(M05)→装甲板组(M07)→动力散热(M09)。",
                "楔形炮塔(M02)座圈对准(-0.55,0,1.55)→电磁主炮(M03)炮盾对准。",
                "遥控武器站(M06)→传感器观瞄(M08)→尾舱货箱(M10)。",
                "A类贴图组最后绑定(M11/M12),识别条跨炮塔/裙板连续。"],
      accept=["含炮全长10.8m/车体8.2m/宽4.2m/高3.1m,偏差≤0.5%",
              "负重轮7对,履带板/裙板6块/侧齐全,炮塔楔形偏后",
              "散热套四段+线圈环x8清晰,非现代坦克套壳",
              "橙识别条在炮塔侧面,队色仅换此条"],
      explode={"M01": (1, 1, 0, 0, 0), "M02": (1, 1, 1.15, 0, 0), "M03": (1, 1, 1.15, 1.1, 0),
               "M04": (1, 1.32, 0, 0, 0), "M05": (1, 1.55, 0.25, 0, 0), "M06": (1, 1, 2.2, 0, 0),
               "M07": (1, 1, 0.65, 0, 0), "M08": (1, 1, 1.75, 0, 0), "M09": (1, 1, 0.85, -0.85, 0),
               "M10": (1, 1, 0.3, -1.25, 0), "M11": (1, 1.8, 0.5, 0, 0), "M12": (1, 1.95, 0.4, 0, 0)}),
 dict(code="V-02", name="步战车「驮兵」", folder="V-02-步战车", build=build_v02, mods=V02_MODS,
      design="V-02-步战车", stars=False, tex=2048, texel="512px/m",
      size="长8.6m x 宽3.6m x 高2.9m(炮塔顶计;舱盖/天线附加件,天线可折叠)",
      crew="车长1 驾驶员1 炮手1 +载员步兵8人;单人驾驶炮塔锁定",
      weapons="双联速射炮 反坦克导弹x4(导弹箱) 烟雾弹x8",
      armor="中型装甲(抗机炮/破片),主动防护弱于坦克,车顶附加装甲",
      power="电驱8x8轮式;公路快越野中,可短时浮渡浅水",
      cargo="步兵8人+乘员3人;尾坡道快速下车;可载货箱4个(减载员)",
      coord="原点车体中心地面投影,x车头+ y右+ z上+,单位m;UE5导入缩放100",
      cap45="V-02 步战车 · 效果45°定版(AI原图) · 8.6x3.6x2.9m四轴8轮",
      cap03="V-02 步战车 · 效果侧视(AI;背景城市偏现代,车体本身为准)",
      diff="AI图背景城市偏现代,工程版只取车体;四轴8轮已冻结(初版6轮作废),导弹箱/小炮塔按45°图。",
      lod=("200k", "82k", "30k", "0~120", "120~400", ">400"),
      pivot="炮塔回转轴z向(1.55,0);双炮俯仰轴y向;导弹箱回转/俯仰;车轮转动+前两轴转向轴z向;尾坡道铰链轴y向",
      nanite="关(可动件多,车轮/炮塔/坡道动画)",
      assembly=["方盒车体(M01)置于原点,锁定;八轮轮组(M02)四轴装配。",
                "装甲板组(M07)→动力散热(M09)→载员舱侧门射击口(M05)。",
                "小炮塔(M03)座圈对准(1.55,0,2.38)→导弹箱(M04)。",
                "尾坡道门(M06)→传感器天线(M08)→车顶行李架(M10)。",
                "A类贴图组最后绑定(M11/M12),侧面双橙条连续。"],
      accept=["长8.6m/宽3.6m/高2.9m,偏差≤0.5%;四轴8轮(非6轮)",
              "小炮塔偏前双联炮,导弹箱4管,尾坡道净宽2.15m",
              "侧门+射击口窗带双侧齐全,载员8席",
              "侧面双橙条位置正确,队色仅换此条"],
      explode={"M01": (1, 1, 0, 0, 0), "M02": (1, 1.35, 0, 0, 0), "M03": (1, 1, 1.05, 0, 0),
               "M04": (1, 1, 1.7, 0, 0), "M05": (1, 1.5, 0.3, 0, 0), "M06": (1, 1, 0.25, -1.15, 0),
               "M07": (1, 1, 0.6, 0, 0), "M08": (1, 1, 1.6, 0, 0), "M09": (1, 1, 0.35, 0.9, 0),
               "M10": (1, 1, 1.25, -0.5, 0), "M11": (1, 1.75, 0.5, 0, 0), "M12": (1, 1.9, 0.35, 0, 0)}),
]

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

for item in ITEMS:
    code, base = item["code"], os.path.join(OUT, item["folder"])
    if os.path.isdir(base): shutil.rmtree(base)
    os.makedirs(base)
    mods = item["build"]()
    all_faces = []
    for mid, *_ in item["mods"]: all_faces += mods[mid]
    # 00 设计原图8张
    d0 = os.path.join(base, "00-设计原图"); os.makedirs(d0)
    src45 = os.path.join(DESIGN, item["design"], f"{item['design']}-效果45.webp")
    srcside = os.path.join(DESIGN, item["design"], f"{item['design']}-侧面.webp")
    bs.caption_ai(src45, os.path.join(d0, "01-效果45度-定版.jpg"), item["cap45"])
    bs.caption_ai(srcside, os.path.join(d0, "03-效果侧视.jpg"), item["cap03"])
    nm = f"{code} {item['name']}"
    queue_render(all_faces, "front", "effect", f"{nm} · 效果正视(同模工程渲染)", os.path.join(d0, "02-效果正视.jpg"), stars=item["stars"])
    queue_render(all_faces, "back", "effect", f"{nm} · 效果背视(同模工程渲染)", os.path.join(d0, "04-效果背视.jpg"), stars=item["stars"])
    queue_render(all_faces, "top", "effect", f"{nm} · 效果顶视(同模工程渲染)", os.path.join(d0, "05-效果顶视.jpg"), stars=item["stars"])
    queue_render(all_faces, "front", "white", f"{nm} · 白膜正视", os.path.join(d0, "06-白膜正视.jpg"))
    queue_render(all_faces, "side", "white", f"{nm} · 白膜侧视", os.path.join(d0, "07-白膜侧视.jpg"))
    exploded = []
    for mid, *_ in item["mods"]:
        sx, sy, dz, dx, dy = item["explode"][mid]
        for verts, color, em, glow in mods[mid]:
            exploded.append(([(p[0]*sx+dx, p[1]*sy+dy, p[2]+dz) for p in verts], color, em, glow))
    queue_render(exploded, "iso", "effect", f"{nm} · 爆炸拆解(12模块)", os.path.join(d0, "08-爆炸拆解.jpg"), stars=item["stars"])
    os.makedirs(os.path.join(base, "_源文件"))
    shutil.copy2(src45, os.path.join(base, "_源文件", os.path.basename(src45)))
    shutil.copy2(srcside, os.path.join(base, "_源文件", os.path.basename(srcside)))
    # 01 模块12x(效果/白膜/拓扑+模块卡)
    for mid, name, cls, dims, center, off, desc, extra in item["mods"]:
        mf = os.path.join(base, "01-模块", f"{mid}-{name}")
        cap = f"{code} {mid} {name} · {cls} · {dims}"
        queue_render(mods[mid], "iso", "effect", cap+" · 效果图", os.path.join(mf, f"{mid}-{name}-效果图.jpg"), stars=item["stars"])
        queue_render(mods[mid], "iso", "white", cap+" · 白膜图", os.path.join(mf, f"{mid}-{name}-白膜图.jpg"))
        queue_render(mods[mid], "iso", "topo", cap+" · 拓扑示意图(禁止照描)", os.path.join(mf, f"{mid}-{name}-拓扑示意图.jpg"))
        write(os.path.join(mf, "模块卡.md"),
f"""# {code} {mid} {name}

- 分类:{cls}({'表面细节:展开UV+贴图通道+绑定参数,不单独建实体' if cls.startswith('A') else '轮廓细节:逐件单独建模'})
- 外形尺寸:{dims}
- 装配中心坐标(m,{item['coord'].split(';')[0]}):{center}
- 爆炸偏移:{off}
- 说明:{desc}
- 冻结参数:{extra}
- 材质:{'MAT-02/MAT-03/MAT-04/MAT-06(见03-材质包)' if cls.startswith('A') else 'MAT-01为主,橙件MAT-02,发光件MAT-03,玻璃MAT-04,暗件MAT-05'}
- 图:效果图/白膜图/拓扑示意图各1张,单物件单图。
- 标注:拓扑图为代码低模示意,非真实网格导出,禁止照描;正式建模按施工步骤数值重拓扑,四边面为主,硬边倒角0.03~0.08倍板厚。代码渲染细节密度低于AI定版图,建模以定版图补细节、以本卡数值定尺寸。
""")
    run_jobs()
    # 02 内部布局
    LAYOUTS[code](os.path.join(base, "02-内部布局", f"{code}-内部布局图.jpg"))
    # 03 材质包
    material_pack(base, code, mats_station(code) if code.startswith("ST") else mats_vehicle(code))
    # 04 文档5份
    doc = os.path.join(base, "04-文档")
    write(os.path.join(doc, "01-参数卡.md"),
f"""# {code} {item['name']} 参数卡(冻结值)

| 项 | 数值 |
|---|---|
| 尺寸 | {item['size']} |
| 乘员岗位 | {item['crew']} |
| 武器 | {item['weapons']} |
| 装甲/护盾 | {item['armor']} |
| 动力 | {item['power']} |
| 货舱/载员 | {item['cargo']} |
| 配色 | 主装甲深灰#2B2F33 结构黑#17191C 次级灰#4A5058 余烬橙#FF6A1A 发光橙#FFB347 玻璃#0E2A33 |
| 队色 | 攻#FF5A1F/守#2EA8FF,仅识别条/灯光/编号底色/尖端色块,不整舰整车换色 |
| 坐标系 | {item['coord']} |

造型基准:00-设计原图/01-效果45度-定版.jpg(AI原图,2048x1152);03侧视同为AI图并已加注差异。{item['diff']}
其余视角/模块/布局图为同模代码工程渲染,轮廓与尺寸按本卡冻结,细节密度低于AI定版图;建模时以定版图补细节、以本卡数值定尺寸。拓扑/UV为示意禁止照描,材质为程序化通道非烘焙PBR。
""")
    rows = "\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[6]} |" for m in item["mods"])
    write(os.path.join(doc, "02-模块清单.md"),
f"""# {code} {item['name']} 模块清单(12模块,A2+B10)

顺序:模块→其拓扑→其材质包紧随;每模块单独文件夹,效果/白膜/拓扑各1张单图。

| 编号 | 模块 | A/B分类 | 尺寸 | 装配中心 | 说明 |
|---|---|---|---|---|---|
{rows}

A类=贴图绑定件(细节在表面:展开图+贴图通道+绑定参数);B类=实体建模型(细节在轮廓:逐件单独建模)。
""")
    steps = [f"# {code} {item['name']} 照书施工步骤(Blender 4.x,单位m)\n",
             f"通用冻结规则:场景单位Metric,Unit Scale=1;{item['coord']}。每步做完对照对应模块效果图;禁止改数值,禁止二选一。最后仅光影/材质粗糙度±0.05/棱角手感可微调。\n"]
    n = 1
    for mid, name, cls, dims, center, off, desc, extra in item["mods"]:
        steps.append(f"\n## {mid} {name}({cls})\n")
        if cls.startswith("B"):
            seq = [f"新建集合 {code}_{mid};主体按尺寸{dims}建模,位置填装配中心{center}。环形件用48/40段阵列(Array+Empty旋转)拼环,段数照模块卡;圆柱件Shift+A→Mesh→Cylinder,Vertices=24(大环/塔28,小件14)。",
                   f"冻结参数照填:{extra}。",
                   "硬边:全选边Ctrl+B倒角,Width=板厚0.05倍,Segments=2;曲面件Shade Smooth+Auto Smooth 35度。",
                   f"面板线:Knife(K)切线或薄盒凹槽,槽宽按比例(轨道港0.6m/载具0.03m),间距按效果图均布;细节密度对照01定版图补齐,不低于模块效果图。",
                   f"UV:U→Smart UV Project,Island Margin=0.003;Texel Density统一{item['texel']},贴图{item['tex']}x{item['tex']}。",
                   f"材质槽按模块卡分配MAT编号;命名 {code}_{mid}_LOD0;原点设到装配中心{center}。",
                   f"验收:与01-模块/{mid}-{name}效果图同角度截图比对,轮廓偏差≤2%,尺寸偏差≤0.5%。"]
        else:
            seq = [f"本件不建实体:在对应B类模块UV展开图上绘制,贴图尺寸{item['tex']}x{item['tex']}。",
                   f"冻结参数照填:{extra}。条纹色#FF6A1A,警示斜纹45度。",
                   "通道:BaseColor画条纹/编号/窗格,Roughness=0.48,Metallic=0.35,发光件Emissive强度3(航道灯8)。",
                   "绑定:贴图与宿主模块同UV集,命名后缀_Decal;队色做材质实例参数开关(攻橙/守冰蓝)。",
                   f"验收:与01-模块/{mid}-{name}效果图比对,条纹/窗带位置偏差≤1%。"]
        for s in seq:
            steps.append(f"{n}. {s}"); n += 1
    write(os.path.join(doc, "03-照书施工步骤.md"), "\n".join(steps)+"\n")
    asm = "\n".join(f"{i+1}. {s}" for i, s in enumerate(item["assembly"]))
    acc = "\n".join(f"- [ ] {s}" for s in item["accept"])
    write(os.path.join(doc, "04-组装顺序与验收清单.md"),
f"""# {code} {item['name']} 组装顺序与验收

## 组装顺序(照此序,每步锁定上一模块)
{asm}
{len(item['assembly'])+1}. 全体对照01-效果45度-定版与08-爆炸拆解,爆炸偏移按模块卡验证可拆。

## 验收清单(逐项打勾,任一不合格返工)
{acc}
- [ ] 12模块齐全(A2+B10),命名{code}_M01~M12,无融合单体、无拼图裁切件
- [ ] 45°/正/侧/背/顶五视角轮廓与设计原图一致,偏差≤2%
- [ ] 白膜无破面/法线翻转,拓扑四边面≥95%,无n-gon残留
- [ ] LOD0/1/2面数达标(见05),碰撞体为凸包组合
- [ ] UE5导入缩放100,材质实例参数齐全,队色仅识别条
""")
    lod0, lod1, lod2, d0d, d1d, d2d = item["lod"]
    write(os.path.join(doc, "05-LOD碰撞与UE5导入.md"),
f"""# {code} {item['name']} LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤{lod0} | ≤{lod1} | ≤{lod2} |
| 切换距离(m) | {d0d} | {d1d} | {d2d} |
| 贴图 | {item['tex']} | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_{code}_Mxx),整体另加1个包围体;活动件碰撞随骨骼/Actor独立。
- 活动件枢轴:{item['pivot']}。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换为材质实例;Nanite={item['nanite']}。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity灯光3/航道灯8。
- 标注:本包拓扑/UV图为代码示意,非真实网格导出,禁止照描;LOD面数为预算规格,须建模后实测回填。材质为程序化通道,非烘焙PBR。
""")
    write(os.path.join(base, "README.md"),
f"""# {code} {item['name']} 工程包(量产批次C)

- 00-设计原图:8张(效果45°定版AI加注/正/侧AI加注/背/顶、白膜正/侧、爆炸拆解)
- 01-模块:12模块(A2+B10)x3图(效果/白膜/拓扑)+模块卡
- 02-内部布局:布局图1张(岗位站位)
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/模块清单/照书施工步骤/组装验收/LOD碰撞UE5
- 查看版.html:一页总览;_源文件:AI原图webp x2

尺寸:{item['size']}
标准:对齐样板S-01/S-05(97文件),单物件单图,模块→拓扑→材质包紧随,A贴图绑定/B实体建模,数值写死。AI与代码渲染差、拓扑UV示意、材质程序化均如实标注。
""")
    def imgs(rel):
        return "\n".join(f'<figure><img src="{html.escape(p)}" loading="lazy"><figcaption>{html.escape(os.path.basename(p))}</figcaption></figure>' for p in rel)
    design_imgs = [f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    mod_imgs = [f"01-模块/{m[0]}-{m[1]}/{m[0]}-{m[1]}-效果图.jpg" for m in item["mods"]]
    page = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{code} {item['name']} 查看版</title>
<style>body{{background:#0d1117;color:#e6edf3;font-family:sans-serif;margin:24px}}
h1{{color:#ff8c3a}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px}}
figure{{margin:0}} img{{width:100%;border:1px solid #30363d;border-radius:8px}} figcaption{{color:#9aa7b4;font-size:13px;margin-top:4px}}
table{{border-collapse:collapse}} td,th{{border:1px solid #30363d;padding:6px 12px}}</style></head><body>
<h1>{code} {item['name']} 工程包(批次C)</h1>
<table><tr><th>尺寸</th><td>{item['size']}</td><th>岗位</th><td>{item['crew']}</td></tr>
<tr><th>武器</th><td>{item['weapons']}</td><th>动力</th><td>{item['power']}</td></tr>
<tr><th>装甲</th><td>{item['armor']}</td><th>货舱/载员</th><td>{item['cargo']}</td></tr></table>
<p>{item['diff']} 代码渲染细节密度低于AI定版图;拓扑/UV示意禁止照描,材质程序化非烘焙。</p>
<h2>设计原图(8张)</h2><div class="grid">{imgs(design_imgs)}</div>
<h2>内部布局(岗位站位)</h2><div class="grid">{imgs([f"02-内部布局/{code}-内部布局图.jpg"])}</div>
<h2>模块效果图(12模块,每模块另有白膜+拓扑)</h2><div class="grid">{imgs(mod_imgs)}</div>
<p>文档:04-文档/01-参数卡.md 起五份;材质:03-材质包。</p>
</body></html>"""
    write(os.path.join(base, "查看版.html"), page)
    cnt = sum(len(fs) for _, _, fs in os.walk(base))
    print(code, item["folder"], "files=", cnt, flush=True)
print("ALL DONE batchC")
