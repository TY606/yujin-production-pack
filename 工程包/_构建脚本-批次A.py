#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""余烬太空线量产批次A:S-02巡洋舰/S-03驱逐舰/S-04护卫舰。
复用样板工程包/build_ships.py渲染引擎,每舰专属模块几何。
AI定版图为造型基准;代码渲染为工程示意,细节密度低于AI定版,如实标注。"""
import os, sys, math, html, shutil
sys.path.insert(0, os.path.expanduser("~/workspace/proactivity/yujin-space/样板工程包"))
import build_ships as B
from build_ships import (box, frustum_x, cyl, disc_x, stripe_x, panels_top, panels_side,
                         vents, render, caption_ai, layout, material_pack,
                         HULL, HULL2, HULL3, DARK, ORANGE, ORANGE2, GLASS, STEEL, GLOW, GLOW2, RED, add, quad)

BASE = os.environ.get("BATCHA_OUT", os.path.expanduser("~/workspace/proactivity/yujin-space/工程包"))

# ---- 快速渲染:与build_ships.render同算法同画质,仅优化渐变/辉光模糊/冗余缩放 ----
import random as _random
from PIL import Image, ImageDraw, ImageFilter
def render(flist, view, mode, caption, path, W=2048, H=1152, stars=False, offset=None):
    u = B.norm(B.VIEWS[view]["u"]); v = B.norm(B.VIEWS[view]["v"])
    to_cam = B.norm(tuple(-c for c in B.cross(u, v)))
    if view == "iso": to_cam = B.norm((0.42, 0.78, 0.46))
    items = []
    for verts, color, em, glow in flist:
        if offset: verts = [tuple(p[k] + offset[k] for k in range(3)) for p in verts]
        n = B.norm(B.cross(tuple(verts[1][k] - verts[0][k] for k in range(3)),
                           tuple(verts[2][k] - verts[0][k] for k in range(3))))
        if B.dot(n, to_cam) <= 0.005 and not em: continue
        if em and B.dot(n, to_cam) <= -0.2: continue
        proj = [(B.dot(p, u), B.dot(p, v)) for p in verts]
        depth = B.dot(tuple(sum(p[k] for p in verts) / len(verts) for k in range(3)), to_cam)
        items.append((depth, proj, color, em, glow, n))
    if not items: raise ValueError("empty render " + path)
    xs = [p[0] for _, pr, _, _, _, _ in items for p in pr]; ys = [p[1] for _, pr, _, _, _, _ in items for p in pr]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    pad = 0.07
    scale = min(W * (1 - 2 * pad) / (maxx - minx or 1), H * (1 - 2 * pad - 0.06) / (maxy - miny or 1))
    cx = (minx + maxx) / 2; cy = (miny + maxy) / 2
    def S(p): return (p[0] - cx) * scale + W / 2, (p[1] - cy) * scale + H * 0.47
    strip = Image.new("RGB", (1, H))
    sp = strip.load()
    for y in range(H):
        t = y / H
        sp[0, y] = (int(6 + 14 * t), int(9 + 16 * t), int(16 + 20 * t)) if stars else (int(14 + 10 * t), int(17 + 11 * t), int(22 + 13 * t))
    img = strip.resize((W, H))
    d = ImageDraw.Draw(img)
    if stars:
        rnd = _random.Random(7)
        for i in range(450):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.choice([1, 1, 1, 2, 2, 3])
            a = rnd.randint(60, 220); d.ellipse([x - r, y - r, x + r, y + r], fill=(a, a, 255))
    light = B.norm((0.45, 0.75, 0.85))
    items.sort(key=lambda t: t[0])
    glow_pts = []
    for depth, proj, color, em, glow, n in items:
        pts = [S(p) for p in proj]
        if mode == "white":
            inten = 0.55 + 0.45 * max(0, B.dot(n, light)); g = int(225 * inten)
            d.polygon(pts, fill=(g, g, g + 4), outline=(90, 95, 102), width=1)
        elif mode == "topo":
            d.polygon(pts, fill=(34, 40, 48), outline=(70, 200, 220), width=1)
            if len(pts) == 4:
                d.line([(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2,
                        (pts[3][0] + pts[2][0]) / 2, (pts[3][1] + pts[2][1]) / 2], fill=(160, 95, 45), width=1)
                d.line([(pts[0][0] + pts[3][0]) / 2, (pts[0][1] + pts[3][1]) / 2,
                        (pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2], fill=(160, 95, 45), width=1)
        else:
            if em: c = color
            else:
                inten = 0.38 + 0.72 * max(0, B.dot(n, light)) + 0.12 * max(0, n[2])
                c = tuple(min(255, int(ch * inten)) for ch in color)
            d.polygon(pts, fill=c, outline=(5, 6, 8), width=1)
            if glow > 0:
                glow_pts.append((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), glow * scale))
    if glow_pts and mode == "effect":
        gl = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        for gx, gy, gr in glow_pts:
            for k in range(5, 0, -1):
                r = gr * (0.7 + 0.55 * k) / 2
                gd.ellipse([gx / 2 - r, gy / 2 - r, gx / 2 + r, gy / 2 + r], fill=(255, 120, 30, 11))
        gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        img = Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB")
        d = ImageDraw.Draw(img)
    d.rectangle([0, H - 52, W, H], fill=(5, 5, 8))
    d.rectangle([0, H - 52, 6, H], fill=ORANGE)
    d.text((22, H - 40), caption, font=B.F(25, True), fill=(240, 240, 240))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    B.save_retry(img, path, quality=92)
    return path
DESIGN = os.path.expanduser("~/workspace/proactivity/yujin-space/设计原图")
LIT = (58, 44, 30)      # 机库内舱暖光
BALL = (150, 155, 162)  # 近防球塔浅灰(定版图特征)

def sphere(cx, cy, cz, r, color=BALL, n=16, m=10):
    rings = []
    for i in range(m + 1):
        phi = -math.pi / 2 + math.pi * i / m
        rr = max(r * math.cos(phi), 0.001); zz = cz + r * math.sin(phi)
        rings.append([(cx + rr * math.cos(2 * math.pi * j / n),
                       cy + rr * math.sin(2 * math.pi * j / n), zz) for j in range(n)])
    for i in range(m):
        for j in range(n):
            k = (j + 1) % n
            quad(rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j], color)

def windows(x0, x1, y, z, n, w=1.4, h=0.8):
    if n < 2: return
    for i in range(n):
        box(x0 + (x1 - x0) * i / (n - 1), y, z, w, 0.22, h, GLOW)

def antennas(pts):
    for (x, y, z, h) in pts:
        cyl((x, y, z), (x, y, z + h), 0.09, STEEL, 6)
        box(x, y, z + h + 0.25, 0.5, 0.5, 0.5, RED)

def ciws(cx, cy, cz, s=1.0, direction=1):
    cyl((cx, cy, cz), (cx, cy, cz + 1.1 * s), 2.2 * s, HULL2, 16)
    box(cx + 0.4 * s * direction, cy, cz + 2.0 * s, 4.6 * s, 3.4 * s, 1.9 * s, HULL3)
    box(cx - 1.6 * s * direction, cy, cz + 2.6 * s, 1.8 * s, 2.4 * s, 1.2 * s, HULL2)
    for sd in (1, -1):
        cyl((cx + 2.4 * s * direction, cy + sd * 0.8 * s, cz + 2.2 * s),
            (cx + 8.2 * s * direction, cy + sd * 0.8 * s, cz + 2.9 * s), 0.3 * s, DARK, 8)
        cyl((cx + 7.0 * s * direction, cy + sd * 0.8 * s, cz + 2.75 * s),
            (cx + 8.2 * s * direction, cy + sd * 0.8 * s, cz + 2.9 * s), 0.44 * s, STEEL, 8)
    sphere(cx - 0.6 * s * direction, cy + 1.5 * s, cz + 3.3 * s, 0.75 * s, GLASS, 12, 8)
    stripe_x(cx + 0.4 * s * direction, cy + 1.75 * s, cz + 1.5 * s, 3.6 * s, 0.4 * s)

def rcs(positions, s=1.0):
    for (cx, cy, cz) in positions:
        box(cx, cy, cz, 5 * s, 2.6 * s, 3.6 * s, HULL2)
        sd = 1 if cy > 0 else -1
        cyl((cx, cy + sd * 1.3 * s, cz), (cx, cy + sd * 2.8 * s, cz), 1.15 * s, DARK, 12)
        box(cx, cy + sd * 2.85 * s, cz, 1.6 * s, 0.22, 1.6 * s, GLOW)
        stripe_x(cx, cy + sd * 1.35 * s, cz + 1.5 * s, 4.2 * s, 0.45 * s)

# ================= S-02 巡洋舰 286x64x52 =================
def build_s02():
    M = {}
    def mod(name, fn):
        B.faces = []; fn(); M[name] = list(B.faces)
    def m02():
        frustum_x(96, 56, -1, 30, 138, 20, -3, 15, HULL)
        frustum_x(138, 20, -3, 15, 143, 6, -4, 7, HULL2)
        box(66, 0, -1, 62, 56, 30, HULL)
        frustum_x(35, 56, -1, 30, 8, 44, -1, 27, HULL)
        box(-14, 0, -1, 44, 44, 27, HULL)
        frustum_x(-36, 44, -1, 27, -58, 60, -1, 31, HULL)
        box(-92, 0, -1, 68, 60, 31, HULL)
        frustum_x(-126, 60, -1, 31, -140, 50, -1, 27, HULL2)
        box(40, 0, 14.8, 150, 40, 2.2, HULL3)
        box(-88, 0, 15.2, 72, 48, 2.4, HULL3)
        box(-10, 0, -15.8, 190, 34, 3.4, HULL2)
        frustum_x(85, 34, -15.8, 3.4, 122, 14, -13, 3, HULL2)
        for sd in (1, -1):
            box(66, sd * 28.6, -8, 58, 1.6, 9, HULL2)
            box(-92, sd * 30.6, -8, 64, 1.6, 9, HULL2)
            box(-14, sd * 22.6, -7, 40, 1.4, 8, HULL2)
            stripe_x(66, sd * 28.25, 8.5, 56, 0.9); stripe_x(-92, sd * 30.25, 8.5, 62, 0.9)
            stripe_x(-14, sd * 22.25, 7.5, 40, 0.9)
            vents(-70, sd * 30.25, -2, 20, 9); vents(50, sd * 28.25, -4, 16, 8)
            windows(-118, -64, sd * 30.25, -11.5, 8); windows(42, 90, sd * 28.25, -11.5, 7)
        panels_top(-120, 120, -16, 16, 16.1, 70, 201, sz=0.5)
        panels_side(-120, 90, -12, 10, 30.15, 40, 202); panels_side(-120, 90, -12, 10, -30.15, 40, 203)
        panels_side(-34, 6, -11, 9, 22.15, 18, 204); panels_side(-34, 6, -11, 9, -22.15, 18, 205)
        antennas([(128, 0, 3, 5), (118, 8, 6, 4), (118, -8, 6, 4)])
    mod("M02", m02)
    def m01():
        box(-72, 0, 17.5, 46, 40, 5, HULL2)
        frustum_x(-52, 36, 22.5, 6, -88, 26, 22.5, 6, HULL)
        box(-72, 0, 25.2, 30, 22, 1.6, HULL3)
        box(-50.5, 0, 22.8, 1.6, 30, 3.6, GLASS)
        for sd in (1, -1):
            box(-70, sd * 16.8, 22.8, 34, 1.0, 3.6, GLASS)
            stripe_x(-72, sd * 20.25, 16.2, 42, 0.8)
            windows(-88, -56, sd * 20.25, 18.6, 6, 1.6, 0.9)
            box(-58, sd * 14, 20.2, 10, 5, 2.2, HULL3)
            vents(-84, sd * 15.5, 21, 8, 3.4)
        box(-89.5, 0, 22.8, 1.4, 24, 3.6, GLASS)
        panels_top(-84, -60, -8, 8, 26.15, 14, 211, sz=0.35)
        cyl((-78, 0, 26.0), (-78, 0, 30.6), 0.55, STEEL, 10)
        box(-78, 0, 29.8, 9, 0.55, 0.55, STEEL); box(-78, 0, 28.2, 0.55, 7, 0.55, STEEL)
        box(-78, 0, 27.2, 4.2, 4.2, 2.2, HULL3)
        box(-75.8, 0, 27.2, 0.5, 3.2, 1.5, GLASS)
        antennas([(-64, 8, 26.0, 4.5), (-64, -8, 26.0, 4.5), (-86, 6, 26.0, 3.6), (-86, -6, 26.0, 3.6)])
    mod("M01", m01)
    def m03():
        box(-136, 0, -1, 12, 52, 27, HULL2)
        for sd in (1, -1):
            box(-128, sd * 24, -3, 26, 15, 19, HULL3)
            cyl((-146, sd * 24, -3), (-139, sd * 24, -3), 7.6, DARK, 22)
            cyl((-147, sd * 24, -3), (-145.4, sd * 24, -3), 8.4, STEEL, 22)
            disc_x(-147.2, sd * 24, -3, 6.4)
            cyl((-144, sd * 8.5, 5), (-138, sd * 8.5, 5), 4.6, DARK, 18)
            cyl((-144.8, sd * 8.5, 5), (-143.6, sd * 8.5, 5), 5.2, STEEL, 18)
            disc_x(-145, sd * 8.5, 5, 3.8)
            stripe_x(-128, sd * 31.75, 4.5, 22, 0.8)
            vents(-122, sd * 31.75, -6, 12, 7)
            panels_side(-138, -118, -10, 4, sd * 31.65, 10, 221 if sd > 0 else 222)
        panels_top(-140, -116, -18, 18, 12.7, 18, 223, sz=0.5)
    mod("M03", m03)
    def triple(cx, cz, direction):
        cyl((cx, 0, cz), (cx, 0, cz + 2.6), 9.5, HULL2, 22)
        box(cx - 1 * direction, 0, cz + 5.4, 24, 16.5, 5.6, HULL3)
        if direction > 0:
            frustum_x(cx + 11, 16.5, cz + 5.4, 5.6, cx + 17, 12, cz + 4.9, 4.2, HULL2)
        else:
            frustum_x(cx - 17, 12, cz + 4.9, 4.2, cx - 11, 16.5, cz + 5.4, 5.6, HULL2)
        box(cx - 11 * direction, 0, cz + 5.8, 5, 13, 4.4, HULL2)
        for dy in (-4.6, 0, 4.6):
            cyl((cx + 14 * direction, dy, cz + 5.6), (cx + 42 * direction, dy, cz + 7.4), 1.05, DARK, 12)
            cyl((cx + 14 * direction, dy, cz + 5.6), (cx + 21 * direction, dy, cz + 6.05), 1.55, STEEL, 12)
            cyl((cx + 36 * direction, dy, cz + 7.0), (cx + 42 * direction, dy, cz + 7.4), 1.35, STEEL, 12)
        for sd in (1, -1):
            stripe_x(cx, sd * 8.4, cz + 3.8, 20, 0.7)
            box(cx + 4 * direction, sd * 6.5, cz + 8.6, 6, 3.4, 1.2, HULL2)
            vents(cx - 6 * direction, sd * 8.4, cz + 6.4, 7, 2.6, n=4)
        sphere(cx - 8 * direction, 5.5, cz + 8.8, 1.5, GLASS, 12, 8)
        antennas([(cx - 12 * direction, -6, cz + 8, 4)])
    def m04():
        triple(88, 15.9, 1); triple(44, 15.9, 1); triple(-112, 16.4, -1)
    mod("M04", m04)
    def m05():
        for (cx, cy, cz, d) in [(70, 24, 13, 1), (70, -24, 13, 1), (18, 19, 11.5, 1),
                                (18, -19, 11.5, 1), (-52, 26, 13.5, -1), (-52, -26, 13.5, -1)]:
            ciws(cx, cy, cz, 1.25, d)
        for (cx, cy, cz, d) in [(104, 18, 11, 1), (104, -18, 11, 1), (58, 0, 15.9, 1),
                                (2, 17, 11.5, 1), (2, -17, 11.5, 1), (-38, 23, 12.5, -1),
                                (-38, -23, 12.5, -1), (-96, 25, 14.5, -1), (-96, -25, 14.5, -1),
                                (-128, 0, 14.5, -1)]:
            ciws(cx, cy, cz, 0.85, d)
    mod("M05", m05)
    def m06():
        box(-14, 0, 13.2, 34, 30, 2.4, HULL2)
        for i in range(4):
            for j in range(4):
                cx = -26.5 + i * 8.4; cy = -11.4 + j * 7.6
                box(cx, cy, 14.7, 7.2, 6.4, 0.7, DARK)
                box(cx, cy, 15.15, 5.6, 4.8, 0.35, HULL3)
                box(cx + 2.2, cy, 15.4, 1.2, 4.8, 0.3, ORANGE)
        for sd in (1, -1): stripe_x(-14, sd * 15.25, 13.6, 32, 0.6)
    mod("M06", m06)
    def m07():
        for sd in (1, -1):
            box(-78, sd * 31.2, -2, 52, 2.6, 17, HULL2)
            box(-78, sd * 32.6, -2, 44, 0.7, 12.5, DARK)
            box(-78, sd * 33.05, -2, 40, 0.45, 10, LIT)
            for i in range(5):
                box(-94 + i * 8.5, sd * 33.35, -5.8, 5.5, 0.4, 2.2, STEEL)
                box(-94 + i * 8.5, sd * 33.35, 2.6, 3.2, 0.4, 0.7, GLOW2)
            stripe_x(-78, sd * 32.75, 7.6, 48, 0.8)
            windows(-98, -58, sd * 32.75, -9.8, 6)
    mod("M07", m07)
    def m08():
        for sd in (1, -1):
            for i in range(4):
                box(48 + i * 15, sd * 28.9, 3.5, 13.6, 1.5, 8.5, HULL3 if i % 2 else HULL2)
                box(-116 + i * 16, sd * 30.9, 3.5, 14.6, 1.5, 8.5, HULL2 if i % 2 else HULL3)
            for i in range(3):
                box(-28 + i * 15, sd * 22.9, 2.5, 13.6, 1.4, 8, HULL3 if i % 2 else HULL2)
        for i in range(5): box(-110 + i * 42, 0, 16.35, 38, 34, 0.9, HULL2 if i % 2 else HULL3)
    mod("M08", m08)
    def m09():
        for sd in (1, -1):
            box(-56, sd * 13, 18.5, 9, 5.5, 5, HULL3)
            sphere(-56, sd * 13, 22.2, 2.6, GLASS, 14, 10)
            box(122, sd * 9, 5, 12, 1.0, 4.5, DARK)
            box(-30, sd * 20.5, 10, 14, 1.0, 5, DARK)
        antennas([(96, 20, 14, 6), (96, -20, 14, 6), (-44, 24, 14.5, 6), (-44, -24, 14.5, 6),
                  (-124, 18, 15.5, 5), (-124, -18, 15.5, 5), (30, 0, 16, 5)])
        box(136, 0, 2.5, 8, 7, 3, HULL3); box(140.2, 0, 2.5, 0.6, 5, 1.8, GLASS)
    mod("M09", m09)
    def m10():
        rcs([(124, 13, 2), (124, -13, 2), (124, 13, -9), (124, -13, -9),
             (-120, 31, 8), (-120, -31, 8), (-120, 31, -12), (-120, -31, -12),
             (10, 23, 6), (10, -23, 6)], 1.15)
    mod("M10", m10)
    def m11():
        for sd in (1, -1):
            stripe_x(20, sd * 28.6, -1.5, 150, 1.5)
            stripe_x(-92, sd * 31.7, -1.5, 60, 1.5)
            for i in range(9): box(96 + i * 4.6, sd * (26 - i * 1.7), -10, 2.6, 0.35, 4.2, ORANGE)
            box(112, sd * 17.5, 3, 11, 0.4, 7, ORANGE); box(112, sd * 17.85, 3, 7.5, 0.3, 4.6, DARK)
        for i in range(8): box(-142.6, -24.5 + i * 7, -13, 0.5, 4, 2.2, ORANGE)
    mod("M11", m11)
    def m12():
        box(-50.2, 0, 22.8, 1.2, 30.5, 3.8, GLASS)
        for sd in (1, -1):
            box(-70, sd * 17.35, 22.8, 34.5, 0.7, 3.8, GLASS)
            windows(-120, 100, sd * 31.0, -14.2, 18, 1.8, 0.9)
            box(-142.7, sd * 20, 9, 0.5, 4.5, 2.2, RED)
            box(141, sd * 5, -1, 1.2, 2.6, 1.2, GLOW)
    mod("M12", m12)
    return M

# ================= S-03 驱逐舰 178x42x34 =================
def build_s03():
    M = {}
    def mod(name, fn):
        B.faces = []; fn(); M[name] = list(B.faces)
    def m02():
        frustum_x(52, 36, -2, 19, 80, 17, -3.5, 11, HULL)
        frustum_x(80, 17, -3.5, 11, 89, 5, -4.5, 6, HULL2)
        box(8, 0, -2, 90, 36, 19, HULL)
        frustum_x(-37, 36, -2, 19, -58, 40, -1.5, 20, HULL)
        box(-72, 0, -1.5, 30, 40, 20, HULL)
        box(6, 0, 8.2, 118, 27, 2.0, HULL3)
        box(-70, 0, 9.2, 32, 33, 2.0, HULL3)
        box(-4, 0, -12.6, 120, 22, 3.2, HULL2)
        frustum_x(56, 22, -12.6, 3.2, 82, 9, -10.5, 2.6, HULL2)
        for sd in (1, -1):
            box(8, sd * 18.5, -6.5, 84, 1.4, 6.5, HULL2)
            box(-70, sd * 20.5, -6, 28, 1.4, 7, HULL2)
            stripe_x(10, sd * 18.25, 4.2, 86, 0.75)
            stripe_x(-70, sd * 20.25, 4.8, 28, 0.75)
            vents(-18, sd * 18.25, -2, 15, 7); vents(-66, sd * 20.25, -1, 11, 6.5)
            windows(-30, 40, sd * 18.25, -9.2, 9, 1.2, 0.7)
        panels_top(-80, 70, -11, 11, 9.45, 55, 301, sz=0.45)
        panels_side(-82, 48, -9, 6, 18.15, 34, 302); panels_side(-82, 48, -9, 6, -18.15, 34, 303)
        antennas([(84, 0, 0, 4), (76, 6, 2, 3.4), (76, -6, 2, 3.4)])
    mod("M02", m02)
    def m01():
        box(-16, 0, 10.4, 34, 27, 3.2, HULL2)
        frustum_x(-2, 24, 14.2, 4.6, -30, 18, 14.2, 4.6, HULL)
        box(-17, 0, 16.9, 22, 16, 1.2, HULL3)
        box(-0.8, 0, 14.5, 1.4, 20, 2.8, GLASS)
        for sd in (1, -1):
            box(-16, sd * 11.6, 14.5, 26, 0.9, 2.8, GLASS)
            stripe_x(-16, sd * 13.75, 9.6, 30, 0.65)
            windows(-28, -6, sd * 13.75, 11.6, 5, 1.3, 0.75)
            box(-6, sd * 10, 12.4, 8, 4, 1.8, HULL3)
        box(-30.8, 0, 14.5, 1.2, 16, 2.8, GLASS)
        panels_top(-26, -8, -6, 6, 17.65, 10, 311, sz=0.3)
        antennas([(-8, 6, 17.5, 3.6), (-8, -6, 17.5, 3.6), (-26, 0, 17.5, 3)])
    mod("M01", m01)
    def m03():
        box(-85, 0, -1.5, 7, 38, 19, HULL2)
        for cy in (-12.5, 0, 12.5):
            cyl((-90, cy, -1.5), (-86, cy, -1.5), 6.3, HULL3, 20)
            cyl((-93, cy, -1.5), (-87, cy, -1.5), 5.4, DARK, 20)
            cyl((-93.9, cy, -1.5), (-92.6, cy, -1.5), 6.0, STEEL, 20)
            disc_x(-94.1, cy, -1.5, 4.5)
        for sd in (1, -1):
            stripe_x(-84, sd * 19.25, 6.5, 7, 0.7)
            vents(-84, sd * 19.25, -6, 6, 5, n=4)
            panels_side(-88, -81, -8, 7, sd * 19.15, 14, 331 if sd > 0 else 332)
            windows(-87, -82, sd * 19.25, 3.2, 3, 1.1, 0.65)
            box(-85, sd * 19.3, -1.5, 5.5, 0.35, 12, HULL3)
        panels_top(-88, -80, -14, 14, 8.3, 10, 321, sz=0.45)
    mod("M03", m03)
    def m04():
        frustum_x(38, 26, 9.6, 3.4, 72, 19, 8.2, 3.0, HULL2)
        box(55, 0, 11.5, 32, 21, 1.1, HULL3)
        for i in range(6):
            for j in range(4):
                cx = 42.5 + i * 5.1; cy = -7.6 + j * 5.05
                box(cx, cy, 12.25, 4.3, 4.3, 0.55, DARK)
                box(cx, cy, 12.6, 3.3, 3.3, 0.3, HULL2)
                box(cx + 1.4, cy, 12.82, 0.8, 3.3, 0.22, ORANGE)
        for sd in (1, -1): stripe_x(55, sd * 10.75, 10.8, 30, 0.55)
    mod("M04", m04)
    def m05():
        for sd in (1, -1):
            box(24, sd * 19.6, -4, 30, 3.2, 7.5, HULL2)
            for i in range(3):
                cz = -6.2 + i * 2.6
                cyl((34, sd * 19.6, cz), (42, sd * 19.6, cz), 1.05, DARK, 14)
                cyl((40.8, sd * 19.6, cz), (42, sd * 19.6, cz), 1.25, STEEL, 14)
                box(42.15, sd * 19.6, cz, 0.35, 1.5, 1.5, ORANGE)
            stripe_x(24, sd * 21.35, -0.9, 27, 0.6)
            vents(14, sd * 21.35, -5, 9, 4.6, n=4)
    mod("M05", m05)
    def m06():
        for (cx, cy, cz, d) in [(30, 0, 9.2, 1), (-44, 13, 9.2, -1), (-44, -13, 9.2, -1), (-76, 0, 10.2, -1)]:
            ciws(cx, cy, cz, 1.05, d)
        for (cx, cy, cz, d) in [(66, 12, 6.5, 1), (66, -12, 6.5, 1), (12, 14.5, 9.2, 1),
                                (12, -14.5, 9.2, 1), (-34, 14.5, 9.2, -1), (-34, -14.5, 9.2, -1),
                                (-62, 15, 10.2, -1), (-62, -15, 10.2, -1)]:
            ciws(cx, cy, cz, 0.72, d)
    mod("M06", m06)
    def m07():
        frustum_x(-28, 13, 12.5, 7, -40, 9, 12.5, 7, HULL2)
        box(-34, 0, 16.2, 7, 6, 1.6, HULL3)
        box(-34, 0, 17.0, 5.5, 8.5, 0.5, DARK)
        for i in range(4): box(-34, -3.2 + i * 2.15, 17.32, 4.6, 1.5, 0.22, STEEL)
        box(-34, 0, 14.8, 13, 0.5, 0.5, STEEL); box(-34, 0, 13.4, 0.5, 11, 0.5, STEEL)
        for sd in (1, -1):
            stripe_x(-34, sd * 5.6, 11.2, 9, 0.55)
            box(-31, sd * 4.6, 14.2, 3.4, 1.6, 2.2, HULL3)
            cyl((-34, sd * 6.4, 13.2), (-34, sd * 6.4, 16.4), 0.09, STEEL, 6)
            box(-34, sd * 6.4, 16.65, 0.45, 0.45, 0.45, RED)
        antennas([(-38, 3, 16.8, 2.6), (-30, -3, 16.8, 2.6)])
    mod("M07", m07)
    def m08():
        for sd in (1, -1):
            for i in range(5):
                box(-28 + i * 17, sd * 18.8, 1.2, 15.4, 1.3, 6.4, HULL3 if i % 2 else HULL2)
            for i in range(2):
                box(-78 + i * 15, sd * 20.8, 1.5, 13.6, 1.3, 6.6, HULL2 if i % 2 else HULL3)
        for i in range(4): box(-66 + i * 34, 0, 9.55, 31, 24, 0.75, HULL2 if i % 2 else HULL3)
    mod("M08", m08)
    def m09():
        for sd in (1, -1):
            box(2, sd * 9, 10.6, 7, 4.2, 3.6, HULL3)
            sphere(2, sd * 9, 13.2, 2.0, GLASS, 14, 10)
            box(78, sd * 6, 2, 9, 0.9, 3.6, DARK)
            box(-52, sd * 17.5, 6, 11, 0.9, 4, DARK)
        antennas([(44, 13, 9.2, 5), (44, -13, 9.2, 5), (-54, 15, 10.2, 4.6),
                  (-54, -15, 10.2, 4.6), (-84, 10, 10.2, 4), (-84, -10, 10.2, 4)])
        box(86, 0, -1, 5, 5.5, 2.6, HULL3); box(88.7, 0, -1, 0.5, 4, 1.5, GLASS)
    mod("M09", m09)
    def m10():
        rcs([(78, 8.5, 0), (78, -8.5, 0), (78, 8.5, -7.5), (78, -8.5, -7.5),
             (-80, 20.5, 5), (-80, -20.5, 5), (-80, 20.5, -8), (-80, -20.5, -8)], 0.9)
    mod("M10", m10)
    def m11():
        for sd in (1, -1):
            stripe_x(4, sd * 19.0, -3.2, 96, 1.2)
            stripe_x(-70, sd * 21.0, -3.2, 28, 1.2)
            for i in range(7): box(58 + i * 4.2, sd * (15.5 - i * 1.25), -7.5, 2.3, 0.32, 3.4, ORANGE)
            box(70, sd * 10.8, 0.5, 9, 0.38, 5.6, ORANGE); box(70, sd * 11.1, 0.5, 6, 0.28, 3.6, DARK)
        for i in range(6): box(-88.8, -15 + i * 6, -9.6, 0.45, 3.4, 1.9, ORANGE)
    mod("M11", m11)
    def m12():
        box(0.2, 0, 14.5, 1.0, 20.5, 3.0, GLASS)
        for sd in (1, -1):
            box(-16, sd * 12.2, 14.5, 26.5, 0.65, 3.0, GLASS)
            windows(-80, 44, sd * 19.6, -10.8, 15, 1.4, 0.75)
            box(-88.9, sd * 15, 6.8, 0.45, 3.8, 1.9, RED)
            box(88.2, sd * 3.6, -3.4, 1.0, 2.0, 1.0, GLOW)
    mod("M12", m12)
    return M

# ================= S-04 护卫舰 112x30x24 =================
def build_s04():
    M = {}
    def mod(name, fn):
        B.faces = []; fn(); M[name] = list(B.faces)
    def m02():
        box(-8, 0, -1, 72, 28, 17, HULL)
        frustum_x(28, 28, -1, 17, 42, 23, -1.2, 14.5, HULL)
        frustum_x(42, 23, -1.2, 14.5, 51, 16, -1.4, 11, HULL)
        frustum_x(51, 16, -1.4, 11, 56, 8, -1.6, 7, HULL2)
        frustum_x(-44, 28, -1, 17, -52, 25, -0.8, 15.5, HULL2)
        box(-2, 0, 8.1, 76, 21, 2.0, HULL3)
        box(-6, 0, -10.6, 66, 19, 2.8, HULL2)
        frustum_x(27, 19, -10.6, 2.8, 46, 10, -8.6, 2.4, HULL2)
        for sd in (1, -1):
            box(-8, sd * 14.4, -5.5, 66, 1.3, 6, HULL2)
            stripe_x(-6, sd * 14.25, 3.6, 68, 0.7)
            stripe_x(36, sd * 12.2, 2.8, 16, 0.65)
            vents(-30, sd * 14.25, -1.5, 12, 6); vents(14, sd * 14.25, -2.5, 10, 5.4)
            windows(-38, 20, sd * 14.25, -8.4, 8, 1.1, 0.65)
        panels_top(-42, 44, -8, 8, 9.35, 44, 401, sz=0.42)
        panels_side(-42, 26, -8, 5, 14.15, 28, 402); panels_side(-42, 26, -8, 5, -14.15, 28, 403)
        antennas([(50, 0, 2.5, 3.2), (44, 5, 4.5, 2.8), (44, -5, 4.5, 2.8)])
    mod("M02", m02)
    def m01():
        box(-14, 0, 9.6, 28, 20, 2.6, HULL2)
        frustum_x(-3, 18, 11.4, 2.4, -25, 14, 11.4, 2.4, HULL)
        box(-14, 0, 12.0, 17, 12.5, 0.9, HULL3)
        box(-2.2, 0, 11.2, 1.2, 15, 2.0, GLASS)
        for sd in (1, -1):
            box(-14, sd * 8.8, 11.2, 20, 0.8, 2.0, GLASS)
            stripe_x(-14, sd * 10.25, 8.9, 24, 0.55)
            windows(-24, -6, sd * 10.25, 10.4, 4, 1.15, 0.65)
            box(-6, sd * 7.5, 10.2, 6.5, 3.4, 1.5, HULL3)
        panels_top(-21, -8, -4.5, 4.5, 12.6, 8, 411, sz=0.28)
        antennas([(-8, 4.5, 12.4, 3.2), (-8, -4.5, 12.4, 3.2), (-21, 0, 12.4, 2.8)])
    mod("M01", m01)
    def m03():
        for sd in (1, -1):
            box(-50, sd * 10.5, -0.8, 11, 9.5, 15, HULL2)
            cyl((-58.5, sd * 10.5, 1.8), (-54, sd * 10.5, 1.8), 3.9, DARK, 20)
            cyl((-59.3, sd * 10.5, 1.8), (-58.2, sd * 10.5, 1.8), 4.4, STEEL, 20)
            disc_x(-59.5, sd * 10.5, 1.8, 3.2)
            cyl((-57.5, sd * 10.5, -5.6), (-54, sd * 10.5, -5.6), 2.4, DARK, 16)
            cyl((-58.1, sd * 10.5, -5.6), (-57.2, sd * 10.5, -5.6), 2.8, STEEL, 16)
            disc_x(-58.3, sd * 10.5, -5.6, 1.9)
            stripe_x(-50, sd * 15.5, 4.8, 10, 0.65)
            vents(-50, sd * 15.5, -2, 8, 6, n=4)
            panels_side(-54, -46, -7, 5, sd * 15.4, 7, 421 if sd > 0 else 422)
    mod("M03", m03)
    def ball_turret(cx, cy, cz, direction=1, s=1.0):
        cyl((cx, cy, cz - 1.6 * s), (cx, cy, cz - 0.4 * s), 2.5 * s, HULL2, 16)
        sphere(cx, cy, cz + 0.9 * s, 2.45 * s, BALL, 14, 10)
        cyl((cx, cy, cz + 0.55 * s), (cx, cy, cz + 0.85 * s), 2.52 * s, HULL2, 18)
        cyl((cx, cy, cz + 1.95 * s), (cx, cy, cz + 2.2 * s), 2.1 * s, HULL2, 18)
        cyl((cx + 1.8 * s * direction, cy, cz + 1.1 * s),
            (cx + 8.6 * s * direction, cy, cz + 1.7 * s), 0.42 * s, DARK, 10)
        cyl((cx + 7.2 * s * direction, cy, cz + 1.58 * s),
            (cx + 8.6 * s * direction, cy, cz + 1.7 * s), 0.62 * s, STEEL, 10)
        sphere(cx + 1.2 * s * direction, cy + 1.7 * s, cz + 2.4 * s, 0.62 * s, GLASS, 12, 8)
        box(cx - 1.9 * s * direction, cy, cz + 1.0 * s, 1.1 * s, 2.6 * s, 1.7 * s, HULL3)
    def m04():
        ball_turret(34, 8.5, 7.6, 1); ball_turret(34, -8.5, 7.6, 1)
        ball_turret(6, 10, 8.2, 1); ball_turret(6, -10, 8.2, 1)
        ball_turret(-34, 9.5, 8.2, -1); ball_turret(-34, -9.5, 8.2, -1)
        for sd in (1, -1):
            cyl((18, sd * 13.2, -1), (18, sd * 14.6, -1), 2.5, HULL2, 16)
            sphere(18, sd * 15.6, -1, 2.45, BALL, 14, 10)
            cyl((18, sd * 17.2, -1), (18, sd * 22.5, -0.4), 0.42, DARK, 10)
            sphere(19.8, sd * 16.4, 0.9, 0.62, GLASS, 12, 8)
    mod("M04", m04)
    def m05():
        for (cx, cy, cz, d) in [(46, 6, 5.2, 1), (46, -6, 5.2, 1), (-42, 10, 7.4, -1), (-42, -10, 7.4, -1)]:
            cyl((cx, cy, cz), (cx, cy, cz + 1.0), 1.7, HULL2, 14)
            sphere(cx, cy, cz + 1.9, 1.55, HULL3, 14, 10)
            cyl((cx + 1.2 * d, cy, cz + 2.1), (cx + 5.2 * d, cy, cz + 2.5), 0.5, DARK, 10)
            box(cx + 5.5 * d, cy, cz + 2.55, 0.9, 0.9, 0.9, GLOW)
        for sd in (1, -1):
            cx, cy, cz = 20, sd * 6.5, 8.6
            cyl((cx, cy, cz), (cx, cy, cz + 1.2), 2.4, HULL2, 16)
            box(cx + 0.5, cy, cz + 2.2, 5.2, 3.6, 2.0, HULL3)
            cyl((cx + 2.8, cy, cz + 2.5), (cx + 11.5, cy, cz + 3.3), 0.48, DARK, 10)
            cyl((cx + 9.8, cy, cz + 3.14), (cx + 11.5, cy, cz + 3.3), 0.66, STEEL, 10)
            stripe_x(cx + 0.5, cy + sd * 1.85, cz + 1.6, 4.2, 0.42)
    mod("M05", m05)
    def m06():
        for sd in (1, -1):
            cx, cy, cz = -26, sd * 7.5, 8.6
            cyl((cx, cy, cz), (cx, cy, cz + 1.1), 2.6, HULL2, 16)
            box(cx, cy, cz + 2.6, 9.5, 5.4, 3.2, HULL3, ry=math.radians(10))
            for i in range(2):
                for j in range(2):
                    box(cx + 4.4, cy - 1.8 + j * 3.6, cz + 1.8 + i * 1.7, 0.7, 2.7, 1.35, DARK)
            stripe_x(cx, cy + sd * 2.8, cz + 1.5, 8.4, 0.45)
            vents(cx - 2, cy + sd * 2.8, cz + 3.2, 5, 2.2, n=3)
    mod("M06", m06)
    def m07():
        box(-52.5, 0, -0.8, 3.5, 13.5, 14.5, HULL3)
        box(-54.6, 0, -0.8, 1.0, 11, 12, DARK)
        box(-55.2, 0, -0.8, 0.5, 9.6, 10.4, LIT)
        for i in range(4):
            box(-55.55, -3.6 + i * 2.4, -4.6, 0.3, 1.7, 1.1, STEEL)
            box(-55.55, -3.6 + i * 2.4, 3.4, 0.3, 1.5, 0.55, GLOW2)
        for sd in (1, -1):
            box(-54.8, sd * 6.1, -0.8, 1.4, 1.2, 12.6, HULL2)
            stripe_x(-52.5, sd * 6.95, 5.6, 3.2, 0.6)
        box(-54.8, 0, 5.9, 1.4, 13.4, 1.2, HULL2)
        box(-54.8, 0, -7.5, 1.4, 13.4, 1.2, HULL2)
        for i in range(5): box(-55.6, -4.4 + i * 2.2, -7.5, 0.35, 1.3, 0.9, ORANGE)
        # 内舱纵深(向艏延伸16m):地板/天花/侧墙/肋框/顶灯带
        box(-44, 0, -6.9, 18, 11, 0.8, HULL2)
        box(-44, 0, 5.3, 18, 11, 0.8, HULL2)
        for sd in (1, -1):
            box(-44, sd * 5.9, -0.8, 18, 0.8, 12.6, HULL3)
            stripe_x(-44, sd * 6.45, 3.8, 16, 0.55)
            vents(-48, sd * 6.45, -3.5, 8, 4.6, n=4)
            windows(-50, -38, sd * 6.45, 0.8, 4, 1.2, 0.65)
            for i in range(4): box(-50 + i * 4.6, sd * 5.35, -0.8, 0.7, 0.5, 11.4, STEEL)
        for i in range(4):
            box(-50 + i * 4.6, 0, 4.75, 2.6, 7.5, 0.35, GLOW2)
            box(-50 + i * 4.6, 0, -6.35, 3.4, 8.6, 0.3, ORANGE)
        panels_top(-52, -36, -4, 4, 5.95, 10, 431, sz=0.35)
    mod("M07", m07)
    def m08():
        for sd in (1, -1):
            for i in range(4):
                box(-36 + i * 17, sd * 14.7, 0.6, 15.4, 1.25, 6.2, HULL3 if i % 2 else HULL2)
            box(36, sd * 12.9, 0.2, 13, 1.2, 6.8, HULL2)
        for i in range(3): box(-34 + i * 30, 0, 9.35, 27, 19, 0.75, HULL2 if i % 2 else HULL3)
    mod("M08", m08)
    def m09():
        for sd in (1, -1):
            box(-2, sd * 7, 9.8, 6, 3.8, 3.2, HULL3)
            sphere(-2, sd * 7, 12.2, 1.8, GLASS, 14, 10)
            box(48, sd * 5, 1.5, 7.5, 0.85, 3.2, DARK)
            box(-40, sd * 13.2, 4.5, 9, 0.85, 3.6, DARK)
        antennas([(26, 10, 8.6, 4.4), (26, -10, 8.6, 4.4), (-46, 8, 8.2, 4),
                  (-46, -8, 8.2, 4), (12, 0, 9.2, 3.6)])
        box(54.5, 0, 0.8, 4.5, 4.8, 2.4, HULL3); box(56.9, 0, 0.8, 0.5, 3.6, 1.4, GLASS)
    mod("M09", m09)
    def m10():
        rcs([(48, 7.5, 0), (48, -7.5, 0), (48, 7.5, -6), (48, -7.5, -6),
             (-44, 14.8, 4.5), (-44, -14.8, 4.5), (-44, 14.8, -6.5), (-44, -14.8, -6.5)], 0.8)
    mod("M10", m10)
    def m11():
        for sd in (1, -1):
            stripe_x(-8, sd * 15.0, -2.6, 70, 1.05)
            for i in range(6): box(34 + i * 3.6, sd * (12.6 - i * 1.05), -6.2, 2.0, 0.3, 3.0, ORANGE)
            box(42, sd * 10.2, 1.2, 8, 0.36, 4.8, ORANGE); box(42, sd * 10.5, 1.2, 5.4, 0.26, 3.1, DARK)
        for i in range(5): box(-56.2, -4.4 + i * 2.2, -8.6, 0.4, 1.4, 1.0, ORANGE)
    mod("M11", m11)
    def m12():
        box(-1.3, 0, 11.2, 0.9, 15.5, 2.2, GLASS)
        for sd in (1, -1):
            box(-14, sd * 9.35, 11.2, 20.5, 0.6, 2.2, GLASS)
            windows(-42, 30, sd * 15.35, -9.4, 13, 1.25, 0.68)
            box(-56.3, sd * 11, 5.4, 0.42, 3.2, 1.6, RED)
            box(55.8, sd * 3.2, -2.2, 0.9, 1.8, 0.9, GLOW)
    mod("M12", m12)
    return M

# ================= 元数据与主流程(仿样板main_build) =================
S02_MODS=[
 ("M01","舰桥塔","B实体建模","46x40x11m(塔顶z=26)","(-72,0,21)","(-8,0,34)","单塔偏后,环形玻璃,主桅","环形玻璃高3.6m,塔基x=-95..-49,主桅顶z=30.6(天线不计舰高)"),
 ("M02","舰体龙骨","B实体建模","286x64x34m","(0,0,-1)","(0,0,0)","前宽-中段收腰-后宽,楔形艏","腰段宽44m(x=-36..8),前段宽56m,后段宽60m,艏尖x=143"),
 ("M03","主引擎组","B实体建模","侧舱26x15x19mx2","(-136,0,-1)","(-42,0,0)","2大侧引擎+2中喷口","大喷口直径15.2m中心y=±24,z=-3;中喷口直径9.2m中心y=±8.5,z=5"),
 ("M04","三联主炮塔组","B实体建模","3座三联","(30,0,20)","(0,0,38)","三联磁轨主炮前二后一,炮管长28m","炮塔x=88/44(向前)/-112(向后),座径19m,管距4.6m,俯仰-5~40度"),
 ("M05","副炮近防炮组","B实体建模","双联副炮6+近防10","(20,0,14)","(26,0,26)","双联副炮x6,近防炮x10","副炮管长10.3m,近防管长7m,回转座直径5.5/3.7m"),
 ("M06","垂发井组","B实体建模","34x30x2.4m","(-14,0,13.2)","(0,0,24)","腰段甲板垂发16井4x4","单井7.2x6.4m,井距8.4x7.6m,盖板橙标"),
 ("M07","机库舷舱","B实体建模","52x2.6x17mx2","(-78,±31.2,-2)","(0,0,-30)","后段双侧机库开口,战机6","开口44x12.5m,内舱暖光,停机位3x2"),
 ("M08","装甲板组","B实体建模","全舰覆板","(0,0,4)","(0,0,48)","侧/顶装甲覆板,板厚1.5m","单板约14x8.5m,缝宽0.4m"),
 ("M09","传感器阵列","B实体建模","传感器球x2+天线群","(-20,0,14)","(-20,0,44)","光电球/舷侧阵面/天线群","传感器球直径5.2m,艏传感器舱x=136"),
 ("M10","姿态推进器组","B实体建模","10组","(0,±24,0)","(40,0,-26)","10组姿态喷口,口径2.6m","艏艉腰三处对称,喷口朝舷外"),
 ("M11","警示涂装贴图组","A贴图绑定","展开4096","(0,±30,0)","(0,44,0)","橙条纹/警示斜纹/舷号286","UV展开后贴MAT-02/MAT-06,舷号位x=112"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开4096","(-40,0,10)","(0,-44,14)","环形玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红,艏灯橙"),
]
S03_MODS=[
 ("M01","舰桥指挥舱","B实体建模","34x27x8.7m","(-16,0,13)","(-6,0,22)","低矮指挥舱,环形玻璃","环形玻璃高2.8m,舱顶z=17.5(天线除外)"),
 ("M02","细长舰体","B实体建模","178x42x23m","(0,0,-2)","(0,0,0)","低矮细长,楔形艏,腹脊","主体宽36m,艉段宽40m,艏尖x=89,甲板z=9.2"),
 ("M03","三联主引擎组","B实体建模","横排三喷口","(-88,0,-1.5)","(-34,0,0)","三喷口横排,直径10.8m","喷口中心y=-12.5/0/12.5,z=-1.5,尾缘x=-94"),
 ("M04","垂发阵列","B实体建模","凸起基座34x26m","(55,0,10.5)","(10,0,20)","舰艏垂发凸起24井4x6","单井4.3x4.3m,井距5.1x5.05m,基座顶z=12"),
 ("M05","太空鱼雷管组","B实体建模","双侧各3管","(28,±19.6,-3.6)","(18,0,-18)","太空鱼雷x6,管口朝艏","管径2.1m,管心z=-6.2/-3.6/-1.0,管口x=42"),
 ("M06","副炮近防炮组","B实体建模","双联副炮4+近防8","(0,0,10)","(20,0,18)","双联副炮x4,近防炮x8","副炮管长8.6m,近防管长5.9m"),
 ("M07","单桅杆雷达","B实体建模","桅顶z=17.3","(-34,0,13.5)","(-8,0,26)","单桅杆+雷达阵面,全舰最高点","阵面8.5x5.5m,横杆13m/11m,桅座x=-40..-28"),
 ("M08","装甲板组","B实体建模","全舰覆板","(0,0,2)","(0,0,32)","侧/顶装甲覆板,板厚1.3m","单板约15x6.4m,缝宽0.35m"),
 ("M09","传感器阵列","B实体建模","传感器球x2+天线群","(0,0,10)","(-14,0,30)","光电球/舷侧阵面/天线群","传感器球直径4m,艏传感器舱x=86"),
 ("M10","姿态推进器组","B实体建模","8组","(0,±17,0)","(30,0,-20)","8组姿态喷口,口径2.1m","艏艉四象限对称"),
 ("M11","警示涂装贴图组","A贴图绑定","展开2048","(0,±19.5,0)","(0,32,0)","橙条纹/警示斜纹/舷号","UV展开后贴MAT-02/MAT-06,舷号位x=70"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(-10,0,8)","(0,-32,10)","环形玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红,艏灯橙"),
]
S04_MODS=[
 ("M01","舰桥舱","B实体建模","28x20x3.9m","(-14,0,10.5)","(-5,0,16)","低舰桥舱,环形玻璃","环形玻璃高2m,舱顶z=12.45"),
 ("M02","圆钝舰体","B实体建模","112x30x21m","(0,0,-1)","(0,0,0)","圆钝艏多段收分,腹脊","主体宽28m,艏尖x=56,艉x=-52,甲板z=9.1"),
 ("M03","双引擎组","B实体建模","引擎舱11x9.5x15mx2","(-52,±10.5,-0.8)","(-24,0,0)","双主引擎+双辅喷口,夹尾机库","主喷口直径7.8m中心y=±10.5,z=1.8;辅喷口直径4.8m,z=-5.6"),
 ("M04","球形近防塔组","B实体建模","球塔x8,球径4.9m","(6,0,6)","(14,0,18)","球形近防塔x8(甲板6+舷侧2)","球径4.9m浅灰分瓣,单管长6.8m,光电球直径1.24m"),
 ("M05","点防御与副炮组","B实体建模","激光4+单联副炮2","(16,0,8)","(20,0,14)","点防御激光x4,单联副炮x2","激光球径3.1m发射口橙光,副炮管长8.7m"),
 ("M06","轻型导弹发射组","B实体建模","双联发射箱x2组","(-26,±7.5,10.5)","(-6,0,22)","轻型导弹x8,倾斜发射箱","每箱4发2x2,箱体9.5x5.4x3.2m倾角10度"),
 ("M07","尾机库","B实体建模","开口11x12m","(-53,0,-0.8)","(-30,0,-12)","尾部机库开口,战机1/登陆艇2","开口净宽9.6m净高10.4m,内舱暖光,门框警示带"),
 ("M08","装甲板组","B实体建模","全舰覆板","(0,0,2)","(0,0,26)","侧/顶装甲覆板,板厚1.25m","单板约15x6.2m,缝宽0.3m"),
 ("M09","传感器阵列","B实体建模","传感器球x2+天线群","(0,0,8)","(-10,0,24)","光电球/舷侧阵面/天线群","传感器球直径3.6m,艏传感器舱x=54.5"),
 ("M10","姿态推进器组","B实体建模","8组","(0,±13,0)","(24,0,-16)","8组姿态喷口,口径1.8m","艏艉四象限对称"),
 ("M11","警示涂装贴图组","A贴图绑定","展开2048","(0,±14.5,0)","(0,26,0)","橙条纹/警示斜纹/舷号","UV展开后贴MAT-02/MAT-06,舷号位x=42"),
 ("M12","玻璃灯光贴图组","A贴图绑定","展开2048","(-8,0,6)","(0,-26,8)","环形玻璃/舷窗灯/尾灯","Emissive强度3,尾灯红,艏灯橙"),
]
SHIPS=[
 dict(code="S-02",name="巡洋舰「断岳级」",folder="S-02-巡洋舰",design="S-02-巡洋舰",L=286,W=64,H=52,mods=S02_MODS,build=build_s02,
      crew="舰长1 舵手1 主炮炮手2 近防炮手1 工程1 通信雷达1 =满编7人(最低4人);轮换编制21人",
      weapons="三联磁轨主炮塔x3(前二后一,炮管28m)+双联副炮x6+近防炮x10+垂发导弹x16",
      armor="装甲覆板厚1.5m+收腰舰体分层;舰桥塔加强环",
      power="2具大侧引擎(喷口直径15.2m)+2中喷口(9.2m)+10组姿态推进器",
      cargo="双侧机库开口44x12.5m,战机6;垂发弹药舱位于腰段甲板下",
      tex="4096",lod=("450k","180k","60k"),dist=("0~1200","1200~3200","3200"),nanite="开(静态舰体),炮塔关",
      moving="主炮塔回转轴z向/俯仰轴y向,机库门滑移轴x向,垂发盖铰链轴y向",
      note="侧面AI图引擎光偏蓝、后主炮塔被舰桥遮挡仅见2塔,以45°定版为准(前二后一);代码渲染引擎光统一余烬橙。",
      rooms=[("舰艏传感器舱",0.03,0.13,0.34,0.66,(60,80,95)),("主炮弹药舱",0.13,0.34,0.20,0.80,(110,70,45)),
             ("垂发弹药舱",0.40,0.56,0.22,0.78,(115,80,40)),("作战指挥舱",0.62,0.76,0.24,0.76,(70,90,110)),
             ("机库左(战机3)",0.56,0.80,0.04,0.24,(85,70,50)),("机库右(战机3)",0.56,0.80,0.76,0.96,(85,70,50)),
             ("工程/动力舱",0.80,0.95,0.16,0.84,(110,60,45)),("生活/医护舱",0.34,0.40,0.30,0.70,(55,85,70)),
             ("逃生舱x8",0.15,0.85,0.01,0.07,(150,60,50)),("逃生舱x8",0.15,0.85,0.93,0.99,(150,60,50))],
      stations=[("舰长",0.69,0.50),("舵手",0.65,0.40),("主炮炮手x2",0.24,0.50),("近防炮手",0.48,0.50),
                ("通信雷达",0.69,0.66),("工程",0.87,0.50)]),
 dict(code="S-03",name="驱逐舰「疾锋级」",folder="S-03-驱逐舰",design="S-03-驱逐舰",L=178,W=42,H=34,mods=S03_MODS,build=build_s03,
      crew="舰长1 舵手1 导弹鱼雷炮手1 近防炮手1 工程1 雷达通信1 =满编6人(最低3人);轮换编制18人",
      weapons="舰艏垂发x24+太空鱼雷x6+双联副炮x4+近防炮x8",
      armor="装甲覆板厚1.3m+细长分层舰体;垂发凸起加强框",
      power="三联高速引擎横排三喷口(直径10.8m)+8组姿态推进器",
      cargo="垂发弹药舱位于艏段甲板下;鱼雷舱双侧各3枚",
      tex="2048",lod=("260k","105k","38k"),dist=("0~900","900~2600","2600"),nanite="开(静态舰体),炮塔关",
      moving="副炮/近防回转轴z向/俯仰轴y向,垂发盖铰链轴y向,鱼雷管盖滑移轴x向",
      note="侧面AI图垂发盖呈开启状(可作发射状态),本包按闭合态建模;AI图引擎光偏蓝,代码渲染统一余烬橙。",
      rooms=[("垂发弹药舱24",0.04,0.24,0.20,0.80,(115,80,40)),("鱼雷舱左x3",0.24,0.42,0.06,0.30,(110,70,45)),
             ("鱼雷舱右x3",0.24,0.42,0.70,0.94,(110,70,45)),("作战指挥舱",0.52,0.68,0.24,0.76,(70,90,110)),
             ("雷达/通信舱",0.68,0.78,0.28,0.72,(60,80,95)),("工程/动力舱",0.80,0.95,0.16,0.84,(110,60,45)),
             ("生活舱",0.42,0.52,0.30,0.70,(55,85,70)),
             ("逃生舱x6",0.15,0.85,0.01,0.07,(150,60,50)),("逃生舱x6",0.15,0.85,0.93,0.99,(150,60,50))],
      stations=[("舰长",0.60,0.50),("舵手",0.56,0.40),("导弹鱼雷炮手",0.34,0.50),("近防炮手",0.46,0.62),
                ("雷达通信",0.73,0.50),("工程",0.87,0.50)]),
 dict(code="S-04",name="护卫舰「守烬级」",folder="S-04-护卫舰",design="S-04-护卫舰",L=112,W=30,H=24,mods=S04_MODS,build=build_s04,
      crew="舰长1 舵手1 近防炮手2 工程雷达1 =满编5人(最低3人);轮换编制15人",
      weapons="球形近防塔x8+点防御激光x4+轻型导弹x8+单联副炮x2",
      armor="装甲覆板厚1.25m+圆钝艏分层;球塔浅灰分瓣壳",
      power="双主引擎(喷口直径7.8m)+双辅喷口(4.8m)+8组姿态推进器",
      cargo="尾机库开口净宽9.6m净高10.4m,战机1或登陆艇2;医疗舱中段",
      tex="2048",lod=("170k","68k","24k"),dist=("0~700","700~2000","2000"),nanite="关(可动件占比高)",
      moving="球塔回转轴z向/俯仰轴y向(舷侧球塔轴y向),导弹箱俯仰轴y向,机库门滑移轴y向",
      note="AI图机库为后段侧开口,工程统一为尾部开口(参数卡冻结);代码渲染按尾开口。",
      rooms=[("舰艏传感器舱",0.03,0.15,0.32,0.68,(60,80,95)),("近防弹药舱",0.15,0.34,0.18,0.82,(110,70,45)),
             ("作战指挥舱",0.46,0.64,0.24,0.76,(70,90,110)),("医疗舱",0.34,0.46,0.28,0.72,(55,95,80)),
             ("导弹舱",0.64,0.76,0.20,0.80,(115,80,40)),("尾机库",0.80,0.96,0.22,0.78,(85,70,50)),
             ("工程舱",0.76,0.96,0.04,0.20,(110,60,45)),("动力舱",0.76,0.96,0.80,0.96,(110,60,45)),
             ("逃生舱x4",0.18,0.74,0.01,0.08,(150,60,50)),("逃生舱x4",0.18,0.74,0.92,0.99,(150,60,50))],
      stations=[("舰长",0.55,0.50),("舵手",0.50,0.40),("近防炮手x2",0.26,0.50),("工程雷达",0.70,0.50)]),
]

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

def fresh(path):
    if os.path.exists(path): os.remove(path)
    return path

for ship in SHIPS:
    base = os.path.join(BASE, ship["folder"]); code = ship["code"]
    mods = ship["build"]()
    all_faces = []
    for mid, *_ in ship["mods"]: all_faces += mods[mid]
    d0 = os.path.join(base, "00-设计原图"); os.makedirs(d0, exist_ok=True)
    src45 = os.path.join(DESIGN, ship["design"], f"{ship['design']}-效果45.webp")
    srcside = os.path.join(DESIGN, ship["design"], f"{ship['design']}-侧面.webp")
    caption_ai(src45, os.path.join(d0, "01-效果45度-定版.jpg"),
               f"{code} {ship['name']} · 效果45°定版(AI原图) · {ship['L']}x{ship['W']}x{ship['H']}m")
    caption_ai(srcside, os.path.join(d0, "03-效果侧视.jpg"),
               f"{code} {ship['name']} · 效果侧视(AI,以45°定版为参考)")
    render(all_faces, "front", "effect", f"{code} {ship['name']} · 效果正视(同模工程渲染)", fresh(os.path.join(d0, "02-效果正视.jpg")), stars=True)
    render(all_faces, "back", "effect", f"{code} {ship['name']} · 效果背视(同模工程渲染)", fresh(os.path.join(d0, "04-效果背视.jpg")), stars=True)
    render(all_faces, "top", "effect", f"{code} {ship['name']} · 效果顶视(同模工程渲染)", fresh(os.path.join(d0, "05-效果顶视.jpg")), stars=True)
    render(all_faces, "front", "white", f"{code} {ship['name']} · 白膜正视", fresh(os.path.join(d0, "06-白膜正视.jpg")))
    render(all_faces, "side", "white", f"{code} {ship['name']} · 白膜侧视", fresh(os.path.join(d0, "07-白膜侧视.jpg")))
    exploded = []
    for mid, name, cls, dims, center, off, desc, extra in ship["mods"]:
        o = tuple(float(v) for v in off.strip("()").split(","))
        for verts, color, em, glow in mods[mid]:
            exploded.append(([tuple(p[k] + o[k] for k in range(3)) for p in verts], color, em, glow))
    render(exploded, "iso", "effect", f"{code} {ship['name']} · 爆炸拆解(12模块)", fresh(os.path.join(d0, "08-爆炸拆解.jpg")), stars=True)
    os.makedirs(os.path.join(base, "_源文件"), exist_ok=True)
    for s in (src45, srcside):
        shutil.copyfile(s, os.path.join(base, "_源文件", os.path.basename(s)))
    for mid, name, cls, dims, center, off, desc, extra in ship["mods"]:
        mf = os.path.join(base, "01-模块", f"{mid}-{name}")
        cap = f"{code} {mid} {name} · {cls} · {dims}"
        render(mods[mid], "iso", "effect", cap + " · 效果图", fresh(os.path.join(mf, f"{mid}-{name}-效果图.jpg")), stars=True)
        render(mods[mid], "iso", "white", cap + " · 白膜图", fresh(os.path.join(mf, f"{mid}-{name}-白膜图.jpg")))
        render(mods[mid], "iso", "topo", cap + " · 拓扑示意图(禁止照描)", fresh(os.path.join(mf, f"{mid}-{name}-拓扑示意图.jpg")))
        write(os.path.join(mf, "模块卡.md"),
f"""# {code} {mid} {name}

- 分类:{cls}({'表面细节:展开UV+贴图通道+绑定参数,不单独建实体' if cls.startswith('A') else '轮廓细节:逐件单独建模'})
- 外形尺寸:{dims}
- 装配中心坐标(m,原点=舰体中心,x艏+ y右舷+ z上+):{center}
- 爆炸偏移(m):{off}
- 说明:{desc}
- 冻结参数:{extra}
- 材质:{'MAT-02/MAT-06/MAT-04(见03-材质包)' if cls.startswith('A') else 'MAT-01舰体装甲为主,橙件MAT-02,发光件MAT-03,玻璃MAT-04,格栅MAT-05'}
- 图:效果图/白膜图/拓扑示意图各1张,单物件单图。
- 标注:拓扑图为代码低模示意,非真实网格导出,禁止照描;正式建模按施工步骤数值重拓扑,四边面为主,硬边倒角0.03~0.08倍板厚。代码渲染细节密度低于AI定版图,补细节以定版图为准、定尺寸以本卡为准。
""")
    layout(ship, fresh(os.path.join(base, "02-内部布局", f"{code}-内部舱室布局图.jpg")))
    material_pack(base, code)
    doc = os.path.join(base, "04-文档")
    write(os.path.join(doc, "01-参数卡.md"),
f"""# {code} {ship['name']} 参数卡(冻结值)

| 项 | 数值 |
|---|---|
| 长x宽x高 | {ship['L']}m x {ship['W']}m x {ship['H']}m |
| 乘员岗位 | {ship['crew']} |
| 武器 | {ship['weapons']} |
| 装甲 | {ship['armor']} |
| 动力 | {ship['power']} |
| 货舱/机库 | {ship['cargo']} |
| 配色 | 主装甲深灰 #2B2F33 / 结构黑 #17191C / 次级灰 #4A5058 / 余烬橙 #FF6A1A / 发光橙 #FFB347 / 玻璃 #0E2A33;攻方队色 #FF5A1F、守方 #2EA8FF(仅识别条/灯光/编号底色/尖端色块) |
| 坐标系 | 原点舰体中心,x艏+ y右舷+ z上+,单位m;UE5导入缩放100(1m=100cm) |
| 舰队尺寸参照 | S-01主力舰420x118x112m、S-05登陆舰68x28x23m(样板冻结值) |

造型基准:00-设计原图/01-效果45度-定版.jpg(AI原图);其余视角/模块图为同模代码工程渲染,轮廓与尺寸按本卡冻结,细节密度低于AI定版图,建模时以定版图补细节、以本卡数值定尺寸。
验收备注:{ship['note']}
""")
    rows = "\n".join(f"| {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} | {m[6]} |" for m in ship["mods"])
    write(os.path.join(doc, "02-模块清单.md"),
f"""# {code} {ship['name']} 模块清单(12模块)

顺序:模块→其拓扑→其材质包紧随;每模块单独文件夹,效果/白膜/拓扑各1张单图。

| 编号 | 模块 | A/B分类 | 尺寸 | 装配中心(m) | 说明 |
|---|---|---|---|---|---|
{rows}

A类=贴图绑定件(细节在表面:展开图+贴图通道+绑定参数);B类=实体建模型(细节在轮廓:逐件单独建模)。
""")
    steps = [f"# {code} {ship['name']} 照书施工步骤(Blender 4.x,单位m)\n",
"通用冻结规则:场景单位Metric,Unit Scale=1;原点舰体中心,x艏+ y右舷+ z上+(Blender中建模时x艏+、y左舷、z上,导出UE5时勾选X Forward/Y Right转换,数值不变)。每步做完对照对应模块效果图;禁止改数值,禁止二选一。最后仅光影/材质粗糙度±0.05/棱角手感可微调。\n"]
    n = 1
    for mid, name, cls, dims, center, off, desc, extra in ship["mods"]:
        steps.append(f"\n## {mid} {name}({cls})\n")
        if cls.startswith("B"):
            seq = [
             f"新建集合 {code}_{mid};在集合内按Shift+A→Mesh→Cube建主体,尺寸填{dims}中的主体值,位置填{center}。",
             f"冻结参数照填:{extra}。圆柱件Shift+A→Mesh→Cylinder,Vertices=24(大喷口32,球塔用UV Sphere Segments=32/Rings=16),半径/深度按模块卡。",
             "硬边:全选边Ctrl+B倒角,Width=板厚0.05倍,Segments=2;曲面件Shade Smooth+Auto Smooth 35度。",
             "面板线:用Knife(K)切线或薄盒凹槽,槽宽0.12m,深度0.05m,间距按效果图均布;格栅用Array修改器,Count=5,Offset=格栅高/5。",
             f"UV:U→Smart UV Project,Island Margin=0.003;装甲大面Texel Density统一{512 if ship['tex']=='4096' else 256}px/m。",
             f"材质槽按模块卡分配MAT编号;命名 {code}_{mid}_LOD0;原点设到装配中心{center}(右键→Set Origin→Origin to 3D Cursor,游标先Shift+S吸附)。",
             f"验收:与01-模块/{mid}-{name}效果图同角度截图比对,轮廓偏差≤2%,尺寸偏差≤0.5%。",
            ]
        else:
            seq = [
             f"本件不建实体:在对应B类模块UV展开图上绘制,贴图尺寸{ship['tex']}x{ship['tex']}。",
             f"冻结参数照填:{extra}。条纹色#FF6A1A,警示斜纹45度,条宽按模块卡。",
             "通道:BaseColor画条纹/舷号,Roughness=0.48,Metallic=0.35,Emissive仅灯光件强度3。",
             "绑定:贴图与宿主模块同UV集,命名后缀_Decal;导出时与宿主同材质实例参数开关。",
             f"验收:与01-模块/{mid}-{name}效果图比对,条纹位置偏差≤1%舰长。",
            ]
        for s in seq:
            steps.append(f"{n}. {s}"); n += 1
    write(os.path.join(doc, "03-照书施工步骤.md"), "\n".join(steps) + "\n")
    write(os.path.join(doc, "04-组装顺序与验收清单.md"),
f"""# {code} {ship['name']} 组装顺序与验收

## 组装顺序(照此序,每步锁定上一模块)
1. 舰体主体(M02)置于原点,锁定位置(0,0,0)。
2. 舰桥(M01)→引擎组(M03)→装甲板组(M08),坐标按模块清单装配中心填入,逐件吸附对齐。
3. 武器模块→传感器→姿态推进器→其余B类模块。
4. A类贴图组最后绑定(M11/M12),检查条纹跨模块连续。
5. 全舰对照01-效果45度-定版与08-爆炸拆解,爆炸偏移按模块卡数值验证可拆。

## 验收清单(逐项打勾,任一不合格返工)
- [ ] 全长{ship['L']}m/宽{ship['W']}m/高{ship['H']}m,偏差≤0.5%
- [ ] 12模块齐全,命名{code}_M01~M12,无融合单体、无拼图裁切件
- [ ] 45°/正/侧/背/顶五视角轮廓与设计原图一致,偏差≤2%
- [ ] 武器数量/位置与参数卡一致({ship['weapons']}),引擎Emissive强度8
- [ ] 橙条纹连续,警示带位置正确,玻璃不透明深色
- [ ] 白膜无破面/法线翻转,拓扑四边面≥95%,无n-gon残留
- [ ] LOD0/1/2面数达标(见05),碰撞体为凸包组合
- [ ] UE5导入缩放100,前向+X,材质实例参数齐全
""")
    write(os.path.join(doc, "05-LOD碰撞与UE5导入.md"),
f"""# {code} {ship['name']} LOD/碰撞/UE5导入规格

| 项 | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| 三角面预算 | ≤{ship['lod'][0]} | ≤{ship['lod'][1]} | ≤{ship['lod'][2]} |
| 切换距离(m) | {ship['dist'][0]} | {ship['dist'][1]} | >{ship['dist'][2]} |
| 贴图 | {ship['tex']} | 1024 | 512 |

- 碰撞:每B类模块1个凸包(UCX_{code}_Mxx),全舰另加1个整体包围盒;活动件碰撞随骨骼/Actor独立。
- 活动件枢轴:{ship['moving']}。
- UE5导入:FBX,Scale=100,Forward=X,Up=Z;Combine Meshes=关(保模块),Import Materials=开后替换为材质实例;Nanite={ship['nanite']}。
- 材质实例参数:Roughness/Metallic按03-材质包冻结值,EmissiveIntensity引擎8/灯光3。
- 标注:本包拓扑/UV图为AI与代码示意,非真实网格导出,禁止照描;LOD面数为预算规格,须建模后实测回填。
""")
    write(os.path.join(base, "README.md"),
f"""# {code} {ship['name']} 工程包(量产批次A)

- 00-设计原图:8张(效果45°定版/正/侧/背/顶、白膜正/侧、爆炸拆解)
- 01-模块:12模块x3图(效果/白膜/拓扑)+模块卡(A贴图绑定2+B实体10)
- 02-内部布局:舱室布局图1张(岗位站位橙点)
- 03-材质包:6材质xPBR通道+说明(程序化示意,非烘焙)
- 04-文档:参数卡/模块清单/照书施工步骤/组装验收/LOD碰撞UE5
- 查看版.html:一页总览

标准:单物件单图,模块→拓扑→材质包紧随,A贴图绑定/B实体建模分类,数值写死。AI定版图与代码渲染细节差、拓扑UV示意、材质程序化如实标注,禁止冒充真导出,拓扑禁止照描。
""")
    def imgs(rel_list):
        return "\n".join(f'<figure><img src="{html.escape(p)}" loading="lazy"><figcaption>{html.escape(os.path.basename(p))}</figcaption></figure>' for p in rel_list)
    design = [f"00-设计原图/{f}" for f in sorted(os.listdir(d0)) if f.endswith(".jpg")]
    mod_imgs = [f"01-模块/{mid}-{name}/{mid}-{name}-效果图.jpg" for mid, name, *_ in ship["mods"]]
    page = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{code} {ship['name']} 查看版</title>
<style>body{{background:#0d1117;color:#e6edf3;font-family:sans-serif;margin:24px}}
h1{{color:#ff8c3a}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px}}
figure{{margin:0}} img{{width:100%;border:1px solid #30363d;border-radius:8px}} figcaption{{color:#9aa7b4;font-size:13px;margin-top:4px}}
table{{border-collapse:collapse}} td,th{{border:1px solid #30363d;padding:6px 12px}}</style></head><body>
<h1>{code} {ship['name']} 工程包</h1>
<table><tr><th>尺寸</th><td>{ship['L']}x{ship['W']}x{ship['H']}m</td><th>岗位</th><td>{ship['crew']}</td></tr>
<tr><th>武器</th><td>{ship['weapons']}</td><th>动力</th><td>{ship['power']}</td></tr>
<tr><th>装甲</th><td>{ship['armor']}</td><th>货舱</th><td>{ship['cargo']}</td></tr></table>
<h2>设计原图(8张)</h2><div class="grid">{imgs(design)}</div>
<h2>内部舱室布局</h2><div class="grid">{imgs([f"02-内部布局/{code}-内部舱室布局图.jpg"])}</div>
<h2>模块效果图(12模块,每模块另有白膜+拓扑)</h2><div class="grid">{imgs(mod_imgs)}</div>
<p>文档:04-文档/01-参数卡.md 起五份;材质:03-材质包。拓扑/UV为示意,禁止照描;代码渲染细节低于AI定版图。</p>
</body></html>"""
    write(os.path.join(base, "查看版.html"), page)
    cnt = sum(len(fs) for _, _, fs in os.walk(base))
    print(code, "done files=", cnt)
print("ALL DONE")
