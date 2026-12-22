# -*- coding: utf-8 -*-
"""
==============================================================================
  SINH NHAT THU 18   (game kinh di 3D, mot file duy nhat)
  mo dau -> Ch1 Vuc & Nha -> Ch2 Nghia trang -> Ch3 Den -> Ch4 Con pet
  -> Ch5 Ban tay tu phia sau
==============================================================================
  Chay:      python sinhnhat18.py
  Cua so:    python sinhnhat18.py --window
  Can cai:   pip install numpy pygame-ce

  DONG GOI THANH .EXE (tren may Windows):
      pip install pygame numpy pyinstaller
      pyinstaller --onefile --noconsole --name "Sinh nhat thu 18" sinhnhat18.py
  File .exe nam trong thu muc dist. Game khong doc file ngoai nao ca nen chi
  can mot minh cai .exe la chay duoc, khong phai gui kem gi them.

  Dieu khien
    WASD di chuyen      W hai lan: chay nhanh    SPACE nhay
    chuot nhin          SHIFT: di ron ren        E tuong tac
    F den pin           G thay pin               chuot trai: ban
    R nap dan           Q doi do tay trai        C dao hai tay
    lan chuot doi do    1..8 chon o do           B mo ba lo
    F11 toan man hinh   ESC tam dung

  File nay gom 11 phan, cuon xuong theo cac dong ===== de tim.
==============================================================================
"""
import os
import sys
import json
import math
import heapq
import random

import numpy as np

try:
    import pygame
except ImportError:
    print("Chua cai pygame. Chay:  pip install numpy pygame-ce")
    sys.exit(1)





# =============================================================================
# 1. ENGINE 3D   - renderer phan mem bang numpy
# =============================================================================

NEAR = 0.06


def rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32)


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], np.float32)


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)


def huong_toi(f):
    """Ma tran xoay dua truc -z cua vat ve huong f (dung cho canh tay)."""
    f = np.asarray(f, np.float32)
    f = f / max(float(np.linalg.norm(f)), 1e-6)
    z = -f
    up = np.array([0, 1, 0], np.float32) if abs(float(f[1])) < .95 else np.array([1, 0, 0], np.float32)
    x = np.cross(up, z)
    x = x / max(float(np.linalg.norm(x)), 1e-6)
    y = np.cross(z, x)
    return np.stack([x, y, z], axis=1).astype(np.float32)


# ----------------------------------------------------------------- Mesh
class Mesh:
    """Gom tam giac. Mau la RGB 0..255."""

    def __init__(self):
        self.tris, self.cols, self.ems, self.dac = [], [], [], []

    def tri(self, a, b, c, col, em=0.0, dac=False):
        """dac=True: tam giac nay la mot mat cua khoi kin, nen mat sau cua no
        khong bao gio nhin thay duoc -> renderer duoc phep bo han di."""
        self.tris.append([a, b, c])
        self.cols.append(col)
        self.ems.append(em)
        self.dac.append(dac)

    def quad(self, a, b, c, d, col, em=0.0, dac=False):
        self.tri(a, b, c, col, em, dac)
        self.tri(a, c, d, col, em, dac)

    def box(self, center, size, col, em=0.0, tint=0.10):
        """Hop chu nhat. tint = do lech sang giua cac mat cho de doc khoi."""
        cx, cy, cz = center
        sx, sy, sz = size
        x0, x1 = cx - sx / 2, cx + sx / 2
        y0, y1 = cy - sy / 2, cy + sy / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        faces = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7),
                 (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]
        mul = [1.0, 1.0 - tint, 1.0 - tint * .5, 1.0 + tint * .5, 1.0 + tint, 1.0 - tint * 1.5]
        col = np.asarray(col, np.float32)
        for i, (a, b, c, d) in enumerate(faces):
            self.quad(p[a], p[b], p[c], p[d], np.clip(col * mul[i], 0, 255), em,
                      dac=True)

    def grid_quad(self, p00, p10, p11, p01, col, nu=3, nv=3, checker=None):
        """Chia mot mat phang thanh luoi -> anh sang muot hon."""
        p00, p10, p11, p01 = [np.asarray(p, np.float32) for p in (p00, p10, p11, p01)]
        for i in range(nu):
            for j in range(nv):
                u0, u1 = i / nu, (i + 1) / nu
                v0, v1 = j / nv, (j + 1) / nv

                def P(u, v):
                    return (p00 * (1 - u) * (1 - v) + p10 * u * (1 - v) +
                            p11 * u * v + p01 * (1 - u) * v)
                c = col
                if checker is not None and (i + j) % 2:
                    c = checker
                self.quad(P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), c)

    def disc(self, center, radius, col, segs=16, em=0.0, up=True, dac=False):
        cx, cy, cz = center
        for i in range(segs):
            a0 = 2 * np.pi * i / segs
            a1 = 2 * np.pi * (i + 1) / segs
            p0 = (cx + radius * np.cos(a0), cy, cz + radius * np.sin(a0))
            p1 = (cx + radius * np.cos(a1), cy, cz + radius * np.sin(a1))
            if up:
                self.tri((cx, cy, cz), p0, p1, col, em, dac)
            else:
                self.tri((cx, cy, cz), p1, p0, col, em, dac)

    def cyl(self, center, radius, height, col, segs=16, em=0.0, cap_col=None):
        cx, cy, cz = center
        y0, y1 = cy, cy + height
        for i in range(segs):
            a0 = 2 * np.pi * i / segs
            a1 = 2 * np.pi * (i + 1) / segs
            x0, z0 = cx + radius * np.cos(a0), cz + radius * np.sin(a0)
            x1, z1 = cx + radius * np.cos(a1), cz + radius * np.sin(a1)
            sh = 0.82 + 0.18 * np.cos(a0)
            c = np.clip(np.asarray(col, np.float32) * sh, 0, 255)
            self.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), c, em,
                      dac=True)
        self.disc((cx, y1, cz), radius, cap_col if cap_col is not None else col,
                  segs, em, dac=True)

    def disc_vert(self, center, radius, col, segs=18, em=0.0, plane='xy'):
        """Dia dung thang (cho mat dong ho)."""
        cx, cy, cz = center
        for i in range(segs):
            a0 = 2 * np.pi * i / segs
            a1 = 2 * np.pi * (i + 1) / segs
            if plane == 'xy':
                p0 = (cx + radius * np.cos(a0), cy + radius * np.sin(a0), cz)
                p1 = (cx + radius * np.cos(a1), cy + radius * np.sin(a1), cz)
            else:  # zy
                p0 = (cx, cy + radius * np.sin(a0), cz + radius * np.cos(a0))
                p1 = (cx, cy + radius * np.sin(a1), cz + radius * np.cos(a1))
            self.tri((cx, cy, cz), p0, p1, col, em)

    def extend(self, other, offset=(0, 0, 0), yaw=0.0):
        R = rot_y(yaw)
        off = np.asarray(offset, np.float32)
        for t, c, e, d in zip(other.tris, other.cols, other.ems, other.dac):
            nt = [tuple(np.asarray(v, np.float32) @ R.T + off) for v in t]
            self.tri(nt[0], nt[1], nt[2], c, e, d)

    def compile(self):
        if not self.tris:
            z = np.zeros((0, 3, 3), np.float32)
            return (z, np.zeros((0, 3), np.float32), np.zeros((0,), np.float32),
                    np.zeros((0,), bool))
        V = np.array(self.tris, np.float32).reshape(-1, 3, 3)
        C = np.array([np.asarray(c, np.float32) for c in self.cols], np.float32).reshape(-1, 3)
        E = np.array(self.ems, np.float32).reshape(-1)
        D = np.array(self.dac, bool).reshape(-1)
        return V, C, E, D


# ----------------------------------------------------------------- Node
class Node:
    """Mot vat the co the di chuyen / quay / an hien."""

    def __init__(self, mesh, pos=(0, 0, 0), yaw=0.0, pitch=0.0, visible=True):
        self.V, self.C, self.E, self.D = mesh.compile()
        self.pos = np.array(pos, np.float32)
        self.yaw = float(yaw)
        self.pitch = float(pitch)
        self.visible = visible
        if len(self.V):
            v = self.V.reshape(-1, 3)
            lo, hi = v.min(axis=0), v.max(axis=0)
            self.bc = (lo + hi) / 2
            self.br = float(np.linalg.norm(hi - lo) / 2) + 0.01
        else:
            self.bc = np.zeros(3, np.float32)
            self.br = 0.0

    def world(self):
        Rm = getattr(self, 'Rm', None)          # xoay tuy y (xac nam, canh tay...)
        if Rm is not None:
            Wv = (self.V.reshape(-1, 3) @ Rm.T + self.pos).reshape(-1, 3, 3)
        elif getattr(self, 'cat_y', None) is not None:
            R = rot_y(self.yaw) @ rot_x(self.pitch) if self.pitch else rot_y(self.yaw)
            Wv = (self.V.reshape(-1, 3) @ R.T + self.pos).reshape(-1, 3, 3)
        else:
            Wv = None
        if Wv is not None:
            cy = getattr(self, 'cat_y', None)
            if cy is not None:                    # tam giac nao cao hon cat_y thi giau di
                Wv = Wv.copy()
                Wv[Wv[:, :, 1].max(axis=1) > cy] = (0.0, -500.0, 0.0)
            return Wv
        if self.pitch:
            R = rot_y(self.yaw) @ rot_x(self.pitch)
        else:
            R = rot_y(self.yaw)
        V = self.V.reshape(-1, 3) @ R.T + self.pos
        return V.reshape(-1, 3, 3)


class Light:
    """Den diem. Neu dat `direction` thi thanh den pin (hinh non)."""

    def __init__(self, pos, color=(255, 230, 190), intensity=1.0, radius=4.0,
                 direction=None, inner_deg=16.0, outer_deg=34.0):
        self.pos = np.array(pos, np.float32)
        self.color = np.array(color, np.float32) / 255.0
        self.intensity = float(intensity)
        self.radius = float(radius)
        self.dir = None if direction is None else np.array(direction, np.float32)
        self.cos_in = float(np.cos(np.radians(inner_deg)))
        self.cos_out = float(np.cos(np.radians(outer_deg)))

    def aim(self, pos, direction):
        self.pos = np.asarray(pos, np.float32)
        d = np.asarray(direction, np.float32)
        self.dir = d / max(float(np.linalg.norm(d)), 1e-9)


# ----------------------------------------------------------------- Renderer
class Renderer:
    def __init__(self, w, h, fov=72.0):
        self.w, self.h, self.fov = w, h, float(fov)
        self.f = (w / 2) / np.tan(np.radians(fov) / 2)
        self.cx, self.cy = w / 2, h / 2
        self.img = np.zeros((h, w, 3), np.float32)
        self.zbuf = np.zeros((h, w), np.float32)
        self.tmp = np.zeros((h, w, 3), np.float32)
        self.ax = (np.arange(w, dtype=np.float32) + np.float32(0.5))
        self.ay = (np.arange(h, dtype=np.float32) + np.float32(0.5))
        _r = np.random.default_rng(5)
        self.noise = _r.normal(0, 1, (h + 48, w + 48)).astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - self.cx) / (w / 2)) ** 2 + ((yy - self.cy) / (h / 2)) ** 2)
        self.vignette = np.clip(1.15 - 0.42 * r ** 2.1, 0, 1).astype(np.float32)[..., None]
        self.noise_seed = 0

    # ---- noi cac node thanh 1 mang
    @staticmethod
    def collect(nodes):
        Vs, Cs, Es, Ds = [], [], [], []
        for n in nodes:
            if not n.visible or len(n.V) == 0:
                continue
            Vs.append(n.world())
            Cs.append(n.C)
            Es.append(n.E)
            Ds.append(n.D)
        if not Vs:
            z = np.zeros((0, 3, 3), np.float32)
            return (z, np.zeros((0, 3), np.float32), np.zeros((0,), np.float32),
                    np.zeros((0,), bool))
        return (np.concatenate(Vs), np.concatenate(Cs), np.concatenate(Es),
                np.concatenate(Ds))

    def render(self, nodes, eye, yaw, pitch, lights, ambient=(10, 10, 14),
               fog=(0.10, (6, 6, 9)), grain=0.0):
        V, C, E, D = self.collect(nodes)
        eye = np.asarray(eye, np.float32)
        fog_d, fog_c = fog
        fog_c = np.asarray(fog_c, np.float32)

        self.img[:] = fog_c
        self.zbuf[:] = 0.0
        if len(V) == 0:
            return self.finish(grain)

        # --- anh sang (flat shading theo mat)
        e1 = V[:, 1] - V[:, 0]
        e2 = V[:, 2] - V[:, 0]
        n = np.cross(e1, e2)
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        n = n / np.maximum(ln, 1e-9)
        ctr = V.mean(axis=1)

        # Mat sau cua mot khoi kin thi khong bao gio nhin thay duoc: bo han di
        # truoc ca khau tinh anh sang. Day la cho tiet kiem lon nhat - truoc
        # day quas nua so tam giac duoc to mau xong moi bi che mat.
        if D.any():
            quay = ((eye[None, :] - ctr) * n).sum(axis=1) <= 0.0
            giu = quay | ~D
            if not giu.all():
                V, C, E, n, ctr = V[giu], C[giu], E[giu], n[giu], ctr[giu]
                if len(V) == 0:
                    return self.finish(grain)

        shade = np.asarray(ambient, np.float32)[None, :] / 255.0
        shade = np.repeat(shade, len(V), axis=0)
        for L in lights:
            if L.intensity <= 0:
                continue
            d = L.pos[None, :] - ctr
            dist = np.linalg.norm(d, axis=1, keepdims=True)
            dh = d / np.maximum(dist, 1e-9)
            ndl = np.abs((n * dh).sum(axis=1, keepdims=True))
            att = L.intensity / (1.0 + (dist / L.radius) ** 2)
            if L.dir is not None:
                cosang = (-dh * L.dir[None, :]).sum(axis=1, keepdims=True)
                spot = np.clip((cosang - L.cos_out) / max(L.cos_in - L.cos_out, 1e-4), 0, 1)
                att = att * (spot ** 1.6)
            shade = shade + L.color[None, :] * (ndl * att)

        col = C * shade
        # em = do tu phat sang: dam bao mat do sang it nhat bang C*em
        em = E[:, None]
        col = np.maximum(col, C * em)

        # --- fog theo khoang cach mat
        dcam = np.linalg.norm(ctr - eye[None, :], axis=1, keepdims=True)
        ff = np.exp(-(dcam * fog_d) ** 1.6)
        col = col * ff + fog_c[None, :] * (1 - ff)
        col = np.clip(col, 0, 255)

        # --- sang khong gian camera
        R = rot_x(-pitch) @ rot_y(-yaw)
        P = (V.reshape(-1, 3) - eye) @ R.T
        P = P.reshape(-1, 3, 3)
        depth = -P[:, :, 2]

        inside = depth > NEAR
        cnt = inside.sum(axis=1)
        keep = cnt == 3
        part = (cnt == 1) | (cnt == 2)

        Pl = [P[keep]]
        Cl = [col[keep]]
        if part.any():
            extraP, extraC = [], []
            for tri, cc in zip(P[part], col[part]):
                for nt in clip_near(tri):
                    extraP.append(nt)
                    extraC.append(cc)
            if extraP:
                Pl.append(np.array(extraP, np.float32))
                Cl.append(np.array(extraC, np.float32))
        P = np.concatenate(Pl) if len(Pl) > 1 else Pl[0]
        col = np.concatenate(Cl) if len(Cl) > 1 else Cl[0]
        if len(P) == 0:
            return self.finish(grain)

        dep = np.maximum(-P[:, :, 2], NEAR)
        iz = 1.0 / dep
        sx = self.cx + self.f * P[:, :, 0] * iz
        sy = self.cy - self.f * P[:, :, 1] * iz

        # --- loai bo tam giac nam ngoai man hinh (tang toc nhieu)
        xmn, xmx = sx.min(axis=1), sx.max(axis=1)
        ymn, ymx = sy.min(axis=1), sy.max(axis=1)
        vis = (xmx >= 0) & (xmn <= self.w - 1) & (ymx >= 0) & (ymn <= self.h - 1)
        if not vis.any():
            return self.finish(grain)
        sx, sy, iz, col = sx[vis], sy[vis], iz[vis], col[vis]
        dmin = dep[vis].min(axis=1)
        order = np.argsort(dmin).tolist()
        self.raster(sx.tolist(), sy.tolist(), iz.tolist(), col, order)
        return self.finish(grain)

    def raster(self, sx, sy, iz, col, order):
        W1, H1 = self.w - 1, self.h - 1
        img, zb, AX, AY = self.img, self.zbuf, self.ax, self.ay
        for i in order:
            x0, x1, x2 = sx[i]
            y0, y1, y2 = sy[i]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if -1e-7 < area < 1e-7:
                continue
            lo = x0 if x0 < x1 else x1
            if x2 < lo:
                lo = x2
            hi = x0 if x0 > x1 else x1
            if x2 > hi:
                hi = x2
            xmin = 0 if lo < 0 else int(lo)
            xmax = W1 if hi > W1 else int(hi) + 1
            if xmax > W1:
                xmax = W1
            lo = y0 if y0 < y1 else y1
            if y2 < lo:
                lo = y2
            hi = y0 if y0 > y1 else y1
            if y2 > hi:
                hi = y2
            ymin = 0 if lo < 0 else int(lo)
            ymax = H1 if hi > H1 else int(hi) + 1
            if ymax > H1:
                ymax = H1
            if xmin > xmax or ymin > ymax:
                continue
            X = AX[xmin:xmax + 1]
            Y = AY[ymin:ymax + 1]
            a0, b0, c0 = y1 - y2, x2 - x1, x1 * y2 - x2 * y1
            a1, b1, c1 = y2 - y0, x0 - x2, x2 * y0 - x0 * y2
            e0 = a0 * X[None, :] + (b0 * Y + c0)[:, None]
            e1 = a1 * X[None, :] + (b1 * Y + c1)[:, None]
            if area > 0:
                ins = e0 >= 0
                ins &= e1 >= 0
                ins &= (e0 + e1) <= area
            else:
                ins = e0 <= 0
                ins &= e1 <= 0
                ins &= (e0 + e1) >= area
            if not ins.any():
                continue
            iz0, iz1, iz2 = iz[i]
            inv = 1.0 / area
            k0 = (iz0 - iz2) * inv
            k1 = (iz1 - iz2) * inv
            z = e0 * k0
            z += e1 * k1
            z += iz2
            sub = zb[ymin:ymax + 1, xmin:xmax + 1]
            ins &= z > sub
            if not ins.any():
                continue
            sub[ins] = z[ins]
            img[ymin:ymax + 1, xmin:xmax + 1][ins] = col[i]

    def finish(self, grain=0.0):
        out = self.tmp
        np.multiply(self.img, self.vignette, out=out)
        if grain > 0:
            self.noise_seed = (self.noise_seed + 37) % 47
            oy = self.noise_seed
            ox = (self.noise_seed * 13) % 47
            out += self.noise[oy:oy + self.h, ox:ox + self.w, None] * grain
        np.clip(out, 0, 255, out=out)
        return out.astype(np.uint8)


def clip_near(tri):
    zs = -tri[:, 2]
    ins = [i for i in range(3) if zs[i] > NEAR]
    out = [i for i in range(3) if zs[i] <= NEAR]

    def lerp(a, b):
        za, zb = -a[2], -b[2]
        t = (NEAR - za) / (zb - za)
        return a + (b - a) * t

    res = []
    if len(ins) == 1:
        a = tri[ins[0]]
        res.append(np.array([a, lerp(a, tri[out[0]]), lerp(a, tri[out[1]])], np.float32))
    elif len(ins) == 2:
        a, b = tri[ins[0]], tri[ins[1]]
        o = tri[out[0]]
        p1, p2 = lerp(a, o), lerp(b, o)
        res.append(np.array([a, b, p2], np.float32))
        res.append(np.array([a, p2, p1], np.float32))
    return res


# =============================================================================
# 2. NHA TIEC    - hinh khoi doan mo dau
# =============================================================================

# --- kich thuoc can nha
LR = dict(x0=-4.0, x1=4.0, z0=-5.0, z1=5.0, h=2.80)      # living room
BR = dict(x0=-9.4, x1=-4.0, z0=-3.2, z1=2.0, h=2.60)     # bedroom
DOOR_BR = (-1.05, 0.65)     # lo cua phong ngu tren tuong x=-4 (theo z)
DOOR_OUT = (-0.75, 0.75)    # lo cua ra ngoai tren tuong z=+5 (theo x)
LR_DOOR_H = 2.10

# --- bang mau
C_FLOOR = (104, 80, 58)
C_FLOOR2 = (88, 67, 48)
C_WALL = (150, 134, 112)
C_WALL_BR = (112, 106, 116)
C_CEIL = (168, 160, 148)
C_WOOD = (122, 86, 54)
C_WOOD_D = (84, 58, 36)
C_CREAM = (238, 226, 198)
C_PINK = (226, 138, 150)
C_CHOCO = (92, 58, 40)
C_FLAME = (255, 198, 96)
C_WHITE = (226, 226, 220)
C_DARK = (44, 42, 46)
C_FABRIC = (96, 84, 104)
C_NIGHT = (36, 52, 86)


def _wall_strip(m, p0, p1, y0, y1, col):
    """Tuong doc tu p0=(x,z) den p1=(x,z), cao y0..y1 (chia luoi cho muot)."""
    (x0, z0), (x1, z1) = p0, p1
    length = float(np.hypot(x1 - x0, z1 - z0))
    nu = max(1, min(4, int(round(length / 2.1))))
    nv = max(1, min(3, int(round((y1 - y0) / 1.1))))
    m.grid_quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), col, nu, nv)


def build_house_lr():
    m = Mesh()
    L, B = LR, BR

    # ---------- san + tran phong khach
    m.grid_quad((L['x0'], 0, L['z0']), (L['x1'], 0, L['z0']),
                (L['x1'], 0, L['z1']), (L['x0'], 0, L['z1']),
                C_FLOOR, 5, 6, checker=C_FLOOR2)
    m.grid_quad((L['x0'], L['h'], L['z0']), (L['x1'], L['h'], L['z0']),
                (L['x1'], L['h'], L['z1']), (L['x0'], L['h'], L['z1']), C_CEIL, 4, 5)

    # ---------- tuong phong khach
    # z = z0 (tuong doi dien nguoi choi luc bat dau)
    _wall_strip(m, (L['x0'], L['z0']), (L['x1'], L['z0']), 0, L['h'], C_WALL)
    # z = z1 co lo cua ra ngoai
    d0, d1 = DOOR_OUT
    _wall_strip(m, (L['x0'], L['z1']), (d0, L['z1']), 0, L['h'], C_WALL)
    _wall_strip(m, (d1, L['z1']), (L['x1'], L['z1']), 0, L['h'], C_WALL)
    _wall_strip(m, (d0, L['z1']), (d1, L['z1']), LR_DOOR_H, L['h'], C_WALL)
    # x = x1
    _wall_strip(m, (L['x1'], L['z0']), (L['x1'], L['z1']), 0, L['h'], C_WALL)
    # x = x0 co lo cua phong ngu
    b0, b1 = DOOR_BR
    _wall_strip(m, (L['x0'], L['z0']), (L['x0'], b0), 0, L['h'], C_WALL)
    _wall_strip(m, (L['x0'], b1), (L['x0'], L['z1']), 0, L['h'], C_WALL)
    _wall_strip(m, (L['x0'], b0), (L['x0'], b1), LR_DOOR_H, L['h'], C_WALL)
    # khung cua go
    m.box((L['x0'], LR_DOOR_H + .05, (b0 + b1) / 2), (.12, .1, b1 - b0), C_WOOD_D)

    # ---------- phong ngu: san + tran + tuong
    m.grid_quad((B['x0'], 0, B['z0']), (B['x1'], 0, B['z0']),
                (B['x1'], 0, B['z1']), (B['x0'], 0, B['z1']), (74, 66, 72), 5, 5)
    m.grid_quad((B['x0'], B['h'], B['z0']), (B['x1'], B['h'], B['z0']),
                (B['x1'], B['h'], B['z1']), (B['x0'], B['h'], B['z1']), (96, 92, 98), 4, 4)
    _wall_strip(m, (B['x0'], B['z0']), (B['x0'], B['z1']), 0, B['h'], C_WALL_BR)   # co cua so
    _wall_strip(m, (B['x0'], B['z0']), (B['x1'], B['z0']), 0, B['h'], C_WALL_BR)
    _wall_strip(m, (B['x0'], B['z1']), (B['x1'], B['z1']), 0, B['h'], C_WALL_BR)

    # cua so phong ngu (kinh toi + khung)
    wx = B['x0'] + 0.02
    m.quad((wx, 1.05, -1.0), (wx, 1.05, 0.35), (wx, 2.00, 0.35), (wx, 2.00, -1.0), C_NIGHT, em=0.55)
    m.box((wx + .03, 1.52, -1.0), (.06, 1.0, .07), C_DARK)
    m.box((wx + .03, 1.52, 0.35), (.06, 1.0, .07), C_DARK)
    m.box((wx + .03, 1.05, -.32), (.06, .07, 1.4), C_DARK)
    m.box((wx + .03, 2.00, -.32), (.06, .07, 1.4), C_DARK)
    m.box((wx + .03, 1.52, -.32), (.05, .05, 1.4), C_DARK)
    return m


def build_party_room():
    """Ban, banh, ghe, banner, dong ho, cong tac, den tran."""
    m = Mesh()
    tx, tz = 0.0, -0.9

    # --- ban
    m.box((tx, .76, tz), (2.3, .09, 1.35), C_WOOD)
    for dx in (-1.02, 1.02):
        for dz in (-.55, .55):
            m.box((tx + dx, .36, tz + dz), (.09, .72, .09), C_WOOD_D)
    # khan ban
    m.box((tx, .70, tz), (2.36, .06, 1.42), (176, 72, 86))

    # --- ghe
    for (cx, cz, cy) in ((-1.5, tz - .1, np.pi / 2), (1.5, tz - .1, -np.pi / 2), (tx + .2, tz - 1.25, 0.0)):
        ch = Mesh()
        ch.box((0, .44, 0), (.46, .07, .46), C_WOOD)
        for ddx in (-.19, .19):
            for ddz in (-.19, .19):
                ch.box((ddx, .22, ddz), (.06, .44, .06), C_WOOD_D)
        ch.box((0, .74, -.21), (.46, .54, .06), C_WOOD)
        m.extend(ch, (cx, 0, cz), cy)

    # --- banh sinh nhat
    m.cyl((tx, .805, tz), .34, .16, C_CREAM, segs=12, cap_col=C_PINK)
    m.cyl((tx, .965, tz), .34, .02, C_CHOCO, segs=12, cap_col=C_CHOCO)
    # --- dia
    for dx in (-.85, .85, 0.0):
        dz = tz - .45 if dx == 0 else tz
        m.disc((tx + dx, .812, dz), .14, C_WHITE, segs=10)

    return m, (tx, tz)


def build_candles(tx, tz):
    """Nen rieng ra de tat duoc."""
    m = Mesh()
    for i in range(5):
        a = 2 * np.pi * i / 5
        x, z = tx + .2 * np.cos(a), tz + .2 * np.sin(a)
        m.box((x, 1.07, z), (.025, .17, .025), (238, 232, 212))
    return m


def build_flames(tx, tz):
    m = Mesh()
    for i in range(5):
        a = 2 * np.pi * i / 5
        x, z = tx + .2 * np.cos(a), tz + .2 * np.sin(a)
        m.box((x, 1.19, z), (.035, .075, .035), C_FLAME, em=1.35)
    return m


def build_decor():
    """Banner co tam giac + bong bay + dong ho 22:00 + ke tivi."""
    m = Mesh()
    zw = LR['z0'] + .03
    cols = [(226, 96, 110), (240, 196, 92), (118, 182, 196), (196, 142, 206)]
    for i in range(9):
        x = -2.9 + i * .72
        c = cols[i % 4]
        m.tri((x - .22, 2.42, zw), (x + .22, 2.42, zw), (x, 2.08, zw), c)
    # day banner
    m.box((0, 2.44, zw), (6.6, .02, .02), (60, 56, 52))

    # ke tivi
    m.box((-2.3, .28, LR['z0'] + .3), (1.7, .56, .5), C_WOOD_D)
    m.box((-2.3, 1.05, LR['z0'] + .28), (1.1, .64, .07), (28, 28, 32))
    m.box((-2.3, 1.05, LR['z0'] + .24), (1.0, .55, .02), (16, 18, 24), em=.08)

    # bong bay
    for (bx, by, bz, c) in ((3.45, 1.95, -3.4, (214, 76, 88)),
                            (3.55, 2.2, -2.5, (228, 190, 86)),
                            (-3.5, 2.05, 1.4, (120, 176, 196))):
        m.cyl((bx, by, bz), .17, .3, c, segs=7, cap_col=c)
        m.quad((bx - .01, by - .7, bz), (bx + .01, by - .7, bz),
               (bx + .01, by, bz), (bx - .01, by, bz), (210, 210, 200))
    return m


def build_clock(hour=22, minute=0):
    """Dong ho tron tren tuong z=z0, kim chi gio."""
    m = Mesh()
    zw = LR['z0'] + .05
    m.disc_vert((1.75, 2.02, zw - .02), .29, (54, 50, 48), segs=16)
    m.disc_vert((1.75, 2.02, zw), .26, (232, 228, 214), segs=16)
    for i in range(12):
        a = 2 * np.pi * i / 12
        mx, my, s = 1.75 + .22 * np.sin(a), 2.02 + .22 * np.cos(a), .022
        m.quad((mx - s, my - s, zw + .006), (mx + s, my - s, zw + .006),
               (mx + s, my + s, zw + .006), (mx - s, my + s, zw + .006), (60, 58, 56))

    def hand(frac, length, width, col):
        a = 2 * np.pi * frac
        dx, dy = np.sin(a), np.cos(a)
        px, py = -dy, dx
        cx, cy = 1.75, 2.02
        tipx, tipy = cx + dx * length, cy + dy * length
        m.quad((cx + px * width, cy + py * width, zw + .012),
               (cx - px * width, cy - py * width, zw + .012),
               (tipx - px * width, tipy - py * width, zw + .012),
               (tipx + px * width, tipy + py * width, zw + .012), col)

    hand(((hour % 12) + minute / 60.0) / 12.0, .13, .018, (40, 38, 40))
    hand(minute / 60.0, .21, .012, (40, 38, 40))
    m.box((1.75, 2.02, zw + .02), (.03, .03, .02), (150, 40, 40))
    return m


def build_switch():
    m = Mesh()
    x = LR['x0'] + .04
    m.box((x, 1.22, .95), (.04, .13, .10), (214, 210, 200), em=.18)
    m.box((x + .03, 1.22, .95), (.02, .06, .05), (236, 232, 224), em=.30)
    return m


def build_ceil_lamp():
    m = Mesh()
    m.box((0, 2.74, -.9), (.05, .12, .05), (40, 40, 40))
    m.cyl((0, 2.50, -.9), .26, .16, (236, 228, 196), segs=10, cap_col=(200, 190, 160))
    m.disc((0, 2.49, -.9), .24, (255, 246, 210), segs=10, em=1.5, up=False)
    return m


def build_door_out():
    """Canh cua ra ngoai, pivot o ban le ben trai lo cua."""
    m = Mesh()
    w = DOOR_OUT[1] - DOOR_OUT[0]
    m.box((w / 2, LR_DOOR_H / 2, 0), (w, LR_DOOR_H, .07), (112, 78, 50))
    m.box((w / 2, LR_DOOR_H / 2, .045), (w * .74, LR_DOOR_H * .82, .015), (96, 66, 42))
    m.box((w - .12, 1.05, .07), (.06, .06, .09), (196, 176, 110), em=.1)
    return m


def build_bedroom():
    """Giuong, tu, ban dau giuong."""
    m = Mesh()
    bx, bz = -7.5, -1.85
    m.box((bx, .18, bz), (1.55, .36, 2.05), C_WOOD_D)          # khung
    m.box((bx, .47, bz), (1.48, .24, 1.98), (176, 170, 178))   # dem
    m.box((bx, .62, bz + .35), (1.44, .10, 1.25), C_FABRIC)    # chan
    m.box((bx, .64, bz - .78), (.92, .16, .36), (214, 210, 206))  # goi
    m.box((bx, .95, bz - 1.08), (1.55, 1.1, .08), C_WOOD)      # dau giuong

    m.box((bx + 1.12, .28, bz - .9), (.44, .56, .44), C_WOOD)  # ban dau giuong
    m.cyl((bx + 1.12, .56, bz - .9), .11, .18, (60, 58, 62), segs=8)
    m.cyl((bx + 1.12, .74, bz - .9), .14, .16, (226, 206, 160), segs=8, cap_col=(200, 184, 150))

    m.box((-8.95, 1.05, 1.5), (.9, 2.1, .55), C_WOOD_D)        # tu
    m.box((-8.52, 1.05, 1.5), (.03, 1.9, .46), (62, 44, 30))
    return m


def build_person(i):
    """Mot nguoi = 4 mesh roi: than, dau (co mat), mieng ngam, mieng ha.
    Mesh dau lay goc toa do o CO -> quay dau/ngua co dung cho.
    Nhan vat quay mat ve huong -Z."""
    skin = (206, 162, 126)
    skin_d = (178, 134, 100)
    hairs = [(34, 30, 32), (48, 34, 26), (28, 26, 30)]
    shirts = [(86, 118, 168), (190, 110, 120), (108, 150, 112)]
    hair, shirt = hairs[i], shirts[i]

    pants = (54, 54, 64)
    body = Mesh()                                   # chi con than minh
    body.box((0, 1.11, 0), (.44, .62, .25), shirt)

    leg = Mesh()                                    # goc toa do = khop hong
    leg.box((0, -.40, 0), (.16, .80, .18), pants)
    leg.box((0, -.755, .035), (.17, .09, .24), (42, 40, 46))
    arm = Mesh()                                    # goc toa do = khop vai
    arm.box((0, -.275, 0), (.11, .55, .12), shirt)
    arm.box((0, -.585, .01), (.10, .09, .13), skin)

    # --- dang NGOI tren ghe (mat huong -Z, tay dat len ban)
    sit = Mesh()
    sit.box((0, .50, .02), (.40, .20, .28), pants)              # mong
    sit.box((-.11, .50, -.20), (.15, .17, .44), pants)          # dui
    sit.box((.11, .50, -.20), (.15, .17, .44), pants)
    sit.box((-.11, .26, -.38), (.14, .48, .15), pants)          # cang chan
    sit.box((.11, .26, -.38), (.14, .48, .15), pants)
    sit.box((-.11, .055, -.45), (.16, .11, .27), (42, 40, 46))  # ban chan
    sit.box((.11, .055, -.45), (.16, .11, .27), (42, 40, 46))
    sit.box((0, .89, .01), (.44, .60, .25), shirt)              # than
    sit.box((-.27, .90, .02), (.11, .44, .12), shirt)           # canh tay
    sit.box((.27, .90, .02), (.11, .44, .12), shirt)
    sit.box((-.24, .76, -.26), (.11, .12, .44), shirt)          # cang tay vuon ra ban
    sit.box((.24, .76, -.26), (.11, .12, .44), shirt)
    sit.box((-.22, .76, -.50), (.10, .09, .14), skin)           # ban tay
    sit.box((.22, .76, -.50), (.10, .09, .14), skin)

    head = Mesh()
    head.box((0, .00, 0), (.13, .10, .13), skin)          # co
    head.box((0, .18, 0), (.23, .27, .23), skin)          # dau
    head.box((0, .335, -.01), (.245, .075, .245), hair)   # toc
    zf = -.121                                            # mat phang truoc mat

    def flat(x, y, w, h, c, z=zf):
        head.quad((x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z),
                  (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z), c)

    flat(-.052, .232, .050, .032, (24, 21, 26))           # mat trai
    flat(.052, .232, .050, .032, (24, 21, 26))            # mat phai
    flat(-.054, .279, .060, .013, hair)                   # long may
    flat(.054, .279, .060, .013, hair)
    flat(0, .186, .024, .030, skin_d, zf + .002)          # mui

    mouth0 = Mesh()                                        # ngam
    mouth0.quad((-.036, .119, zf), (.036, .119, zf),
                (.036, .132, zf), (-.036, .132, zf), (112, 62, 62))
    mouth1 = Mesh()                                        # ha mieng
    mouth1.quad((-.031, .098, zf), (.031, .098, zf),
                (.031, .143, zf), (-.031, .143, zf), (46, 22, 26))
    import copy
    return {'b': body, 'bs': sit, 'h': head, 'm0': mouth0, 'm1': mouth1,
            'legL': leg, 'legR': copy.deepcopy(leg),
            'armL': arm, 'armR': copy.deepcopy(arm)}


NECK_Y = 1.47      # khop co khi dung
NECK_SIT = 1.19    # khop co khi ngoi
HIP = (0.12, 0.80, 0.00)     # khop hong
SHO = (0.28, 1.395, 0.02)    # khop vai
EYE_Y = 1.66       # tam mat, dung de tinh goc ngua co
CLOCK_PT = (1.75, 2.02, -4.95)


# ------------------------------------------------------------ collision
BLOCK = [
    (-1.22, 1.22, -1.65, -0.15),    # ban
    (-1.80, -1.20, -1.30, -0.70),   # ghe trai
    (1.20, 1.80, -1.30, -0.70),     # ghe phai
    (-0.10, 0.50, -2.40, -1.90),    # ghe truoc
    (-3.20, -1.40, -5.00, -4.55),   # ke tivi
    (-8.30, -6.70, -2.95, -0.75),   # giuong
    (-9.40, -8.45, 1.20, 1.80),     # tu
]

LR_ROOMS = [
    (-4.00, 4.00, -5.00, 5.00),     # phong khach
    (-9.40, -4.00, -3.20, 2.00),    # phong ngu
    (-4.20, -3.80, -1.05, 0.65),    # loi cua
]
PAD = 0.30


def can_stand(x, z):
    ok = False
    for (x0, x1, z0, z1) in LR_ROOMS:
        if x0 + PAD <= x <= x1 - PAD and z0 + PAD <= z <= z1 - PAD:
            ok = True
            break
    if not ok:
        # cho phep dung giua loi cua (hep hon PAD)
        for (x0, x1, z0, z1) in LR_ROOMS[2:]:
            if x0 - .25 <= x <= x1 + .25 and z0 + .18 <= z <= z1 - .18:
                ok = True
    if not ok:
        return False
    for (x0, x1, z0, z1) in BLOCK:
        if x0 - PAD < x < x1 + PAD and z0 - PAD < z < z1 + PAD:
            return False
    return True


def build_world():
    house = build_house_lr()
    party, (tx, tz) = build_party_room()
    nodes = {}
    nodes['house'] = Node(house)
    nodes['party'] = Node(party)
    nodes['decor'] = Node(build_decor())
    nodes['clock'] = Node(build_clock(22, 0))
    nodes['switch'] = Node(build_switch())
    nodes['lamp'] = Node(build_ceil_lamp())
    nodes['bedroom'] = Node(build_bedroom())
    nodes['candles'] = Node(build_candles(tx, tz))
    nodes['flames'] = Node(build_flames(tx, tz))
    nodes['door'] = Node(build_door_out(), pos=(DOOR_OUT[0], 0, LR['z1']), yaw=0.0)
    for i in range(3):
        for k, mesh in build_person(i).items():
            nodes[f'p{i}{k}'] = Node(mesh)
    return nodes, (tx, tz)


# =============================================================================
# 3. CHUONG 1    - hinh khoi cai vuc va can nha
# =============================================================================

# ----------------------------------------------------------------- mau
ROCK = (96, 82, 75)
ROCK_D = (64, 53, 50)
ROCK_L = (122, 105, 96)
BLOOD = (74, 14, 16)
BLOOD_D = (48, 8, 11)
BONE = (196, 188, 168)
EM_BONE = 0.42      # xuong tu phat sang mo -> nhin thay duong trong bong toi
BONE_D = (150, 142, 124)


# ----------------------------------------------------------------- gore
def add_skull(m, x, y, z, s=1.0, yaw=0.0, em=0.0):
    h = Mesh()
    h.box((0, .09 * s, 0), (.17 * s, .18 * s, .19 * s), BONE, em=em)
    h.box((0, -.02 * s, .02 * s), (.13 * s, .07 * s, .15 * s), BONE_D, em=em)
    for dx in (-.045, .045):
        h.quad((dx * s - .028 * s, .09 * s, -.096 * s), (dx * s + .028 * s, .09 * s, -.096 * s),
               (dx * s + .028 * s, .135 * s, -.096 * s), (dx * s - .028 * s, .135 * s, -.096 * s),
               (12, 10, 12))
    h.quad((-.018 * s, .02 * s, -.096 * s), (.018 * s, .02 * s, -.096 * s),
           (.018 * s, .055 * s, -.096 * s), (-.018 * s, .055 * s, -.096 * s), (14, 11, 12))
    m.extend(h, (x, y, z), yaw)


def add_bone(m, x, y, z, length=.5, yaw=0.0, s=1.0, em=0.0):
    b = Mesh()
    b.box((0, 0, 0), (length, .045 * s, .045 * s), BONE, em=em)
    b.box((-length / 2, 0, 0), (.07 * s, .08 * s, .08 * s), BONE_D, em=em)
    b.box((length / 2, 0, 0), (.07 * s, .08 * s, .08 * s), BONE_D, em=em)
    m.extend(b, (x, y, z), yaw)


def add_blood(m, x, y, z, r=.6, col=BLOOD):
    rng = np.random.default_rng(int(abs(x * 97 + z * 131)) % 9999)
    n = 7
    pts = []
    for i in range(n):
        a = 2 * np.pi * i / n
        rr = r * (0.55 + 0.75 * rng.random())
        pts.append((x + rr * np.cos(a), y, z + rr * np.sin(a)))
    for i in range(n):
        m.tri((x, y, z), pts[i], pts[(i + 1) % n], col)


def add_ribcage(m, x, y, z, yaw=0.0, em=0.0):
    r = Mesh()
    r.box((0, .02, 0), (.06, .06, .7), BONE_D, em=em)
    for i in range(5):
        zz = -.28 + i * .14
        r.box((0, .16, zz), (.42, .035, .035), BONE, em=em)
        r.box((-.2, .09, zz), (.035, .16, .035), BONE, em=em)
        r.box((.2, .09, zz), (.035, .16, .035), BONE, em=em)
    m.extend(r, (x, y, z), yaw)


# ================================================================= VUC
PILLARS = [                      # (x, z, kich thuoc, cao mat tren)
    (0.0, 2.0, 2.1, -0.10),
    (-1.3, -1.3, 2.1, 0.15),
    (1.2, -4.6, 2.1, -0.20),
    (-1.1, -7.9, 2.1, 0.10),
    (1.3, -11.2, 2.1, -0.10),
    (-1.0, -14.5, 2.1, 0.05),    # cot cuoi: se truot sang x = +2.2
]
TRICK_X = 2.2
LEDGE_A = (-5.0, 5.0, 5.0, 13.0, 0.0)       # bo xuat phat
LEDGE_B = (-6.0, 6.0, -21.5, -17.2, 0.0)    # bo ben kia


def _rock_block(m, x0, x1, z0, z1, top, depth=5.0, col=ROCK):
    """Khoi da: mat tren + 4 vach xuong duoi."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    m.grid_quad((x0, top, z0), (x1, top, z0), (x1, top, z1), (x0, top, z1),
                col, max(1, int((x1 - x0) / 2.2)), max(1, int((z1 - z0) / 2.2)),
                checker=ROCK_D)
    for (ax, az, bx, bz) in ((x0, z0, x1, z0), (x1, z0, x1, z1),
                             (x1, z1, x0, z1), (x0, z1, x0, z0)):
        m.quad((ax, top, az), (bx, top, bz), (bx, top - depth, bz), (ax, top - depth, az),
               ROCK_D)
    return cx, cz


def build_statue():
    """Tuong than canh vuc: be da, ao choang, vuong mien nhon,
    mat do phat sang, om mot bat lua truoc bung. Quay mat ve -Z."""
    ST, ST_D, ST_L = (84, 78, 70), (58, 54, 49), (104, 97, 87)
    m = Mesh()
    m.box((0, .30, 0), (2.30, .60, 2.30), ST_D)              # be
    m.box((0, .74, 0), (1.95, .28, 1.95), ST)
    m.box((0, 1.60, 0), (1.50, 1.44, 1.24), ST)              # ao choang xoe
    m.box((0, 2.50, 0), (1.18, .50, 1.02), ST_L)
    m.box((0, 3.08, 0), (1.26, .78, .96), ST)                # than tren
    m.box((-.74, 2.98, -.18), (.26, .98, .30), ST_D)         # hai canh tay
    m.box((.74, 2.98, -.18), (.26, .98, .30), ST_D)
    m.box((-.42, 2.60, -.48), (.44, .24, .42), ST_D)         # ban tay nang bat
    m.box((.42, 2.60, -.48), (.44, .24, .42), ST_D)
    m.box((0, 3.74, -.02), (.64, .60, .62), ST_L)            # dau
    m.box((0, 4.14, -.02), (.78, .24, .76), ST)              # vanh mu
    for dx, hh in ((-.27, .44), (0.0, .66), (.27, .44)):
        m.box((dx, 4.26 + hh / 2, -.02), (.17, hh, .17), ST_L)   # vuong mien nhon
    for dx in (-.155, .155):                                  # mat do
        m.quad((dx - .095, 3.76, -.335), (dx + .095, 3.76, -.335),
               (dx + .095, 3.90, -.335), (dx - .095, 3.90, -.335), (232, 56, 40), em=1.6)
    m.quad((-.05, 3.56, -.335), (.05, 3.56, -.335),
           (.05, 3.70, -.335), (-.05, 3.70, -.335), (150, 30, 26), em=.8)
    m.cyl((0, 2.44, -.66), .36, .28, ST_D, segs=10, cap_col=ST)   # bat lua
    m.disc((0, 2.73, -.66), .31, (246, 104, 46), segs=10, em=1.8)
    for k in range(5):                                        # chu khac tren be
        m.quad((-.7 + k * .35, .38, -1.17), (-.7 + k * .35 + .20, .38, -1.17),
               (-.7 + k * .35 + .20, .50, -1.17), (-.7 + k * .35, .50, -1.17),
               (188, 44, 34), em=.9)
    return m


GATE_PT = (0.0, 0.0, -19.0)
GATE_W, GATE_H, GATE_T = 1.70, 4.00, 0.46


def build_gate():
    """Cong da ben bo kia, khac ki tu co sang do. Buoc vao la dich chuyen."""
    ST, ST_D = (76, 70, 64), (54, 50, 46)
    fr, gl = Mesh(), Mesh()
    w, h, t = GATE_W, GATE_H, GATE_T
    for sx in (-w, w):
        fr.box((sx, h / 2, 0), (.72, h, t), ST)
    fr.box((0, h + .38, 0), (2 * w + .72, .76, t + .12), ST)
    fr.box((0, h + .92, 0), (1.30, .42, t + .12), ST_D)
    fr.quad((-w + .36, .03, 0), (w - .36, .03, 0),
            (w - .36, h, 0), (-w + .36, h, 0), (9, 5, 7))     # long cong toi den
    zf = t / 2 + .014          # ki tu nam o MAT TRUOC (phia nguoi choi di toi)
    lz = (t + .12) / 2 + .014
    rng = np.random.default_rng(31)
    COL = (214, 42, 30)
    for sx in (-w, w):                                         # ki tu doc hai cot
        for k in range(8):
            y = .42 + k * .44
            for b in range(int(rng.integers(2, 4))):
                bw = float(rng.uniform(.07, .24))
                bh = float(rng.uniform(.035, .065))
                ox = float(rng.uniform(-.17, .17))
                oy = float(rng.uniform(-.10, .10))
                gl.quad((sx + ox - bw / 2, y + oy, zf), (sx + ox + bw / 2, y + oy, zf),
                        (sx + ox + bw / 2, y + oy + bh, zf), (sx + ox - bw / 2, y + oy + bh, zf),
                        COL, em=1.0)
    for k in range(9):                                         # ki tu tren xa ngang
        x = -1.55 + k * .39
        bw = float(rng.uniform(.10, .26))
        gl.quad((x - bw / 2, h + .22, lz), (x + bw / 2, h + .22, lz),
                (x + bw / 2, h + .32, lz), (x - bw / 2, h + .32, lz), COL, em=1.0)
        gl.quad((x - bw / 2, h + .46, lz), (x + bw / 2, h + .46, lz),
                (x + bw / 2, h + .54, lz), (x - bw / 2, h + .54, lz), COL, em=1.0)
    for k in range(6):                                         # vong tron trong long cong
        a = 2 * np.pi * k / 6
        gx, gy = 1.05 * np.cos(a), 2.1 + 1.05 * np.sin(a)
        gl.quad((gx - .10, gy - .04, .016), (gx + .10, gy - .04, .016),
                (gx + .10, gy + .04, .016), (gx - .10, gy + .04, .016), COL, em=1.0)
    return fr, gl


def _scale_mesh(m, k):
    """Ban sao cua mesh, phong to / thu nho k lan quanh goc toa do."""
    out = Mesh()
    for t, c, e, d in zip(m.tris, m.cols, m.ems, m.dac):
        out.tri(*[tuple(float(x) * k for x in v) for v in t], c, e, d)
    return out


def build_chasm(bridge=False, tuong_sau=True):
    """bridge=True: lan quay lai, co con duong da thang tap, khoi nhay.
    tuong_sau=False: bo vach da sau cong (chuong 3 dung lai con duong nay,
    o do sau bo ben kia la cong trang cua tien phong)."""
    nodes, platforms = {}, []
    m = Mesh()

    # bo xuat phat + bo ben kia
    for (x0, x1, z0, z1, top) in (LEDGE_A, LEDGE_B):
        _rock_block(m, x0, x1, z0, z1, top, depth=9.0)
        platforms.append((x0, x1, z0, z1, top))

    # vach da hai ben cho co cam giac hep
    VACH = (34, 27, 26)
    for sx in (-11.5, 11.5):
        m.grid_quad((sx, 8.0, 14.0), (sx, 8.0, -23.0), (sx, -10.0, -23.0), (sx, -10.0, 14.0),
                    VACH, 6, 3)
    if tuong_sau:
        m.grid_quad((-11.5, 8.0, -23.0), (11.5, 8.0, -23.0), (11.5, -10.0, -23.0),
                    (-11.5, -10.0, -23.0), VACH, 5, 3)
    m.grid_quad((-11.5, 8.0, 14.5), (11.5, 8.0, 14.5), (11.5, -10.0, 14.5),
                (-11.5, -10.0, 14.5), VACH, 5, 3)

    # xuong + mau tren hai bo
    rng = np.random.default_rng(3)
    for _ in range(16):
        x = float(rng.uniform(-4.5, 4.5))
        z = float(rng.uniform(5.4, 12.6))
        add_bone(m, x, 0.03, z, float(rng.uniform(.3, .62)), float(rng.uniform(0, 3.14)), em=EM_BONE)
    for _ in range(6):
        add_skull(m, float(rng.uniform(-4.3, 4.3)), 0.09, float(rng.uniform(5.5, 12.4)),
                  1.0, float(rng.uniform(0, 6.28)), em=EM_BONE)
    for _ in range(9):
        add_blood(m, float(rng.uniform(-4.6, 4.6)), 0.012, float(rng.uniform(5.2, 12.8)),
                  float(rng.uniform(.35, .95)))
    add_ribcage(m, 2.6, 0.03, 9.4, 0.7, em=EM_BONE)
    add_ribcage(m, -3.1, 0.03, 6.8, 2.2, em=EM_BONE)
    for _ in range(10):
        add_bone(m, float(rng.uniform(-5.5, 5.5)), 0.03, float(rng.uniform(-21.0, -17.6)),
                 float(rng.uniform(.3, .6)), float(rng.uniform(0, 3.14)), em=EM_BONE)
    for _ in range(4):
        add_skull(m, float(rng.uniform(-5, 5)), 0.09, float(rng.uniform(-21.0, -17.6)),
                  1.0, float(rng.uniform(0, 6.28)), em=EM_BONE)
    for _ in range(6):
        add_blood(m, float(rng.uniform(-5.5, 5.5)), 0.012, float(rng.uniform(-21.2, -17.4)),
                  float(rng.uniform(.3, .9)))
    nodes['chasm'] = Node(m)

    # --- hai buc tuong than hai ben, quay mat vao giua
    st = build_statue()
    nodes['tuong_t'] = Node(st, pos=(-4.9, 0, -6.4), yaw=-np.pi / 2)
    nodes['tuong_p'] = Node(st, pos=(4.9, 0, -6.4), yaw=np.pi / 2)

    # --- cong co ben bo kia
    fr, gl = build_gate()
    nodes['cong'] = Node(fr, pos=GATE_PT)
    nodes['conggl'] = Node(gl, pos=GATE_PT)

    # --- tung cot da la mot Node rieng (cot cuoi phai truot duoc)
    for i, (x, z, s, top) in enumerate(PILLARS):
        pm = Mesh()
        _rock_block(pm, -s / 2, s / 2, -s / 2, s / 2, top, depth=7.0,
                    col=ROCK_L if i % 2 == 0 else ROCK)
        r2 = np.random.default_rng(10 + i)
        add_blood(pm, float(r2.uniform(-s / 3, s / 3)), top + .012,
                  float(r2.uniform(-s / 3, s / 3)), .3)
        for _ in range(3):
            add_bone(pm, float(r2.uniform(-s / 2.6, s / 2.6)), top + .03,
                     float(r2.uniform(-s / 2.6, s / 2.6)), float(r2.uniform(.26, .5)),
                     float(r2.uniform(0, 3.14)), em=EM_BONE)
        if i in (1, 4):
            add_skull(pm, float(r2.uniform(-s / 3, s / 3)), top + .09,
                      float(r2.uniform(-s / 3, s / 3)), 1.0, float(r2.uniform(0, 6)),
                      em=EM_BONE)
        nodes[f'pil{i}'] = Node(pm, pos=(x, 0, z))
    # --- lan quay lai: mot con duong da lien mach bac qua vuc
    if bridge:
        for i in range(len(PILLARS)):
            nodes[f'pil{i}'].visible = False
            nodes[f'pil{i}']._gone = True
        bm = Mesh()
        bz0, bz1, bw = LEDGE_B[3] - .2, LEDGE_A[2] + .2, 1.75
        _rock_block(bm, -bw, bw, bz0, bz1, -0.02, depth=6.0, col=ROCK_L)
        r3 = np.random.default_rng(99)
        for i in range(16):                      # lan can hai ben
            z = bz0 + (bz1 - bz0) * (i + .5) / 16
            for sx in (-1, 1):
                bm.box((sx * (bw - .12), .34, z), (.14, .72, .14), ROCK_D)
        for i in range(9):
            z = bz0 + (bz1 - bz0) * (i + .5) / 9
            add_blood(bm, float(r3.uniform(-bw + .4, bw - .4)), .005, z,
                      float(r3.uniform(.25, .6)))
            if i % 3 == 0:
                add_bone(bm, float(r3.uniform(-bw + .4, bw - .4)), .03, z,
                         float(r3.uniform(.3, .55)), float(r3.uniform(0, 3.14)), em=EM_BONE)
        nodes['cau'] = Node(bm)
        platforms.append((-bw, bw, bz0, bz1, -0.02))
    # nam san duoi dat o goc trong cung ben trai cua bo xuat phat
    return dict(nodes=nodes, platforms=platforms, blockers=[],
                spawn=(-4.25, 0.0, 12.05))


def pillar_rect(i, x):
    """Hinh chu nhat mat tren cua cot i khi no dang o toa do x."""
    _, z, s, top = PILLARS[i]
    return (x - s / 2, x + s / 2, z - s / 2, z + s / 2, top)


# ================================================================= CAN NHA
W_IN = (134, 124, 112)      # tuong trong
W_OUT = (96, 90, 84)        # tuong ngoai
FLOOR_H = (92, 74, 58)
FLOOR_H2 = (78, 62, 48)
TILE = (150, 148, 142)
TILE2 = (126, 126, 122)
YARD = (54, 58, 46)
YARD2 = (46, 50, 40)
WOOD = (104, 74, 48)
WOOD_D = (72, 50, 32)
METAL = (104, 106, 112)
WHITE = (198, 196, 190)
RUST = (118, 72, 44)

WALL_H = 3.20              # tran tang 1 (truoc 2.70: nhay len la dau xuyen tran)
DOOR_H = 2.05
HOUSE = dict(x0=-22.0, x1=-2.0, z0=-7.0, z1=7.0)      # nha moi 20 x 14 m (truoc 12 x 12)
YARD_R = dict(x0=-24.5, x1=8.0, z0=-9.5, z1=9.5)
GATE_Z = (0.6, 2.3)
# Mat bang tang 1 (nhin tu tren xuong, bac o tren):
#   | SANH CAU THANG | BEP (ban an) | PHONG KHACH |
#   |---------------- HANH LANG 2.4 m ------------- cua truoc (tuong dong)
#   | PHONG NGU      | LAM VIEC     | PHONG TAM   |
CUA_TRUOC = -0.6                           # cua truoc o tuong dong, z -0.6..0.6
HL = (-1.2, 1.2)                           # hanh lang chay doc giua nha
CUA_BAC = [(-19.2, -18.2), (-12.6, -11.4), (-6.0, -4.8)]   # cua tu hanh lang vao 3 phong phia bac
CUA_NAM = [(-17.8, -16.8), (-10.0, -9.0), (-4.6, -3.6)]    # cua vao 3 phong phia nam
ROOMS = {                                  # ten: (x0,x1,z0,z1)
    'hanhlang': (-22.0, -2.0, -1.2, 1.2),
    'sanh':     (-22.0, -15.0, 1.2, 7.0),
    'bep':      (-15.0, -9.0, 1.2, 7.0),
    'khach':    (-9.0, -2.0, 1.2, 7.0),
    'ngu':      (-22.0, -13.0, -7.0, -1.2),
    'lamviec':  (-13.0, -6.0, -7.0, -1.2),
    'tam':      (-6.0, -2.0, -7.0, -1.2),
}
ROOM_TEN = {'hanhlang': 'Hành lang', 'sanh': 'Sảnh cầu thang',
            'khach': 'Phòng khách', 'bep': 'Bếp', 'tam': 'Phòng tắm',
            'lamviec': 'Phòng làm việc', 'ngu': 'Phòng ngủ', 'san': 'Sân'}
# ---------------- tang 2 ----------------
FLOOR2_Y = 3.35            # cao do mat san tang 2
WALL_H2 = 3.00             # tuong tang 2 cao bao nhieu
ROOF_Y = FLOOR2_Y + WALL_H2
# Cau thang nam trong sanh, chay theo huong bac: chan thang o phia nam.
STAIR = dict(x0=-21.80, x1=-20.10, z_chan=1.60, z_dinh=5.70, bac=17)   # sat tuong tay sanh
LO2 = (-21.85, -20.05, 1.40, 6.00)    # lo thung tren san tang 2 (x0,x1,z0,z1)
ROOMS2 = {                                 # ten: (x0,x1,z0,z1)
    'g2_sanh': (-22.0, -15.0, 1.2, 7.0),
    'g2_hanh': (-22.0, -2.0, -1.2, 1.2),
    'g2_ngu':  (-9.0, -2.0, 1.2, 7.0),
    'g2_gac':  (-15.0, -9.0, 1.2, 7.0),
    'g2_kho':  (-6.0, -2.0, -7.0, -1.2),
    'g2_trong': (-13.0, -6.0, -7.0, -1.2),
    'g2_ngu2': (-22.0, -13.0, -7.0, -1.2),
}
ROOM_TEN2 = {'g2_sanh': 'Sảnh trên', 'g2_hanh': 'Hành lang trên',
             'g2_ngu': 'Phòng ngủ trên', 'g2_gac': 'Gác xép',
             'g2_kho': 'Buồng kho', 'g2_trong': 'Phòng trống',
             'g2_ngu2': 'Phòng ngủ sau'}

HOUSE_SPAWN = (-2.60, 0.0, 0.20)
# cho dat con mat tren canh cong o san (x hoi loi ra phia san cho de thay)
CONG_K = (GATE_Z[1] - GATE_Z[0]) / (2 * (GATE_W - .36))   # cong da o san nho hon cong o vuc
CONG_MAT_P = (YARD_R['x1'] - .10, 2.1 * CONG_K, (GATE_Z[0] + GATE_Z[1]) / 2)


def _wx(m, blk, x, z0, z1, gap=None, col=W_IN, h=WALL_H):
    segs = [(z0, z1)] if gap is None else [(z0, gap[0]), (gap[1], z1)]
    for a, b in segs:
        if b - a > 0.02:
            m.grid_quad((x, 0, a), (x, 0, b), (x, h, b), (x, h, a), col,
                        max(1, min(6, int(round((b - a) / 1.95)))), 2)
            blk.append((x - .07, x + .07, a, b, 0.0, h))
    if gap:
        m.grid_quad((x, DOOR_H, gap[0]), (x, DOOR_H, gap[1]),
                    (x, h, gap[1]), (x, h, gap[0]), col, 1, 1)


def _wz(m, blk, z, x0, x1, gap=None, col=W_IN, h=WALL_H):
    segs = [(x0, x1)] if gap is None else [(x0, gap[0]), (gap[1], x1)]
    for a, b in segs:
        if b - a > 0.02:
            m.grid_quad((a, 0, z), (b, 0, z), (b, h, z), (a, h, z), col,
                        max(1, min(6, int(round((b - a) / 1.95)))), 2)
            blk.append((a, b, z - .07, z + .07, 0.0, h))
    if gap:
        m.grid_quad((gap[0], DOOR_H, z), (gap[1], DOOR_H, z),
                    (gap[1], h, z), (gap[0], h, z), col, 1, 1)


def _wx2(m, blk, x, z0, z1, y0, y1, gap=None, col=W_IN):
    """Nhu _wx nhung tuong bat dau tu do cao y0 - dung cho tang 2."""
    segs = [(z0, z1)] if gap is None else [(z0, gap[0]), (gap[1], z1)]
    for a, b in segs:
        if b - a > 0.02:
            m.grid_quad((x, y0, a), (x, y0, b), (x, y1, b), (x, y1, a), col,
                        max(1, min(6, int(round((b - a) / 1.95)))), 2)
            blk.append((x - .07, x + .07, a, b, y0, y1))
    if gap and y0 + DOOR_H < y1:
        m.grid_quad((x, y0 + DOOR_H, gap[0]), (x, y0 + DOOR_H, gap[1]),
                    (x, y1, gap[1]), (x, y1, gap[0]), col, 1, 1)


def _wz2(m, blk, z, x0, x1, y0, y1, gap=None, col=W_IN):
    segs = [(x0, x1)] if gap is None else [(x0, gap[0]), (gap[1], x1)]
    for a, b in segs:
        if b - a > 0.02:
            m.grid_quad((a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), col,
                        max(1, min(6, int(round((b - a) / 1.95)))), 2)
            blk.append((a, b, z - .07, z + .07, y0, y1))
    if gap and y0 + DOOR_H < y1:
        m.grid_quad((gap[0], y0 + DOOR_H, z), (gap[1], y0 + DOOR_H, z),
                    (gap[1], y1, z), (gap[0], y1, z), col, 1, 1)


KHUNG_CS = (70, 56, 42)       # khung cua so go


def _tuong_ngoai(m, blk, truc, c, a, b, y0, y1, cua=None, cs=(), col=W_OUT):
    """Tuong ngoai co o cua di (cua) va cac o cua so (cs).

    truc='x': tuong nam o x=c, chay theo z tu a->b. truc='z': tuong o z=c.
    cs: list (u0, u1, bau, dau) - bau/dau la do cao (tinh tu y0) cua mep
    duoi / mep tren o cua so. Cua so de trong (nhin ra ngoai duoc) nhung
    van chan nguoi, nen vat chan van la ca buc tuong."""
    def P(u, v):
        return (c, y0 + v, u) if truc == 'x' else (u, y0 + v, c)
    h = y1 - y0
    lo = list(cs)
    if cua:
        lo.append((cua[0], cua[1], 0.0, DOOR_H))
    moc = sorted({a, b} | {q for l in lo for q in (l[0], l[1])})
    for u0, u1 in zip(moc, moc[1:]):
        if u1 - u0 < .01:
            continue
        um = (u0 + u1) / 2
        o = next((l for l in lo if l[0] <= um <= l[1]), None)
        dai = [(0.0, h)] if o is None else [(0.0, o[2]), (o[3], h)]
        for v0, v1 in dai:
            if v1 - v0 > .01:
                m.grid_quad(P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), col,
                            max(1, min(4, int(round((u1 - u0) / 1.95)))), 1)
    # vat chan: ca buc tuong tru o cua di
    doan = [(a, b)] if not cua else [(a, cua[0]), (cua[1], b)]
    for u0, u1 in doan:
        if u1 - u0 > .02:
            blk.append((c - .07, c + .07, u0, u1, y0, y1) if truc == 'x'
                       else (u0, u1, c - .07, c + .07, y0, y1))
    # khung cua so: bau, lanh to, hai thanh dung, chu thap o giua
    for (u0, u1, vb, vd) in cs:
        def B(u, v, su, sv, sd):
            if truc == 'x':
                m.box((c, y0 + v, u), (sd, sv, su), KHUNG_CS)
            else:
                m.box((u, y0 + v, c), (su, sv, sd), KHUNG_CS)
        um, w = (u0 + u1) / 2, u1 - u0
        B(um, vb - .03, w + .16, .06, .30)          # bau cua so nho ra
        B(um, vd + .03, w + .12, .06, .18)
        for ue in (u0 - .03, u1 + .03):
            B(ue, (vb + vd) / 2, .06, vd - vb, .18)
        B(um, (vb + vd) / 2, .05, vd - vb, .06)     # chan song dung
        B(um, (vb + vd) / 2 + .1, w, .05, .06)      # chan song ngang


def _cay_thong(m, x, z, h, r, rng):
    """Cay thong: than go + ba tang tan hinh non sau mat."""
    m.box((x, h * .18, z), (.26, h * .36, .26), (40, 32, 26), em=.08)
    xanh = np.array((34, 58, 44), np.float32) * rng.uniform(.8, 1.15)
    for k in range(3):
        yb = h * (.22 + .24 * k)
        yt = yb + h * .42
        rk = r * (1.0 - .27 * k)
        n = 6
        for i in range(n):
            a0 = 2 * np.pi * i / n + k * .5
            a1 = 2 * np.pi * (i + 1) / n + k * .5
            sh = .75 + .25 * math.cos(a0 - 1.0)
            m.tri((x, yt, z), (x + rk * math.cos(a0), yb, z + rk * math.sin(a0)),
                  (x + rk * math.cos(a1), yb, z + rk * math.sin(a1)),
                  np.clip(xanh * sh, 0, 255), em=.10)


def _cay_chet(m, x, z, h, rng):
    """Cay chet tro canh, khong con la."""
    vo = (44, 40, 38)
    m.box((x, h / 2, z), (.24, h, .24), vo, em=.08)
    for i in range(3):
        a = rng.uniform(0, 2 * np.pi)
        y = h * rng.uniform(.45, .85)
        L = rng.uniform(.8, 1.5)
        dx, dz = math.cos(a), math.sin(a)
        p0 = (x, y, z)
        p1 = (x + dx * L, y + L * .7, z + dz * L)
        ox, oz = -dz * .06, dx * .06
        m.quad((p0[0] - ox, p0[1], p0[2] - oz), (p0[0] + ox, p0[1], p0[2] + oz),
               (p1[0] + ox, p1[1], p1[2] + oz), (p1[0] - ox, p1[1], p1[2] - oz), vo, em=.08)
        m.quad((p0[0], p0[1] - .06, p0[2]), (p0[0], p0[1] + .06, p0[2]),
               (p1[0], p1[1] + .04, p1[2]), (p1[0], p1[1] - .04, p1[2]), vo, em=.08)


def _bui(m, x, z, r):
    m.box((x, r * .45, z), (r * 1.6, r * .9, r * 1.4), (30, 44, 30))
    m.box((x + r * .2, r * .8, z - r * .1), (r * 1.1, r * .6, r * 1.0), (36, 52, 34))


def build_rung(nodes, blockers):
    """Nha nam giua rung: dat rung ngoai hang rao, cay thong + cay chet moc
    day xung quanh, chua mot loi mon tu cong san di vao rung."""
    Y = YARD_R
    X0, X1, Z0, Z1 = -58.0, 40.0, -42.0, 42.0
    DAT, DAT2 = (36, 40, 30), (31, 35, 26)
    dm = Mesh()
    for (a, b, c, d) in ((X0, X1, Y['z1'], Z1), (X0, X1, Z0, Y['z0']),
                         (X0, Y['x0'], Y['z0'], Y['z1']), (Y['x1'], X1, Y['z0'], Y['z1'])):
        dm.grid_quad((a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d), DAT,
                     max(2, int((b - a) / 9)), max(2, int((d - c) / 9)), checker=DAT2)
    gz = (GATE_Z[0] + GATE_Z[1]) / 2           # loi mon dat ra khoi cong
    dm.quad((Y['x1'], .01, gz - .9), (X1, .01, gz - 1.6), (X1, .01, gz + 1.6),
            (Y['x1'], .01, gz + .9), (44, 38, 30))
    nodes['rung_dat'] = Node(dm)

    rng = np.random.RandomState(1818)
    pts = []
    for _ in range(4000):
        if len(pts) >= 170:
            break
        x = rng.uniform(X0 + 4, X1 - 4)
        z = rng.uniform(Z0 + 4, Z1 - 4)
        if Y['x0'] - 1.4 < x < Y['x1'] + 1.4 and Y['z0'] - 1.4 < z < Y['z1'] + 1.4:
            continue
        if x > Y['x1'] and abs(z - gz) < 3.2:           # chua loi mon
            continue
        # gan nha thi day, xa thi thua (dang nao suong cung nuot het)
        dx = max(Y['x0'] - x, 0, x - Y['x1'])
        dz = max(Y['z0'] - z, 0, z - Y['z1'])
        if rng.uniform() < min(1.0, math.hypot(dx, dz) / 34.0):
            continue
        if any((x - px) ** 2 + (z - pz) ** 2 < 2.4 ** 2 for px, pz in pts):
            continue
        pts.append((x, z))
    nhom = {}
    for (x, z) in pts:
        k = (int((x - X0) // 8), int((z - Z0) // 8))
        mm = nhom.setdefault(k, Mesh())
        if rng.uniform() < .78:
            _cay_thong(mm, x, z, rng.uniform(6.5, 11.0), rng.uniform(1.4, 2.2), rng)
        else:
            _cay_chet(mm, x, z, rng.uniform(4.0, 6.5), rng)
    for k, mm in nhom.items():
        nodes[f'rung_{k[0]}_{k[1]}'] = Node(mm)

    # vai cay, bui, goc cay trong san truoc
    sm = Mesh()
    for (x, z, h) in ((5.2, -7.6, 7.5), (6.6, 7.4, 8.5), (-0.6, -8.4, 6.8)):
        _cay_thong(sm, x, z, h, 1.5, rng)
        blockers.append((x - .2, x + .2, z - .2, z + .2, 0.0, 3.0))
    _cay_chet(sm, 2.2, 8.2, 5.0, rng)
    blockers.append((2.0, 2.4, 8.0, 8.4, 0.0, 3.0))
    for (x, z) in ((-1.45, 3.6), (-1.45, 5.4), (-1.45, -3.6), (-1.45, -5.6)):
        _bui(sm, x, z, .45)
        blockers.append((x - .3, x + .3, z - .3, z + .3, 0.0, .8))
    sm.cyl((3.4, 0, -5.4), .38, .42, (62, 48, 36), segs=8, cap_col=(110, 90, 66))   # goc cay
    blockers.append((3.1, 3.7, -5.7, -5.1, 0.0, .42))
    for (x, z, r) in ((4.4, 5.2, .32), (-0.9, 8.6, .4), (6.8, -4.6, .28)):
        sm.box((x, r * .4, z), (r * 1.6, r * .8, r * 1.3), (70, 68, 66))
    nodes['san_cay'] = Node(sm)


def _quad_lo(m, x0, x1, z0, z1, y, lo, col, checker=None):
    """Tam san (hoac tran) co duc san mot cai lo chu nhat o giua.

    Tra ve danh sach cac manh con lai de con dem di lam be dung chan."""
    hx0, hx1, hz0, hz1 = lo
    hx0, hx1 = max(x0, hx0), min(x1, hx1)
    hz0, hz1 = max(z0, hz0), min(z1, hz1)
    if hx1 <= hx0 or hz1 <= hz0:
        manh = [(x0, x1, z0, z1)]
    else:
        manh = [(x0, x1, z0, hz0), (x0, x1, hz1, z1),
                (x0, hx0, hz0, hz1), (hx1, x1, hz0, hz1)]
    out = []
    for (a, b, c, d) in manh:
        if b - a < .02 or d - c < .02:
            continue
        m.grid_quad((a, y, c), (b, y, c), (b, y, d), (a, y, d), col,
                    max(1, min(6, int((b - a) / 2.4) + 1)),
                    max(1, min(6, int((d - c) / 2.4) + 1)), checker=checker)
        out.append((a, b, c, d))
    return out


def _solid(m, blk, center, size, col, em=0.0, block=True, h_block=None, inset=0.07):
    m.box(center, size, col, em=em)
    if block:
        cx, cy, cz = center
        sx, sy, sz = size
        ix = max(0.02, sx / 2 - inset)
        iz = max(0.02, sz / 2 - inset)
        blk.append((cx - ix, cx + ix, cz - iz, cz + iz,
                    cy - sy / 2, h_block if h_block else cy + sy / 2))



def build_corpse(kind='nhoi'):
    """Xac nguoi. kind: 'nhoi' = bi nhet vao tu lanh, 'treo' = treo trong tu."""
    SK = (152, 140, 132)
    SK_D = (118, 106, 100)
    CLOTH = (70, 66, 74)
    BL = (84, 16, 18)
    m = Mesh()
    if kind == 'nhoi':                      # co quap, dau nga sang mot ben
        m.box((0, .30, 0), (.34, .40, .30), CLOTH)        # than
        m.box((0, .13, -.14), (.30, .16, .26), CLOTH)     # chan gap
        m.box((-.09, .05, -.26), (.12, .12, .22), SK_D)
        m.box((.09, .05, -.26), (.12, .12, .22), SK_D)
        m.box((-.20, .34, -.08), (.10, .26, .10), SK_D)   # tay thong
        m.box((.20, .30, -.10), (.10, .22, .10), SK_D)
        m.box((.06, .60, -.04), (.21, .24, .21), SK)      # dau nga
        m.box((.06, .715, -.05), (.215, .05, .215), (34, 30, 32))
        for dx in (-.04, .08):                             # mat mo trang dai
            m.quad((dx - .035, .615, -.148), (dx + .035, .615, -.148),
                   (dx + .035, .655, -.148), (dx - .035, .655, -.148), (206, 202, 196))
            m.quad((dx - .014, .622, -.150), (dx + .014, .622, -.150),
                   (dx + .014, .646, -.150), (dx - .014, .646, -.150), (18, 16, 18))
        m.quad((-.05, .545, -.148), (.05, .545, -.148),
               (.05, .585, -.148), (-.05, .585, -.148), (26, 10, 12))   # mom ha
        for (bx, by, bw, bh) in ((-.05, .16, .22, .22), (.08, .40, .16, .26)):
            m.quad((bx - bw / 2, by, -.152), (bx + bw / 2, by, -.152),
                   (bx + bw / 2, by + bh, -.152), (bx - bw / 2, by + bh, -.152), BL)
    else:                                    # treo lo lung, chan khong cham dat
        m.box((0, 1.00, 0), (.07, .55, .07), (46, 42, 40))  # day thung long
        m.box((0, .96, 0), (.14, .12, .14), SK_D)           # co
        m.box((0, 1.14, -.01), (.22, .26, .22), SK)         # dau nga ra sau
        m.box((0, 1.265, -.02), (.225, .05, .225), (36, 32, 34))
        for dx in (-.05, .05):
            m.quad((dx - .032, 1.145, -.116), (dx + .032, 1.145, -.116),
                   (dx + .032, 1.185, -.116), (dx - .032, 1.185, -.116), (206, 202, 196))
            m.quad((dx - .012, 1.152, -.118), (dx + .012, 1.152, -.118),
                   (dx + .012, 1.176, -.118), (dx - .012, 1.176, -.118), (18, 16, 18))
        m.quad((-.045, 1.055, -.116), (.045, 1.055, -.116),
               (.045, 1.105, -.116), (-.045, 1.105, -.116), (24, 9, 11))
        m.box((0, .60, 0), (.38, .62, .24), CLOTH)          # than
        m.box((-.24, .60, .02), (.10, .58, .11), SK_D)      # tay buong thong
        m.box((.24, .60, .02), (.10, .58, .11), SK_D)
        m.box((-.10, .16, 0), (.13, .64, .15), (58, 54, 60))  # chan
        m.box((.10, .16, 0), (.13, .64, .15), (58, 54, 60))
        m.box((-.10, -.14, .03), (.14, .09, .24), SK_D)
        m.box((.10, -.14, .03), (.14, .09, .24), SK_D)
        for (bx, by, bw, bh) in ((-.02, .45, .20, .30), (.10, .78, .13, .20)):
            m.quad((bx - bw / 2, by, -.124), (bx + bw / 2, by, -.124),
                   (bx + bw / 2, by + bh, -.124), (bx - bw / 2, by + bh, -.124), BL)
    return m



# ============================================================ TAY NGUOI CHOI
# Cac mesh nay dung trong HE TOA DO CAMERA: -Z la huong nhin, +X phai, +Y len.
SKIN_P = (198, 158, 124)
SKIN_PD = (168, 130, 100)
SLEEVE = (58, 62, 74)


EM_VM = 0.40        # tay tu sang nhe de luon nhin thay trong bong toi
VM_X = 0.175        # tay cach tam man hinh bao nhieu


def _forearm(m, x, y, z, col=SLEEVE):
    m.box((x, y, z), (.088, .088, .30), col, em=EM_VM * .8)
    m.box((x, y + .004, z - .178), (.098, .098, .075), SKIN_P, em=EM_VM)


def vm_torch(side=-1):
    """Ban tay cam den pin. side=-1 tay trai, +1 tay phai."""
    m = Mesh()
    x = VM_X * side
    _forearm(m, x, -.196, -.355)
    m.box((x, -.180, -.487), (.106, .108, .120), SKIN_P, em=EM_VM)
    for i in range(3):
        m.box((x - .040 * side, -.140, -.515 + i * .036),
              (.032, .028, .032), SKIN_PD, em=EM_VM)
    m.box((x, -.168, -.625), (.070, .070, .215), (44, 46, 52), em=EM_VM * .72)
    m.box((x, -.168, -.750), (.088, .088, .048), (116, 114, 110), em=EM_VM * .72)
    return m


def vm_torch_lens(side=-1):
    m = Mesh()
    x = VM_X * side
    m.quad((x - .038, -.206, -.776), (x + .038, -.206, -.776),
           (x + .038, -.130, -.776), (x - .038, -.130, -.776),
           (255, 246, 206), em=1.9)
    return m


def vm_gun(side=1):
    """Ban tay cam sung."""
    m = Mesh()
    x = VM_X * side
    _forearm(m, x, -.226, -.355)
    m.box((x, -.212, -.487), (.106, .116, .120), SKIN_P, em=EM_VM)
    for i in range(3):
        m.box((x + .040 * side, -.172, -.515 + i * .036),
              (.032, .028, .032), SKIN_PD, em=EM_VM)
    m.box((x, -.240, -.492), (.062, .140, .090), (38, 38, 42), em=EM_VM * .72)
    m.box((x, -.154, -.585), (.064, .072, .255), (62, 62, 68), em=EM_VM * .72)
    m.box((x, -.126, -.620), (.047, .030, .205), (88, 88, 94), em=EM_VM * .72)
    m.box((x, -.154, -.722), (.040, .040, .060), (34, 34, 38), em=EM_VM * .72)
    m.box((x, -.112, -.700), (.015, .018, .018), (170, 168, 160), em=EM_VM * .72)
    return m


def vm_bang_dan(side=1):
    """Bang dan roi ra / lap vao, de nhin thay hanh dong nap dan."""
    m = Mesh()
    x = VM_X * side
    # Dat hoi cao va hoi lech vao trong so voi bao dan that, de no nam trong
    # khung hinh. Dung chuan thi no khuat han duoi mep man hinh, khong thay gi.
    x -= .022 * side
    m.box((x, -.216, -.470), (.050, .084, .074), (34, 34, 38), em=EM_VM * .90)
    m.box((x, -.172, -.470), (.054, .016, .078), (72, 70, 74), em=EM_VM * .90)
    m.box((x, -.260, -.470), (.054, .014, .078), (50, 48, 52), em=EM_VM * .90)
    # vai dau dan vang he ra o mieng bang
    for i in (-1, 1):
        m.box((x + .012 * i, -.178, -.470), (.010, .010, .028),
              (196, 164, 80), em=EM_VM * 1.25)
    return m


def vm_muzzle(side=1):
    m = Mesh()
    x, y, z = VM_X * side, -.154, -.760
    for r, c in ((.028, (255, 236, 160)), (.050, (255, 162, 52))):
        m.quad((x - r, y - r, z), (x + r, y - r, z),
               (x + r, y + r, z), (x - r, y + r, z), c, em=2.2)
    m.box((x, y, z - .035), (.022, .022, .07), (255, 206, 110), em=2.0)
    return m


def build_viewmodel():
    """Moi mon do co ban cho ca hai tay."""
    out = {}
    for tag, side in (('L', -1), ('R', 1)):
        out['den_' + tag] = vm_torch(side)
        out['lens_' + tag] = vm_torch_lens(side)
        out['sung_' + tag] = vm_gun(side)
        out['chop_' + tag] = vm_muzzle(side)
        out['bang_' + tag] = vm_bang_dan(side)
    return out


def build_blood_bit():
    m = Mesh()
    m.box((0, 0, 0), (.075, .075, .075), (96, 14, 16))
    return m


def build_blood_splat():
    m = Mesh()
    m.quad((-.17, 0, -.17), (.17, 0, -.17), (.17, 0, .17), (-.17, 0, .17), (74, 11, 13))
    m.quad((-.26, 0, -.07), (.26, 0, -.07), (.26, 0, .07), (-.26, 0, .07), (62, 9, 11))
    return m


def build_safe_door():
    """Canh ket sat, ban le ben trai (goc toa do = ban le)."""
    m = Mesh()
    m.box((.33, .42, 0), (.66, .80, .05), (82, 84, 90))
    m.box((.33, .42, -.035), (.56, .70, .02), (62, 64, 70))
    m.cyl((.46, .38, -.055), .075, .05, (178, 170, 120), segs=8)      # num vung
    m.box((.58, .42, -.055), (.05, .22, .05), (150, 146, 120))        # tay nam
    for i in range(3):
        m.box((.20 + i * .055, .60, -.052), (.045, .045, .02),
              (210, 190, 110), em=.55)
    return m


def m_pistol():
    m = Mesh()
    m.box((0, .055, 0), (.055, .11, .075), (40, 40, 44))
    m.box((0, .12, -.09), (.058, .062, .24), (64, 64, 70))
    m.box((0, .145, -.12), (.042, .028, .19), (92, 92, 98))
    return m


def m_cuc_do():
    """Cuc do cong doi: mot cuc thit da gi do, do, tu phat sang nhe."""
    m = Mesh()
    m.box((0, .085, 0), (.090, .082, .090), (142, 20, 24), em=.70)
    m.box((0, .095, 0), (.062, .112, .062), (196, 32, 30), em=1.05)
    m.box((0, .080, 0), (.115, .052, .058), (172, 26, 26), em=.88)
    m.box((.035, .130, -.03), (.030, .030, .030), (226, 58, 44), em=1.25)
    m.disc((0, .004, 0), .17, (116, 12, 14), 12, em=.45)   # quang do hat ra san
    return m


def m_ammo():
    m = Mesh()
    m.box((0, .055, 0), (.20, .11, .13), (86, 76, 50))
    m.box((0, .112, 0), (.205, .012, .135), (62, 54, 36))
    for i in range(4):
        m.box((-.06 + i * .04, .13, 0), (.022, .05, .022), (188, 162, 92), em=.5)
    return m


def add_tranh(m, x, y, z, huong, w, h, kieu):
    """Treo mot buc tranh len tuong. (x,y,z) = tam tranh sat mat tuong,
    huong = mat tranh quay ve '+x' '-x' '+z' '-z'. kieu: chan_dung /
    trang_do / gia_dinh."""
    def P(u, v, off):
        if huong == '+z':
            return (x + u, y + v, z + off)
        if huong == '-z':
            return (x - u, y + v, z - off)
        if huong == '+x':
            return (x + off, y + v, z - u)
        return (x - off, y + v, z + u)

    def o(u0, v0, u1, v1, col, off, em=0.0):
        m.quad(P(u0, v0, off), P(u1, v0, off), P(u1, v1, off), P(u0, v1, off), col, em=em)

    def tron(cu, cv, r, col, off, em=0.0, n=12, ry=None):
        ry = r if ry is None else ry
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            m.tri(P(cu, cv, off), P(cu + r * math.cos(a0), cv + ry * math.sin(a0), off),
                  P(cu + r * math.cos(a1), cv + ry * math.sin(a1), off), col, em=em)

    hw, hh, b = w / 2, h / 2, .07
    KHUNG = (62, 40, 22)
    o(-hw - b, -hh - b, hw + b, hh + b, KHUNG, .015)           # khung
    o(-hw - b, hh, hw + b, hh + b, (92, 64, 36), .03)           # canh tren sang hon
    if kieu == 'chan_dung':                     # nguoi khong mat, hai mat do
        o(-hw, -hh, hw, hh, (44, 30, 26), .03)
        tron(0, -hh * .55, hw * .78, (16, 12, 12), .04, ry=hh * .42)   # vai
        tron(0, hh * .12, hw * .36, (20, 14, 14), .045, ry=hh * .30)   # dau
        for du in (-.07, .07):
            o(du - .025, hh * .16, du + .025, hh * .16 + .025, (210, 24, 20), .05, em=1.0)
    elif kieu == 'trang_do':                    # dem, trang do, doi den
        for i in range(4):
            c = 14 + i * 9
            o(-hw, -hh + h * i / 4, hw, -hh + h * (i + 1) / 4, (c, c - 4, c + 6), .03)
        tron(hw * .38, hh * .45, hh * .22, (196, 40, 30), .04, em=.9)
        for i in range(5):
            u = -hw + w * (i + .5) / 5
            m.tri(P(u - hw * .32, -hh, .045), P(u + hw * .32, -hh, .045),
                  P(u, -hh + h * (.25 + .15 * ((i * 7) % 3)), .045), (8, 8, 10))
    else:                                       # anh gia dinh bi cao mat
        o(-hw, -hh, hw, hh, (170, 150, 116), .03)
        for i, du in enumerate((-hw * .55, 0, hw * .55)):
            sc = 1.0 if i != 1 else .7
            tron(du, -hh * .45, hw * .22 * sc, (64, 52, 44), .04, ry=hh * .32 * sc)
            tron(du, hh * .05 * sc, hw * .14 * sc, (64, 52, 44), .045, ry=hh * .2 * sc)
            for k in range(3):                  # vet cao do ngang mat
                vv = hh * (.0 + .06 * k) * sc
                o(du - hw * .17, vv, du + hw * .17, vv + .012, (150, 20, 18), .05, em=.3)


def build_den_ngu():
    """Den ngu de ban: de, than, chao den sang am."""
    m = Mesh()
    m.cyl((0, 0, 0), .07, .03, (70, 60, 50), segs=8, cap_col=(86, 74, 62))
    m.cyl((0, .03, 0), .015, .20, (90, 80, 70), segs=6)
    m.cyl((0, .20, 0), .11, .14, (236, 176, 96), segs=8, em=.95, cap_col=(255, 210, 130))
    return m


def build_house():
    """Can nha: tang 1 co hanh lang chay giua, cac phong mo ra hai ben,
    moi phong mot canh cua dong mo duoc. Cuoi hanh lang la sanh cau thang,
    cua sanh khoa - phai co chia moi len tang 2 duoc."""
    nodes, blockers, platforms, items, noisy = {}, [], [], [], []
    trong_tu = []          # do dang nam trong tu, mo tu ra moi nhat duoc
    cua = []               # cac canh cua dong mo duoc
    H, Y = HOUSE, YARD_R

    def chunk(name, build):
        mm = Mesh()
        build(mm)
        nodes[name] = Node(mm)

    # ================= SAN + NEN + TRAN =================
    nx, nz = 3, 3
    for i in range(nx):
        for j in range(nz):
            ax = Y['x0'] + (Y['x1'] - Y['x0']) * i / nx
            bx = Y['x0'] + (Y['x1'] - Y['x0']) * (i + 1) / nx
            az = Y['z0'] + (Y['z1'] - Y['z0']) * j / nz
            bz = Y['z0'] + (Y['z1'] - Y['z0']) * (j + 1) / nz
            chunk(f'san{i}{j}', lambda m, ax=ax, bx=bx, az=az, bz=bz:
                  m.grid_quad((ax, 0, az), (bx, 0, az), (bx, 0, bz), (ax, 0, bz),
                              YARD, 3, 3, checker=YARD2))
    for rn, (ax, bx, az, bz) in ROOMS.items():
        if rn == 'tam':
            chunk('nen_' + rn, lambda m, ax=ax, bx=bx, az=az, bz=bz:
                  m.grid_quad((ax, .02, az), (bx, .02, az), (bx, .02, bz), (ax, .02, bz),
                              TILE, 4, 6, checker=TILE2))
        else:
            chunk('nen_' + rn, lambda m, ax=ax, bx=bx, az=az, bz=bz:
                  m.grid_quad((ax, .01, az), (bx, .01, az), (bx, .01, bz), (ax, .01, bz),
                              FLOOR_H, 4, 5, checker=FLOOR_H2))
        if rn == 'sanh':          # sanh cau thang: tran phai duc cho thang len
            chunk('tran_' + rn, lambda m, ax=ax, bx=bx, az=az, bz=bz:
                  _quad_lo(m, ax, bx, az, bz, WALL_H, LO2, (74, 70, 66)))
        else:
            chunk('tran_' + rn, lambda m, ax=ax, bx=bx, az=az, bz=bz:
                  m.grid_quad((ax, WALL_H, az), (bx, WALL_H, az), (bx, WALL_H, bz),
                              (ax, WALL_H, bz), (74, 70, 66), 2, 3))
    platforms.append((Y['x0'], Y['x1'], Y['z0'], Y['z1'], 0.0))

    # ================= TUONG =================
    walls = []

    def WX(x, z0, z1, gap=None, col=W_IN):
        m = Mesh()
        _wx(m, blockers, x, z0, z1, gap, col)
        walls.append(m)

    def WZ(z, x0, x1, gap=None, col=W_IN):
        m = Mesh()
        _wz(m, blockers, z, x0, x1, gap, col)
        walls.append(m)

    def WX2(x, z0, z1, gap=None, col=W_IN):
        m = Mesh()
        _wx2(m, blockers, x, z0, z1, FLOOR2_Y, ROOF_Y, gap, col)
        walls.append(m)

    def WZ2(z, x0, x1, gap=None, col=W_IN):
        m = Mesh()
        _wz2(m, blockers, z, x0, x1, FLOOR2_Y, ROOF_Y, gap, col)
        walls.append(m)

    def WZn(WZf, z, x0, x1, cua_ds):
        """Tuong theo truc x co nhieu o cua: chia thanh tung doan, moi doan mot o."""
        cur = x0
        for (a, b) in sorted(cua_ds):
            WZf(z, cur, b, gap=(a, b))
            cur = b
        WZf(z, cur, x1)

    def TN(truc, c, a, b, y0, y1, cua_=None, cs=()):
        m = Mesh()
        _tuong_ngoai(m, blockers, truc, c, a, b, y0, y1, cua_, cs)
        walls.append(m)
    CS1 = dict(        # cua so tang 1: (u0, u1, mep duoi, mep tren)
        bac=[(-16.7, -15.7, .95, 2.15), (-12.55, -11.35, 1.05, 2.15),
             (-8.7, -7.7, .95, 2.15), (-6.1, -5.0, .95, 2.15)],
        nam=[(-21.4, -20.4, .95, 2.15), (-15.6, -14.4, .95, 2.15),
             (-12.4, -11.4, .95, 2.15), (-7.6, -6.6, .95, 2.15), (-4.4, -3.6, 1.45, 2.15)],
        tay=[(-6.2, -5.2, .95, 2.15), (-.5, .5, .95, 2.15)],
        dong=[(5.2, 6.2, .95, 2.15), (-6.4, -5.6, 1.45, 2.15)])
    CS2 = dict(
        bac=[(-16.7, -15.7, .95, 2.05), (-12.3, -11.1, .95, 2.05), (-7.9, -6.9, .95, 2.05)],
        nam=[(-21.4, -20.4, .95, 2.05), (-15.6, -14.4, .95, 2.05), (-10.2, -8.8, .95, 2.05)],
        tay=[(-6.4, -5.4, .95, 2.05), (-.5, .5, .95, 2.05)],
        dong=[(2.4, 3.6, .95, 2.05)])
    for y0, y1, CS in ((0.0, WALL_H, CS1), (FLOOR2_Y, ROOF_Y, CS2)):
        TN('x', H['x0'], H['z0'], H['z1'], y0, y1, cs=CS['tay'])
        TN('x', H['x1'], H['z0'], H['z1'], y0, y1,
           cua_=(CUA_TRUOC, CUA_TRUOC + 1.2), cs=CS['dong'])
        TN('z', H['z0'], H['x0'], H['x1'], y0, y1, cs=CS['nam'])
        TN('z', H['z1'], H['x0'], H['x1'], y0, y1, cs=CS['bac'])
    for y0, WXf, WZf in ((0.0, WX, WZ), (FLOOR2_Y, WX2, WZ2)):
        WZn(WZf, HL[1], H['x0'], H['x1'], CUA_BAC)       # tuong bac hanh lang
        WZn(WZf, HL[0], H['x0'], H['x1'], CUA_NAM)       # tuong nam hanh lang
        WXf(-15.0, HL[1], H['z1'])                       # sanh | bep
        WXf(-9.0, HL[1], H['z1'])                        # bep  | khach
        WXf(-13.0, H['z0'], HL[0])                       # ngu  | lam viec
        WXf(-6.0, H['z0'], HL[0])                        # lam viec | tam

    # ================= CANH CUA DONG MO DUOC =================
    def add_cua(idd, nhan, truc, x, z, w, y=0.0, mo=-1.45, khoa=False):
        """truc='x': canh cua nam tren tuong z = const, ban le o (x, z).
        truc='z': canh cua nam tren tuong x = const, ban le o (x, z)."""
        m = Mesh()
        if truc == 'x':
            m.box((w / 2, DOOR_H / 2, 0), (w, DOOR_H, .07), WOOD)
            m.box((w - .14, 1.02, -.05), (.05, .32, .04), (182, 172, 130), em=.45)
            blk = (x, x + w, z - .08, z + .08, y, y + DOOR_H)
        else:
            m.box((0, DOOR_H / 2, w / 2), (.07, DOOR_H, w), WOOD)
            m.box((-.05, 1.02, w - .14), (.04, .32, .05), (182, 172, 130), em=.45)
            blk = (x - .08, x + .08, z, z + w, y, y + DOOR_H)
        if truc == 'x':
            m.box((w / 2, DOOR_H / 2, 0), (w * .86, DOOR_H * .88, .085), WOOD_D)
        else:
            m.box((0, DOOR_H / 2, w / 2), (.085, DOOR_H * .88, w * .86), WOOD_D)
        ten = 'canhcua_' + idd
        nodes[ten] = Node(m, pos=(x, y, z))
        blockers.append(blk)
        cua.append(dict(id=idd, nhan=nhan, node=ten, x=x + (w / 2 if truc == 'x' else 0),
                        z=z + (0 if truc == 'x' else w / 2), y=y, w=w,
                        open=False, k=0.0, yaw=mo, blk=blk, khoa=khoa))

    add_cua('truoc', 'cửa trước', 'z', -2.0, CUA_TRUOC, 1.2, mo=1.45)
    add_cua('khach', 'cửa phòng khách', 'x', -6.0, HL[1], 1.2)
    add_cua('bep', 'cửa bếp', 'x', -12.6, HL[1], 1.2)
    add_cua('tam', 'cửa phòng tắm', 'x', -4.6, HL[0], 1.0, mo=1.45)
    add_cua('lamviec', 'cửa phòng làm việc', 'x', -10.0, HL[0], 1.0, mo=1.45)
    add_cua('ngu', 'cửa phòng ngủ', 'x', -17.8, HL[0], 1.0, mo=1.45)
    for idd, nhan, tr, x, z, w, mo_ in (
            ('g2khach', 'cửa phòng ngủ trên', 'x', -6.0, HL[1], 1.2, -1.45),
            ('g2bep', 'cửa gác xép', 'x', -12.6, HL[1], 1.2, -1.45),
            ('g2tam', 'cửa buồng kho', 'x', -4.6, HL[0], 1.0, 1.45),
            ('g2lam', 'cửa phòng trống', 'x', -10.0, HL[0], 1.0, 1.45),
            ('g2ngu', 'cửa phòng ngủ sau', 'x', -17.8, HL[0], 1.0, 1.45),
            ('g2sanh', 'cửa sảnh trên', 'x', -19.2, HL[1], 1.0, -1.45)):
        add_cua(idd, nhan, tr, x, z, w, y=FLOOR2_Y, mo=mo_)
    add_cua('bancong', 'cửa ban công', 'z', -2.0, CUA_TRUOC, 1.2, y=FLOOR2_Y, mo=1.45)

    # ================= BAN CONG TANG 2 (ngay tren cua truoc) =================
    BC = (H['x1'], H['x1'] + 2.4, -2.2, 2.2)
    bm = Mesh()
    bm.box(((BC[0] + BC[1]) / 2, FLOOR2_Y - .09, 0), (BC[1] - BC[0], .18, BC[3] - BC[2]),
           (78, 64, 50))
    bm.grid_quad((BC[0], FLOOR2_Y + .005, BC[2]), (BC[1], FLOOR2_Y + .005, BC[2]),
                 (BC[1], FLOOR2_Y + .005, BC[3]), (BC[0], FLOOR2_Y + .005, BC[3]),
                 FLOOR_H, 3, 4, checker=FLOOR_H2)
    platforms.append((BC[0], BC[1], BC[2], BC[3], FLOOR2_Y))
    LAN = (82, 62, 42)
    for (a, b, c, d) in ((BC[1] - .06, BC[1], BC[2], BC[3]),
                         (BC[0], BC[1], BC[2], BC[2] + .06),
                         (BC[0], BC[1], BC[3] - .06, BC[3])):
        bm.box(((a + b) / 2, FLOOR2_Y + 1.0, (c + d) / 2), (b - a + .04, .07, d - c + .04), LAN)
        bm.box(((a + b) / 2, FLOOR2_Y + .12, (c + d) / 2), (b - a, .05, d - c), LAN)
        blockers.append((a - .04, b + .04, c - .04, d + .04, FLOOR2_Y, FLOOR2_Y + 1.05))
        L = max(b - a, d - c)
        for i in range(int(L / .28) + 1):
            t = min(i * .28, L)
            px = a + (b - a) / 2 if b - a < .1 else a + t
            pz = c + (d - c) / 2 if d - c < .1 else c + t
            bm.box((px, FLOOR2_Y + .52, pz), (.04, .92, .04), LAN)
    for pz in (BC[2] + .12, BC[3] - .12):            # hai cot do ban cong
        _solid(bm, blockers, (BC[1] - .14, FLOOR2_Y / 2 - .09, pz), (.2, FLOOR2_Y - .18, .2),
               (70, 56, 42))
    nodes['bancong'] = Node(bm)

    # cua sanh cau thang: khoa so, phai co ma moi mo duoc
    add_cua('sanh', 'cửa lên cầu thang', 'x', -19.2, HL[1], 1.0, mo=-1.45, khoa=True)
    cua2 = cua[-1]
    km_ = Mesh()
    km_.box((0, 0, 0), (.06, .16, .12), (176, 140, 60), em=.25)       # than o khoa
    km_.box((0, .11, 0), (.03, .07, .09), (150, 150, 156))            # cang khoa
    km_.box((.032, -.02, -.025), (.006, .05, .03), (40, 30, 20))      # hai banh so
    km_.box((.032, -.02, .025), (.006, .05, .03), (40, 30, 20))
    nodes['o_khoa_so'] = Node(km_, pos=(-18.45, 1.05, HL[1] - .09), yaw=math.pi / 2)

    # ================= HANG RAO GO THUA + CONG =================
    # Rao go cao ngang nguc, ho giua cac thanh - dung trong san nhin ra
    # thay rung. Vat chan van cao 2.2 cho khong treo qua duoc.
    GO_R, GO_R2 = (74, 60, 46), (62, 50, 38)

    def rao(truc, c, a, b):
        fm = Mesh()
        L = b - a
        def P(u, y):
            return (c, y, u) if truc == 'x' else (u, y, c)
        for i in range(int(L / .30)):
            u = a + .08 + i * .30
            col = GO_R if i % 3 else GO_R2
            hh = 1.30 + .06 * ((i * 7) % 3)
            fm.quad(P(u, 0), P(u + .15, 0), P(u + .15, hh), P(u, hh), col)
            fm.tri(P(u, hh), P(u + .15, hh), P(u + .075, hh + .10), col)
        for y in (.32, 1.05):                         # hai thanh ngang
            fm.quad(P(a, y), P(b, y), P(b, y + .09), P(a, y + .09), GO_R2)
        n = max(1, int(L / 2.4))
        for i in range(n + 1):                        # cot rao
            u = a + L * i / n
            q = P(u, .75)
            fm.box(q, (.14, 1.5, .14), (58, 46, 34))
        walls.append(fm)
        blockers.append((c - .12, c + .12, a, b, 0, 2.2) if truc == 'x'
                        else (a, b, c - .12, c + .12, 0, 2.2))
    rao('z', Y['z0'], Y['x0'], Y['x1'])
    rao('z', Y['z1'], Y['x0'], Y['x1'])
    rao('x', Y['x0'], Y['z0'], Y['z1'])
    rao('x', Y['x1'], Y['z0'], GATE_Z[0])
    rao('x', Y['x1'], GATE_Z[1], Y['z1'])

    build_rung(nodes, blockers)

    # ================= CAU THANG + TANG 2 =================
    sm = Mesh()
    sz0, sz1 = STAIR['z_chan'], STAIR['z_dinh']       # -0.6 -> 3.1
    sx0, sx1 = STAIR['x0'], STAIR['x1']
    nb = STAIR['bac']
    tre = (sz1 - sz0) / nb
    for i in range(nb):
        bz0 = sz0 + tre * i
        bz1 = bz0 + tre
        h = FLOOR2_Y * (i + 1) / nb
        cz = (bz0 + bz1) / 2
        sm.box(((sx0 + sx1) / 2, h - .055, cz), (sx1 - sx0, .11, tre), WOOD_D)
        sm.box(((sx0 + sx1) / 2, h - .14, cz), ((sx1 - sx0) * .92, .11, tre * .9),
               (56, 40, 26))
        if i >= 3:        # ba bac duoi de ho lam cho buoc len
            sm.box((sx1 + .07, h / 2, cz), (.12, h, tre), (66, 48, 30))
            blockers.append((sx1 + .01, sx1 + .15, bz0, bz1, 0.0, h))
    nodes['cauthang'] = Node(sm)
    platforms.append((sx0, sx1, sz0, sz1, 0.0, (2, 0.0, FLOOR2_Y)))

    for rn, (ax, bx, az, bz) in ROOMS2.items():
        mm = Mesh()
        manh = _quad_lo(mm, ax, bx, az, bz, FLOOR2_Y, LO2, FLOOR_H, checker=FLOOR_H2)
        nodes['san2_' + rn] = Node(mm)
        for (a, b, c, d) in manh:
            platforms.append((a, b, c, d, FLOOR2_Y))
        tm = Mesh()
        tm.grid_quad((ax, ROOF_Y, az), (bx, ROOF_Y, az), (bx, ROOF_Y, bz),
                     (ax, ROOF_Y, bz), (70, 66, 62), 2, 3)
        nodes['mai_' + rn] = Node(tm)

    lc = Mesh()                                   # lan can quanh mieng lo
    for (a, b, c, d) in ((LO2[0], LO2[1], LO2[2] - .06, LO2[2] + .06),
                         (LO2[0], LO2[1], LO2[3] - .06, LO2[3] + .06),
                         (LO2[1] - .06, LO2[1] + .06, LO2[2], LO2[3] - .9)):
        lc.box(((a + b) / 2, FLOOR2_Y + .50, (c + d) / 2),
               (b - a, 1.00, d - c), (82, 62, 42))
        blockers.append((a, b, c, d, FLOOR2_Y, FLOOR2_Y + 1.00))
    nodes['lancan2'] = Node(lc)

    for i, wm in enumerate(walls):
        nodes[f'w{i}'] = Node(wm)

    # ================= CONG DA (giong cong o duong do) + CON MAT =================
    # Truoc day la canh cong thanh sat. Gio la cai cong da khac ki tu do, thu
    # nho lai cho long cong vua khit cho trong cua hang rao. Mat truoc quay
    # vao trong san (yaw -pi/2: mat +z cua mesh quay sang -x).
    fr_, gl_ = build_gate()
    cg = (YARD_R['x1'], 0, (GATE_Z[0] + GATE_Z[1]) / 2)
    nodes['gate'] = Node(_scale_mesh(fr_, CONG_K), pos=cg, yaw=-np.pi / 2)
    nodes['gate_gl'] = Node(_scale_mesh(gl_, CONG_K), pos=cg, yaw=-np.pi / 2)
    blockers.append((YARD_R['x1'] - .15, YARD_R['x1'] + .15, GATE_Z[0], GATE_Z[1], 0, 2.2))

    ex, ey, ez = CONG_MAT_P
    mm_ = Mesh()
    mm_.disc_vert((0, 0, 0), .235, (212, 200, 186), 20, em=.80, plane='zy')
    mm_.disc_vert((-.014, 0, 0), .118, (150, 18, 20), 18, em=1.20, plane='zy')
    nodes['cong_mat'] = Node(mm_, pos=(ex, ey, ez))
    pm_ = Mesh()
    pm_.disc_vert((0, 0, 0), .056, (8, 5, 7), 14, em=.20, plane='zy')
    nodes['cong_nguoi'] = Node(pm_, pos=(ex - .024, ey, ez))
    for nm_, sg_ in (('cong_mi1', 1), ('cong_mi2', -1)):
        lm_ = Mesh()
        lm_.box((0, 0, 0), (.05, .34, .62), (38, 36, 40))
        nodes[nm_] = Node(lm_, pos=(ex - .038, ey + sg_ * .17, ez))
    for nm_ in ('cong_mat', 'cong_nguoi', 'cong_mi1', 'cong_mi2'):
        nodes[nm_]._gone = True


    # ================= NOI THAT TANG 1 =================
    # Bay nhu nha that: do lon dua lung sat tuong, chua loi di tu cua vao.
    def room_node(name, build):
        m = Mesh()
        build(m)
        nodes[name] = Node(m)

    def ghe(m, x, z, yaw, y0=0.0):
        """Ghe tua: mat ghe + lung ghe (lung o phia sau theo huong ngoi)."""
        R = rot_y(yaw)
        def P(dx, dy, dz):
            q = R @ np.array([dx, 0, dz], np.float32)
            return (x + float(q[0]), y0 + dy, z + float(q[2]))
        _solid(m, blockers, P(0, .23, 0), (.42, .46, .42), WOOD_D)
        sz = (.42, .5, .05) if abs(math.sin(yaw)) < .5 else (.05, .5, .42)
        m.box(P(0, .72, .19), sz, WOOD_D)

    def ban(m, x, z, w, d, y0=0.0, h=.76, col=WOOD):
        """Ban: mat ban + bon chan; vat chan bang ca khoi."""
        m.box((x, y0 + h - .025, z), (w, .05, d), col)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.box((x + sx * (w / 2 - .05), y0 + (h - .05) / 2, z + sz * (d / 2 - .05)),
                      (.06, h - .05, .06), WOOD_D)
        blockers.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2, y0, y0 + h))

    def giuong(m, x, z_dau, y0=0.0, w=1.6, dai=2.1, dau_bac=False, col=(150, 146, 150)):
        """Giuong: dau giuong ap sat tuong (z_dau), chan giuong huong vao phong."""
        sg = 1 if dau_bac else -1                  # dau giuong o phia +z hay -z
        zc = z_dau - sg * dai / 2
        _solid(m, blockers, (x, y0 + .25, zc), (w, .5, dai), WOOD_D)
        m.box((x, y0 + .58, zc), (w - .08, .22, dai - .08), col)
        m.box((x, y0 + .72, z_dau - sg * .35), (w * .56, .14, .36), (206, 202, 196))
        m.box((x, y0 + .70, zc - sg * .25), (w - .06, .05, dai * .55), (92, 30, 34))   # chan dap
        m.box((x, y0 + .55, z_dau - sg * .04), (w, 1.1, .08), WOOD)                  # thanh dau giuong

    def f_khach(m):                      # x -9..-2, z 1.2..7 (cua x -6..-4.8 o tuong nam)
        m.quad((-8.0, .015, 2.6), (-4.8, .015, 2.6), (-4.8, .015, 5.6), (-8.0, .015, 5.6),
               (88, 28, 30))                                                # tham
        _solid(m, blockers, (-8.52, .22, 4.1), (.85, .44, 2.2), (82, 74, 86))      # sofa sat tuong tay
        m.box((-8.47, .50, 4.1), (.75, .12, 2.1), (98, 88, 102))
        m.box((-8.88, .75, 4.1), (.18, .6, 2.2), (70, 62, 74))
        for z_ in (3.03, 5.17):
            m.box((-8.52, .52, z_), (.85, .30, .14), (70, 62, 74))
        ban(m, -7.0, 4.1, .6, 1.1, h=.42)                                    # ban tra
        _solid(m, blockers, (-6.6, .22, 6.35), (.8, .44, .8), (82, 74, 86))  # ghe banh
        m.box((-6.6, .7, 6.68), (.8, .55, .14), (70, 62, 74))
        _solid(m, blockers, (-2.27, .25, 4.1), (.45, .5, 1.6), WOOD_D)      # ke TV sat tuong dong
        m.box((-2.30, .86, 4.1), (.06, .62, 1.10), (22, 22, 26))              # TV
        m.box((-2.27, .53, 4.1), (.2, .06, .3), (40, 40, 44))
        m.box((-2.4, .8, 6.6), (.05, 1.6, .05), (60, 58, 50))                 # den cay o goc
        m.box((-2.4, 1.65, 6.6), (.32, .26, .32), (200, 180, 120), em=.3)
        add_blood(m, -5.6, .03, 2.4, .8)
    room_node('do_khach', f_khach)

    def f_bep(m):                        # x -15..-9, z 1.2..7 (cua x -12.6..-11.4)
        _solid(m, blockers, (-12.95, .45, 6.70), (3.9, .9, .6), (116, 112, 106))   # quay bep doc tuong bac
        m.box((-12.95, .925, 6.70), (3.95, .05, .64), (82, 80, 78))
        m.box((-12.5, .955, 6.68), (.62, .02, .42), (150, 150, 148))         # bon rua
        m.box((-12.5, 1.05, 6.92), (.05, .18, .05), (180, 180, 184))         # voi nuoc
        m.box((-14.3, .955, 6.68), (.62, .02, .50), (36, 36, 40))            # bep nau
        for dx in (-.15, .15):
            for dz in (-.12, .12):
                m.box((-14.3 + dx, .97, 6.68 + dz), (.16, .01, .16), (70, 70, 74))
        ban(m, -12.0, 3.9, 1.6, .9)                                          # ban an 6 ghe
        for (x_, z_, yw) in ((-12.5, 3.12, 0.0), (-11.5, 3.12, 0.0),
                             (-12.5, 4.68, math.pi), (-11.5, 4.68, math.pi),
                             (-13.15, 3.9, -math.pi / 2), (-10.85, 3.9, math.pi / 2)):
            ghe(m, x_, z_, yw)
        add_blood(m, -10.5, .03, 2.6, .7)
        add_blood(m, -13.6, .95, 6.6, .3, col=BLOOD_D)
    room_node('do_bep', f_bep)

    def f_tam(m):                        # x -6..-2, z -7..-1.2 (cua x -4.6..-3.6)
        _solid(m, blockers, (-4.65, .33, -6.35), (2.6, .66, 1.25), (186, 186, 182))  # bon tam sat tuong nam
        m.grid_quad((-5.8, .5, -6.85), (-3.5, .5, -6.85), (-3.5, .5, -5.85), (-5.8, .5, -5.85),
                    (52, 56, 58), 3, 2)
        _solid(m, blockers, (-5.65, .35, -2.0), (.5, .7, .5), WHITE)        # bon cau goc tay bac
        m.box((-5.65, .72, -2.0), (.52, .08, .54), (214, 212, 206))
        m.box((-5.88, .95, -2.0), (.18, .5, .48), WHITE)
        _solid(m, blockers, (-2.30, .42, -3.40), (.5, .84, .75), WHITE)     # bon rua sat tuong dong
        m.box((-2.30, .86, -3.40), (.52, .04, .77), (214, 212, 206))
        m.box((-2.33, .87, -3.40), (.32, .02, .46), (120, 140, 150))
        m.box((-2.10, .98, -3.40), (.05, .16, .05), (180, 180, 184))
        m.box((-2.06, 1.2, -5.0), (.06, .05, .7), (180, 180, 184))           # thanh treo khan
        m.box((-2.12, .95, -5.0), (.04, .5, .6), (160, 70, 60))
        add_blood(m, -4.6, .52, -6.4, .55)
        add_blood(m, -4.0, .03, -3.0, .9)
    room_node('do_tam', f_tam)

    def f_lamviec(m):                    # x -13..-6, z -7..-1.2 (cua x -10..-9)
        ban(m, -9.6, -6.55, 2.0, .8)                                         # ban lam viec sat tuong nam
        _solid(m, blockers, (-8.95, .26, -6.55), (.66, .52, .74), WOOD_D)    # hoc ban (chua ngan keo)
        m.box((-10.3, .80, -6.75), (.12, .06, .12), (60, 58, 50))             # den ban
        m.box((-10.3, .95, -6.75), (.03, .28, .03), (60, 58, 50))
        m.box((-10.3, 1.10, -6.70), (.2, .08, .16), (200, 180, 120), em=.25)
        m.box((-9.6, .78, -6.65), (.36, .02, .26), (214, 206, 186))           # giay to
        ghe(m, -9.9, -5.55, 0.0)
        _solid(m, blockers, (-12.75, 1.0, -4.0), (.45, 2.0, 1.6), WOOD_D)    # ke sach sat tuong tay
        rr = random.Random(9)
        for i_ in range(4):
            y_ = .35 + i_ * .5
            m.box((-12.75, y_, -4.0), (.42, .04, 1.55), WOOD)
            zz = -4.72
            while zz < -3.32:
                wb = rr.uniform(.05, .12)
                hb = rr.uniform(.22, .38)
                m.box((-12.70, y_ + hb / 2 + .02, zz + wb / 2), (.3, hb, wb),
                      rr.choice([(90, 40, 36), (50, 60, 80), (70, 76, 52), (120, 100, 70)]))
                zz += wb + .01
        _solid(m, blockers, (-11.5, .22, -2.2), (.8, .44, .8), (70, 62, 74))  # ghe doc sach
        m.box((-11.5, .7, -1.87), (.8, .55, .14), (60, 52, 64))
        add_blood(m, -8.2, .03, -3.8, .8)
    room_node('do_lamviec', f_lamviec)

    def f_ngu(m):                        # x -22..-13, z -7..-1.2 (cua x -17.8..-16.8)
        giuong(m, -18.5, -6.96)                                              # dau giuong ap tuong nam
        _solid(m, blockers, (-19.62, .28, -6.65), (.45, .56, .40), WOOD_D)   # hai tu dau giuong
        _solid(m, blockers, (-17.38, .28, -6.65), (.45, .56, .40), WOOD_D)
        _solid(m, blockers, (-13.27, .45, -4.0), (.5, .9, 1.4), WOOD)        # ban phan sat tuong dong
        m.box((-13.06, 1.45, -4.0), (.04, .9, .8), (140, 160, 168), em=.1)   # guong
        m.quad((-19.6, .015, -4.6), (-17.4, .015, -4.6), (-17.4, .015, -3.0), (-19.6, .015, -3.0),
               (70, 60, 50))
        add_blood(m, -16.0, .03, -3.0, .9)
        add_blood(m, -18.9, .61, -6.2, .45)
    room_node('do_ngu', f_ngu)

    def f_sanh(m):                       # x -22..-15, z 1.2..7 (cau thang sat tuong tay)
        for k in range(3):                                                   # moc treo ao
            m.box((-15.06, 1.7, 5.4 + k * .35), (.08, .05, .05), (150, 140, 110))
        m.quad((-19.0, .015, 2.2), (-16.4, .015, 2.2), (-16.4, .015, 4.4), (-19.0, .015, 4.4),
               (60, 40, 36))
        add_blood(m, -17.5, .03, 3.0, .7)
    room_node('do_sanh', f_sanh)

    # ---------------- ket sat (phong lam viec)
    SF, SF_D, SF_I = (70, 72, 78), (54, 56, 62), (40, 42, 48)
    sm2 = Mesh()
    sm2.box((0, .42, .29), (.72, .84, .05), SF_D)
    sm2.box((-.335, .42, 0), (.05, .84, .62), SF)
    sm2.box((.335, .42, 0), (.05, .84, .62), SF)
    sm2.box((0, .815, 0), (.72, .05, .62), SF)
    sm2.box((0, .025, 0), (.72, .05, .62), SF_D)
    sm2.box((0, .05, .02), (.62, .01, .54), SF_I)
    # dua lung vao tuong dong phong lam viec (x = -6), cua quay vao trong phong (-x)
    SAFE_C, SAFE_YAW = (-6.38, -3.20), math.pi / 2
    Rk = rot_y(SAFE_YAW)
    nodes['ketsat'] = Node(sm2, pos=(SAFE_C[0], 0, SAFE_C[1]), yaw=SAFE_YAW)
    bl = Rk @ np.array([-.33, 0, -.32], np.float32)
    nodes['ketcua'] = Node(build_safe_door(), pos=(SAFE_C[0] + float(bl[0]), 0,
                                                   SAFE_C[1] + float(bl[2])), yaw=SAFE_YAW)
    blockers.append((SAFE_C[0] - .31, SAFE_C[0] + .31, SAFE_C[1] - .36, SAFE_C[1] + .36, 0, .9))
    SAFE_PT = (SAFE_C[0], 0.5, SAFE_C[1])
    SAFE_DOOR = 'ketcua'

    # ================= TU / NGAN KEO / RUONG =================
    containers = []
    kich_thuoc = {}

    def add_container(idd, x, z, label, door_mesh, door_pos, open_yaw,
                      content_mesh, content_pos, gives, line, content_yaw=0.0,
                      chua=(), y=0.0):
        nodes['cua_' + idd] = Node(door_mesh, pos=door_pos)
        ten = None
        if content_mesh is not None:
            cn = Node(content_mesh, pos=content_pos, yaw=content_yaw)
            cn._gone = True
            nodes['trong_' + idd] = cn
            ten = 'trong_' + idd
        containers.append(dict(id=idd, x=x, z=z, y=y, label=label, open=False,
                               k=0.0, door='cua_' + idd, yaw=open_yaw,
                               content=ten, gives=gives, line=line,
                               chua=[it['id'] for it in chua]))
        for it in chua:
            trong_tu.append(it)

    def item(idd, kind, pos, mesh, label):
        nodes['it_' + idd] = Node(mesh, pos=pos)
        items.append(dict(id=idd, kind=kind, pos=np.array(pos, np.float32), label=label))

    def hidden(idd, kind, pos, mesh, label):
        nd = Node(mesh, pos=pos)
        nd._gone = True
        nodes['it_' + idd] = nd
        return dict(id=idd, kind=kind, pos=np.array(pos, np.float32), label=label)

    def m_torch():
        m = Mesh()
        m.cyl((0, 0, 0), .045, .26, (46, 48, 54), segs=8, cap_col=(70, 72, 78))
        m.cyl((0, .26, 0), .065, .07, (120, 118, 112), segs=8, cap_col=(220, 216, 180))
        m.disc((0, .331, 0), .055, (255, 248, 200), segs=8, em=1.4)
        return m

    def m_key(col):
        m = Mesh()
        m.box((0, .02, 0), (.025, .018, .17), col, em=.55)
        m.box((0, .02, -.085), (.07, .018, .07), col, em=.55)
        m.box((.04, .02, .055), (.05, .018, .022), col, em=.55)
        m.box((.04, .02, .085), (.05, .018, .022), col, em=.55)
        return m

    def m_paper():
        m = Mesh()
        m.quad((-.11, .01, -.15), (.11, .01, -.15), (.11, .01, .15), (-.11, .01, .15),
               (222, 214, 190), em=.62)
        m.quad((-.07, .012, -.09), (.07, .012, -.09), (.07, .012, -.07), (-.07, .012, -.07),
               (60, 55, 50))
        m.quad((-.07, .012, -.02), (.05, .012, -.02), (.05, .012, .0), (-.07, .012, .0),
               (60, 55, 50))
        return m

    def m_giay_nhau():
        """Manh giay bi vo nhau roi vuot ra: mau vang ua, mat gap khuc."""
        m = Mesh()
        r = np.random.default_rng(18)
        nu, nv, hw, hd = 4, 5, .12, .16
        P = [[(-hw + 2 * hw * i / nu, .012 + float(r.uniform(0, .022)),
               -hd + 2 * hd * j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                v = float(r.uniform(-1, 1))
                col = (int(206 + 22 * v), int(184 + 20 * v), int(110 + 16 * v))
                m.tri(P[i][j], P[i + 1][j], P[i + 1][j + 1], col, em=.55)
                col2 = (int(col[0] * .88), int(col[1] * .86), int(col[2] * .84))
                m.tri(P[i][j], P[i + 1][j + 1], P[i][j + 1], col2, em=.55)
        for k in range(3):                       # may dong chu nguech ngoac
            z = -.08 + k * .06
            m.quad((-.07, .04, z), (.06 - .03 * k, .04, z), (.06 - .03 * k, .04, z + .012),
                   (-.07, .04, z + .012), (70, 52, 34))
        return m

    def m_batt():
        m = Mesh()
        m.cyl((0, 0, 0), .024, .105, (36, 90, 60), segs=7, cap_col=(190, 180, 120))
        m.box((0, .055, 0), (.016, .012, .016), (200, 190, 130), em=.55)
        return m

    # huong mat tu quay ve: nam (-z), bac (+z), tay (-x), dong (+x)
    HUONG = {'nam': 0.0, 'bac': math.pi, 'tay': math.pi / 2, 'dong': -math.pi / 2}

    def than_tu(idd, x, y, z, w, h, d, col=WOOD_D, a=0.0):
        m = Mesh()                                       # dung o goc toa do, mat truoc -z
        m.box((0, h / 2, d / 2 - .03), (w, h, .06), col)
        m.box((-w / 2 + .03, h / 2, 0), (.06, h, d), col)
        m.box((w / 2 - .03, h / 2, 0), (.06, h, d), col)
        m.box((0, h - .03, 0), (w, .06, d), col)
        m.box((0, .03, 0), (w, .06, d), col)
        nodes['than_' + idd] = Node(m, pos=(x, y, z), yaw=a)
        ex, ez = (w / 2, d / 2) if abs(math.sin(a)) < .5 else (d / 2, w / 2)
        blockers.append((x - ex, x + ex, z - ez, z + ez, y, y + h))

    def tu(idd, x, y, z, label, w, h, d, chua, line, col=WOOD_D, mo=1.35,
           xac=None, xac_pos=None, xac_yaw=0.0, huong='nam', mau_cua=None):
        a = HUONG[huong]
        than_tu(idd, x, y, z, w, h, d, col, a)
        kich_thuoc[idd] = (w, h)
        # ke go ngay duoi moi mon do ben trong -> khong con do lo lung
        km = Mesh()
        day = y + .06
        for it in chua:
            iy = float(it['pos'][1])
            if iy > day + .03:
                km.box((0, iy - .02 - y, 0), (w - .12, .04, d - .08), col)
            elif iy < day:
                it['pos'][1] = day
                nodes['it_' + it['id']].pos[1] = day
        if km.tris:
            nodes['ke_' + idd] = Node(km, pos=(x, y, z), yaw=a)
        dm = Mesh()
        dm.box((w / 2, h / 2, 0), (w, h, .055), mau_cua or col)
        dm.box((w - .14, h / 2, -.042), (.05, .34, .035), (122, 118, 112))
        bl = rot_y(a) @ np.array([-w / 2, 0, -d / 2], np.float32)
        add_container(idd, x, z, label, dm, (x + float(bl[0]), y, z + float(bl[2])), mo,
                      xac, xac_pos or (x, y, z), None, line, chua=chua, y=y,
                      content_yaw=xac_yaw)
        containers[-1]['yaw0'] = a
        nodes['cua_' + idd].yaw = a

    def keo(idd, x, y, z, label, w, d, chua, line, col=WOOD, huong='nam'):
        """Ngan keo nam gon trong long ban; keo ra 0.44 m ve phia mat truoc."""
        a = HUONG[huong]
        kich_thuoc[idd] = (w, .22)
        dm = Mesh()
        dm.box((0, .015, 0), (w, .03, d), col)                       # day khay
        dm.box((-w / 2 + .015, .10, 0), (.03, .17, d), col)          # hai thanh ben
        dm.box((w / 2 - .015, .10, 0), (.03, .17, d), col)
        dm.box((0, .10, d / 2 - .015), (w, .17, .03), col)           # thanh sau
        dm.box((0, .10, -d / 2 + .02), (w * .95, .17, .04), (62, 44, 28))
        dm.box((0, .12, -d / 2 - .01), (.16, .045, .035), (140, 134, 126))
        tr = rot_y(a) @ np.array([0, 0, -.44], np.float32)
        dx, dz = float(tr[0]), float(tr[2])
        for it in chua:                     # do nam trong khay: keo ra thi di theo
            it['pos'][0] = float(it['pos'][0]) + dx
            it['pos'][1] = y + .03
            it['pos'][2] = float(it['pos'][2]) + dz
            nodes['it_' + it['id']].pos[:] = it['pos']
        add_container(idd, x, z, label, dm, (x, y, z), 0.0,
                      None, (0, 0, 0), None, line, chua=chua, y=y)
        containers[-1]['truot'] = (dx, dz)
        nodes['cua_' + idd].yaw = a

    F2 = FLOOR2_Y
    # --- TANG 1 ---
    tu('tusach', -4.0, 0.0, 6.77, 'tủ sách', 1.10, 1.60, .45,
       [hidden('pin3', 'battery', (-4.0, .55, 6.77), m_batt(), 'Viên pin')],
       'Toàn sách ẩm. Có viên pin kẹt giữa hai cuốn.', mo=1.35)
    tu('tulanh', -10.0, 0.0, 6.60, 'tủ lạnh', .95, 1.75, .70,
       [hidden('pin4', 'battery', (-10.0, .30, 6.60), m_batt(), 'Viên pin')],
       'Trong tủ lạnh có người. Bị nhét vào đây từ lâu rồi.', col=(158, 156, 152),
       mo=-1.35, xac=build_corpse('nhoi'), xac_pos=(-10.0, 0.12, 6.35))
    # tu bep treo tuong ngay tren quay bep
    tu('tubep', -13.2, 1.45, 6.80, 'tủ bếp', 1.0, .70, .40,
       [dict(hidden('ma_cua', 'note', (-13.2, 1.51, 6.80), m_giay_nhau(), 'Mảnh giấy'),
             slot='ma_cua')],
       'Trong tủ bếp có một cái chìa treo trên móc. Như cố tình để sẵn.',
       mo=-1.35)
    # tu guong treo tren tuong, ngay phia tren bon rua; canh cua chinh la tam guong
    tu('tuguong', -2.15, 1.20, -3.40, 'tủ gương', .75, .70, .26,
       [hidden('pin5', 'battery', (-2.15, 1.40, -3.40), m_batt(), 'Viên pin')],
       'Sau cánh gương là mấy lọ thuốc hết hạn. Và một viên pin.', mo=-1.35,
       col=(206, 204, 198), huong='tay', mau_cua=(150, 170, 178))
    # ngan keo nam trong hoc ban ben phai, keo ra ve phia phong (ghe ngoi o ben trai)
    keo('keolamviec', -8.95, .52, -6.55, 'ngăn kéo bàn', .56, .62,
        [hidden('pin6', 'battery', (-8.95, .55, -6.55), m_batt(), 'Viên pin')],
        'Ngăn kéo đầy giấy tờ cũ. Có một viên pin lăn ở góc.', huong='bac')
    tu('tuao', -21.68, 0.0, -3.50, 'tủ quần áo', 1.10, 2.00, .58,
       [], 'Có người treo trong tủ. Chân không chạm đất.', mo=1.35,
       xac=build_corpse('treo'), xac_pos=(-21.62, 0.62, -3.50), xac_yaw=np.pi / 2,
       huong='dong')
    tu('tugiay', -15.25, 0.0, 3.00, 'tủ giày', .80, 1.05, .46,
       [hidden('pin7', 'battery', (-15.25, .36, 3.00), m_batt(), 'Viên pin')],
       'Tủ giày. Giày của cả nhà vẫn còn đủ đôi.', mo=-1.35, huong='tay')

    # --- TANG 2: do dac ---
    def f_g2ngu(m):                      # phong ngu cua minh: x -9..-2, z 1.2..7
        giuong(m, -4.2, 6.96, y0=F2, w=1.4, dai=2.0, dau_bac=True, col=(146, 140, 144))
        _solid(m, blockers, (-5.25, F2 + .25, 6.7), (.40, .50, .40), WOOD_D)   # tu dau giuong
        ban(m, -2.35, 3.0, .70, 1.30, y0=F2)                                    # ban hoc sat tuong dong
        m.box((-2.30, F2 + .79, 3.4), (.26, .02, .34), (214, 206, 186))
        ghe(m, -3.45, 3.25, -math.pi / 2, y0=F2)
        m.quad((-6.0, F2 + .015, 3.0), (-3.2, F2 + .015, 3.0), (-3.2, F2 + .015, 4.8),
               (-6.0, F2 + .015, 4.8), (60, 50, 70))
        add_blood(m, -5.0, F2 + .03, 2.4, .85)
    chunk('dg2_ngu', f_g2ngu)

    def f_g2gac(m):                      # gac xep: x -15..-9
        for (bx, bz, sz) in ((-14.4, 6.4, .75), (-13.55, 6.45, .62), (-9.7, 2.0, .70),
                             (-10.5, 2.0, .55)):
            _solid(m, blockers, (bx, F2 + sz / 2, bz), (sz, sz, sz), RUST)
        _solid(m, blockers, (-14.72, F2 + 1.0, 3.5), (.5, 2.0, 1.4), WOOD_D)
        for i in range(4):
            m.box((-14.72, F2 + .35 + i * .5, 3.5), (.46, .05, 1.35), WOOD)
        add_blood(m, -12.0, F2 + .03, 3.0, .9)
    chunk('dg2_gac', f_g2gac)

    def f_g2kho(m):                      # buong kho: x -6..-2, z -7..-1.2
        _solid(m, blockers, (-4.2, F2 + 1.0, -6.72), (1.6, 2.0, .5), WOOD_D)
        for i in range(4):
            m.box((-4.2, F2 + .35 + i * .5, -6.72), (1.55, .05, .46), WOOD)
        for (bx, bz, sz) in ((-5.4, -2.1, .66), (-5.35, -2.9, .54)):
            _solid(m, blockers, (bx, F2 + sz / 2, bz), (sz, sz, sz), RUST)
        add_blood(m, -4.2, F2 + .03, -4.6, .7)
    chunk('dg2_kho', f_g2kho)

    def f_g2ngu2(m):                     # phong ngu sau: x -22..-13
        giuong(m, -18.5, -6.96, y0=F2, col=(142, 136, 140))
        _solid(m, blockers, (-13.27, F2 + .45, -4.0), (.5, .9, 1.4), WOOD)
        add_blood(m, -16.0, F2 + .03, -3.4, .8)
    chunk('dg2_ngu2', f_g2ngu2)

    tu('tuao2', -8.68, F2, 5.50, 'tủ quần áo', 1.0, 2.00, .58,
       [hidden('khoa_ket', 'khoaket', (-8.68, F2 + .12, 5.50), m_key((196, 160, 86)),
               'Chìa khoá két')],
       'Trong tủ toàn áo của mình. Cái nào cũng ướt.', mo=1.35, huong='dong')
    keo('keoban2', -2.40, F2 + .52, 2.70, 'ngăn kéo bàn', .60, .52,
        [dict(hidden('ma_ket', 'note', (-2.40, F2 + .55, 2.70), m_giay_nhau(), 'Mảnh giấy'),
              slot='ma_ket')],
        'Trong ngăn kéo có một tờ giấy. Chữ viết run run.', huong='tay')
    tu('ruong2', -12.0, F2, 6.55, 'rương gỗ', 1.20, .80, .70,
       [hidden('pin10', 'battery', (-12.0, F2 + .18, 6.55), m_batt(), 'Viên pin')],
       'Trong rương có tóc. Rất nhiều tóc.', col=(96, 62, 38), mo=-1.35)
    tu('tukho2', -2.30, F2, -3.50, 'tủ hồ sơ', .75, 1.50, .50,
       [hidden('pin11', 'battery', (-2.30, F2 + .60, -3.50), m_batt(), 'Viên pin')],
       'Tủ hồ sơ. Trong mỗi ngăn là một tập ảnh của mình.', mo=-1.35, huong='tay')
    tu('tudaugiuong2', -17.38, F2, -6.70, 'tủ đầu giường', .50, .62, .44,
       [hidden('pin8', 'battery', (-17.38, F2 + .22, -6.70), m_batt(), 'Viên pin')],
       'Ngăn tủ đầu giường. Một viên pin và một cái răng.', col=WOOD, mo=1.35,
       huong='bac')
    tu('thung2', -9.5, F2, -4.50, 'thùng gỗ', .85, .85, .80,
       [hidden('pin9', 'battery', (-9.5, F2 + .20, -4.50), m_batt(), 'Viên pin')],
       'Trong thùng cũng có một người. Cuộn tròn như đang ngủ.',
       col=(112, 70, 44), mo=-1.35,
       xac=build_corpse('nhoi'), xac_pos=(-9.5, F2 + .08, -4.30))

    # ================= TRANH TREO TUONG + DEN NGU =================
    tm_ = Mesh()
    add_tranh(tm_, -6.8, 2.05, 6.96, '-z', .95, .70, 'trang_do')        # phong khach
    add_tranh(tm_, -20.5, 1.95, -1.24, '-z', .70, .90, 'chan_dung')     # phong ngu
    add_tranh(tm_, -9.6, 2.00, -6.96, '+z', 1.00, .70, 'gia_dinh')      # phong lam viec
    add_tranh(tm_, -17.5, 2.10, 6.96, '-z', .60, .80, 'chan_dung')      # sanh cau thang
    add_tranh(tm_, -4.2, F2 + 1.85, 6.96, '-z', .85, .65, 'gia_dinh')   # phong ngu tren
    add_tranh(tm_, -21.96, F2 + 1.80, -4.0, '+x', .80, .60, 'trang_do')  # phong ngu sau
    add_tranh(tm_, -12.96, F2 + 1.80, -4.4, '+x', .60, .80, 'chan_dung')  # phong trong
    nodes['tranh'] = Node(tm_)

    den_ngu = []
    for i, (dx, dy, dz) in enumerate(((-17.38, .56, -6.65),       # den ngu tren tu dau giuong
                                      (-17.38, F2 + .62, -6.70),
                                      (-5.25, F2 + .50, 6.70))):
        nodes[f'den_ngu{i}'] = Node(build_den_ngu(), pos=(dx, dy, dz))
        den_ngu.append(Light((dx, dy + .26, dz), (255, 168, 92), .85, 3.4))

    # do trong ket sat
    in_safe = [
        hidden('sung', 'gun', (SAFE_C[0] + .10, .18, SAFE_C[1] + .15), m_pistol(), 'Khẩu súng'),
        hidden('hopdan', 'ammo', (SAFE_C[0] + .08, .18, SAFE_C[1] - .15), m_ammo(), 'Hộp đạn'),
    ]
    item('pin0', 'battery', (-7.60, .02, 0.30), m_batt(), 'Viên pin')

    # Hai mon cong nem ra sau khi noi xong: an di, ph_cong moi cho hien ra.
    # Den pin nam ngang (pitch pi/2) thi dau den chi theo huong yaw.
    nodes['it_den_nem'] = Node(m_torch(), pos=(0, -9, 0), pitch=np.pi / 2)
    nodes['it_den_nem']._gone = True
    nodes['it_giay_nem'] = Node(m_giay_nhau(), pos=(0, -9, 0))
    nodes['it_giay_nem']._gone = True
    item('pin1', 'battery', (-15.80, .02, -0.40), m_batt(), 'Viên pin')

    # (khong rai manh kinh vo nua - dap phai la no nghe thay, kho qua)

    for ct in containers:
        ct['w'], ct['h'] = kich_thuoc.get(ct['id'], (.8, 1.0))

    # Nav cua con quai: chi tinh vat can o tang 1, va cua thi coi nhu di qua
    # duoc (no tu day cua ra), khong thi no ket cung mot cho.
    blk_cua = {c['blk'] for c in cua}
    nav_blk = [b for b in blockers
               if b not in blk_cua and b[5] > 0.15 and b[4] < 1.6]
    # tang 2: vat chan tren san tang 2, cong them cai lo cau thang (khong buoc vao duoc)
    nav_blk2 = [b for b in blockers
                if b not in blk_cua and b[4] >= FLOOR2_Y - .2 and b[5] > FLOOR2_Y + .15]
    nav_blk2.append((LO2[0], LO2[1], LO2[2], LO2[3], FLOOR2_Y, FLOOR2_Y + 2.0))

    return dict(nodes=nodes, platforms=platforms, blockers=blockers, items=items,
                noisy=noisy, containers=containers, in_safe=in_safe,
                trong_tu=trong_tu, cua2=cua2, cua=cua, nav_blk=nav_blk, nav_blk2=nav_blk2,
                safe_door=SAFE_DOOR, spawn=HOUSE_SPAWN, safe_pt=SAFE_PT, den_ngu=den_ngu,
                safe_yaw=SAFE_YAW,
                gate_pt=(YARD_R['x1'], 1.0, (GATE_Z[0] + GATE_Z[1]) / 2))

def room_of(x, z):
    for name, (a, b, c, d) in ROOMS.items():
        if a <= x <= b and c <= z <= d:
            return name
    return 'san'


# ================================================================= QUAI VAT
def build_monster():
    """Quai vat: than, dau, hai chan hai tay tach rieng de vung khi di."""
    skin = (138, 118, 110)
    skin_d = (104, 86, 82)
    gore = (96, 26, 26)

    torso = Mesh()
    torso.box((0, 1.22, .04), (.40, .78, .22), skin)          # than, hoi gu
    torso.box((0, 1.02, .02), (.34, .30, .24), gore)          # bung toac
    for (bx, by, bw, bh) in ((-.06, .86, .14, .22), (.09, .95, .10, .30),
                             (-.14, 1.40, .09, .18)):
        torso.quad((bx - bw / 2, by, -.113), (bx + bw / 2, by, -.113),
                   (bx + bw / 2, by + bh, -.113), (bx - bw / 2, by + bh, -.113), (82, 18, 20))

    def leg():
        m = Mesh()
        m.box((0, -.44, 0), (.15, .88, .16), skin_d)
        m.box((0, -.82, .04), (.17, .12, .30), skin_d)
        return m

    def arm(sgn):
        m = Mesh()
        m.box((0, -.42, 0), (.11, .84, .11), skin)
        m.box((sgn * .02, -1.00, .08), (.10, .52, .10), skin_d)
        m.box((sgn * .03, -1.28, .10), (.13, .10, .24), skin_d)
        return m

    head = Mesh()
    head.box((0, .02, .02), (.12, .16, .12), skin_d)         # co nghieng
    head.box((0, .20, -.02), (.21, .30, .23), skin)          # dau dai
    head.box((0, .355, -.02), (.19, .05, .21), gore)
    zf = -.140
    for dx in (-.050, .050):                                  # hoc mat bi khau kin
        head.quad((dx - .034, .248, zf), (dx + .034, .248, zf),
                  (dx + .034, .292, zf), (dx - .034, .292, zf), (26, 13, 14))
        for s2 in range(4):
            y = .252 + s2 * .012
            head.quad((dx - .040, y, zf - .003), (dx + .040, y, zf - .003),
                      (dx + .040, y + .005, zf - .003), (dx - .040, y + .005, zf - .003),
                      (172, 158, 140))
    head.quad((-.074, .086, zf), (.074, .086, zf),
              (.074, .186, zf), (-.074, .186, zf), (20, 7, 9))
    for i in range(5):
        x = -.056 + i * .028
        head.quad((x - .009, .160, zf - .004), (x + .009, .160, zf - .004),
                  (x + .009, .186, zf - .004), (x - .009, .186, zf - .004), (208, 198, 182))
        head.quad((x - .009, .086, zf - .004), (x + .009, .086, zf - .004),
                  (x + .009, .112, zf - .004), (x - .009, .112, zf - .004), (208, 198, 182))
    head.quad((-.030, .000, zf + .002), (.030, .000, zf + .002),
              (.030, .086, zf + .002), (-.030, .086, zf + .002), (78, 16, 18))

    return {'b': torso, 'h': head,
            'legL': leg(), 'legR': leg(), 'armL': arm(-1), 'armR': arm(1),
            'tents': []}


def build_tim():
    """Trai tim that: hai thuy tren, thon nhon xuong duoi, mach mau tren dau."""
    m = Mesh()
    DO, DO_S, DO_T = (168, 22, 30), (196, 52, 56), (122, 12, 20)
    m.box((-.03, .022, 0), (.066, .08, .08), DO, em=.5)            # thuy trai
    m.box((.032, .026, 0), (.066, .086, .08), DO, em=.5)            # thuy phai
    m.box((0, -.018, 0), (.104, .07, .086), DO_T, em=.45)           # than
    m.box((.004, -.062, 0), (.07, .05, .072), DO_T, em=.45)
    m.box((.008, -.095, 0), (.034, .032, .046), (104, 10, 16), em=.4)   # chop nhon
    m.box((.02, .03, -.041), (.026, .05, .004), DO_S, em=.6)        # vet bong uot
    m.box((-.028, .0, -.044), (.012, .07, .004), (90, 20, 40), em=.4)   # mach chay doc
    m.cyl((-.008, .055, 0), .012, .04, (186, 44, 66), segs=6)       # dong mach chu
    m.cyl((.03, .058, .012), .009, .034, (110, 46, 104), segs=6)    # dong mach phoi
    m.cyl((-.044, .052, -.01), .007, .03, (70, 60, 130), segs=6)    # tinh mach
    return m


def build_vet_dan():
    m = Mesh()
    m.box((0, 0, 0), (.055, .055, .02), (60, 6, 8), em=.30)
    m.box((0, -.07, .002), (.02, .10, .016), (120, 14, 18), em=.25)       # mau chay xuong
    return m


MON_HIP = (0.14, 0.88, 0.00)      # khop hong (x doi dau cho chan trai)
MON_SHO = (0.27, 1.62, 0.10)      # khop vai
MON_NECK = 1.62


# =============================================================================
# 4. AM THANH    - tu tong hop, khong can file
# =============================================================================

SR = 44100


def _lp(x, k=24):
    if k <= 1:
        return x
    ker = np.ones(k, np.float32) / k
    return np.convolve(x, ker, mode='same')


def _env(n, a=0.005, d=0.3, p=2.0):
    t = np.linspace(0, 1, n, dtype=np.float32)
    at = max(1, int(n * a))
    e = np.ones(n, np.float32)
    e[:at] = np.linspace(0, 1, at, dtype=np.float32)
    e *= np.exp(-t / max(d, 1e-3)) ** p
    return e


def _n(sec):
    return int(SR * sec)


def make_bank(rng=None):
    rng = rng or np.random.default_rng(7)
    b = {}

    # thoi nen
    n = _n(0.55)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 40) * _env(n, .02, .13, 1.6)
    b['blow'] = x * 0.35

    # cong tac den
    n = _n(0.12)
    x = rng.normal(0, 1, n).astype(np.float32) * _env(n, .001, .012, 1.0)
    b['switch'] = _lp(x, 3) * 0.45

    # cua mo (ken ket)
    n = _n(1.3)
    t = np.linspace(0, 1.3, n, dtype=np.float32)
    f = 190 + 120 * np.sin(t * 7.0) + 60 * t
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 60) * 0.07
    b['door'] = (x * _env(n, .08, .55, 1.0)).astype(np.float32)

    # dong sam cua
    n = _n(0.9)
    t = np.linspace(0, 0.9, n, dtype=np.float32)
    x = np.sin(2 * np.pi * 68 * t) * np.exp(-t * 9) * 0.6
    x += np.sin(2 * np.pi * 41 * t) * np.exp(-t * 5) * 0.5
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 14) * np.exp(-t * 26) * 0.4
    b['shut'] = x

    # tieng nen phong (loop)
    n = _n(6.0)
    t = np.linspace(0, 6.0, n, dtype=np.float32)
    x = (np.sin(2 * np.pi * 44 * t) * .18 + np.sin(2 * np.pi * 45.7 * t) * .14 +
         np.sin(2 * np.pi * 88.5 * t) * .05)
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 300) * 0.9
    fade = np.minimum(1, np.minimum(t / .8, (6.0 - t) / .8))
    b['ambience'] = (x * fade * 0.5).astype(np.float32)

    # nhip tim
    n = _n(1.5)
    t = np.linspace(0, 1.5, n, dtype=np.float32)
    def thump(t0, amp):
        tt = np.clip(t - t0, 0, None)
        return np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 15) * amp * (t >= t0)
    b['heart'] = (thump(0.0, .85) + thump(0.33, .55)).astype(np.float32)

    # tieng thi tham
    n = _n(2.6)
    t = np.linspace(0, 2.6, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 25)
    x *= (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t)) * np.minimum(1, t / .4) * np.exp(-t * .5)
    b['whisper'] = x * 0.45

    # cu danh cuoi
    n = _n(2.4)
    t = np.linspace(0, 2.4, n, dtype=np.float32)
    f = 330 * np.exp(-t * 2.4) + 32
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) * 0.85
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 8) * np.exp(-t * 9) * 0.6
    x += np.sin(2 * np.pi * 36 * t) * np.exp(-t * 1.1) * 0.6
    b['stinger'] = x

    # can bang am luong
    target = dict(blow=.50, switch=.45, door=.42, shut=.88, ambience=.26,
                  heart=.70, whisper=.30, stinger=1.0)
    for k, v in b.items():
        pk = float(np.abs(v).max())
        if pk > 1e-6:
            b[k] = (v / pk * target.get(k, .6)).astype(np.float32)
    return b


class Audio:
    """Boc pygame.mixer; loi gi cung khong lam vo game."""

    def __init__(self, pygame=None, volume=0.8):
        self.ok = False
        self.master = 1.0
        self.snd = {}
        self.pg = pygame
        self.chan_amb = None
        if pygame is None:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(SR, -16, 2, 512)
            info = pygame.mixer.get_init()
            if not info:
                return
            ch = info[2]
            bank = make_bank()
            bank.update(make_bank2())
            for k, v in bank.items():
                a = np.clip(v, -1, 1)
                a = (a * 32767 * volume).astype(np.int16)
                if ch == 2:
                    a = np.repeat(a[:, None], 2, axis=1)
                self.snd[k] = pygame.sndarray.make_sound(np.ascontiguousarray(a))
            pygame.mixer.set_num_channels(16)
            self.ok = True
        except Exception as e:
            print("[audio] tat tieng:", e)
            self.ok = False

    def set_master(self, v):
        self.master = max(0.0, min(1.0, float(v)))
        if self.ok and self.chan_amb:
            try:
                self.chan_amb.set_volume(0.55 * self.master)
            except Exception:
                pass

    def play(self, name, vol=1.0):
        if not self.ok or name not in self.snd or self.master <= 0.001:
            return
        try:
            if name == 'ambience':
                c = self.snd[name].play(loops=-1, fade_ms=1500)
                if c:
                    c.set_volume(0.55 * self.master)
                self.chan_amb = c
            else:
                c = self.snd[name].play()
                if c:
                    c.set_volume(vol * self.master)
        except Exception:
            pass

    def stop(self):
        if self.ok:
            try:
                self.pg.mixer.stop()
            except Exception:
                pass


def make_bank2(rng=None):
    """Am thanh rieng cho Chuong 1."""
    rng = rng or np.random.default_rng(21)
    b = {}
    n = _n(1.0)
    t = np.linspace(0, 1.0, n, dtype=np.float32)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 7) * .8
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 12) * np.exp(-t * 14) * .7
    b['land'] = x                                                   # tiep dat

    n = _n(2.2)                                                      # roi xuong
    t = np.linspace(0, 2.2, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 90) * (t / 2.2) ** 2
    b['fall'] = x

    n = _n(1.6)                                                      # chet
    t = np.linspace(0, 1.6, n, dtype=np.float32)
    f = 220 * np.exp(-t * 2.0) + 28
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3)
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 10) * np.exp(-t * 6) * .7
    b['die'] = x

    n = _n(1.7)                              # tieng het luc bi tom - rat to
    t = np.linspace(0, 1.7, n, dtype=np.float32)
    f = 760 * np.exp(-t * 1.15) + 105 + 55 * np.sin(2 * np.pi * 6.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * .55 + np.sin(ph * 2.01) * .32 + np.sin(ph * .5) * .42
    x += rng.normal(0, 1, n).astype(np.float32) * .6 * np.exp(-t * 1.3)
    env = np.clip(t / 0.010, 0, 1) * np.exp(-t * 1.0)        # vao that gat
    b['scream'] = np.tanh(x * env * 3.4).astype(np.float32)

    n = _n(.45)                                                      # nhat do
    t = np.linspace(0, .45, n, dtype=np.float32)
    x = np.sin(2 * np.pi * (900 + 500 * t) * t) * np.exp(-t * 11) * .5
    b['pickup'] = x

    n = _n(.5)                                                       # khoa, khong mo duoc
    t = np.linspace(0, .5, n, dtype=np.float32)
    x = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 20) * .6
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 6) * np.exp(-t * 30) * .5
    b['locked'] = x

    n = _n(1.8)                                                      # mo ket
    t = np.linspace(0, 1.8, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 30) * np.exp(-t * 2.2) * .5
    x += np.sin(2 * np.pi * 120 * t) * np.exp(-t * 3) * .5
    b['safe'] = x

    n = _n(1.1)                                                      # sung
    t = np.linspace(0, 1.1, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 4) * np.exp(-t * 18)
    x += np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) * .8
    b['shot'] = x

    # --- tieng nap dan: ba cu, dung rieng tung cu de khop voi tay
    n = _n(.26)                                                      # rut bang ra
    t = np.linspace(0, .26, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 3) * np.exp(-t * 34) * 1.2
    x += np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 44) * .30
    x += np.sin(2 * np.pi * 420 * t) * np.exp(-t * 26) * .18
    b['nap_ra'] = x

    n = _n(.30)                                                      # dong bang vao
    t = np.linspace(0, .30, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 6) * np.exp(-t * 26) * 1.5
    x += np.sin(2 * np.pi * 150 * t) * np.exp(-t * 17) * .75
    x += np.sin(2 * np.pi * 760 * t) * np.exp(-t * 38) * .22
    b['nap_vao'] = x

    n = _n(.22)                                                      # len nong
    t = np.linspace(0, .22, n, dtype=np.float32)
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 2) * np.exp(-t * 40) * 1.3
    x += np.sin(2 * np.pi * 2550 * t) * np.exp(-t * 60) * .34
    x += np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 48) * .26
    b['nap_len'] = x

    n = _n(.6)                                                       # manh vo
    x = _lp(rng.normal(0, 1, n).astype(np.float32), 3) * _env(n, .002, .09, 1.4)
    b['glass'] = x * .8

    n = _n(2.6)                                                      # tieng gam
    t = np.linspace(0, 2.6, n, dtype=np.float32)
    f = 62 + 26 * np.sin(2 * np.pi * .7 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .8
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 35) * .6
    x *= np.minimum(1, t / .5) * np.exp(-t * .55)
    b['growl'] = x

    n = _n(2.0)                                                      # cong mo
    t = np.linspace(0, 2.0, n, dtype=np.float32)
    f = 150 + 90 * np.sin(t * 5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .12
    x += _lp(rng.normal(0, 1, n).astype(np.float32), 50) * .12
    b['gate'] = x * _env(n, .1, .9, 1.0)

    n = _n(.9)                                                       # dich chuyen
    t = np.linspace(0, .9, n, dtype=np.float32)
    f = 40 * np.exp(t * 3.6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .2)
    b['warp'] = x

    n = _n(1.0)                                                      # coi bao dong ket sat
    t = np.linspace(0, 1.0, n, dtype=np.float32)
    f = 760 + 520 * (0.5 - 0.5 * np.cos(2 * np.pi * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * .55 + np.sin(ph * 2.01) * .25
    b['coi'] = _lp(x.astype(np.float32), 2) * _env(n, .01, .05, 1.0)

    n = _n(.16)                                                      # tach: chot ket bat
    t = np.linspace(0, .16, n, dtype=np.float32)
    x = np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 60) + rng.normal(0, 1, n) * np.exp(-t * 90) * .6
    b['tach'] = x.astype(np.float32)

    target = dict(land=.7, fall=.35, die=.95, pickup=.45, locked=.5, safe=.6, coi=.95, tach=.9,
                  shot=1.0, glass=.7, growl=.75, gate=.5, warp=.8,
                  nap_ra=.42, nap_vao=.52, nap_len=.40)
    for k, v in b.items():
        pk = float(np.abs(v).max())
        if pk > 1e-6:
            b[k] = (v / pk * target.get(k, .6)).astype(np.float32)
    return b


# =============================================================================
# 5. MO DAU      - kich ban tiec sinh nhat
# =============================================================================

EYE_H = 1.66
SPEED = 2.35
MOUSE_SENS = 0.0026

SPEAKER_IDX = {"Minh": 0, "Thảo": 1, "Khoa": 2}


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


CAKE = (0.0, -0.9)
SWITCH = (-3.85, 0.95)
BED = (-7.5, -2.0)

# ---------------------------------------------------------------- kich ban
# (thoi diem, nguoi noi, cau thoai)  -- nguoi noi "" = suy nghi cua nhan vat
PARTY_LINES = [
    (0.6, "Minh", "Chúc mừng sinh nhật mày! 18 tuổi rồi đấy."),
    (4.2, "Thảo", "Thổi nến đi, ước gì thì ước nhanh lên."),
    (8.0, "Khoa", "Mười tám. Đủ tuổi rồi nhỉ."),
    (11.2, "Minh", "Đủ tuổi gì cơ?"),
    (13.6, "Khoa", "... Đủ tuổi uống rượu. Mày nghĩ gì thế?"),
    (17.4, "Thảo", "Ê, thổi nến đi chứ. Nến chảy xuống bánh hết rồi kìa."),
    (21.5, "", "Sao nãy giờ cả ba đứa không đứa nào chớp mắt thế nhỉ."),
]
WISH_LINES = [
    (0.4, "Thảo", "Yeahhh! Chúc mừng sinh nhật!"),
    (3.0, "Khoa", "Mày ước gì thế? Nói ra là không linh đâu."),
    (5.8, "", "Tao ước... năm nay đừng có gì thay đổi cả."),
    (8.4, "Khoa", "Muộn rồi. Mày ước xong thì nó cũng nghe xong rồi."),
]
CLOCK_LINES = [
    (0.8, "Khoa", "Ơ khoan... mấy giờ rồi nhỉ?"),
    (3.4, "Khoa", "Hai hai giờ. Đúng giờ rồi đấy."),
    (6.0, "Minh", "Thôi chết. Muộn rồi, bọn tao phải về đây."),
    (8.8, "Thảo", "Mai bọn tao qua dọn giúp cho. Ngủ ngon nhé."),
    (11.0, "", "Nãy giờ chưa đứa nào hỏi bố mẹ mình đi đâu."),
]
LEAVE_LINES = [
    (1.2, "Minh", "Sinh nhật vui vẻ nhé. Khoá cửa cẩn thận đấy."),
    (4.4, "Thảo", "Mà khoá hay không thì cũng thế thôi."),
    (7.6, "", "..."),
    (8.8, "", "Nó vừa nói gì thế?"),
]
ALONE_LINES = [
    (1.0, "", "Thôi... cũng muộn rồi."),
    (4.0, "", "Mai dọn sau. Đi ngủ đã."),
    (7.8, "", "Nhà im quá. Im hơn cả lúc chưa ai đến."),
]
LIE_LINES = [
    # (giay, nguoi noi, cau) - nguoi choi tu noi thi de nguoi noi la ""
]

# ====================== CHU DO LUC DANG NGU ======================
# Danh ra tung chu mot, mau chay xuong duoi tung chu.
# Them cau thi them vao ca bon cai tuple ben duoi cho du so phan tu.
MSG_NGU = ("MÀY LÀ VẬT HIẾN TẾ CỦA TA",)
MSG_TOC = (0.085,)                  # giay cho moi chu, tung cau
MSG_GIU = (2.6,)                    # danh xong roi giu lai bao lau
MSG_TOI = (0.0,)                    # toi om bao lau truoc cau sau


def _lich_chu_do(t0=2.4):
    """Moc gio cua tung cau: (bat dau danh, danh xong, tat han)."""
    out, t = [], t0
    for i, cau in enumerate(MSG_NGU):
        xong = t + len(cau) * MSG_TOC[i]
        tat = xong + MSG_GIU[i]
        out.append((t, xong, tat))
        t = tat + MSG_TOI[i]
    return out


MSG_LICH = _lich_chu_do()


class Game:
    def __init__(self, rw=448, rh=252, fov=74):
        self.R = Renderer(rw, rh, fov)
        self.rw, self.rh = rw, rh
        self.nodes, (self.tx, self.tz) = build_world()
        self.N = self.nodes

        # 3 nguoi ban: moi nguoi 4 node (than / dau / mieng ngam / mieng ha)
        self.paths = [None, None, None]
        # ngoi dung vao ba cai ghe quanh ban
        self.home = [(-1.50, -1.00, -np.pi / 2), (1.50, -1.00, np.pi / 2), (0.20, -2.15, np.pi)]
        self.pers, self.pstate = [], []
        for i, (x, z, yaw) in enumerate(self.home):
            self.pers.append({k: self.N[f'p{i}{k}'] for k in
                              ('b', 'bs', 'h', 'm0', 'm1',
                               'legL', 'legR', 'armL', 'armR')})
            self.pstate.append(dict(pos=np.array([x, 0.0, z], np.float32), yaw=yaw,
                                    base=yaw, hyaw=0.0, hpitch=0.0, dead=False,
                                    stand=0.0, walk=0.0))

        # camera
        self.pos = np.array([0.0, EYE_H, 3.2], np.float32)
        self.yaw, self.pitch = 0.0, -0.04
        self.bob = 0.0
        self.last_dt = 1 / 60.0

        # anh sang
        self.lamp = Light((0, 2.46, -0.9), (255, 228, 182), 2.45, 4.3)
        self.cand = Light((self.tx, 1.24, self.tz), (255, 182, 104), 0.85, 1.15)
        self.moon = Light((-9.95, 1.65, -0.35), (118, 146, 215), 1.05, 3.5)
        self.moon2 = Light((-8.2, 1.15, -1.1), (84, 108, 170), 0.40, 2.4)
        self.lamp_on, self.cand_on = 1.0, 1.0

        # trang thai kich ban
        self.phase = "FADE_IN"
        self.t = 0.0
        self.total = 0.0
        self.sub = None          # (speaker, text, het_han)
        self.objective = ""
        self.prompt = ""
        self.fade = 1.0          # 1 = den kin
        self.eyelid = 0.0        # 0..1
        self.msg_chars = 0
        self.msg_i = 0           # dang danh cau thu may trong man chu do
        self.dread = 0.0         # vien do bop dan vao giua man hinh
        self.locked = True       # khoa dieu khien
        self.door_yaw = 0.0
        self.shake = 0.0
        self.events = []         # am thanh can phat: danh sach ten
        self.done = False
        self._fired = set()
        self.opt = {'fog': True}

    # ------------------------------------------------------------ tien ich
    def say(self, speaker, text, dur=None):
        if dur is None:
            dur = max(2.4, min(6.0, 1.1 + len(text) * 0.062))
        self.sub = (speaker, text, self.total + dur)

    def run_lines(self, lines, tag):
        for i, (tt, sp, tx) in enumerate(lines):
            key = (tag, i)
            if self.t >= tt and key not in self._fired:
                self._fired.add(key)
                self.say(sp, tx)

    def near(self, target, r=1.75):
        dx = self.pos[0] - target[0]
        dz = self.pos[2] - target[1]
        return dx * dx + dz * dz < r * r

    def goto(self, phase):
        self.phase = phase
        self.t = 0.0

    # ------------------------------------------------------------ cap nhat
    def update(self, dt, inp):
        dt = min(dt, 0.06)
        self.last_dt = dt
        self.t += dt
        self.total += dt
        self.events = []
        if self.sub and self.total > self.sub[2]:
            self.sub = None

        if not self.locked:
            self.look(inp.get('look', (0, 0)))
            self.walk(dt, inp.get('move', (0, 0)))

        getattr(self, "ph_" + self.phase.lower())(dt, inp)

        # nen: tat/bat
        self.N['flames'].visible = self.cand_on > 0.5
        self.cand.intensity = 0.85 * self.cand_on
        self.lamp.intensity = 2.45 * self.lamp_on
        self.N['lamp'].E[:] = np.where(self.N['lamp'].E > 0, 1.5 * self.lamp_on + 0.02, 0)
        self.N['door'].yaw = self.door_yaw

        # cat bot phong khong nhin thay -> chay nhanh hon
        in_br = self.pos[0] < -4.4
        self.N['bedroom'].visible = self.pos[0] < -1.6
        for k in ('decor', 'clock', 'party', 'candles', 'door'):
            self.N[k].visible = not in_br
        self.N['flames'].visible = (not in_br) and self.cand_on > 0.5
        self.sync_people(in_br)

    # --------------------------------------------------- nguoi: dong bo node
    def sync_people(self, in_br):
        spk = self.sub[0] if self.sub else None
        talker = SPEAKER_IDX.get(spk, -1)
        for i, d in enumerate(self.pers):
            st = self.pstate[i]
            alive = (not st['dead']) and (not in_br)
            k_up = st['stand']
            up = k_up >= 0.5
            ny = NECK_SIT + (NECK_Y - NECK_SIT) * k_up
            neck = np.array([0.0, ny, 0.0], np.float32)
            sway = 0.05 * math.sin(self.total * 0.8 + i * 2.1)
            nod = 0.012 * math.sin(self.total * 1.3 + i)
            moving = self.paths[i] is not None
            if moving:
                st['walk'] += self.last_dt * 7.4
            amp = 0.46 if moving else 0.0
            swg = math.sin(st['walk']) * amp
            Rb = rot_y(st['yaw'])
            limb = {'legL': (-1, HIP, 1.0), 'legR': (1, HIP, -1.0),
                    'armL': (-1, SHO, -0.8), 'armR': (1, SHO, 0.8)}
            for k, n in d.items():
                if k == 'b':
                    n.visible = alive and up
                    n.pos, n.yaw, n.pitch = st['pos'], st['yaw'], 0.0
                elif k == 'bs':
                    n.visible = alive and not up
                    n.pos, n.yaw, n.pitch = st['pos'], st['yaw'], 0.0
                elif k in limb:
                    sx, pv, mul = limb[k]
                    n.visible = alive and up
                    off = np.array([sx * pv[0], pv[1], pv[2]], np.float32)
                    n.pos = st['pos'] + (Rb @ off)
                    n.yaw = st['yaw']
                    n.pitch = swg * mul
                else:
                    n.visible = alive
                    n.pos = st['pos'] + neck
                    n.yaw = st['yaw'] + st['hyaw'] + sway
                    n.pitch = st['hpitch'] + nod
            openm = (i == talker) and math.sin(self.total * 17.0) > -0.15
            d['m0'].visible = alive and not openm
            d['m1'].visible = alive and openm

    def aim_person(self, i, pt, k, body_share=0.62):
        """Quay nguoi thu i nhin vao diem pt. k=0 binh thuong, k=1 nhin han."""
        st = self.pstate[i]
        if k <= 0.001:
            st['yaw'], st['hyaw'], st['hpitch'] = st['base'], 0.0, 0.0
            return
        dx = pt[0] - float(st['pos'][0])
        dz = pt[2] - float(st['pos'][2])
        want = math.atan2(-dx, -dz)
        delta = (want - st['base'] + math.pi) % (2 * math.pi) - math.pi
        st['yaw'] = st['base'] + delta * body_share * k
        st['hyaw'] = delta * (1 - body_share) * k
        eh = EYE_Y - (NECK_Y - NECK_SIT) * (1.0 - st['stand'])
        dy = pt[1] - (float(st['pos'][1]) + eh)
        st['hpitch'] = math.atan2(dy, max(0.3, math.hypot(dx, dz))) * k

    # ------------------------------------------------------------ dieu khien
    def look(self, rel):
        dx, dy = rel
        self.yaw -= dx * MOUSE_SENS
        self.pitch -= dy * MOUSE_SENS
        self.pitch = max(-1.35, min(1.35, self.pitch))

    def walk(self, dt, mv):
        mx, mz = mv
        if mx == 0 and mz == 0:
            self.bob *= 0.90
            return
        n = math.hypot(mx, mz)
        mx, mz = mx / n, mz / n
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
        vx = (fx * mz + rx * mx) * SPEED * dt
        vz = (fz * mz + rz * mx) * SPEED * dt
        if can_stand(self.pos[0] + vx, self.pos[2]):
            self.pos[0] += vx
        if can_stand(self.pos[0], self.pos[2] + vz):
            self.pos[2] += vz
        self.bob = min(1.0, self.bob + dt * 5)

    # ------------------------------------------------------------ cac man
    def ph_fade_in(self, dt, inp):
        self.fade = max(0.0, 1.0 - self.t / 2.6)
        self.locked = True
        if self.t > 1.0 and ('intro', 0) not in self._fired:
            self._fired.add(('intro', 0))
            self.say("", "Sinh nhật thứ 18 của mày.", 4.0)
        if self.t > 3.2:
            self.locked = False
            self.goto("PARTY")

    def ph_party(self, dt, inp):
        self.run_lines(PARTY_LINES, 'party')
        self.objective = "Thổi nến"
        if self.t > 5.0 and self.near(CAKE, 1.95):
            self.prompt = "[E]  Thổi nến"
            if inp.get('interact'):
                self.cand_on = 0.0
                self.events.append('blow')
                self.prompt = ""
                self.goto("WISH")
        else:
            self.prompt = ""

    def ph_wish(self, dt, inp):
        self.objective = ""
        self.lamp_on = 0.30 if self.t < 2.2 else 1.0
        self.run_lines(WISH_LINES, 'wish')
        if self.t > 12.4:
            self.goto("CLOCK")

    def ph_clock(self, dt, inp):
        self.run_lines(CLOCK_LINES, 'clock')
        t = self.t
        if t < 1.0:
            k = 0.0
        elif t < 2.4:
            k = _smooth((t - 1.0) / 1.4)        # ngoai dau ra sau nhin dong ho
        elif t < 5.4:
            k = 1.0                              # giu nguyen, doc gio
        else:
            k = 1.0 - _smooth((t - 5.4) / 1.4)   # quay lai
        self.aim_person(2, CLOCK_PT, k * 0.88, body_share=0.52)
        if 2.6 < t < 5.4:
            self.aim_person(1, CLOCK_PT, _smooth((t - 2.6) / 1.2) * 0.75, body_share=0.35)
        elif 5.4 <= t < 6.8:
            self.aim_person(1, CLOCK_PT, (1 - _smooth((t - 5.4) / 1.4)) * 0.75, body_share=0.35)
        if self.t > 12.0:
            for i in range(3):
                sx, sz, _ = self.home[i]
                self.paths[i] = [(sx * 0.5, 2.2 + i * 0.5), (0.0, 4.4), (0.0, 6.6)]
            self.events.append('door')
            self.goto("LEAVE")

    def ph_leave(self, dt, inp):
        self.run_lines(LEAVE_LINES, 'leave')
        for i in range(3):          # dung day khoi ghe
            self.pstate[i]['stand'] = min(1.0, self.pstate[i]['stand'] + dt / 0.75)
        self.door_yaw = -1.45 * min(1.0, self.t / 1.1) if self.t < 7.0 \
            else -1.45 * max(0.0, 1.0 - (self.t - 7.0) / 0.5)
        if self.t > 7.4 and ('leave', 'shut') not in self._fired:
            self._fired.add(('leave', 'shut'))
            self.events.append('shut')
        for i in range(3):
            self.step_person(i, dt)
        if self.t > 10.8:
            for i in range(3):
                self.pstate[i]['dead'] = True
            self.goto("ALONE")

    def step_person(self, i, dt):
        p = self.paths[i]
        if not p:
            return
        st = self.pstate[i]
        tx, tz = p[0]
        d = np.array([tx - st['pos'][0], 0, tz - st['pos'][2]], np.float32)
        dist = float(np.linalg.norm(d))
        if dist < 0.12:
            p.pop(0)
            if not p:
                self.paths[i] = None
            return
        d /= dist
        st['stand'] = 1.0
        st['pos'] = st['pos'] + d * (1.55 * dt)
        st['yaw'] = st['base'] = math.atan2(-float(d[0]), -float(d[2]))
        st['hyaw'] = st['hpitch'] = 0.0
        st['pos'][1] = abs(math.sin(self.total * 7 + i)) * 0.035

    def ph_alone(self, dt, inp):
        self.run_lines(ALONE_LINES, 'alone')
        self.objective = "Tắt đèn"
        if self.near(SWITCH, 1.45):
            self.prompt = "[E]  Tắt đèn"
            if inp.get('interact'):
                self.lamp_on = 0.0
                self.events.append('switch')
                self.prompt = ""
                self.objective = ""
                self.goto("DARK")
        else:
            self.prompt = ""

    def ph_dark(self, dt, inp):
        self.objective = "Về phòng ngủ"
        if self.t > 1.5 and ('dark', 0) not in self._fired:
            self._fired.add(('dark', 0))
            self.events.append('ambience')
        if self.near(BED, 1.7):
            self.objective = ""
            self.prompt = "[E]  Lên giường"
            if inp.get('interact'):
                self.prompt = ""
                self.lie_from = (self.pos.copy(), self.yaw, self.pitch)
                self.goto("LIE")
        else:
            self.prompt = ""

    def ph_lie(self, dt, inp):
        self.locked = True
        k = min(1.0, self.t / 2.4)
        k = k * k * (3 - 2 * k)
        p0, y0, pi0 = self.lie_from
        tgt = np.array([-7.5, 0.80, -2.45], np.float32)
        self.pos = p0 * (1 - k) + tgt * k
        ty = math.pi * 0.98
        dy = (ty - y0 + math.pi) % (2 * math.pi) - math.pi
        self.yaw = y0 + dy * k
        self.pitch = pi0 * (1 - k) + 1.02 * k
        self.run_lines(LIE_LINES, 'lie')
        if self.t > 7.5:
            self.events.append('heart')
            self.goto("SLEEP")

    def ph_sleep(self, dt, inp):
        # chop mat vai lan roi nham han
        t = self.t
        if t < 1.1:
            self.eyelid = 0.75 * max(0.0, math.sin(t * 5.4))
        elif t < 2.0:
            self.eyelid = 0.1
        elif t < 2.9:
            self.eyelid = 0.9 * max(0.0, math.sin((t - 2.0) * 3.5))
        else:
            self.eyelid = min(1.0, (t - 2.9) / 2.3)
        if self.eyelid >= 1.0:
            self.goto("MESSAGE")

    def ph_message(self, dt, inp):
        """Nham mat xong thi co cai gi do noi thang vao trong dau.

        Cau trong MSG_NGU danh ra tung chu, mau chay xuong duoi theo. Danh
        xong, giu lai mot nhip la vao thang chuong 1, khong co man tieu de."""
        self.eyelid = 1.0
        t = self.t
        self.msg_i, self.msg_chars = -1, 0
        for i, (go, xong, tat) in enumerate(MSG_LICH):
            if go <= t < tat:                       # dang hien cau thu i
                self.msg_i = i
                self.msg_chars = min(len(MSG_NGU[i]),
                                     int((t - go) / MSG_TOC[i]) + 1)
                self.dread = min(1.0, 0.45 + (t - go) / 3.0)
                break
        else:
            self.dread = max(0.0, self.dread - dt * 2.2)   # giua hai cau: toi om

        for i, (go, xong, tat) in enumerate(MSG_LICH):
            if t > go and ('m_go', i) not in self._fired:
                self._fired.add(('m_go', i))
                self.events.append('whisper')
            if t > xong and ('m_xong', i) not in self._fired:
                self._fired.add(('m_xong', i))
                if i == len(MSG_NGU) - 1:           # cau chot: cu dam
                    self.events.append('stinger')
                    self.shake = 1.0
                else:
                    self.events.append('heart')
                    self.shake = 0.55
        self.shake = max(0.0, self.shake - dt * 1.4)
        if t > MSG_LICH[-1][2] + 1.2:
            self.done = True        # khong co man tieu de nua: vao thang ch1

    # ------------------------------------------------------------ ve
    def lights(self):
        L = []
        if self.lamp.intensity > 0.01:
            L.append(self.lamp)
        if self.cand.intensity > 0.01:
            L.append(self.cand)
        L.append(self.moon)
        L.append(self.moon2)
        return L

    def ambient(self):
        warm = np.array([30, 25, 21], np.float32) * self.lamp_on
        cold = np.array([7, 8, 14], np.float32)
        return tuple(np.maximum(warm, cold))

    def frame(self):
        eye = self.pos.copy()
        if not self.locked:
            eye[1] += math.sin(self.total * 8.5) * 0.022 * self.bob
            eye[1] += math.sin(self.total * 1.6) * 0.008
        yaw, pitch = self.yaw, self.pitch
        if self.shake > 0:
            yaw += math.sin(self.total * 61) * 0.02 * self.shake
            pitch += math.sin(self.total * 47) * 0.02 * self.shake
        fogd = 0.052 if self.lamp_on > 0.5 else 0.085
        if not self.opt.get('fog', True):
            fogd = 0.012
        img = self.R.render(list(self.N.values()), eye, yaw, pitch,
                            self.lights(), ambient=self.ambient(),
                            fog=(fogd, (8, 8, 13)),
                            grain=2.0 if self.lamp_on < 0.5 else 1.0)
        return img

    # text hien thi -> main.py ve len
    def hud(self):
        out = []
        if self.objective:
            out.append(('obj', self.objective))
        if self.prompt:
            out.append(('prompt', self.prompt))
        if self.sub:
            sp, tx, _ = self.sub
            out.append(('sub', (sp, tx)))
        if self.dread > 0.01:
            out.append(('dread', self.dread))
        if self.phase == "MESSAGE" and self.msg_i >= 0 and self.msg_chars > 0:
            out.append(('msg_mau', (MSG_NGU[self.msg_i], self.msg_chars)))
        return out


# =============================================================================
# 6. CHUONG 1    - vat ly, kho do, quai vat
# =============================================================================

GRAV = 17.0
JUMP_V = 6.6
SPD_CROUCH, SPD_WALK, SPD_RUN = 1.30, 2.60, 4.20
EYE_STAND, EYE_CROUCH = 1.66, 1.02
BODY_R = 0.24
FOOT_R = 0.34       # do tha khi dap vao ria be
COYOTE = 0.16       # van nhay duoc trong 0.16s sau khi roi khoi be
JUMP_BUF = 0.18     # bam nhay hoi som truoc khi tiep dat van an
DEATH_Y = -9.0
MOUSE_SENS = 0.0026
CULL = 13.5
CODE = "7 4 1 9"
BANG_DAN = 15        # mot bang day duoc bao nhieu vien
NAP_LAU = 1.75       # nap xong het bao nhieu giay
NAP_TIENG = ((0.02, 'nap_ra'), (0.78, 'nap_vao'), (0.92, 'nap_len'))


def nap_bang(f):
    """Bang dan dang o dau trong lan nap (f = 0..1).
    Tra ve (co_thay_khong, lech xuong bao nhieu met)."""
    if f < 0.32:                       # bang cu tuot ra, roi xuong
        return True, -(f / 0.32) * 0.075
    if f < 0.46:                       # da roi khoi tay
        return False, 0.0
    if f < 0.82:                       # bang moi dua len
        return True, -0.075 * (1.0 - (f - 0.46) / 0.36)
    return False, 0.0                  # da vao khop, nam trong than sung


def _clamp(v, a, b):
    return a if v < a else (b if v > b else v)


# ===================================================================== A*
class Nav:
    def __init__(self, bounds, blockers, cell=0.25, pad=0.24):
        x0, x1, z0, z1 = bounds
        self.cell, self.x0, self.z0 = cell, x0, z0
        self.nx = max(1, int((x1 - x0) / cell))
        self.nz = max(1, int((z1 - z0) / cell))
        xs = x0 + (np.arange(self.nx) + .5) * cell
        zs = z0 + (np.arange(self.nz) + .5) * cell
        X, Z = xs[:, None], zs[None, :]
        g = np.ones((self.nx, self.nz), bool)
        for (a, b, c, d, y0, y1) in blockers:
            if y1 <= 0.15:
                continue
            g &= ~((X > a - pad) & (X < b + pad) & (Z > c - pad) & (Z < d + pad))
        self.g = g

    def cell_of(self, x, z):
        i = int(_clamp((x - self.x0) / self.cell, 0, self.nx - 1))
        j = int(_clamp((z - self.z0) / self.cell, 0, self.nz - 1))
        return i, j

    def world(self, i, j):
        return (self.x0 + (i + .5) * self.cell, self.z0 + (j + .5) * self.cell)

    def nearest_free(self, i, j):
        if self.g[i, j]:
            return i, j
        for r in range(1, 9):
            for di in range(-r, r + 1):
                for dj in (-r, r):
                    a, b = i + di, j + dj
                    if 0 <= a < self.nx and 0 <= b < self.nz and self.g[a, b]:
                        return a, b
            for dj in range(-r, r + 1):
                for di in (-r, r):
                    a, b = i + di, j + dj
                    if 0 <= a < self.nx and 0 <= b < self.nz and self.g[a, b]:
                        return a, b
        return i, j

    def path(self, p0, p1, budget=5000):
        s = self.nearest_free(*self.cell_of(p0[0], p0[1]))
        t = self.nearest_free(*self.cell_of(p1[0], p1[1]))
        if s == t:
            return [self.world(*t)]
        g = self.g
        openh = [(0.0, s)]
        came, cost = {s: None}, {s: 0.0}
        R2 = math.sqrt(2)
        n = 0
        found = False
        while openh and n < budget:
            _, cur = heapq.heappop(openh)
            if cur == t:
                found = True
                break
            n += 1
            ci, cj = cur
            for di, dj, w in ((1, 0, 1.), (-1, 0, 1.), (0, 1, 1.), (0, -1, 1.),
                              (1, 1, R2), (1, -1, R2), (-1, 1, R2), (-1, -1, R2)):
                a, b = ci + di, cj + dj
                if not (0 <= a < self.nx and 0 <= b < self.nz) or not g[a, b]:
                    continue
                if di and dj and not (g[ci + di, cj] and g[ci, cj + dj]):
                    continue
                nc = cost[cur] + w
                if nc < cost.get((a, b), 1e18):
                    cost[(a, b)] = nc
                    h = math.hypot(a - t[0], b - t[1])
                    heapq.heappush(openh, (nc + h, (a, b)))
                    came[(a, b)] = cur
        if not found:
            return None
        out, c = [], t
        while c is not None:
            out.append(self.world(*c))
            c = came[c]
        out.reverse()
        return out[1:] if len(out) > 1 else out


# ================================================================= QUAI VAT
class Monster:
    def __init__(self, body, head, limbs, tents, nav, home, nav2=None):
        self._navs = [nav, nav2]          # luoi tim duong tang 1, tang 2
        self.tang = 0
        self.target_tang = 0
        self.cau = None                   # dang leo cau thang: dict(pts, i)
        self.cau_mo = True
        self.b, self.h = body, head
        self.limbs = limbs          # {'legL':Node, 'legR':..., 'armL':..., 'armR':...}
        self.tents = tents
        self.moving = False
        self.walk = 0.0
        self.pos = np.array([home[0], 0.0, home[1]], np.float32)
        self.yaw = 0.0
        self.state = 'sleep'
        self.hp = 6
        self.path = None
        self.target = None
        self.repath = 0.0
        self.stun = 0.0
        self.alert = 0.0
        self.growl_t = 2.0
        self.step_t = 0.0

    @property
    def nav(self):
        return self._navs[self.tang] or self._navs[0]

    @property
    def xz(self):
        return (float(self.pos[0]), float(self.pos[2]))

    def hear(self, pt, loud, tang=0):
        if self.state in ('sleep', 'dead'):
            return False
        if tang != self.tang:
            loud *= 0.5                   # tieng dong qua san nha nho di mot nua
            if not self.cau_mo:
                return False
        d = math.hypot(pt[0] - self.pos[0], pt[1] - self.pos[2])
        if d < loud:
            # tieng dong o gan cho cu thi giu duong dang di (khong tinh lai lien tuc
            # moi buoc chan - truoc day vi the ma no dung im tinh duong mai)
            moi = (self.target is None or tang != self.target_tang or
                   math.hypot(pt[0] - self.target[0], pt[1] - self.target[1]) > .8)
            self.target = pt
            self.target_tang = tang
            if moi:
                self.path = None
            self.state = 'hunt'
            self.alert = 9.0
            return True
        return False

    def _bat_dau_leo(self, len_):
        sx = (STAIR['x0'] + STAIR['x1']) / 2
        B = (sx, 0.0, STAIR['z_chan'] + .25)
        St = (sx, FLOOR2_Y, STAIR['z_dinh'] - .05)
        T = (LO2[1] + .50, FLOOR2_Y, STAIR['z_dinh'] - .15)
        self.cau = dict(pts=[B, St, T] if len_ else [T, St, B], i=1, len_=len_)
        self.path = None

    def _leo_tick(self, dt, spd):
        c = self.cau
        tx, ty, tz = c['pts'][c['i']]
        dx, dy, dz = tx - self.pos[0], ty - self.pos[1], tz - self.pos[2]
        dd = math.sqrt(dx * dx + dz * dz)
        if dd < .12:
            self.pos[1] = ty
            c['i'] += 1
            if c['i'] >= len(c['pts']):
                self.tang = 1 if c['len_'] else 0
                self.cau = None
                self.path = None
            return
        k = min(1.0, spd * .75 * dt / dd)
        self.pos[0] += dx * k
        self.pos[1] += dy * k
        self.pos[2] += dz * k
        self.yaw = math.atan2(-dx, -dz)
        self.moving = True
        self.walk += dt * 5.0

    def shot(self):
        self.hp -= 1
        self.flinch = 1.0
        if not hasattr(self, 'vet'):
            self.vet = []
        if len(self.vet) < 6:                       # them mot vet dan tren nguc / bung
            self.vet.append((random.uniform(-.15, .15), random.uniform(.92, 1.50), -.125))
        if self.hp <= 0:
            self.state = 'dead'                     # khong an di nua: xac do Chapter lo
            return 'kill'
        # trung dan chi giat nguoi (flinch) chu khong dung im - van lao tiep
        return 'hit'

    def wander_pt(self):
        # lang thang: thinh thoang tu len / xuong tang kia
        if self.cau_mo and self._navs[1] is not None and random.random() < .25:
            self.target_tang = 1 - self.tang
        else:
            self.target_tang = self.tang
        if self.target_tang != self.tang:
            return self.xz
        for _ in range(30):
            i = random.randrange(self.nav.nx)
            j = random.randrange(self.nav.nz)
            if self.nav.g[i, j]:
                return self.nav.world(i, j)
        return self.xz

    def update(self, dt, player_xz, ev, player_tang=0):
        self.flinch = max(0.0, getattr(self, 'flinch', 0.0) - dt * 2.6)
        if self.state in ('sleep', 'dead'):
            return
        if self.cau is not None:                      # dang leo cau thang
            self._leo_tick(dt, 2.95 if self.state == 'hunt' else 1.4)
            self.step_t += dt
            return
        if self.stun > 0:
            self.stun -= dt
            if self.stun <= 0:
                self.state = 'hunt'
                self.target = self.wander_pt()
                self.path = None
            return

        self.alert = max(0.0, self.alert - dt)
        if self.state == 'hunt' and self.alert <= 0:
            self.state = 'wander'
            self.target = None

        # nghe thay hoi tho / buoc rat gan (cung tang moi tinh)
        d_pl = math.hypot(player_xz[0] - self.pos[0], player_xz[1] - self.pos[2])
        if player_tang != self.tang:
            d_pl = 99.0
        if d_pl < 2.2:
            if (self.target is None or
                    math.hypot(self.target[0] - player_xz[0],
                               self.target[1] - player_xz[1]) > 0.6):
                self.target = player_xz
                self.path = None
            self.state = 'hunt'
            self.alert = max(self.alert, 5.0)
            self.target_tang = self.tang

        if self.target is None:
            self.target = self.wander_pt()
            self.path = None

        # muc tieu o tang kia: di toi dau cau thang truoc
        di = self.target
        if self.target_tang != self.tang and self.cau_mo and self._navs[1] is not None:
            sx = (STAIR['x0'] + STAIR['x1']) / 2
            di = (sx, STAIR['z_chan'] + .25) if self.tang == 0 else \
                (LO2[1] + .50, STAIR['z_dinh'] - .15)
            if math.hypot(di[0] - self.pos[0], di[1] - self.pos[2]) < .35:
                self._bat_dau_leo(self.tang == 0)
                return
        elif self.target_tang != self.tang:
            self.target_tang = self.tang
            self.target = None
            return

        self.repath -= dt
        if self.path is None or self.repath <= 0:
            self.repath = 0.75
            self.path = self.nav.path(self.xz, di)

        spd = 2.95 if self.state == 'hunt' else 1.00
        self.moving = False
        if not self.path and d_pl < 3.2:
            # rat gan ma khong tim duoc duong (nguoi choi nup sau do dac) -> lao thang
            dx, dz = player_xz[0] - self.pos[0], player_xz[1] - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd > 0.05:
                self.pos[0] += dx / dd * spd * dt
                self.pos[2] += dz / dd * spd * dt
                self.yaw = math.atan2(-dx, -dz)
                self.moving = True
        if self.path:
            tx, tz = self.path[0]
            dx, dz = tx - self.pos[0], tz - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd < 0.18:
                self.path.pop(0)
                if not self.path and self.target_tang == self.tang:
                    self.target = None
            else:
                self.pos[0] += dx / dd * spd * dt
                self.pos[2] += dz / dd * spd * dt
                self.moving = True
                want = math.atan2(-dx, -dz)
                dy = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
                self.yaw += dy * min(1.0, dt * 6)
        if self.moving:
            self.walk += dt * (6.6 if self.state == 'hunt' else 3.2)
        nen = FLOOR2_Y if self.tang == 1 else 0.0
        self.pos[1] = nen + (abs(math.sin(self.walk)) * 0.018 if self.moving else 0.0)
        self.step_t += dt * (1.6 if self.state == 'hunt' else 0.7)

        self.growl_t -= dt
        if self.growl_t <= 0:
            self.growl_t = random.uniform(5.0, 11.0) if self.state != 'hunt' \
                else random.uniform(2.2, 4.0)
            vol = _clamp(1.25 - d_pl / 16.0, 0.12, 1.0)
            ev.append(('growl', vol))

    def hide(self):
        self.b.visible = self.h.visible = False
        for nd in self.limbs.values():
            nd.visible = False
        for nd, _, _ in self.tents:
            nd.visible = False

    def sync(self):
        if self.state == 'dead':
            return
        fl = getattr(self, 'flinch', 0.0)
        self.b.pos = self.pos
        self.b.yaw = self.yaw
        hyaw = self.yaw + 0.22 * math.sin(self.step_t * 1.1)
        neck = np.array([0, MON_NECK, 0], np.float32)
        self.h.pos = self.pos + neck
        self.h.yaw = hyaw
        self.h.pitch = -0.18
        # chan tay vung theo nhip buoc
        Rb = rot_y(self.yaw)
        amp = (0.62 if self.state == 'hunt' else 0.40) if self.moving else 0.0
        sw = math.sin(self.walk) * amp
        lean = -0.10 if self.moving else 0.0
        self.b.pitch = lean + 0.45 * fl                   # trung dan: giat nguoi ngua ra sau
        self.h.pitch = -0.18 + 0.60 * fl
        for key, (sx, pv, mul) in (
                ('legL', (-1, MON_HIP, 1.0)), ('legR', (1, MON_HIP, -1.0)),
                ('armL', (-1, MON_SHO, -0.75)), ('armR', (1, MON_SHO, 0.75))):
            nd = self.limbs[key]
            off = np.array([sx * pv[0], pv[1], pv[2]], np.float32)
            nd.pos = self.pos + (Rb @ off)
            nd.yaw = self.yaw
            nd.pitch = sw * mul + (0.06 if key.startswith('arm') else 0.0)

        R = rot_y(hyaw)
        t = self.step_t
        for nd, root, ph in self.tents:
            nd.pos = self.pos + neck + (R @ root)
            nd.yaw = hyaw + 0.34 * math.sin(t * 1.7 + ph)
            nd.pitch = 0.26 * math.sin(t * 1.25 + ph * 1.6)


# =================================================================== CHUONG
class Chapter:
    def __init__(self, rw=448, rh=252, fov=76):
        self.R = Renderer(rw, rh, fov)
        self.area = None
        self.phase = "NAM"
        self.t = self.total = 0.0
        self.sub = None
        self.objective = ""
        self.prompt = ""
        self.note = ""
        self.note_t = 0.0
        self.fade = 1.0
        self.eyelid = 0.0
        self.red = 0.0
        self.events = []
        self.done = False
        self.next_chapter = False
        self._fired = set()
        self.locked = True
        self.deaths = 0
        self.dead_t = 0.0
        self.scare_t = 0.0        # >0 la dang bi hu tan mat
        self.chet_han = False     # chet la het, lam lai ca game tu dau
        self.opt = {'fog': True}

        # nguoi choi
        self.vel_y = 0.0
        self.on_ground = False
        self.coyote = 0.0
        self.jump_buf = 0.0
        self.crouch = False
        self.eye = EYE_STAND
        self.yaw, self.pitch = 0.0, -0.25
        self.xac, self.cui, self.khoa_xac, self.rung_cam = None, 0.0, False, 0.0
        self.bao_dong, self.canh_bao_t = 0.0, 0.0
        self.bob = 0.0
        self.step_t = 0.0
        self.stand_k = 0.0

        # kho do
        self.inv = dict(torch=False, keys=[], paper=False, batt=0,
                        gun=False, ammo=0, box=0, le=0, gatekey=False,
                        key2=False)
        self.torch_on = False
        self.torch_batt = 0.0
        self.safe_open = False
        self.gate_open = False
        self.cong_i = 0          # dang o cau thoai thu may cua canh cong
        self.cong_t = 0.0        # luc cau do hien ra (chong bam E dinh hai cau)
        self.mat_k = 0.0         # con mat tren cong mo bao nhieu: 0 nham, 1 mo
        self.nem_t = -1.0        # dong ho luc cong nem den + giay ra (-1: chua nem)
        self.den_dat = None      # anh den pin dang nam duoi dat (Light) hoac None
        self.doc_k = 0.0         # manh giay dang gio len doc bao nhieu: 0 ha, 1 gio
        self.doc_mo = False
        self.glass_cd = 0.0
        self.noise_cd = 0.0
        self.recoil = 0.0
        self.muzzle = 0.0
        self.nap = 0.0            # con bao nhieu giay nua moi nap xong
        self.nap_i = 0            # da phat den tieng thu may trong NAP_TIENG
        self.safe_t = 0.0
        self.slots = [dict(id='tay', label='Trống', have=True),
                      dict(id='den', label='Đèn pin', have=False),
                      dict(id='sung', label='Súng', have=False),
                      dict(id='giay', label='Mảnh giấy', have=False),
                      dict(id='ma_cua', label='Mật mã cửa', have=False),
                      dict(id='ma_ket', label='Mật mã két', have=False),
                      dict(id='khoa_ket', label='Chìa khoá két', have=False),
                      dict(id='tim', label='Trái tim', have=False)]
        self.zoom = None          # dang phong to o khoa so / ket sat
        self.hand = {'L': 0, 'R': 0}
        self.blood = []
        self.mon = None
        # ca lan dau toi vuc cung di tren cay cau thang, khoi nhay qua cot
        self.load_chasm(bridge=True)

    # ------------------------------------------------------------- khu vuc
    def load_chasm(self, bridge=False):
        d = build_chasm(bridge)
        self.area = 'chasm'
        self.N = d['nodes']
        self.base_platforms = d['platforms']
        self.blockers = []
        self.spawn = np.array(d['spawn'], np.float32)
        self.respawn_pt = np.array((0.0, 0.05, 10.5), np.float32)
        self.pos = self.spawn.copy()
        self.bridge = bridge
        self.pillar_x = [p[0] for p in PILLARS]
        self.trick_on, self.trick_k = False, 0.0
        self.last_pillar = -1
        self.vel_y = 0.0
        self.items = []
        self.da_nhat = set()      # id nhung mon da nhat roi
        self.do_trong = {}
        self.cua = []
        self.tuong = []
        self.nav_blk = None
        self.cua2 = None
        self.noisy = []
        self.cont = []
        # gan nhu khong co anh sang: tia lot tu cai lo da roi xuong,
        # hai bat lua tren tay tuong than, va anh do hat ra tu cong co
        self.gate_light = Light((0.0, 2.3, -18.5), (236, 60, 42), 1.5, 8.0)
        self.lights_cache = [
            Light((0.0, 15.0, 11.0), (170, 168, 180), 2.4, 10.5),
            Light((-4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
            Light((4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
            self.gate_light]

    def load_house(self):
        d = build_house()
        self.area = 'house'
        self.N = d['nodes']
        self.base_platforms = d['platforms']
        self.blockers = d['blockers']
        self.items = d['items']
        self.noisy = d['noisy']
        self.cont = d['containers']
        self.in_safe = d['in_safe']
        self.do_trong = {it['id']: it for it in d['trong_tu']}
        self.cua2 = d['cua2']
        self.cua = d['cua']
        self.nav_blk = d['nav_blk']
        self.nav_blk2 = d['nav_blk2']
        self.loc_tuong()
        self._all_items = list(d['items'])
        self.safe_door = d['safe_door']
        self.den_ngu = d['den_ngu']
        self.safe_yaw = d.get('safe_yaw', 0.0)
        self.den_bao = Light((d['safe_pt'][0] + .5, 1.2, d['safe_pt'][2] + .6), (255, 30, 24), 0.0, 6.5)
        self.bao_dong, self.bao_coi, self.canh_bao_t = 0.0, 0.0, 0.0

        # --- tay nguoi choi (dung he toa do camera)
        vm = build_viewmodel()
        self.vm = {}
        for k, mesh in vm.items():
            nd = Node(mesh)
            nd._vm = True
            nd.visible = False
            self.N['vm_' + k] = nd
            self.vm[k] = nd
        self.muzzle_side = 'R'

        # --- hat mau + vung mau dong lai
        self.blood = []
        for i in range(20):
            b = Node(build_blood_bit())
            b._gone = True
            s = Node(build_blood_splat())
            s._gone = True
            self.N[f'mau{i}'] = b
            self.N[f'vung{i}'] = s
            self.blood.append(dict(bit=b, splat=s, live=False,
                                   p=np.zeros(3, np.float32), v=np.zeros(3, np.float32)))
        self.safe_pt = d['safe_pt']
        self.gate_pt = d['gate_pt']
        self.spawn = np.array(d['spawn'], np.float32)
        self.respawn_pt = self.spawn.copy()
        self.pos = self.spawn.copy()
        self.vel_y = 0.0
        self.yaw, self.pitch = math.pi / 2, -0.08
        self.torch = Light((0, 0, 0), (255, 246, 216), 0.0, 7.0,
                           direction=(0, 0, -1), inner_deg=15, outer_deg=33)
        self.moon = Light((3.0, 9.0, -2.0), (82, 98, 146), 0.52, 16.0)
        self.flash = Light((0, 0, 0), (255, 238, 196), 0.0, 9.0)
        # con mat tren cong mo ra thi do ruc ca khoang san truoc mat
        self.cong_den = Light(CONG_MAT_P, (226, 46, 38), 0.0, 8.5)
        mm = build_monster()
        self.N['mon_b'] = Node(mm['b'])
        self.N['mon_h'] = Node(mm['h'])
        limbs = {}
        for key in ('legL', 'legR', 'armL', 'armR'):
            nd = Node(mm[key])
            self.N['mon_' + key] = nd
            limbs[key] = nd
        tents = []
        for i, (tm, root) in enumerate(mm['tents']):
            nd = Node(tm)
            self.N[f'mon_t{i}'] = nd
            tents.append((nd, np.array(root, np.float32), i * 1.7))
        nav2 = Nav((HOUSE['x0'], HOUSE['x1'] + 2.5, HOUSE['z0'], HOUSE['z1']), self.nav_blk2)
        self.mon = Monster(self.N['mon_b'], self.N['mon_h'], limbs, tents,
                           None, (-16.0, -3.6), nav2=nav2)
        self.lam_nav()
        self.mon_wake = 14.0
        for i in range(6):
            nd = Node(build_vet_dan())
            nd._gone = True
            self.N[f'vet{i}'] = nd
        tm = Mesh()
        _forearm(tm, 0, 0, 0, col=SLEEVE)
        for nm, mesh in (('tay_moi', tm), ('tim_moi', build_tim()),
                         ('tim_moi2', _scale_mesh(build_tim(), 1.14)),
                         ('vm_tim', build_tim())):
            nd = Node(mesh)
            nd._gone = True
            self.N[nm] = nd
        lo = Mesh()
        lo.box((0, 0, 0), (.24, .26, .05), (40, 4, 6), em=.15)
        lo.box((0, 0, -.02), (.30, .32, .02), (110, 14, 16), em=.25)
        self.N['lo_tim'] = Node(lo)
        self.N['lo_tim']._gone = True
        for i, r in enumerate((.35, .6, .85, 1.1)):          # vung mau loang dan duoi xac
            vm = Mesh()
            vm.disc((0, .012 + i * .002, 0), r, (70, 6, 8), segs=14)
            nd = Node(vm)
            nd._gone = True
            self.N[f'vung_xac{i}'] = nd
        vm = Mesh()                                          # mau chay ra luc moi tim
        r3 = np.random.default_rng(7)
        n_ = 18
        for i in range(n_):
            a0, a1 = 2 * np.pi * i / n_, 2 * np.pi * (i + 1) / n_
            q0, q1 = r3.uniform(.75, 1.0), r3.uniform(.75, 1.0)
            vm.tri((0, 0, 0), (math.cos(a0) * q0, 0, math.sin(a0) * q0),
                   (math.cos(a1) * q1, 0, math.sin(a1) * q1), (92, 6, 9), em=.08)
        nd = Node(vm)
        nd._gone = True
        nd.Rm = np.eye(3, dtype=np.float32)
        self.N['vung_moi'] = nd
        self.xac = None
        self.cui = 0.0
        self.khoa_xac = False
        self.rung_cam = 0.0

    # ------------------------------------------------------------- tien ich
    def say(self, text, dur=None, who=""):
        if dur is None:
            dur = max(2.4, min(6.5, 1.2 + len(text) * .062))
        self.sub = (who, text, self.total + dur)

    def ten_loang_ngoang(self, n=9, mach=0):
        """Cai ten cua canh cong: ki tu loang ngoang, doi lien tuc nen mat
        khong bat kip - doc khong noi, chi thay no chay chay."""
        r = random.Random(int(self.total * 13.0) * 131 + mach)
        return "".join(r.choice(GLYPH_CONG) for _ in range(n))

    def toast(self, text, dur=2.6):
        self.note, self.note_t = text, self.total + dur

    def platforms(self):
        out = list(self.base_platforms)
        if self.area == 'chasm' and not self.bridge:
            # co cau thi cot da da an di: khong de chung thanh mat dat vo hinh
            for i in range(len(PILLARS)):
                out.append(pillar_rect(i, self.pillar_x[i]))
        return out

    def ground_at(self, x, z, y=None, r=FOOT_R):
        """Chi can mot phan ban chan con cham be la van dung duoc (do tha ria).

        Be co the la mot mat doc (cau thang): phan tu thu 6 cua platform la
        (truc, cao o dau, cao o cuoi), truc 0 = theo x, 2 = theo z.
        Truyen y vao thi chi tinh nhung be khong cao hon y - co the la hai
        tang chong len nhau, dung tang 1 thi khong bi hut len san tang 2."""
        best, idx = None, None
        rr = r * r
        for k, pl in enumerate(self.platforms()):
            x0, x1, z0, z1, top = pl[0], pl[1], pl[2], pl[3], pl[4]
            cx = x0 if x < x0 else (x1 if x > x1 else x)
            cz = z0 if z < z0 else (z1 if z > z1 else z)
            dx, dz = x - cx, z - cz
            if dx * dx + dz * dz > rr:
                continue
            if len(pl) > 5 and pl[5]:                     # be doc
                ax, h0, h1 = pl[5]
                a0, a1, c = (x0, x1, cx) if ax == 0 else (z0, z1, cz)
                t = _clamp((c - a0) / max(1e-6, a1 - a0), 0.0, 1.0)
                top = h0 + (h1 - h0) * t
            if y is not None and top > y:
                continue
            if best is None or top > best:
                best, idx = top, k
        return best, idx

    def tran_at(self, x, z, y):
        """Tran nha ngay tren dau (None neu dang o ngoai san). Tran tang 1 la
        mat duoi san tang 2 (tru lo cau thang); tang 2 la mai nha."""
        H = HOUSE
        if not (H['x0'] <= x <= H['x1'] and H['z0'] <= z <= H['z1']):
            return None
        tran = ROOF_Y
        for pl in self.base_platforms:
            if len(pl) > 5 and pl[5]:
                continue
            if pl[0] <= x <= pl[1] and pl[2] <= z <= pl[3] and pl[4] > y + .5:
                tran = min(tran, pl[4] - (FLOOR2_Y - WALL_H))
        return tran

    def blocked(self, x, z, y):
        top = y + (1.15 if self.crouch else 1.70)
        for (a, b, c, d, y0, y1) in self.blockers:
            if (x + BODY_R > a and x - BODY_R < b and z + BODY_R > c and z - BODY_R < d
                    and top > y0 and y < y1 - 0.02):
                return True
        return False

    def noise(self, loud, pt=None):
        # Dang rón rén thi lam gi cung khe: mo cua, keo ngan keo, nhat do.
        if self.crouch:
            loud *= 0.35
        if self.mon is None:
            return
        self.mon.hear(pt or (float(self.pos[0]), float(self.pos[2])), loud,
                      tang=self.tang_minh() if pt is None else 0)

    def die(self, reason, hu=False):
        """hu=True: bi tom tan mat - cai mat no ap thang vao man hinh."""
        if self.dead_t > 0:
            return
        self.deaths += 1
        self.chet_han = True
        self.red = 1.0
        if hu:
            self.scare_t = 1e-6
            self.dead_t = 3.6
            self.locked = True
            self.events.append('scream')
            self.say(reason, 3.0)
        else:
            self.dead_t = 2.1
            self.events.append('die')
            self.say(reason, 2.4)

    def scare_tick(self, dt):
        """Man hu: quay phat mat ve phia no, roi cai dau no ap sat vao mat.

        Keo dai 1.5 giay: 0.22 giay dau la cai dau lao toi, sau do no dung
        do rung bay bay truoc mat, den do nhay nhu dang chap chon."""
        self.scare_t += dt
        s = self.scare_t
        self.locked = True
        if not self.mon:
            return
        eye = self.eye_pos()
        mx, mz = float(self.mon.pos[0]), float(self.mon.pos[2])
        want = math.atan2(-(mx - eye[0]), -(mz - eye[2]))
        d = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += d * min(1.0, dt * 30)                 # giat dau ve phia no
        self.pitch += (0.02 - self.pitch) * min(1.0, dt * 24)
        k = min(1.0, s / 0.22)
        k = k * k * (3 - 2 * k)                           # lao toi that nhanh
        f = self.forward()
        run = math.sin(s * 44) * .022 * (1 - min(1.0, s / 1.4))
        # dung sat qua thi chi thay mot mang thit phang, phai lui ra mot chut
        # cho vua khit cai mat vao khung hinh
        hp = eye + f * (1.60 - 0.96 * k)
        hp[1] = eye[1] - 0.20 + run
        hp[0] += run * .7
        self.mon.h.pos[:] = hp
        self.mon.h.yaw = self.yaw + math.pi               # mat quay vao mat minh
        self.mon.h._gone = False
        self.mon.h.visible = True
        bp = eye + f * (1.9 - 0.55 * k)
        bp[1] = 0.0
        self.mon.b.pos[:] = bp
        self.mon.b.yaw = self.yaw + math.pi
        for nd in list(self.mon.limbs.values()) + list(self.mon.tents):
            nd._gone = True
        # do nhay chap chon, nhung phai nhin ro duoc cai mat nen de vua phai
        self.red = 0.30 if (int(s * 19) % 2 == 0) else 0.06

    def respawn(self):
        self.pos = self.respawn_pt.copy()
        self.vel_y = 0.0
        self.crouch = False
        self.pitch = -0.08
        if self.area == 'chasm':
            self.yaw = 0.0
            self.trick_on, self.trick_k = False, 0.0
            self.pillar_x = [p[0] for p in PILLARS]
            self.last_pillar = -1
        else:
            self.yaw = math.pi / 2
            if self.mon and self.mon.state not in ('dead',):
                self.mon.pos = np.array([-16.0, 0, -3.6], np.float32)
                self.mon.tang, self.mon.cau = 0, None
                self.mon.state = 'wander'
                self.mon.target = None
                self.mon.path = None
                self.mon.alert = 0.0

    # ------------------------------------------------------------- cap nhat
    def update(self, dt, inp):
        dt = min(dt, .06)
        self.t += dt
        self.total += dt
        self.events = []
        if self.sub and self.total > self.sub[2]:
            self.sub = None
        if self.note and self.total > self.note_t:
            self.note = ""
        self.red = max(0.0, self.red - dt * (0.5 if self.dead_t > 0 else 1.6))
        self.glass_cd = max(0.0, self.glass_cd - dt)
        self.noise_cd = max(0.0, self.noise_cd - dt)

        if self.dead_t > 0:
            self.dead_t -= dt
            if self.scare_t > 0 and self.scare_t < 1.55:
                self.scare_tick(dt)
            if self.dead_t <= 0:
                self.done = True          # chet la het van, main.py cho lam lai
                self.red = 0.5
            return

        if not self.locked and not self.zoom and not self.khoa_xac:
            self.look(inp.get('look', (0, 0)))
            self.move(dt, inp)

        getattr(self, "ph_" + self.phase.lower())(dt, inp)

        if self.area == 'house':
            self.house_tick(dt, inp)
        else:
            self.chasm_tick(dt)
        self.cull()

    def chasm_tick(self, dt):
        """Ki tu tren cong co nhip nhay nhu dang tho."""
        p = (0.80 + 0.34 * math.sin(self.total * 1.55)
             + 0.10 * math.sin(self.total * 5.3 + 1.1))
        self.N['conggl'].E[:] = 1.15 * p
        self.gate_light.intensity = 1.45 * p

    def look(self, rel):
        self.yaw -= rel[0] * MOUSE_SENS
        self.pitch = _clamp(self.pitch - rel[1] * MOUSE_SENS, -1.35, 1.35)

    def move(self, dt, inp):
        want_crouch = bool(inp.get('crouch'))
        self.crouch = want_crouch
        mx, mz = inp.get('move', (0, 0))
        run = bool(inp.get('sprint')) and not self.crouch and mz > 0
        spd = SPD_CROUCH if self.crouch else (SPD_RUN if run else SPD_WALK)

        moving = (mx or mz)
        if moving:
            n = math.hypot(mx, mz)
            mx, mz = mx / n, mz / n
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
            vx = (fx * mz + rx * mx) * spd * dt
            vz = (fz * mz + rz * mx) * spd * dt
            if not self.blocked(self.pos[0] + vx, self.pos[2], self.pos[1]):
                self.pos[0] += vx
            if not self.blocked(self.pos[0], self.pos[2] + vz, self.pos[1]):
                self.pos[2] += vz
            self.bob = min(1.0, self.bob + dt * 5)
            self.step_t += dt * (1.9 if run else (1.0 if not self.crouch else .55))
        else:
            self.bob *= .90

        # nhay: co coyote time va dem phim
        if inp.get('jump'):
            self.jump_buf = JUMP_BUF
        self.jump_buf = max(0.0, self.jump_buf - dt)
        self.coyote = max(0.0, self.coyote - dt)
        if self.jump_buf > 0 and self.coyote > 0:
            self.vel_y = JUMP_V
            self.on_ground = False
            self.coyote = 0.0
            self.jump_buf = 0.0
            self.noise(9.0)
        # trong luc
        self.vel_y -= GRAV * dt
        self.pos[1] += self.vel_y * dt
        if self.area == 'house' and self.vel_y > 0:      # nhay trong nha: dau cham tran
            tran = self.tran_at(float(self.pos[0]), float(self.pos[2]), float(self.pos[1]))
            cao = (1.15 if self.crouch else 1.70) + .10
            if tran is not None and self.pos[1] + cao > tran:
                self.pos[1] = tran - cao
                self.vel_y = 0.0
        # trong nha co hai tang: chi bam vao be nao khong cao hon chan minh
        # (cong them mot chut cho buoc len duoc bac thang / go cua)
        yf = float(self.pos[1]) + 0.45 if self.area == 'house' else None
        g, _ = self.ground_at(float(self.pos[0]), float(self.pos[2]), yf)
        if g is not None and self.pos[1] <= g + .001 and self.vel_y <= 0:
            if not self.on_ground and self.vel_y < -4.0:
                self.events.append('land')
                self.noise(9.0)
            self.pos[1] = g
            self.vel_y = 0.0
            self.on_ground = True
            self.coyote = COYOTE
        else:
            self.on_ground = False

        # tieng buoc chan
        if moving and self.on_ground and self.noise_cd <= 0:
            if self.crouch:
                pass
            elif run:
                self.noise_cd = .30
                self.noise(12.0)
            else:
                self.noise_cd = .55
                self.noise(6.0)

        # dam vao manh kinh: vo mot lan roi thoi
        if moving and self.on_ground:
            for g2 in self.noisy:
                if g2['done']:
                    continue
                if (self.pos[0] - g2['x']) ** 2 + (self.pos[2] - g2['z']) ** 2 < g2['r'] ** 2:
                    g2['done'] = True
                    nd = self.N.get(g2['node'])
                    if nd is not None:
                        nd._gone = True
                        nd.visible = False
                    self.events.append('glass')
                    self.noise(16.0)
                    self.toast("Mảnh kính vỡ dưới chân. Nó nghe thấy rồi.")
                    break

        if self.pos[1] < DEATH_Y:
            self.die("Mày rơi xuống vực.")

    # ------------------------------------------------------------- cac man
    def nhac_cho(self):
        """Dang trong doan dien, khong dieu khien duoc - noi cho nguoi choi biet
        la game van chay chu khong phai treo."""
        if not self.prompt and not self.sub:
            self.prompt = "( đang diễn — chờ một chút )"

    def ph_nam(self, dt, inp):
        """Mo chuong 1: tinh day duoi dat, nam nghieng trong mot goc vuc.

        Nua dau con nam (may quay sat dat, mat he ra tung ti mot), nua sau
        la ngoi day - nguoi ngoc len, cai nhin keo ve giua."""
        self.locked = True
        self.fade = max(0.0, 1.0 - self.t / 3.4)
        if self.t < .05:
            self.events.append('land')
        if self.t < 2.9:                     # con nam, tho don
            self.stand_k = 0.0
            self.yaw = 1.18
            self.pitch = -0.30 + math.sin(self.t * 1.45) * .04
            self.eyelid = max(0.0, .66 * (1.0 - self.t / 3.6))
        else:                                # ngoi day
            k = min(1.0, (self.t - 2.9) / 2.2)
            k = k * k * (3 - 2 * k)
            self.stand_k = 0.42 * k
            self.yaw = 1.18 * (1 - k)
            self.pitch = -0.30 + 0.22 * k
            self.eyelid = 0.0
        self.nhac_cho()
        if self.t > 1.1 and ('n', 0) not in self._fired:
            self._fired.add(('n', 0))
            pass  # (da xoa cau tu noi)
        if self.t > 4.0 and ('n', 1) not in self._fired:
            self._fired.add(('n', 1))
            self.events.append('heart')
            pass  # (da xoa cau tu noi)
        if self.t > 5.4:
            self.red = .4
            self.goto("WAKE")

    def ph_wake(self, dt, inp):
        """Ngoi day roi dung han len."""
        self.locked = True
        k = min(1.0, self.t / 2.6)
        k = k * k * (3 - 2 * k)
        self.stand_k = 0.42 + 0.58 * k
        self.pitch = -0.08 - 0.09 * k
        self.yaw *= (1 - min(1.0, dt * 1.2))
        self.nhac_cho()
        if self.t > .7 and ('w', 0) not in self._fired:
            self._fired.add(('w', 0))
            pass  # (da xoa cau tu noi)
        if self.t > 3.0 and ('w', 1) not in self._fired:
            self._fired.add(('w', 1))
            pass  # (da xoa cau tu noi)
        if self.t > 4.9:
            self.locked = False
            self.goto("JUMP")

    def ph_jump(self, dt, inp):
        self.objective = "Đi qua cầu, bước vào cánh cổng"
        self.prompt = ""
        g, idx = self.ground_at(float(self.pos[0]), float(self.pos[2]))
        if self.on_ground and idx is not None and idx >= 2:
            self.last_pillar = idx - 2
        # cot cuoi truot sang ngang dung luc dang bay toi
        if (not self.on_ground and self.last_pillar == 4
                and self.pos[2] < PILLARS[4][1] - .25 and not self.trick_on):
            self.trick_on = True
            self.events.append('glass')
        if self.trick_on and self.trick_k < 1.0:
            self.trick_k = min(1.0, self.trick_k + dt / .75)
            k = self.trick_k * self.trick_k * (3 - 2 * self.trick_k)
            self.pillar_x[5] = PILLARS[5][0] * (1 - k) + TRICK_X * k
        gx, gz = GATE_PT[0], GATE_PT[2]
        if self.on_ground and math.hypot(self.pos[0] - gx, self.pos[2] - gz) < 1.5:
            self.events.append('warp')
            self.goto("PORTAL")

    def ph_portal(self, dt, inp):
        self.locked = True
        self.fade = min(1.0, self.t / 1.4)
        if self.t > 1.5 and self.area == 'chasm':
            self.load_house()
            # khong roi thang vao trong nha nua: buoc ra tu canh cong o san
            self.pos = np.array([self.gate_pt[0] - 4.2, 0.0,
                                 self.gate_pt[2]], np.float32)
            self.respawn_pt = self.pos.copy()
            self.yaw, self.pitch = math.pi / 2, -0.06   # con quay lung lai cong
            self.vel_y = 0.0
            self.phase = "CONG"
            self.t = 0.0
            self.fade = 1.0

    def ph_cong(self, dt, inp):
        """Buoc ra tu canh cong o san. Quay nguoi lai thi con mat mo ra.

        Thoai bam E de qua cau. Noi het thi con mat nham lai va an di, canh
        cong tro ve binh thuong, roi moi tra lai quyen dieu khien."""
        self.locked = True
        self.fade = max(0.0, 1.0 - self.t / 2.2)
        if self.t > 1.3:                       # tu quay nguoi lai nhin cai cong
            k = min(1.0, (self.t - 1.3) / 1.9)
            k = k * k * (3 - 2 * k)
            self.yaw = math.pi / 2 - math.pi * k
            if self.nem_t < 0:                 # nhin thang vao con mat giua cong
                self.pitch = -0.06
        self.cong_mat_tick(dt)
        if self.t < 3.0:                       # chua quay xong thi chua noi gi
            return

        if self.cong_i < len(CONG_THOAI):
            self.mat_k = min(1.0, self.mat_k + dt / 0.9)       # mo mat ra
            if self.mat_k < 1.0:
                return
            if self.sub is None:                               # dua cau ke tiep
                who, tx = CONG_THOAI[self.cong_i]
                if who:
                    self.events.append('warp' if self.cong_i == 0 else 'whisper')
                self.say(tx, 999.0, who=who)   # khong tu tat, cho nguoi bam E
                self.cong_t = self.total
            else:
                cho = self.total - self.cong_t
                self.prompt = "▶   Bấm  E  để nói tiếp"
                # Khong bam thi sau 9 giay tu chay tiep - khong de ai ket cung
                # o day ma tuong game treo.
                if (inp.get('interact') and cho > 0.40) or cho > 9.0:
                    self.sub = None
                    self.cong_i += 1
        else:
            # noi xong: cong nem ra cai den pin dang bat va mot manh giay,
            # con mat nham lai. Do roi xuong roi moi tra quyen dieu khien.
            self.prompt = ""
            if self.nem_t < 0:
                self.bat_dau_nem()
            # mat nhin theo cai den pin dang bay roi xoay tit duoi san
            dn = self.N['it_den_nem'].pos
            e = self.eye_pos()
            dx, dz = float(dn[0] - e[0]), float(dn[2] - e[2])
            muc_p = math.atan2(float(dn[1] - e[1]), max(.3, math.hypot(dx, dz)))
            muc_y = math.atan2(-dx, -dz)
            w = min(1.0, dt * 3.2)
            self.pitch += (muc_p - self.pitch) * w
            self.yaw += (math.atan2(math.sin(muc_y - self.yaw),
                                    math.cos(muc_y - self.yaw))) * w
            self.mat_k = max(0.0, self.mat_k - dt / 1.1)       # nham mat lai
            if self.mat_k <= 0.0 and self.nem_t > NEM_DEN_T + 2.2:
                self.mat_k = 0.0
                self.cong_mat_tick(0.0)    # an han con mat, cong tro ve binh thuong
                self.phase = "HOUSE"
                self.t = 2.0           # bo qua doan mo man cua HOUSE
                self.locked = False
                self.mon_wake = MON_WAKE   # dem tu luc duoc di, khong tinh luc dien

    # ------------------------------------------- cong nem den pin + manh giay
    def bat_dau_nem(self):
        self.nem_t = 0.0
        self._nem_reg = set()
        self._nem_keu = set()
        for nm in ('it_den_nem', 'it_giay_nem'):
            self.N[nm]._gone = False
            self.N[nm].visible = True
        if 'den_nem' not in self.da_nhat:
            self.den_dat = Light((0, 0, 0), (255, 246, 216), 1.15, 7.0,
                                 direction=(-1, 0, 0), inner_deg=15, outer_deg=33)
        self.events.append('warp')

    def nem_tick(self, dt):
        """Do cong nem ra: bay vong cung, den pin roi xuong roi xoay vai vong
        tren san (den van bat, quet anh sang quanh san)."""
        if self.nem_t < 0:
            return
        self.nem_t += dt
        t = self.nem_t
        o = np.array([CONG_MAT_P[0] - .15, CONG_MAT_P[1] - .10, CONG_MAT_P[2]], np.float32)
        for iid, toi, T, cao, lbl, kind in (
                ('den_nem', DEN_NEM_TOI, NEM_DEN_T, .95, 'Đèn pin', 'torch'),
                ('giay_nem', GIAY_NEM_TOI, NEM_GIAY_T, .70, 'Mảnh giấy', 'note')):
            if iid in self.da_nhat:
                continue
            nd = self.N['it_' + iid]
            dich = np.array([toi[0], 0.0, toi[1]], np.float32)
            huong = math.atan2(float(dich[0] - o[0]), float(dich[2] - o[2]))
            if t < T:                                   # dang bay
                u = t / T
                p = o + (dich - o) * u
                p[1] = o[1] * (1 - u) + .05 * u + cao * u * (1 - u) * 2
                nd.pos[:] = p
                if kind == 'torch':
                    nd.yaw = huong + .4
                    nd.pitch = np.pi / 2 + 4 * np.pi * u          # lon hai vong tren khong
                else:
                    nd.yaw = huong + 7.0 * t
                    nd.pitch = .5 * math.sin(t * 17.0) * (1 - u)  # giay phap phoi
            else:                                       # nam duoi san
                tt = t - T
                if kind == 'torch':
                    # roi xuong la xoay tit vai vong roi cham dan, truot them chut
                    nd.yaw = huong + .4 + 13.0 * (1 - math.exp(-1.05 * tt))
                    nd.pitch = np.pi / 2
                    tr = .40 * (1 - math.exp(-3.0 * tt))
                    nd.pos[:] = (dich[0] + math.sin(huong) * tr, .05,
                                 dich[2] + math.cos(huong) * tr)
                else:
                    nd.yaw = huong + 7.0 * T
                    nd.pitch = 0.0
                    nd.pos[:] = (dich[0], 0.0, dich[2])
                if iid not in self._nem_keu:
                    self._nem_keu.add(iid)
                    self.events.append('switch' if kind == 'torch' else 'pickup')
                if iid not in self._nem_reg:            # roi xuong roi thi nhat duoc
                    self._nem_reg.add(iid)
                    self.items.append(dict(id=iid, kind=kind, label=lbl, slot='giay',
                                           pos=nd.pos.copy()))
                for it in self.items:                   # den con truot: cap nhat cho nhat
                    if it['id'] == iid:
                        it['pos'][:] = nd.pos
            if kind == 'torch' and self.den_dat is not None:
                R = rot_y(nd.yaw) @ rot_x(nd.pitch)
                dau = R @ np.array([0.0, 1.0, 0.0], np.float32)
                self.den_dat.aim(nd.pos + R @ np.array([0.0, .34, 0.0], np.float32), dau)
                self.den_dat.intensity = 1.15 * (1.0 + .04 * math.sin(self.total * 29))

    def cong_mat_tick(self, dt):
        """Ve con mat tren canh cong theo mat_k: mi khep/mo, con nguoi dao."""
        if 'cong_mat' not in self.N:
            return
        # Khoi khong muon con mat: cong noi chuyen bang anh do toa ra tu long cong
        for nm in ('cong_mat', 'cong_nguoi', 'cong_mi1', 'cong_mi2'):
            self.N[nm]._gone = True
        self.cong_den.intensity = 1.6 * self.mat_k * (0.85 + 0.15 * math.sin(self.total * 7))
        if 'gate_gl' in self.N:
            self.N['gate_gl'].E[:] = 1.15 + 1.2 * self.mat_k
        return
        hien = self.mat_k > 0.002
        for nm in ('cong_mat', 'cong_nguoi', 'cong_mi1', 'cong_mi2'):
            self.N[nm]._gone = not hien
        if not hien:
            return
        ex, ey, ez = CONG_MAT_P
        # chop mat: cu 6.4 giay khep mot cai that nhanh
        bl = 0.0 if (self.total % 6.4) < 0.17 else 1.0
        mo = self.mat_k * bl
        self.cong_den.intensity = 2.4 * mo
        # mo het co thi mi van an lem vao tren duoi -> con mat hinh qua hanh
        # nhan, khong tron vanh vanh nhu cai bia ban
        self.N['cong_mi1'].pos[1] = ey + (.17 + .155 * mo)
        self.N['cong_mi2'].pos[1] = ey - (.17 + .155 * mo)
        # con nguoi dao theo nguoi choi, cong them mot nhip dao vat vo
        dy = _clamp((float(self.eye_pos()[1]) - ey) * .07, -.05, .05)
        dz = _clamp((float(self.pos[2]) - ez) * .07, -.07, .07)
        self.N['cong_nguoi'].pos[1] = ey + dy + math.sin(self.total * .73) * .016
        self.N['cong_nguoi'].pos[2] = ez + dz + math.sin(self.total * 1.13) * .022

    def ph_house(self, dt, inp):
        self.fade = max(0.0, 1.0 - self.t / 1.6)
        self.locked = self.t < 1.0
        if self.t > 1.4 and ('h', 0) not in self._fired:
            self._fired.add(('h', 0))
            pass  # (da xoa cau tu noi)
        if self.t > 6.0 and ('h', 1) not in self._fired and not self.inv['torch']:
            self._fired.add(('h', 1))
            pass  # (da xoa cau tu noi)
        # cong da nhan tim: phai tu buoc vao long cong moi di tiep
        if (self.gate_open and self.pos[0] > self.gate_pt[0] - .45
                and GATE_Z[0] - .2 <= self.pos[2] <= GATE_Z[1] + .2):
            self.goto("NEM")

    def ph_nem(self, dt, inp):
        """Buoc ra khoi cong can nha -> bi nem nguoc lai cai vuc."""
        self.locked = True
        self.fade = min(1.0, self.t / 1.8)
        if self.t > 0.2 and ('nem', 0) not in self._fired:
            self._fired.add(('nem', 0))
            pass  # (da xoa cau tu noi)
            self.events.append('warp')
        if self.t > 2.4 and self.area == 'house':
            self.load_chasm(bridge=True)
            self.pos = np.array([0.0, 0.05, 10.5], np.float32)
            self.respawn_pt = self.pos.copy()
            self.yaw, self.pitch = 0.0, -0.05
            self.vel_y = 0.0
            self.on_ground = True
            self.mon = None
            self.goto("DUONG")
            self.fade = 1.0

    def ph_duong(self, dt, inp):
        """Quay lai vuc, lan nay co con duong thang. Vao cong la sang chuong 2."""
        self.fade = max(0.0, 1.0 - self.t / 2.0)
        self.locked = self.t < 1.2
        self.objective = "Đi tới cánh cổng"
        if self.t > 1.6 and ('d', 0) not in self._fired:
            self._fired.add(('d', 0))
            pass  # (da xoa cau tu noi)
        if self.t > 7.0 and ('d', 1) not in self._fired:
            self._fired.add(('d', 1))
            pass  # (da xoa cau tu noi)
        gx, gz = GATE_PT[0], GATE_PT[2]
        if self.on_ground and math.hypot(self.pos[0] - gx, self.pos[2] - gz) < 1.5:
            self.events.append('warp')
            self.goto("SANG2")

    def ph_sang2(self, dt, inp):
        self.locked = True
        self.fade = min(1.0, self.t / 1.6)
        if self.t > 2.2:
            self.next_chapter = True
            self.done = True

    def ph_end(self, dt, inp):
        self.locked = True
        self.fade = min(1.0, self.t / 2.2)
        if self.t > 6.0:
            self.done = True

    def goto(self, ph):
        self.phase = ph
        self.t = 0.0

    # ------------------------------------------------------------ can nha
    def house_tick(self, dt, inp):
        self.nem_tick(dt)
        self.bao_dong_tick(dt)
        if not self.khoa_xac:              # ngoi xuong truoc ket, buong ra thi dung day
            muc = .40 if (self.zoom and self.zoom['kind'] == 'ket') else 0.0
            self.cui += _clamp(muc - self.cui, -dt / .35, dt / .5)
        if self.zoom:                      # dang cam o khoa / ket: phim chi dung cho no
            self.zoom_tick(dt, inp)
            inp = {}
            self.prompt = ""
            self.note = ""
        if not self.gate_open:             # ki tu tren cong da tho nhip, nhu cong o vuc
            p = (0.80 + 0.34 * math.sin(self.total * 1.55)
                 + 0.10 * math.sin(self.total * 5.3 + 1.1))
            self.N['gate_gl'].E[:] = 1.15 * p
        # manh giay: gio len / ha xuong tu tu, kieu cam ban do
        gi = self.giay_hand()
        gid = self.holding(gi) if gi else None
        if gid != getattr(self, '_doc_id', None):      # doi sang manh khac: ha xuong
            self.doc_mo, self.doc_k = False, 0.0
            self._doc_id = gid
        muc = 1.0 if self.doc_mo else 0.0
        self.doc_k += _clamp(muc - self.doc_k, -dt / .28, dt / .28)
        # dang dien man canh cong noi chuyen: khong cho con quai thuc giac,
        # cung khong chay interact() keo no xoa mat dong nhac "E de tiep"
        if self.phase == "CONG":
            self.mon_wake = MON_WAKE
            return
        # den pin
        if self.torch_hand():
            if inp.get('torch'):
                if self.torch_batt > 0:
                    self.torch_on = not self.torch_on
                    self.events.append('switch')
                else:
                    self.toast("Đèn hết pin. Nhấn R để thay.")
            if inp.get('battery') and not self.nap_uu_tien(inp):
                if self.inv['batt'] > 0 and self.torch_batt < 30:
                    self.inv['batt'] -= 1
                    self.torch_batt = 210.0
                    self.toast("Đã thay pin mới.")
                    self.events.append('switch')
                elif self.inv['batt'] <= 0:
                    self.toast("Không còn viên pin nào.")
            if self.torch_on:
                self.torch_batt -= dt
                if self.torch_batt <= 0:
                    self.torch_batt = 0.0
                    self.torch_on = False
                    self.toast("Đèn pin tắt ngóm.")

        # doi do: lan chuot / so = tay PHAI, Q = tay TRAI
        sc = inp.get('scroll', 0)
        if sc:
            self.cycle_hand('R', -1 if sc > 0 else 1)
        if inp.get('hand_l'):
            self.cycle_hand('L', 1)
        if inp.get('swap'):
            self.swap_hands()
        if inp.get('slot'):
            k = inp['slot'] - 1
            if 0 <= k < len(self.slots) and (self.slots[k]['have'] or k == 0):
                if k == 0 or self.hand['L'] != k:
                    self.hand['R'] = k

        # ban sung: tay nao cam sung cung ban duoc
        self.recoil = max(0.0, self.recoil - dt * 7.0)
        self.muzzle = max(0.0, self.muzzle - dt)
        gh = self.gun_hand()
        if self.nap > 0:
            self.nap = max(0.0, self.nap - dt)
            while (self.nap_i < len(NAP_TIENG)
                   and 1.0 - self.nap / NAP_LAU >= NAP_TIENG[self.nap_i][0]):
                self.events.append((NAP_TIENG[self.nap_i][1], .85))
                self.nap_i += 1
            if self.nap <= 0:
                self.nap_xong()
        elif inp.get('reload') and gh and self.dead_t <= 0:
            self.nap_dan()
        gi = self.giay_hand()
        if inp.get('shoot') and gi and (gi == 'R' or not gh):
            self.doc_mo = not self.doc_mo
        elif inp.get('shoot') and gh and self.dead_t <= 0:
            self.muzzle_side = gh
            self.shoot()

        # tu / thung dang bat ra
        for cu in self.cua:
            if cu['k'] < 1.0:
                cu['k'] = min(1.0, cu['k'] + dt / 0.55)
                kk = cu['k'] * cu['k'] * (3 - 2 * cu['k'])
                self.N[cu['node']].yaw = cu['yaw'] * (kk if cu['open'] else 1 - kk)
        for ct in self.cont:
            if ct['open'] and ct['k'] < 1.0:
                ct['k'] = min(1.0, ct['k'] + dt / 0.85)
                kk = ct['k'] * ct['k'] * (3 - 2 * ct['k'])
                nd = self.N[ct['door']]
                if ct.get('truot'):                 # ngan keo: truot ra
                    dx, dz = ct['truot']
                    nd.pos[0] = ct['x'] + dx * kk
                    nd.pos[2] = ct['z'] + dz * kk
                elif abs(ct['yaw']) > 0.01:
                    nd.yaw = ct.get('yaw0', 0.0) + ct['yaw'] * kk
                else:
                    nd.pitch = 1.30 * kk

        # ket sat dang mo ra
        if self.safe_open and self.safe_t < 1.0:
            self.safe_t = min(1.0, self.safe_t + dt / 1.15)
            k = self.safe_t * self.safe_t * (3 - 2 * self.safe_t)
            self.N[self.safe_door].yaw = self.safe_yaw - 1.50 * k

        self.update_blood(dt)
        self.vet_tick()
        if self.xac:
            self.xac_tick(dt)

        # quai vat
        if self.mon:
            self.mon_wake -= dt
            if self.mon_wake <= 0 and self.mon.state == 'sleep':
                self.mon.state = 'wander'
                self.events.append(('growl', 0.9))
                pass  # (da xoa cau tu noi)
            self.mon.update(dt, (float(self.pos[0]), float(self.pos[2])), self.events,
                            player_tang=self.tang_minh())
            self.mon.sync()
            # lan dau thang mu lai hoi gan: nghe nhu co nguoi
            if ('gan_quai', 0) not in self._fired and self.mon.state != 'dead':
                dq = math.hypot(float(self.mon.pos[0] - self.pos[0]),
                                float(self.mon.pos[2] - self.pos[2]))
                if dq < GAN_QUAI_LAN_DAU:
                    self._fired.add(('gan_quai', 0))
                    self.say("Cảm giác như có bước chân và tiếng thở của ai đó.", 4.0)
            if self.mon.state not in ('sleep', 'dead'):
                # No chi day canh cua nao no sap chui qua, chu khong phai
                # di ngang la bat het cua len.
                mf = (-math.sin(self.mon.yaw), -math.cos(self.mon.yaw))
                for cu in self.cua:
                    if cu['open'] or cu['khoa'] or abs(cu['y'] - float(self.mon.pos[1])) > 1.5:
                        continue
                    dx = cu['x'] - float(self.mon.pos[0])
                    dz = cu['z'] - float(self.mon.pos[2])
                    d = math.hypot(dx, dz)
                    if d > 0.95 or d < 1e-4:
                        continue
                    if (dx * mf[0] + dz * mf[1]) / d > 0.55:   # dang huong vao
                        self.mo_cua(cu, True)
                d = math.hypot(self.pos[0] - self.mon.pos[0], self.pos[2] - self.mon.pos[2])
                if abs(float(self.pos[1]) - float(self.mon.pos[1])) > 1.2:
                    d = 99.0          # khac tang (hoac no dang tren cau thang, minh o duoi)
                if d < 0.85:
                    self.die("Nó tóm được mày.", hu=True)
                self.near_mon = d
            else:
                self.near_mon = 99.0
        if not self.zoom:
            self.interact(inp)
        self.set_objective()

    def nap_uu_tien(self, inp):
        """R vua nap dan vua thay pin. Dang cam sung va bang chua day thi
        nap dan duoc uu tien, con thay pin thi de cho nut G."""
        return (bool(inp.get('reload')) and self.inv['gun'] and self.gun_hand()
                and self.nap <= 0 and self.inv['ammo'] < BANG_DAN
                and self.du_tru() > 0)

    def du_tru(self):
        """Con bao nhieu vien ngoai bang dan (dan le + cac hop chua mo)."""
        return self.inv['le'] + self.inv['box'] * BANG_DAN

    def nap_dan(self):
        """Bat dau nap. Khong an lien - mat NAP_LAU giay va khong ban duoc."""
        if self.nap > 0 or not self.inv['gun']:
            return False
        if self.inv['ammo'] >= BANG_DAN:
            self.toast("Băng đạn đã đầy.")
            return False
        if self.du_tru() <= 0:
            self.toast("Không còn viên nào để nạp.")
            return False
        self.nap = NAP_LAU
        self.nap_i = 0
        self.noise(12.0)          # lach cach cung du de no nghe thay
        return True

    def nap_xong(self):
        self.nap = 0.0
        can = BANG_DAN - self.inv['ammo']
        while self.inv['le'] < can and self.inv['box'] > 0:
            self.inv['box'] -= 1
            self.inv['le'] += BANG_DAN
        lay = min(can, self.inv['le'])
        self.inv['le'] -= lay
        self.inv['ammo'] += lay
        self.toast(f"Nạp xong. {self.inv['ammo']} viên trong băng.")

    def shoot(self):
        if self.nap > 0:
            return
        if self.inv['ammo'] <= 0:
            if self.du_tru() > 0:
                self.toast("Hết băng. Đang nạp...")
                self.nap_dan()
            else:
                self.toast("Hết đạn.")
                self.events.append(('locked', .5))
            return
        self.inv['ammo'] -= 1
        self.events.append('shot')
        self.noise(30.0)
        self.recoil = 1.0
        self.muzzle = 0.075
        m = self.mon
        if m and m.state not in ('sleep', 'dead') and abs(float(m.pos[1] - self.pos[1])) < 1.4:
            dx = float(m.pos[0] - self.pos[0])
            dz = float(m.pos[2] - self.pos[2])
            d = math.hypot(dx, dz)
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            if d < 15 and (dx * fx + dz * fz) / max(d, .01) > 0.930:
                r = m.shot()
                self.spray_blood((float(m.pos[0]), float(m.pos[1]) + 1.15, float(m.pos[2])), 20)
                self.red = max(self.red, .22)
                self.events.append(('growl', 1.0))           # rong len vi dau
                if r == 'kill':
                    self.events.append('stinger')
                    m.sync()
                    self.xac = dict(p=m.pos.copy(), yaw=float(m.yaw), nga=0.0, lat=0.0,
                                    dung=0.0, vung=0.0,
                                    p0={k: float(nd.pitch) for k, nd in m.limbs.items()},
                                    b0=float(m.b.pitch), h0=float(m.h.pitch),
                                    lat_on=False, moi=-1.0, xong=False, keu=False,
                                    nen=FLOOR2_Y if m.tang == 1 else 0.0)

    # ------------------------------------------------------- ba lo
    def pack_view(self):
        """Tra ve noi dung tay va ba lo de main.py ve ra."""
        tay = []
        for h in ('L', 'R'):
            s = self.slots[self.hand[h]]
            tay.append((s['label'] if s['id'] != 'tay' else None, s['id']))
        do = []
        for i, s in enumerate(self.slots):
            if s['id'] == 'tay' or not s['have']:
                continue
            if i in (self.hand['L'], self.hand['R']):
                continue
            do.append((s['label'], s['id']))
        if self.inv['batt']:
            do.append((f"Pin dự phòng  x{self.inv['batt']}", None))
        if self.inv['box']:
            do.append((f"Hộp đạn  x{self.inv['box']}", None))
        if self.inv['le']:
            do.append((f"Đạn lẻ  x{self.inv['le']}", None))
        if self.inv['ammo'] and self.inv['gun']:
            do.append((f"Băng đạn: {self.inv['ammo']}/{BANG_DAN} viên"
                       + (f"  ·  dự trữ {self.du_tru()}" if self.du_tru() else ""),
                       None))
        for k in self.inv['keys']:
            do.append(("Chìa khoá", None))
        if self.inv['paper']:
            do.append((f"Tờ mật mã  ({CODE})", None))
        if self.inv['gatekey']:
            do.append(("Cục đỏ phát sáng", None))
        return dict(tay=tay, do=do, ten="BA LÔ")

    def pack_unequip(self, hand):
        self.hand[hand] = 0

    def pack_equip(self, item_id):
        idx = next((i for i, s in enumerate(self.slots)
                    if s['id'] == item_id and s['have']), None)
        if idx is None:
            return
        if self.hand['R'] == 0:
            self.hand['R'] = idx
        elif self.hand['L'] == 0:
            self.hand['L'] = idx
        else:
            self.hand['R'] = idx

    # ------------------------------------------------------- luu / nap
    def snapshot(self):
        """Chup lai tien trinh de luu ra file."""
        if self.area != 'house':
            return {'stage': 'chasm'}
        return {
            'stage': 'house',
            'pos': [float(v) for v in self.pos],
            'yaw': float(self.yaw), 'pitch': float(self.pitch),
            'inv': {'torch': self.inv['torch'], 'keys': list(self.inv['keys']),
                    'paper': self.inv['paper'], 'batt': self.inv['batt'],
                    'gun': self.inv['gun'], 'ammo': self.inv['ammo'],
                    'box': self.inv['box'], 'gatekey': self.inv['gatekey'],
                    'key2': self.inv['key2']},
            'hand': dict(self.hand),
            'have': [s['have'] for s in self.slots],
            'taken': sorted(self.da_nhat),
            'safe_open': self.safe_open, 'gate_open': self.gate_open,
            'cua': [[c3['open'], c3['khoa']] for c3 in self.cua],
            'cont': [c2['open'] for c2 in self.cont],
            'glass': [g['done'] for g in self.noisy],
            'torch_on': self.torch_on, 'torch_batt': float(self.torch_batt),
            'mon_hp': self.mon.hp if self.mon else 6,
            'mon_dead': bool(self.mon and self.mon.state == 'dead'),
            'xac': (None if not self.xac else
                    dict(p=[float(v) for v in self.xac['p']], yaw=self.xac['yaw'],
                         nen=self.xac.get('nen', 0.0),
                         lat=1.0 if self.xac['lat'] > 0 else 0.0, xong=self.xac['xong'],
                         vet=list(getattr(self.mon, 'vet', [])))),
            'deaths': self.deaths,
        }

    def restore(self, snap):
        """Nap lai tien trinh da luu."""
        if snap.get('stage') != 'house':
            return
        self.load_house()
        self.phase, self.t, self.fade, self.locked = "HOUSE", 2.0, 0.0, False
        self.pos = np.array(snap['pos'], np.float32)
        self.yaw, self.pitch = snap['yaw'], snap['pitch']
        self.inv.update(snap['inv'])
        self.hand = {k: int(v) for k, v in snap['hand'].items()}
        for s, h in zip(self.slots, snap['have']):
            s['have'] = h
        taken = set(snap.get('taken', []))
        self.da_nhat = set(taken)
        for cu, (op, kh) in zip(self.cua, snap.get('cua', [])):
            cu['khoa'] = kh
            if op:
                cu['open'], cu['k'] = True, 1.0
                self.N[cu['node']].yaw = cu['yaw']
                if cu['blk'] in self.blockers:
                    self.blockers.remove(cu['blk'])
        for it in list(self.items):
            if it['id'] in taken:
                self.items.remove(it)
                nd = self.N.get('it_' + it['id'])
                if nd is not None:
                    nd._gone = True
                    nd.visible = False
        if self.inv['torch']:              # ban luu cu: da co den tu truoc
            self.da_nhat.add('den_nem')
        if not {'den_nem', 'giay_nem'} <= self.da_nhat:
            self.bat_dau_nem()
            self.events.clear()
            self.nem_tick(99.0)            # coi nhu da roi xuong tu lau
        if self.cua2 and not self.cua2['khoa']:
            self.N['o_khoa_so']._gone = True
            self.lam_nav()
        self.safe_open = snap['safe_open']
        if self.safe_open:
            self.safe_t = 1.0
            self.N[self.safe_door].yaw = self.safe_yaw - 1.50
            for it in self.in_safe:
                if it['id'] not in taken:
                    self.N['it_' + it['id']]._gone = False
                    self.items.append(it)
        self.gate_open = snap['gate_open']
        if self.gate_open:
            self.N['gate_gl'].E[:] = 2.2
            self.mo_loi_cong()
        for ct, op in zip(self.cont, snap.get('cont', [])):
            if not op:
                continue
            ct['open'], ct['k'] = True, 1.0
            nd = self.N[ct['door']]
            if ct.get('truot'):                 # ngan keo thi keo ra
                dx, dz = ct['truot']
                nd.pos[0] = ct['x'] + dx
                nd.pos[2] = ct['z'] + dz
            elif abs(ct['yaw']) > 0.01:
                nd.yaw = ct.get('yaw0', 0.0) + ct['yaw']
            else:
                nd.pitch = 1.30
            if ct['content']:                   # tu co cai xac ben trong
                cn = self.N[ct['content']]
                cn._gone = False
                cn.visible = True
            for iid in ct.get('chua', ()):      # do trong tu da lo ra tu truoc
                it = self.do_trong.pop(iid, None)
                if it is not None and iid not in taken:
                    self.N['it_' + iid]._gone = False
                    self.items.append(it)
        for g, dn in zip(self.noisy, snap['glass']):
            if dn:
                g['done'] = True
                nd = self.N.get(g['node'])
                if nd is not None:
                    nd._gone = True
        self.torch_on = snap['torch_on']
        self.torch_batt = snap['torch_batt']
        if self.mon:
            self.mon.hp = snap['mon_hp']
            if snap['mon_dead']:
                self.mon.state = 'dead'
                xs = snap.get('xac')
                if xs:
                    self.mon.vet = [tuple(v) for v in xs.get('vet', [])]
                    self.xac = dict(p=np.array(xs['p'], np.float32), yaw=xs['yaw'], nga=9.0,
                                    lat=xs['lat'], lat_on=False, moi=-1.0,
                                    xong=xs['xong'], keu=True, nen=xs.get('nen', 0.0),
                                    vung=1.0 if xs['xong'] else 0.0)
                    self.N['lo_tim']._gone = not xs['xong']
                    self.xac_pose()
                else:
                    self.mon.hide()
        self.deaths = snap['deaths']
        self.mon_wake = 6.0

    # ------------------------------------------------------- hai ban tay
    def cycle_hand(self, hand, d):
        n = len(self.slots)
        other = 'R' if hand == 'L' else 'L'
        i = self.hand[hand]
        for _ in range(n):
            i = (i + d) % n
            s = self.slots[i]
            if not (s['have'] or s['id'] == 'tay'):
                continue
            if i != 0 and self.hand[other] == i:
                continue
            break
        self.hand[hand] = i

    def holding(self, hand):
        return self.slots[self.hand[hand]]['id']

    def gun_hand(self):
        for h in ('R', 'L'):
            if self.holding(h) == 'sung' and self.inv['gun']:
                return h
        return None

    def giay_hand(self):
        for h in ('R', 'L'):
            if self.holding(h) in GIAY_DOC:
                return h
        return None

    def co(self, slot_id):
        return any(st['id'] == slot_id and st['have'] for st in self.slots)

    def co_do(self, slot_id, co=True):
        """Bo vao (hoac lay ra khoi) thanh do ma khong cam len tay."""
        for i, st in enumerate(self.slots):
            if st['id'] == slot_id:
                st['have'] = co
                if not co:
                    for h in ('L', 'R'):
                        if self.hand[h] == i:
                            self.hand[h] = 0

    def torch_hand(self):
        for h in ('L', 'R'):
            if self.holding(h) == 'den' and self.inv['torch']:
                return h
        return None

    def equip(self, slot_id):
        """Nhan vat thuan tay phai: do moi luon vao tay phai,
        mon dang cam o tay phai bi don sang tay trai."""
        idx = next(i for i, s in enumerate(self.slots) if s['id'] == slot_id)
        self.slots[idx]['have'] = True
        if self.hand['R'] == idx or self.hand['L'] == idx:
            return
        cu = self.hand['R']
        self.hand['R'] = idx
        if cu != 0:
            self.hand['L'] = cu

    def swap_hands(self):
        self.hand['L'], self.hand['R'] = self.hand['R'], self.hand['L']

    # ------------------------------------------------------- mau van
    # ------------------------------------------- xac thang mu, moi tim
    def xac_R(self):
        X = self.xac
        e = lambda k: k * k * (3 - 2 * k)
        nga = -math.pi / 2 * min(1.0, X['nga']) ** 2         # roi nhanh dan nhu bi trong luc keo
        return rot_y(X['yaw']) @ rot_z(math.pi * e(min(1.0, X['lat']))) @ rot_x(nga)

    def xac_goc(self):
        X = self.xac
        lift = .12 * min(1.0, X['nga']) + .30 * math.sin(math.pi * min(1.0, X['lat']))
        return np.array([X['p'][0], X.get('nen', 0.0) + lift, X['p'][2]], np.float32)

    def xac_diem(self, off):
        return self.xac_goc() + self.xac_R() @ np.array(off, np.float32)

    def xac_pose(self):
        """Tu the xac. Luc moi chet (dung < 2s): dung im, chan tay tu tu thu
        ve thang. Nam xuong roi thi tay xuoi doc than, hai chan khep."""
        m = self.mon
        X = self.xac
        Rc, P = self.xac_R(), self.xac_goc()
        u = min(1.0, X.get('dung', 2.0) / 2.0)
        k = u * u * (3 - 2 * u)
        p0 = X.get('p0', {})
        parts = [(m.b, (0, 0, 0), rot_x(X.get('b0', 0.0) * (1 - k))),
                 (m.h, (0, MON_NECK, 0), rot_x(X.get('h0', -.18) * (1 - k) - .18 * k))]
        for key, (sx, pv, rz) in (('legL', (-1, MON_HIP, -.02)), ('legR', (1, MON_HIP, .02)),
                                  ('armL', (-1, MON_SHO, -.06)), ('armR', (1, MON_SHO, .06))):
            rest = rot_z(rz * k) @ rot_x(p0.get(key, 0.0) * (1 - k))
            parts.append((m.limbs[key], (sx * pv[0], pv[1], pv[2]), rest))
        for nd, off, rest in parts:
            nd.Rm = Rc @ rest
            nd.pos = P + Rc @ np.array(off, np.float32)
            nd._gone = False
        lo = self.N['lo_tim']
        lo.Rm, lo.pos = Rc, P + Rc @ np.array((0, 1.05, -.12), np.float32)

    def vet_tick(self):
        m = self.mon
        vet = getattr(m, 'vet', []) if m else []
        for i in range(6):
            nd = self.N[f'vet{i}']
            if i >= len(vet) or (m.state == 'sleep'):
                nd._gone = True
                continue
            nd._gone = False
            if self.xac:
                R, P = self.xac_R(), self.xac_goc()
            else:
                R, P = rot_y(m.yaw) @ rot_x(m.b.pitch), m.pos
            nd.Rm = R
            nd.pos = P + R @ np.array(vet[i], np.float32)

    def xac_tick(self, dt):
        X = self.xac
        e = lambda k: k * k * (3 - 2 * k)
        if X.get('dung', 2.0) < 2.0:                         # dung im 2 giay roi moi do
            X['dung'] = min(2.0, X['dung'] + dt)
            self.xac_pose()
            return
        if X['nga'] < 1.0:                                   # tu tu do xuong
            X['nga'] = min(1.0, X['nga'] + dt / 1.5)
            if X['nga'] >= 1.0:
                self.events.append('land')
                self.noise(8.0)
                self.rung_cam = .03
                self.spray_blood(self.xac_diem((0, 1.0, -.1)), 14)
        else:
            X['nga'] += dt                                   # dem giay tu luc nam xuong
            if not X['keu'] and X['nga'] > 1.7:
                X['keu'] = True
                self.say("Eo ơi, mình phải moi tim nó sao? Kinh quá.", 4.0)
        for i in range(4):                                   # vung mau loang rong dan
            nd = self.N[f'vung_xac{i}']
            if X['nga'] >= 1.0 + i * 1.6:
                nd._gone = False
                nd.pos[:] = self.xac_diem((0, .95, 0))
                nd.pos[1] = X.get('nen', 0.0)
        self.rung_cam = max(0.0, self.rung_cam - dt * .08)
        # lat xac: cui xuong, xo mot cai cho no lan ngua ra
        if X['lat_on'] and X['lat'] < 1.0:
            X['lat'] = min(1.0, X['lat'] + dt / 1.6)
            self.cui = .55 * math.sin(math.pi * X['lat'])
            self.nhin_toi(self.xac_diem((0, .9, 0)), dt)
            if X['lat'] >= 1.0:
                X['lat_on'] = False
                self.khoa_xac = False
                self.events.append('land')
                self.spray_blood(self.xac_diem((0, 1.05, -.1)), 10)
        if X['moi'] >= 0 and not X['xong']:
            self.moi_tick(dt)
        # mau tu lo nguc chay ra, loang rong dan tren san (khong vang)
        if X['moi'] >= 2.7:
            X['vung'] = min(1.0, X.get('vung', 0.0) + dt / 9.0)
        vm = self.N['vung_moi']
        if X.get('vung', 0.0) > 0:
            r = .08 + .92 * (1 - (1 - X['vung']) ** 2)
            vm._gone = False
            c_ = self.xac_diem((0, 1.05, -.16))
            vm.pos = np.array([c_[0], X.get('nen', 0.0) + .022, c_[2]], np.float32)
            vm.Rm = rot_y(X['yaw']) @ np.diag(np.array([r * .85, 1.0, r * 1.15], np.float32))
        else:
            vm._gone = True
        self.xac_pose()

    def nhin_toi(self, diem, dt, toc=3.0):
        e = self.eye_pos()
        dx, dz = float(diem[0] - e[0]), float(diem[2] - e[2])
        muc_p = math.atan2(float(diem[1] - e[1]), max(.2, math.hypot(dx, dz)))
        muc_y = math.atan2(-dx, -dz)
        w = min(1.0, dt * toc)
        self.pitch += (muc_p - self.pitch) * w
        self.yaw += math.atan2(math.sin(muc_y - self.yaw), math.cos(muc_y - self.yaw)) * w

    def moi_tick(self, dt):
        """Ngoi xuong tu tu, thoc tay vao nguc no, giat, roi rut trai tim ra."""
        X = self.xac
        X['moi'] += dt
        t = X['moi']
        e = lambda k: _clamp(k, 0, 1) ** 2 * (3 - 2 * _clamp(k, 0, 1))
        nguc = self.xac_diem((0, 1.05, -.16))
        if t < 6.2:
            self.cui = e(t / 1.6)
        else:
            self.cui = 1.0 - e((t - 6.2) / 1.2)
        self.nhin_toi(nguc if t < 5.0 else nguc + np.array([0, .5, 0], np.float32), dt, 2.2)
        eye = self.eye_pos()
        Rcam = rot_y(self.yaw) @ rot_x(self.pitch)
        vai = eye + Rcam @ np.array([.20, -.34, .05], np.float32)
        truoc_mat = eye + Rcam @ np.array([.02, -.08, -.40], np.float32)
        # vi tri ban tay theo tung doan
        if t < 1.3:
            tay = None
        elif t < 2.7:                                        # vuon tay xuong nguc no
            k = e((t - 1.3) / 1.4)
            tay = vai + (nguc - vai) * k
        elif t < 4.8:                                        # thoc vao trong, giat giat
            tay = nguc - np.array([0, .07, 0], np.float32)
            tay = tay + np.array([math.sin(t * 23) * .02, math.sin(t * 31) * .025,
                                  math.cos(t * 19) * .02], np.float32)
            if int(t / .38) != int((t - dt) / .38):
                self.events.append(('land', .30))
        elif t < 6.2:                                        # rut ra, dua len truoc mat
            k = e((t - 4.8) / 1.4)
            tay = nguc + (truoc_mat - nguc) * k
        else:
            tay = None
        tm = self.N['tay_moi']
        if tay is not None:
            f = tay - vai
            Rm = huong_toi(f)
            tm.Rm = Rm
            tm.pos = tay - Rm @ np.array([0, 0, -.178], np.float32)
            tm._gone = False
        else:
            tm._gone = True
        # trai tim: hien ra luc rut tay, dap thinh thich
        dap = (t * 1.6) % 1.0 < .22
        for nm, hien in (('tim_moi', not dap), ('tim_moi2', dap)):
            nd = self.N[nm]
            if 4.8 <= t < 6.6:
                nd._gone = not hien
                nd.pos = (tay if tay is not None else truoc_mat) + Rcam @ np.array([0, .02, -.06], np.float32)
                nd.Rm = Rcam
            else:
                nd._gone = True
        if 4.8 <= t < 6.6 and int(t * 1.6) != int((t - dt) * 1.6):
            self.events.append(('heart', .9))
        if t >= 4.8:
            self.N['lo_tim']._gone = False
        if t >= 7.4:
            X['xong'] = True
            self.khoa_xac = False
            self.cui = 0.0
            self.N['tay_moi']._gone = True
            self.equip('tim')

    def spray_blood(self, at, n=12):
        free = [b for b in self.blood if not b['live']]
        for b in free[:n]:
            b['live'] = True
            b['p'] = np.array([at[0] + random.uniform(-.1, .1),
                               at[1] + random.uniform(-.15, .15),
                               at[2] + random.uniform(-.1, .1)], np.float32)
            a = random.uniform(0, 6.283)
            s = random.uniform(1.2, 4.2)
            b['v'] = np.array([math.cos(a) * s, random.uniform(1.0, 3.4),
                               math.sin(a) * s], np.float32)
            b['san'] = FLOOR2_Y if at[1] > FLOOR2_Y - .2 else 0.0
            b['bit']._gone = False
            b['bit'].visible = True
            b['bit'].pos = b['p']

    def update_blood(self, dt):
        for b in self.blood:
            if not b['live']:
                continue
            b['v'][1] -= 16.0 * dt
            b['p'] = b['p'] + b['v'] * dt
            if b['p'][1] <= b.get('san', 0.0) + 0.03:
                b['live'] = False
                b['bit']._gone = True
                b['bit'].visible = False
                sp = b['splat']
                sp.pos = np.array([b['p'][0], b.get('san', 0.0) + 0.022, b['p'][2]], np.float32)
                sp.yaw = random.uniform(0, 3.14)
                sp._gone = False
                sp.visible = True
            else:
                b['bit'].pos = b['p']

    # ------------------------------------------------------- tay nguoi choi
    def sync_viewmodel(self, eye):
        vt = self.N.get('vm_tim')
        if self.area != 'house' or self.phase not in ("HOUSE",) or self.khoa_xac:
            for nd in self.vm.values():
                nd.visible = False
            if vt is not None:
                vt._gone = True
            return
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        if vt is not None:                       # dang cam trai tim: no van con dap
            h = 'R' if self.holding('R') == 'tim' else ('L' if self.holding('L') == 'tim' else None)
            vt._gone = h is None
            if h:
                sd = 1.0 if h == 'R' else -1.0
                dap = 1.0 + (.06 if (self.total * 1.4) % 1.0 < .2 else 0.0)
                vt.Rm = R @ rot_y(.5 * sd) * (dap * .85)
                vt.pos = eye + R @ np.array([sd * .19, -.15 + .01 * math.sin(self.total * 2),
                                             -.40], np.float32)
        bx = math.sin(self.step_t * 9.0) * .013 * self.bob
        by = -abs(math.cos(self.step_t * 9.0)) * .011 * self.bob + .042
        base = eye + R @ np.array([bx, by, 0.0], np.float32)
        # dang nap thi ha sung xuong, keo vao nguoi roi dua len lai
        f_nap = (1.0 - self.nap / NAP_LAU) if self.nap > 0 else 1.0
        nk = math.sin(math.pi * f_nap) if self.nap > 0 else 0.0
        bang_hien, bang_dy = nap_bang(f_nap) if self.nap > 0 else (False, 0.0)
        gun_base = eye + R @ np.array([bx - nk * .030,
                                       by - self.recoil * .012 + nk * .100,
                                       self.recoil * .075 + nk * .055], np.float32)
        lit = self.torch_on and self.torch_batt > 0
        vis = {k: False for k in self.vm}
        for h in ('L', 'R'):
            it = self.holding(h)
            if it == 'den':
                vis['den_' + h] = True
                vis['lens_' + h] = lit
            elif it == 'sung':
                vis['sung_' + h] = True
                vis['chop_' + h] = self.muzzle > 0 and self.nap <= 0
                vis['bang_' + h] = bang_hien
            # 'tay' = khong cam gi -> bo tay xuong, khong ve gi ca
        for k, nd in self.vm.items():
            nd.visible = vis[k]
            sung = k.startswith(('sung_', 'chop_', 'bang_'))
            if sung:
                # keo sung vao giua man hinh cho nhin ro tay nap
                sd = -1.0 if k.endswith('_L') else 1.0
                dy = bang_dy if k.startswith('bang_') else 0.0
                nd.pos = gun_base + R @ np.array([-nk * .055 * sd, dy, 0.0],
                                                 np.float32)
            else:
                nd.pos = base
            nd.yaw = self.yaw + (nk * .030 if sung else 0.0)
            nd.pitch = self.pitch + (0.0)

    def interact(self, inp):
        """Chon thu GAN NHAT de tuong tac, khong uu tien loai nao."""
        self.prompt = ""
        if self.khoa_xac:                 # dang lat xac / moi tim: khong nhac gi ca
            return
        px, pz = float(self.pos[0]), float(self.pos[2])
        pressed = bool(inp.get('interact'))

        # Nha hai tang: phai xet ca do cao, khong thi dung tang 2 lai voi
        # duoc cai tu o ngay duoi chan minh.
        py = float(self.pos[1])

        # Chi tuong tac voi thu DANG NHIN VAO: tam man hinh phai chia vao no,
        # trong tam voi cua tay, va khong co buc tuong nao chan o giua.
        eye = self.eye_pos()
        fw = self.forward()

        def nhin(diem, r, tam):
            v = np.asarray(diem, np.float32) - eye
            d = float(np.linalg.norm(v))
            doc = float(v @ fw)
            if d > tam or doc <= .05 or abs(float(v[1])) > 2.2:
                return None
            lech = math.sqrt(max(0.0, d * d - doc * doc))
            cho = r + .06 * doc
            if lech > cho:
                return None
            if not self.thay_duoc(px, pz, float(diem[0]), float(diem[2]), py):
                return None
            return lech / cho + d * .05            # chia cang trung, cang gan thi cang uu tien

        cands = []

        def them(kind, obj, diem, r, tam):
            sc = nhin(diem, r, tam)
            if sc is not None:
                cands.append((sc, kind, obj))

        for it in self.items:
            p_ = it['pos']
            them('item', it, (float(p_[0]), float(p_[1]) + .05, float(p_[2])), .22, 2.3)
        for ct in self.cont:
            if not ct['open']:
                w_, h_ = ct.get('w', .8), ct.get('h', 1.0)
                cy_ = ct.get('y', 0.0) + min(h_, 1.7) * .5
                them('cont', ct, (ct['x'], cy_, ct['z']), min(.55, max(w_, h_) * .5), 2.4)
        for cu in self.cua:
            them('cua', cu, (cu['x'], cu['y'] + 1.0, cu['z']), .50, 2.3)
        if not self.safe_open:
            them('safe', None, (self.safe_pt[0], .45, self.safe_pt[2]), .45, 2.3)
        if not self.gate_open:
            them('gate', None, (self.gate_pt[0], 1.2, self.gate_pt[2]), .85, 3.2)
        X = self.xac
        if X and X['nga'] >= 1.0 and not X['xong'] and not self.khoa_xac:
            them('xac', None, tuple(float(v) for v in self.xac_diem((0, .9, 0))), .75, 2.8)
        if not cands:
            if self.giay_hand():
                if not self.doc_mo:
                    self.prompt = "[E]  Giơ mảnh giấy lên đọc"
                if pressed:
                    self.doc_mo = not self.doc_mo
            return
        cands.sort(key=lambda c: c[0])
        _, kind, obj = cands[0]

        if kind == 'xac':
            if self.xac['lat'] <= 0:
                self.prompt = "[E]  Lật xác lên"
                if pressed:
                    self.xac['lat_on'] = True
                    self.khoa_xac = True
                    self.events.append(('growl', .25))
            else:
                self.prompt = "[E]  Moi tim"
                if pressed:
                    self.xac['moi'] = 0.0
                    self.khoa_xac = True
            return
        if kind == 'item':
            self.prompt = f"[E]  Nhặt {obj['label']}"
            if pressed:
                self.pickup(obj)
        elif kind == 'cont':
            self.prompt = f"[E]  Mở {obj['label']}"
            if pressed:
                self.open_container(obj)
        elif kind == 'cua':
            if obj['khoa']:
                self.prompt = "[E]  Ổ khoá số"
                if pressed:
                    self.mo_zoom('khoa_so', obj)
            else:
                self.prompt = ("[E]  Đóng " if obj['open'] else "[E]  Mở ") + obj['nhan']
                if pressed:
                    self.mo_cua(obj, not obj['open'])
        elif kind == 'safe':
            self.prompt = "[E]  Két sắt"
            if pressed:
                self.mo_zoom('ket', None)
        elif kind == 'gate':
            if self.co('tim'):
                self.prompt = "[E]  Đưa trái tim cho cổng"
                if pressed:
                    self.gate_open = True
                    self.co_do('tim', False)          # cong nuot mat trai tim
                    self.events.append('gate')
                    self.N['gate_gl'].E[:] = 2.2
                    self.mo_loi_cong()
                    self.say("Cảm ơn vì đã giúp ta.", 4.0, who="Cổng")
                    pass  # (da xoa cau tu noi)
            else:
                self.prompt = "[E]  Cổng — nó đang đợi cái thứ nó đòi"
                if pressed:
                    self.events.append('locked')
                    self.toast("Nó không mở. Nó đòi trái tim.")

    def pickup(self, it):
        self.items.remove(it)
        self.da_nhat.add(it['id'])
        self.N['it_' + it['id']].visible = False
        self.N['it_' + it['id']]._gone = True
        self.events.append('pickup')
        k = it['kind']
        if k == 'torch':
            self.inv['torch'] = True
            self.torch_batt = 150.0
            self.torch_on = True
            self.den_dat = None              # den dang nam duoi san thi tat anh do
            self.equip('den')
            self.toast("Đèn pin. Vẫn còn sáng.")
        elif k == 'note':
            self.equip(it.get('slot', 'giay'))
            self.toast("Mảnh giấy nhàu nát.")
        elif k == 'khoaket':
            self.co_do('khoa_ket')
            self.toast("Chìa khoá két.")
        elif k == 'key':
            self.inv['keys'].append(it['id'])
            self.toast(f"{it['label']}  ({len(self.inv['keys'])}/3)")
        elif k == 'key2':
            self.inv['key2'] = True
            self.toast("Chìa khoá cửa cầu thang. Cửa đó ở trên đầu cầu thang.")
        elif k == 'paper':
            self.inv['paper'] = True
            self.say(f"Mật mã két: {CODE}", 5.0)
        elif k == 'gun':
            self.inv['gun'] = True
            self.inv['ammo'] = 15
            self.equip('sung')
            self.toast("Khẩu súng, 15 viên. Đèn dồn sang tay trái. C để đảo tay.")
        elif k == 'ammo':
            self.inv['box'] += 1
            self.toast(f"Hộp đạn dự phòng  ({self.inv['box']})")
        elif k == 'gatekey':
            self.inv['gatekey'] = True
            self.toast("Chìa khoá cổng.")
        elif k == 'battery':
            self.inv['batt'] += 1
            self.toast(f"Viên pin  (đang có {self.inv['batt']})")

    def loc_tuong(self):
        """Loc rieng nhung vat can cao - tuong va canh cua. Ban ghe thap thi
        khong tinh, dung ben kia cai ban van voi toi duoc."""
        self.tuong = [b for b in self.blockers if b[5] - b[4] >= 1.2]

    def thay_duoc(self, x0, z0, x1, z1, y):
        """Giua minh va cai do co buc tuong nao chan ngang khong.

        Bo qua chinh cai hop cua mon do (tu, ket) va cai hop minh dang dung
        trong do, khong thi lan nao cung bao la bi chan."""
        tu = [t for t in self.tuong
              if not (t[0] < x1 < t[1] and t[2] < z1 < t[3])
              and not (t[0] < x0 < t[1] and t[2] < z0 < t[3])
              and t[4] < y + 1.3 and t[5] > y + 0.3]
        if not tu:
            return True
        n = max(2, int(math.hypot(x1 - x0, z1 - z0) / 0.18))
        for i in range(1, n):
            t = i / n
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            for (a, b, c, e, _, _) in tu:
                if a < x < b and c < z < e:
                    return False
        return True

    def mo_cua(self, cu, m):
        """Mo (m=True) hoac dong mot canh cua, va bat/bo cho chan duong."""
        if cu['open'] == m:
            return
        cu['open'] = m
        cu['k'] = 0.0
        self.noise(5.0)        # khong keu tieng gi, nhung no van nghe thay
        if m:
            if cu['blk'] in self.blockers:
                self.blockers.remove(cu['blk'])
        elif cu['blk'] not in self.blockers:
            self.blockers.append(cu['blk'])
        self.loc_tuong()

    def open_container(self, ct):
        ct['open'] = True
        ct['k'] = 0.0
        if ct['content']:                   # tu co cai xac -> giat minh mot cai
            cn = self.N[ct['content']]
            cn._gone = False
            cn.visible = True
            self.events.append('stinger')
            self.red = 0.34
        self.events.append('safe')
        self.noise(6.0)
        pass  # (da xoa cau tu noi)
        for iid in ct.get('chua', ()):      # do ben trong lo ra, con phai nhat
            it = self.do_trong.pop(iid, None)
            if it is None:
                continue
            nd = self.N['it_' + iid]
            nd._gone = False
            nd.visible = True
            self.items.append(it)
        if ct['gives'] == 'battery':
            self.inv['batt'] += 1
            self.toast(f"Có một viên pin trong đó  (đang có {self.inv['batt']})")

    # ------------------------------------------- o khoa so + ket sat phong to
    def mo_zoom(self, kind, obj):
        self.zoom = dict(kind=kind, obj=obj, t=0.0, sel=0, so=[0] * len(MA_CUA),
                         quay=0, goc=0.0, nhap=[], chia=0.0, rung=0.0, ok=-1.0,
                         bao="")
        self._zm_prev = (0, 0)
        self.doc_mo = False
        self.events.append('switch')

    def zoom_tick(self, dt, inp):
        z = self.zoom
        z['t'] += dt
        z['rung'] = max(0.0, z['rung'] - dt * 2.5)
        mx, mz = inp.get('move', (0, 0))
        px, pz = self._zm_prev
        self._zm_prev = (mx, mz)
        trai = mx < 0 and px >= 0
        phai = mx > 0 and px <= 0
        len_ = (mz > 0 and pz <= 0) or inp.get('scroll', 0) > 0
        xuong = (mz < 0 and pz >= 0) or inp.get('scroll', 0) < 0
        if z['ok'] >= 0:                                 # dang mo ra: cho xong roi dong
            z['ok'] += dt
            if z['ok'] > 1.1:
                self.xong_zoom()
            return
        if inp.get('jump') or inp.get('rmb'):            # Space / chuot phai: buong ra
            self.zoom = None
            return
        # ---- chuot: bam mot cai = mot nac, giu chuot thi tu xoay tiep
        cx_, cy_ = inp.get('chuot', (9, 9))
        bam = bool(inp.get('shoot'))
        giu = bool(inp.get('hold_click'))
        if bam:
            z['giu_t'] = -.35                             # giu lau hon 0.35 s moi tu lap
        elif giu:
            z['giu_t'] = z.get('giu_t', 0.0) + dt
        lap = (not bam) and giu and z.get('giu_t', 0.0) >= 0
        if lap:
            z['giu_t'] -= .16
        nhan = bam or lap
        chot = bool(inp.get('interact'))
        if z['kind'] == 'khoa_so':
            n = len(z['so'])
            trung = False
            for i in range(n):
                x0, y0, w0, h0 = zk_banh(i, n)
                if x0 <= cx_ <= x0 + w0 and y0 - .02 <= cy_ <= y0 + h0 + .02:
                    trung = True
                    if nhan:
                        z['sel'] = i
                        if cy_ < y0 + h0 / 2:
                            len_ = True
                        else:
                            xuong = True
            cang = abs(cx_) < ZK['r_cang'] + .04 and -ZK['bh'] / 2 - .20 < cy_ < -ZK['bh'] / 2
            if bam and cang:
                chot = True
            elif bam and not trung and not (abs(cx_) < ZK['bw'] / 2 + .02 and
                                            abs(cy_) < ZK['bh'] / 2 + .02):
                self.zoom = None                          # bam ra ngoai: buong
                return
        else:
            ddx, ddy = cx_ - ZT['dx'], cy_
            d_num = math.hypot(ddx, ddy)
            d_lo = math.hypot(cx_ - ZT['kx'], cy_)
            if bam and d_lo < ZT['kr'] + .02:
                chot = True                               # bam lo khoa = cam chia
            elif d_num < ZT['R'] * .42:
                if bam:
                    chot = True                           # bam giua num = chot so
            elif d_num < ZT['R'] + .03:
                if nhan:
                    if ddx > 0:
                        phai = True
                    else:
                        trai = True
            elif bam and (abs(cx_) > ZT['sz'] / 2 or abs(cy_) > ZT['sz'] / 2):
                self.zoom = None
                return
        if z['kind'] == 'khoa_so':
            if trai:
                z['sel'] = (z['sel'] - 1) % len(z['so'])
            if phai:
                z['sel'] = (z['sel'] + 1) % len(z['so'])
            if len_ or xuong:
                z['so'][z['sel']] = (z['so'][z['sel']] + (1 if len_ else -1)) % 10
                self.events.append(('switch', .35))
            if chot:
                if "".join(map(str, z['so'])) == MA_CUA:
                    z['ok'] = 0.0
                    self.events.append('safe')
                else:
                    z['rung'] = 1.0
                    self.events.append('locked')
                    self.noise(4.0)                       # giat o khoa: thang mu nghe thay
        else:                                             # ket sat
            if z['chia'] < 1.0:                           # chua cam chia
                if z['chia'] > 0:
                    z['chia'] = min(1.0, z['chia'] + dt / .9)
                elif chot:
                    if self.co('khoa_ket'):
                        z['chia'] = .001
                        self.events.append('switch')
                    else:
                        z['rung'] = 1.0
                        z['bao'] = "Ổ khoá trống. Cần chìa."
                        self.events.append('locked')
                return
            if trai or xuong:
                z['quay'] = (z['quay'] - 1) % 10
                self.events.append(('switch', .3))
            if phai or len_:
                z['quay'] = (z['quay'] + 1) % 10
                self.events.append(('switch', .3))
            muc = -z['quay'] * 2 * math.pi / 10
            d = (muc - z['goc'] + math.pi) % (2 * math.pi) - math.pi
            z['goc'] += d * min(1.0, dt * 14)
            if chot:
                z['nhap'].append(z['quay'])
                self.events.append(('locked', .5))
                so = [int(c) for c in CODE.split()]
                if len(z['nhap']) >= len(so):
                    if z['nhap'] == so:
                        z['ok'] = 0.0
                        self.events.append('safe')
                    else:
                        self.bao_dong_ket()

    def lam_nav(self):
        """Luoi tim duong tang 1 cho thang mu. Cua cau thang con khoa thi no
        khong chui qua duoc (va cung khong len tang 2 duoc)."""
        blk = list(self.nav_blk)
        khoa = bool(self.cua2 and self.cua2['khoa'])
        if khoa:
            blk.append(self.cua2['blk'])
        self.mon._navs[0] = Nav((YARD_R['x0'], YARD_R['x1'], YARD_R['z0'], YARD_R['z1']), blk)
        self.mon.cau_mo = not khoa
        self.mon.path = None

    def tang_minh(self):
        return 1 if float(self.pos[1]) > 1.6 else 0

    def loc_cay(self, eye):
        """Cay sau lung hoac chim han trong suong thi khoi ve cho nhe may."""
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        xa = 24.0 if self.opt.get("fog", True) else 60.0
        for k, nd in self.N.items():
            if not k.startswith('rung_') or k == 'rung_dat':
                continue
            dx, dz = nd.bc[0] - eye[0], nd.bc[2] - eye[2]
            d = math.hypot(dx, dz)
            nd.visible = d - nd.br < xa and (dx * fx + dz * fz) > -nd.br - 2.0

    def mo_loi_cong(self):
        """Cong nhan tim xong thi cho di qua: bo vat chan o long cong."""
        for b in list(self.blockers):
            if abs(b[0] - (YARD_R['x1'] - .15)) < .01 and abs(b[2] - GATE_Z[0]) < .01:
                self.blockers.remove(b)
        self.loc_tuong()

    def bao_dong_ket(self):
        """Nhap sai ma ket: tach mot cai, dung bat day, ket hu inh oi va nhay
        den do. Thang mu nghe thay la lao toi cho cai ket."""
        self.zoom = None
        self.events.append('tach')
        self.bao_dong = BAO_DONG_LAU
        self.bao_coi = 0.0
        self.canh_bao_t = 2.8
        self.rung_cam = max(self.rung_cam, .02)
        if self.mon and self.mon.state == 'sleep':
            self.mon.state = 'wander'

    def bao_dong_tick(self, dt):
        if self.canh_bao_t > 0:
            self.canh_bao_t -= dt
        if self.bao_dong <= 0:
            self.den_bao.intensity = 0.0
            return
        self.bao_dong -= dt
        self.bao_coi -= dt
        if self.bao_coi <= 0:
            self.bao_coi = 1.0
            self.events.append(('coi', 1.0))
            if self.mon and self.mon.state not in ('sleep', 'dead'):
                self.mon.hear((self.safe_pt[0], self.safe_pt[2]), 99.0)
        self.den_bao.intensity = 3.2 if (self.bao_dong * 5) % 1.0 < .5 else 0.0
        self.rung_cam = max(0.0, self.rung_cam - dt * .05)

    def xong_zoom(self):
        z, self.zoom = self.zoom, None
        if z['kind'] == 'khoa_so':
            cu = z['obj']
            cu['khoa'] = False
            self.mo_cua(cu, True)
            self.N['o_khoa_so']._gone = True
            self.lam_nav()
        else:
            self.co_do('khoa_ket', False)                 # chia cam luon trong o
            self.open_safe()

    def open_safe(self):
        self.safe_open = True
        self.safe_t = 0.0
        self.events.append('safe')
        self.noise(10.0)
        for it in self.in_safe:                 # do lo ra, phai tu tay nhat
            nd = self.N['it_' + it['id']]
            nd._gone = False
            nd.visible = True
            self.items.append(it)
        pass  # (da xoa cau tu noi)

    def set_objective(self):
        mo2 = bool(self.cua2 and not self.cua2['khoa'])
        chet = bool(self.mon and self.mon.state == 'dead')
        if self.gate_open:
            self.objective = "Bước vào cánh cổng"
        elif self.co('tim'):
            self.objective = "Mang trái tim ra cho cánh cổng ngoài sân"
        elif chet:
            self.objective = "Lấy trái tim của nó"
        elif self.inv['gun']:
            self.objective = "Giết thằng mù"
        elif self.safe_open:
            self.objective = "Lấy đồ trong két sắt"
        elif mo2:
            self.objective = "Tìm chìa khoá két và mật mã két trên tầng 2"
        else:
            self.objective = "Tìm mật mã mở cửa cầu thang"

    def cull(self):
        eye = self.pos
        for n in self.N.values():
            if getattr(n, '_vm', False):
                continue
            if getattr(n, '_gone', False):
                n.visible = False
                continue
            if n.br > 9.0:
                n.visible = True
                continue
            c = n.bc + n.pos
            d = math.sqrt(float((c[0] - eye[0]) ** 2 + (c[1] - eye[1]) ** 2
                                + (c[2] - eye[2]) ** 2))
            n.visible = (d - n.br) < CULL
        if self.area == 'chasm':
            for i in range(len(PILLARS)):
                self.N[f'pil{i}'].pos[0] = self.pillar_x[i]
        if self.mon and self.mon.state == 'dead' and self.xac is None:
            self.mon.hide()

    def eye_pos(self):
        h = (EYE_CROUCH if self.crouch else EYE_STAND) - .95 * self.cui
        if self.phase in ("NAM", "WAKE"):
            # stand_k: 0 = dang nam sap dat, 0.42 = ngoi, 1 = dung han
            h = 0.22 + (EYE_STAND - 0.22) * self.stand_k
        e = self.pos.copy()
        e[1] += h
        if not self.locked and self.on_ground:
            e[1] += math.sin(self.step_t * 9.0) * .022 * self.bob
        return e

    def forward(self):
        cp = math.cos(self.pitch)
        return np.array([-math.sin(self.yaw) * cp, math.sin(self.pitch),
                         -math.cos(self.yaw) * cp], np.float32)

    def frame(self):
        eye = self.eye_pos()
        if self.area == 'house':
            self.sync_viewmodel(eye)
        if self.area == 'chasm':
            lights = self.lights_cache
            amb, fog = (11, 10, 12), (0.064, (4, 4, 5))
            if not self.opt.get('fog', True):
                amb, fog = (24, 22, 24), (0.014, (4, 4, 5))
        else:
            lights = [self.moon]
            if self.mat_k > 0.01:                    # con mat tren cong dang mo
                lights = lights + [self.cong_den]
            if self.scare_t > 0:
                # soi vua du thay cai mat, hat tu duoi len cho no gom
                self.flash.pos = eye + self.forward() * SCARE_L[0]
                self.flash.pos[1] += SCARE_L[1]
                self.flash.intensity = SCARE_L[2]
                self.flash.range = SCARE_L[3]
                lights = lights + [self.flash]
            if self.muzzle > 0:                      # chop lua soi sang ca phong
                f = self.muzzle / 0.075
                self.flash.pos = eye + self.forward() * 0.6
                self.flash.intensity = 7.5 * f
                lights = lights + [self.flash]
            if self.torch_on and self.torch_batt > 0:
                w = _clamp(self.torch_batt / 25.0, 0.25, 1.0)
                flick = 1.0 + 0.05 * math.sin(self.total * 31) * (1.2 - w)
                self.torch.intensity = 1.18 * w * flick
                self.torch.aim(eye + self.forward() * 0.15, self.forward())
                lights = [self.moon, self.torch]
            if self.den_dat is not None:             # den pin cong nem ra, dang nam duoi san
                lights = lights + [self.den_dat]
            if self.bao_dong > 0:
                lights = lights + [self.den_bao]
            lights = lights + [l for l in self.den_ngu
                               if (l.pos[0] - eye[0]) ** 2 + (l.pos[2] - eye[2]) ** 2 < 100]
            amb, fog = (11, 11, 15), (0.095, (15, 17, 25))
            if not self.opt.get('fog', True):
                amb, fog = (26, 26, 32), (0.016, (15, 17, 25))
            self.loc_cay(eye)
        shake = 0.0
        if self.dead_t > 0:
            shake = 0.035
        shake = max(shake, self.rung_cam)
        if self.scare_t > 0:                        # dang bi hu: rung manh han
            shake = 0.115 * max(0.0, 1.0 - self.scare_t / 1.5) + 0.02
        yaw = self.yaw + math.sin(self.total * 57) * shake
        pitch = self.pitch + math.sin(self.total * 43) * shake
        return self.R.render(list(self.N.values()), eye, yaw, pitch, lights,
                             ambient=amb, fog=fog, grain=2.2)

    def hud(self):
        out = []
        if 0 < self.scare_t < 1.75:
            # dang bi hu: don sach man hinh, chi con cai mat no
            out.append(('dread', min(0.85, self.scare_t * 4)))
            if self.red > 0.01:
                out.append(('red', min(0.82, self.red)))
            return out
        if self.objective:
            out.append(('obj', self.objective))
        if self.prompt:
            out.append(('prompt', self.prompt))
        if self.sub:
            sp, tx, _ = self.sub
            if '{' in tx:                 # ten cai cong / ten cai cuc do
                tx = (tx.replace('{TEN}', self.ten_loang_ngoang(9, 3))
                        .replace('{VAT}', self.ten_loang_ngoang(7, 11)))
            out.append(('sub', (sp, tx)))
        if self.note:
            out.append(('note', self.note))
        if self.red > 0.01:
            out.append(('red', min(0.82, self.red)))
        if self.dead_t > 0:
            out.append(('msg', "BẠN ĐÃ CHẾT"))
        if self.area == 'house':
            bits = []
            if self.inv['torch'] and self.torch_hand():
                pct = int(self.torch_batt / 210 * 100)
                bits.append(f"Đèn {'BẬT' if self.torch_on else 'tắt'} · pin {max(0,pct)}%"
                            f" · dự phòng {self.inv['batt']}")
            if self.inv['gun']:
                if self.nap > 0:
                    n = int(round((1.0 - self.nap / NAP_LAU) * 10))
                    bits.append("Nạp đạn  " + "█" * n + "·" * (10 - n))
                else:
                    bits.append(f"Súng  {self.inv['ammo']}/{BANG_DAN} viên  "
                                f"(dự trữ {self.du_tru()})   ·  R nạp đạn")
            if bits:
                out.append(('corner', bits))
            gi = self.giay_hand()
            if gi and not self.zoom:
                out.append(('giay', (self.doc_k, gi, self.holding(gi))))
            if self.zoom:
                out.append(('zoom', self.zoom))
            if self.canh_bao_t > 0:
                out.append(('canh_bao', self.canh_bao_t))
            if self.doc_k < .5 and not self.zoom:
                out.append(('cross', bool(self.gun_hand())))
            if not self.zoom:
                out.append(('hotbar', (self.slots, self.hand)))
            if getattr(self, 'near_mon', 99) < 7.0:
                out.append(('dread', _clamp(1.0 - self.near_mon / 7.0, 0, 1)))
        if self.phase == "END":
            out.append(('title_mau', "CHƯA BỎ CUỘC SAO?"))
            if self.t > 2.2:
                out.append(('title2', "— còn tiếp —"))
        return out


# =============================================================================
# 7. CHUONG 2    - nghia trang, dau lau bi phong an
# =============================================================================

# =============================================================================
# 2. THONG SO NGUOI CHOI (giong sinhnhat18.py)
# =============================================================================
NG_GRAV, NG_JUMP_V = 17.0, 6.6
NG_SPD_CROUCH, NG_SPD_WALK, NG_SPD_RUN = 1.30, 2.60, 4.20
NG_EYE_STAND, NG_EYE_CROUCH = 1.66, 1.02
NG_BODY_R, NG_FOOT_R = 0.24, 0.34
NG_COYOTE, NG_JUMP_BUF = 0.16, 0.18
NG_MOUSE_SENS = 0.0026
NG_STEP = 0.35                         # buoc len duoc vat thap hon 0.35
NG_CULL = 15.5
NG_AMB = (17, 19, 27)
NG_FOG = (0.100, (20, 23, 30))   # khoi xam lanh, khong phai den xi

NG_X0, NG_X1, NG_Z0, NG_Z1 = -26.0, 26.0, -30.0, 17.0     # tuong bao quanh nghia trang
NG_SKULL_XZ = (0.0, -25.0)
NG_ALTAR_C = (0.0, -22.4)
NG_SPAWN = (0.0, 14.6)
NG_DAU_DAT = (1.15, -23.8)      # dau lau lan ngay duoi chan cot da khac chu co
NG_KEU_XA = 7.0                 # lai gan hon chung nay thi dau lau keu cuu
NG_MO_DAU = 17.0                # canh mo dau dai bao lau roi moi tra quyen dieu khien
NG_MO_Z = 12.4                  # cho dung luc mo dau (cach cong do ~5 m)

# --- vi tri tung manh xuong khi da rap thanh bo xuong dung thang
_P2 = math.pi / 2
# Bo xuong truoc day cao 4.48 m, dung canh nguoi choi trong nhu nguoi ti hon.
# Gio thu ca hinh khoi lan cac diem noi xuong con bang nguoi choi (~1.78 m).
NG_TL = 0.397


def ng_thu_nho(m, k=None):
    """Thu nho mot khoi hinh quanh goc toa do cua chinh no."""
    k = NG_TL if k is None else k
    m.tris = [[(p[0] * k, p[1] * k, p[2] * k) for p in tri] for tri in m.tris]
    return m


def _tl(v):
    return tuple(c * NG_TL for c in v)


NG_SKEL_GOC = {
    'legL':   ((-.30, 1.01, .02), 0.0, _P2),
    'legR':   ((.30, 1.01, .02), 0.0, _P2),
    'pelvis': ((0.0, 1.84, 0.0), 0.0, 0.0),
    'spine':  ((0.0, 2.72, -.06), 0.0, -_P2),
    'ribs':   ((0.0, 2.95, .02), 0.0, -_P2),
    'armL':   ((-.53, 2.62, .06), 0.0, _P2),
    'armR':   ((.53, 2.62, .06), 0.0, _P2),
    'vai':    ((0.0, 3.32, .02), 0.0, 0.0),        # xuong don ngang vai
}
NG_SKEL = {k: (_tl(off), yw, pt) for k, (off, yw, pt) in NG_SKEL_GOC.items()}
NG_SKULL_ON = _tl((0.0, 3.80, .02))   # so gan len dinh co
NG_NECK_AT = _tl((0.0, 3.42, -.04))   # dot song co noi so voi cot song


def ng_build_neck():
    """May dot song co - khong co cai nay nhin cu cut lut."""
    m = Mesh()
    B, B2 = NG_BONE_C, (206, 198, 174)
    for i in range(4):
        y = i * .105
        m.box((0, y, 0), (.19 - i * .012, .072, .17), B)
        m.box((0, y, -.085), (.07, .05, .07), B2)
    m.box((0, .42, 0), (.23, .06, .20), B2)
    return ng_thu_nho(m)
NG_WALK = [(1.95, -23.6), (1.95, -27.6), (0.30, -30.4)]   # duong no di ra cong

NG_SKIN = (198, 158, 124)
NG_SLEEVE = (58, 62, 74)
NG_BONE_C = (222, 214, 190)
NG_STONE = (92, 94, 104)
NG_STONE_D = (60, 60, 70)
NG_EM_VM = 0.40
NG_VM_X = 0.175
NG_BANG = 15                             # mot bang dan duoc 15 vien
NG_NAP_LAU = 1.75                        # nap xong het bao nhieu giay
NG_NAP_TIENG = ((0.02, 'nap_ra'), (0.78, 'nap_vao'), (0.92, 'nap_len'))


def ng_nap_bang(f):
    """Bang dan dang o dau trong lan nap (f = 0..1).
    Tra ve (co_thay_khong, lech xuong bao nhieu met)."""
    if f < 0.32:
        return True, -(f / 0.32) * 0.075
    if f < 0.46:
        return False, 0.0
    if f < 0.82:
        return True, -0.075 * (1.0 - (f - 0.46) / 0.36)
    return False, 0.0


# =============================================================================
# 3. TIEN ICH TAO HINH
# =============================================================================
def ng_prism(m, p0, p1, r0, r1, col, em=0.0, sides=4):
    """Thanh lang tru noi hai diem (canh cay, xuong, tru...)."""
    p0 = np.array(p0, np.float32)
    p1 = np.array(p1, np.float32)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return
    d /= L
    a = np.array([0, 1, 0], np.float32)
    if abs(d[1]) > .9:
        a = np.array([1, 0, 0], np.float32)
    u = np.cross(d, a)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    ang = [2 * np.pi * (i + .5) / sides for i in range(sides)]
    ra = [p0 + r0 * (np.cos(t) * u + np.sin(t) * v) for t in ang]
    rb = [p1 + r1 * (np.cos(t) * u + np.sin(t) * v) for t in ang]
    col = np.asarray(col, np.float32)
    for i in range(sides):
        j = (i + 1) % sides
        sh = 0.8 + 0.2 * np.cos(ang[i])
        m.quad(ra[j], ra[i], rb[i], rb[j], np.clip(col * sh, 0, 255), em, dac=True)
    for i in range(sides):
        j = (i + 1) % sides
        m.tri(p1, rb[j], rb[i], col, em, dac=True)


def ng_ribbon(m, c, d, length, width, col, em=0.0):
    """Thanh det nam trong mat phang XY (cho ky tu co va van go cheo)."""
    cx, cy, cz = c
    dx, dy = d
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n, dy / n
    px, py = -dy, dx
    hl, hw = length / 2, width / 2
    P = [(cx - dx * hl - px * hw, cy - dy * hl - py * hw, cz),
         (cx + dx * hl - px * hw, cy + dy * hl - py * hw, cz),
         (cx + dx * hl + px * hw, cy + dy * hl + py * hw, cz),
         (cx - dx * hl + px * hw, cy - dy * hl + py * hw, cz)]
    m.quad(P[0], P[1], P[2], P[3], col, em)


def ng_annulus(m, r0, r1, y, col, segs=28, em=0.0, c=(0, 0)):
    for i in range(segs):
        a0 = 2 * np.pi * i / segs
        a1 = 2 * np.pi * (i + 1) / segs
        p = lambda r, a: (c[0] + r * np.cos(a), y, c[1] + r * np.sin(a))
        if r0 <= 0.001:
            m.tri(p(0, 0), p(r1, a0), p(r1, a1), col, em)
        else:
            m.quad(p(r0, a0), p(r1, a0), p(r1, a1), p(r0, a1), col, em)


# --------------------------------------------------------------- xuong
def ng_build_bone(kind):
    """Moi manh xuong nam doc theo truc z, goc o giua. Xuong to (bo xuong khong lo)."""
    m = Mesh()
    B, B2 = NG_BONE_C, (200, 192, 168)
    if kind == 'spine':
        ng_prism(m, (0, .09, -.72), (0, .09, .72), .05, .05, B2, sides=4)
        for i in range(10):
            z = -.66 + i * .147
            m.box((0, .10, z), (.24, .17, .11), B)
            m.box((0, .21, z), (.06, .09, .08), B2)
    elif kind == 'ribs':
        m.box((0, .08, 0), (.10, .12, .70), B2)
        for k in range(6):
            z = -.30 + k * .12
            for s in (-1, 1):
                ng_prism(m, (s * .04, .10, z), (s * .30, .26, z), .034, .03, B)
                ng_prism(m, (s * .30, .26, z), (s * .40, .06, z), .03, .025, B)
        m.box((0, .30, 0), (.10, .06, .60), B)
    elif kind == 'pelvis':
        for s in (-1, 1):
            m.box((s * .24, .11, 0), (.32, .20, .40), B)
            m.box((s * .38, .17, -.08), (.14, .12, .26), B2)
        m.box((0, .10, .12), (.20, .17, .22), B2)
    elif kind == 'arm':
        ng_prism(m, (0, .07, -.62), (0, .07, 0), .06, .05, B)
        m.box((0, .07, -.66), (.16, .13, .14), B2)
        m.box((0, .07, 0), (.13, .12, .13), B2)
        for s in (-1, 1):
            ng_prism(m, (s * .03, .07, .02), (s * .03, .07, .52), .035, .028, B)
        m.box((0, .05, .60), (.16, .06, .16), B2)
        for i in range(4):
            ng_prism(m, (-.06 + i * .04, .05, .66), (-.06 + i * .04, .05, .80), .014, .01, B)
    elif kind == 'vai':                     # hai xuong don, nam ngang theo truc x
        m.box((0, .08, 0), (.16, .12, .18), B2)
        for sx in (-1, 1):
            ng_prism(m, (sx * .07, .08, 0), (sx * .28, .10, .05), .04, .036, B)
            ng_prism(m, (sx * .28, .10, .05), (sx * .50, .09, -.02), .036, .034, B)
            m.box((sx * .53, .09, -.02), (.11, .11, .12), B2)
    elif kind == 'leg':
        ng_prism(m, (0, .09, -.88), (0, .09, -.02), .085, .065, B)
        m.box((0, .09, -.92), (.22, .17, .16), B2)
        m.box((0, .09, 0), (.20, .17, .15), B2)
        ng_prism(m, (0, .08, .04), (0, .07, .76), .06, .045, B)
        m.box((0, .05, .84), (.18, .08, .26), B2)
    return ng_thu_nho(m)


def ng_build_o_sang():
    """Vet dat sang nhe cho biet dat khuc xuong vao dau (keo gian theo khuc xuong)."""
    m = Mesh()
    ng_annulus(m, 0.0, 1.0, .016, (112, 126, 102), segs=24, em=.45)
    ng_annulus(m, 1.0, 1.35, .014, (64, 74, 60), segs=24, em=.3)
    return m


def ng_build_wisp():
    m = Mesh()
    ng_prism(m, (0, .12, 0), (0, 1.05, 0), .035, .012, (150, 220, 255), em=0.9)
    m.box((0, 1.12, 0), (.07, .07, .07), (200, 240, 255), em=1.2)
    return m


NG_BONES = [
    dict(id='spine', mesh='spine', name="Cột sống", at=(-15.8, -3.0),
         hint="nằm dưới gốc cây khô to bên trái nghĩa địa",
         slot=(0.0, -.95)),
    dict(id='ribs', mesh='ribs', name="Khung xương sườn", at=(-15.0, -11.9),
         hint="nằm trên bậc thềm của lăng mộ đá phía bên trái",
         slot=(0.0, -.95)),
    dict(id='pelvis', mesh='pelvis', name="Xương chậu", at=(15.9, -6.4),
         hint="nằm cạnh cái giếng cũ bên phải",
         slot=(0.0, .12)),
    dict(id='armL', mesh='arm', name="Cánh tay trái", at=(-22.3, -26.2),
         hint="nằm ở góc tường xa tít phía sau bên trái",
         slot=(-.78, -.95)),
    dict(id='armR', mesh='arm', name="Cánh tay phải", at=(17.0, -15.0),
         hint="nằm trên nấm mồ mới đào ở bên phải, phía sau",
         slot=(.78, -.95)),
    dict(id='legL', mesh='leg', name="Chân trái", at=(8.3, 10.6),
         hint="nằm gần lối vào, cạnh một chiếc đèn lồng đỏ",
         slot=(-.26, 1.10)),
    dict(id='legR', mesh='leg', name="Chân phải", at=(2.0, -7.7),
         hint="nằm dưới chân bức tượng thiên thần gãy cánh ở giữa nghĩa địa",
         slot=(.26, 1.10)),
    # khuc thu tam. giu=False: khong dat vung cam mo, de bai mo cu khong doi cho
    dict(id='vai', mesh='vai', name="Xương đòn", at=(22.4, -26.8),
         hint="nằm ở góc tường xa tít phía sau bên phải",
         slot=(0.0, -.47), giu=False),
]
# --- xep xuong: thu tu dat (khuc cuoi luon la mot canh tay) va cho nam cua tung khuc
NG_XEP_THU = ('legL', 'legR', 'pelvis', 'spine', 'ribs', 'vai', 'armR', 'armL')
NG_XEP_O = {k: (NG_ALTAR_C[0] + off[0] * NG_TL, NG_ALTAR_C[1] + .85 - off[1] * NG_TL)
            for k, (off, _y, _p) in NG_SKEL_GOC.items()}
NG_XEP_KT = {'legL': (.09, .38), 'legR': (.09, .38), 'pelvis': (.24, .16), 'spine': (.08, .32),
             'ribs': (.20, .20), 'vai': (.26, .08), 'armL': (.08, .32), 'armR': (.08, .32)}
NG_CHAN_GIUA = (NG_ALTAR_C[0], NG_ALTAR_C[1] + .50)     # dat nham: thanh "chan giua"
NG_DONG = (NG_ALTAR_C[0] + 1.55, NG_ALTAR_C[1] + .9)     # dong xuong mang ve
NG_LUI_TOI = (0.0, NG_ALTAR_C[1] + 4.8)                  # xep xong thi lui ra day de nhin


def ng_build_skull():
    m = Mesh()
    B = (224, 216, 194)
    m.box((0, .36, -.02), (.80, .64, .72), B)
    m.box((0, .68, .02), (.62, .08, .58), (234, 226, 206))
    m.box((0, .45, .29), (.72, .10, .14), (204, 196, 174))
    m.box((0, .00, .12), (.58, .30, .50), B)
    for s in (-1, 1):
        m.box((s * .31, .10, .22), (.14, .22, .24), (198, 190, 168))
        m.box((s * .19, .27, .34), (.26, .24, .06), (8, 8, 12))
        m.quad((s * .19 - .07, .21, .375), (s * .19 + .07, .21, .375),
               (s * .19 + .07, .33, .375), (s * .19 - .07, .33, .375), (130, 255, 220), em=2.2)
    m.tri((0, .15, .375), (-.06, .04, .375), (.06, .04, .375), (8, 8, 12))
    for i in range(6):
        m.box((-.2 + i * .08, -.14, .34), (.07, .10, .07), (238, 232, 216))
    for i in range(4):                                  # vet nut tren so
        m.box((-.1 + i * .07, .70, .10 + i * .06), (.03, .02, .16), (150, 142, 124))
    return ng_thu_nho(m)


def ng_build_jaw():
    m = Mesh()
    m.box((0, -.07, .26), (.54, .12, .44), (214, 206, 184))
    for i in range(6):
        m.box((-.2 + i * .08, .0, .42), (.07, .09, .07), (238, 232, 216))
    for s in (-1, 1):
        m.box((s * .27, .06, .0), (.08, .22, .14), (200, 192, 170))
    return ng_thu_nho(m)


# --------------------------------------------------------------- vat the
def ng_build_gravestone(kind, h, col):
    m = Mesh()
    c = np.array(col, np.float32)
    if kind == 0:
        m.box((0, h / 2, 0), (.72, h, .20), c)
        m.box((0, h + .04, 0), (.58, .10, .17), c * .92)
    elif kind == 1:
        m.box((0, h / 2, 0), (.20, h, .18), c)
        m.box((0, h * .72, 0), (.70, .20, .18), c)
    else:
        m.box((0, .12, 0), (.60, .24, .50), c * .9)
        m.box((0, .24 + h * .45, 0), (.32, h * .9, .30), c)
        m.tri((-.16, .24 + h * .9, -.15), (.16, .24 + h * .9, -.15), (0, .24 + h * 1.1, 0), c * 1.1)
        m.tri((-.16, .24 + h * .9, .15), (0, .24 + h * 1.1, 0), (.16, .24 + h * .9, .15), c * 1.1)
    m.box((0, .06, .95), (.62, .12, 1.5), (46, 40, 34))     # nam mo
    return m


def ng_build_tree(rng):
    m = Mesh()
    bark = (58, 46, 38)
    H = rng.uniform(3.4, 4.6)
    ng_prism(m, (0, 0, 0), (0, H, 0), .34, .14, bark, sides=6)
    for i in range(6):
        y = H * rng.uniform(.35, .95)
        a = rng.uniform(0, 6.28)
        L = rng.uniform(1.0, 1.9)
        up = rng.uniform(.3, .9)
        tip = (math.cos(a) * L, y + up, math.sin(a) * L)
        base = (0, y, 0)
        ng_prism(m, base, tip, .09, .035, bark)
        for j in range(2):
            a2 = a + rng.uniform(-.9, .9)
            L2 = rng.uniform(.5, 1.0)
            ng_prism(m, tip, (tip[0] + math.cos(a2) * L2, tip[1] + rng.uniform(.1, .6),
                           tip[2] + math.sin(a2) * L2), .035, .012, bark)
    for i in range(5):                                      # re cay
        a = i * 1.26
        ng_prism(m, (0, .2, 0), (math.cos(a) * .7, 0, math.sin(a) * .7), .10, .03, bark)
    return m


def ng_build_lamp_post():
    m = Mesh()
    iron = (36, 36, 42)
    m.box((0, .15, 0), (.34, .30, .34), NG_STONE_D)
    ng_prism(m, (0, .3, 0), (0, 2.45, 0), .07, .05, iron)
    m.box((0, 2.5, 0), (.34, .06, .34), iron)
    for sx in (-1, 1):
        for sz in (-1, 1):
            ng_prism(m, (sx * .14, 2.52, sz * .14), (sx * .14, 2.96, sz * .14), .018, .018, iron)
    m.box((0, 3.0, 0), (.38, .06, .38), iron)
    m.tri((-.2, 3.03, -.2), (.2, 3.03, -.2), (0, 3.25, 0), iron)
    m.tri((.2, 3.03, -.2), (.2, 3.03, .2), (0, 3.25, 0), iron)
    m.tri((.2, 3.03, .2), (-.2, 3.03, .2), (0, 3.25, 0), iron)
    m.tri((-.2, 3.03, .2), (-.2, 3.03, -.2), (0, 3.25, 0), iron)
    return m


def ng_build_lamp_flame():
    m = Mesh()
    m.box((0, 2.76, 0), (.20, .36, .20), (255, 204, 128), em=2.4)
    return m


def ng_build_lantern_post():
    m = Mesh()
    wood = (70, 52, 38)
    ng_prism(m, (0, 0, 0), (0, 1.75, 0), .05, .04, wood)
    ng_prism(m, (0, 1.75, 0), (.42, 1.80, 0), .035, .03, wood)
    ng_prism(m, (.42, 1.80, 0), (.42, 1.64, 0), .008, .008, (30, 30, 30))
    return m


def ng_build_lantern_body():
    m = Mesh()
    m.cyl((.42, 1.34, 0), .15, .30, (240, 84, 52), segs=8, em=1.5, cap_col=(255, 200, 120))
    m.box((.42, 1.66, 0), (.12, .04, .12), (30, 30, 30))
    return m


def ng_build_mausoleum():
    m = Mesh()
    S, S2 = (98, 100, 110), (78, 80, 90)
    m.box((0, 1.6, 0), (5.4, 3.2, 4.4), S)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * 2.9, 1.7, sz * 2.4 if sz > 0 else sz * 2.4), (.5, 3.4, .5), S2) if sz > 0 else None
    for sx in (-2.1, -.7, .7, 2.1):
        m.box((sx, 1.5, 2.45), (.42, 3.0, .42), S2)
    m.box((0, 3.25, 2.4), (5.8, .3, 1.4), S2)
    # mai nha
    a, b = (-3.0, 3.2, -2.5), (3.0, 3.2, -2.5)
    c, d = (-3.0, 3.2, 2.9), (3.0, 3.2, 2.9)
    r0, r1 = (-3.0, 4.5, 0.2), (3.0, 4.5, 0.2)
    m.quad(a, b, r1, r0, NG_STONE_D)
    m.quad(r0, r1, d, c, NG_STONE_D)
    m.tri(a, r0, c, S2)
    m.tri(b, d, r1, S2)
    m.box((0, 1.2, 2.2), (1.5, 2.4, .12), (14, 14, 18))      # cua toi
    m.box((0, 2.55, 2.28), (.5, .5, .1), (130, 126, 116))
    return m


def ng_build_well():
    m = Mesh()
    m.box((0, .5, 0), (2.2, 1.0, 2.2), (96, 94, 100))
    m.quad((-.7, 1.01, -.7), (.7, 1.01, -.7), (.7, 1.01, .7), (-.7, 1.01, .7), (4, 4, 6))
    for s in (-1, 1):
        ng_prism(m, (s * 1.0, 1.0, 0), (s * 1.0, 2.5, 0), .07, .07, (70, 52, 38))
    ng_prism(m, (-1.0, 2.5, 0), (1.0, 2.5, 0), .06, .06, (70, 52, 38))
    m.tri((-1.3, 2.5, -.2), (1.3, 2.5, -.2), (0, 3.0, 0), (60, 46, 36))
    m.tri((-1.3, 2.5, .2), (0, 3.0, 0), (1.3, 2.5, .2), (60, 46, 36))
    return m


def ng_build_statue():
    m = Mesh()
    S = (118, 120, 130)
    m.box((0, .45, 0), (1.2, .9, 1.2), NG_STONE)
    ng_prism(m, (0, .9, 0), (0, 2.1, 0), .38, .28, S, sides=6)
    m.box((0, 2.35, 0), (.40, .42, .40), S)
    m.box((-.55, 2.0, -.2), (.18, 1.0, .46), S)             # canh con nguyen
    m.box((.45, 1.7, -.2), (.16, .5, .40), S)               # canh gay
    m.box((.6, .95, .4), (.3, .12, .2), S)                  # manh vo
    m.box((0, 1.4, .35), (.56, .10, .10), S)                # tay giang
    return m


def ng_build_mui_ten_mau(x, z, goc, dai=1.1):
    """Mui ten ve bang mau duoi dat, chi theo goc (0 = huong -z)."""
    m = Mesh()
    R = rot_y(goc)
    MAU, MAU_D = (128, 10, 12), (92, 6, 8)

    def P(u, v):
        q = R @ np.array([u, 0, -v], np.float32)
        return (x + float(q[0]), .024, z + float(q[2]))
    m.quad(P(-.09, 0), P(.09, 0), P(.09, dai), P(-.09, dai), MAU, em=.30)
    m.tri(P(-.30, dai), P(.30, dai), P(0, dai + .55), MAU, em=.30)
    rr = random.Random(int(x * 10 + z))
    for _ in range(9):                                   # giot mau vay ra
        u, v = rr.uniform(-.35, .35), rr.uniform(-.2, dai + .5)
        r = rr.uniform(.02, .06)
        m.quad(P(u - r, v - r), P(u + r, v - r), P(u + r, v + r), P(u - r, v + r), MAU_D, em=.2)
    return m


def ng_build_khoi():
    """Mot cum khoi: vai dia tron xam chong len nhau, luon quay mat ve
    phia nguoi choi (billboard) nen nhin ra cuc khoi tron."""
    m = Mesh()
    for (x, y, z, r, c) in ((0, 0, 0, .30, (88, 86, 96)), (.16, .10, .02, .22, (104, 102, 112)),
                            (-.14, .06, .04, .24, (96, 94, 104)), (.02, -.12, .03, .18, (80, 78, 88))):
        m.disc_vert((x, y, z), r, c, 12, em=.28, plane='xy')
    return m


def ng_build_grave_open():
    m = Mesh()
    m.box((0, .15, 0), (1.7, .30, 3.2), (52, 42, 34))
    m.quad((-.6, .02, -2.0), (.6, .02, -2.0), (.6, .02, -3.2), (-.6, .02, -3.2), (6, 5, 5)) if False else None
    m.quad((-.7, .02, 1.7), (.7, .02, 1.7), (.7, .02, 3.1), (-.7, .02, 3.1), (4, 4, 5))
    m.box((0, .55, 1.0), (.06, 1.1, .06), (70, 52, 38))
    return m


def ng_build_door_closed(rng):
    """Cua da bi bit kin: tam da, van go dong cheo, xich. (khong co ky tu)"""
    m = Mesh()
    m.grid_quad((-3.1, 0, -29.3), (3.1, 0, -29.3), (3.1, 6.2, -29.3), (-3.1, 6.2, -29.3),
                (62, 60, 72), nu=10, nv=10, checker=(58, 56, 68))
    m.box((0, 3.1, -29.55), (6.2, 6.2, .5), (48, 46, 56))
    wood = (74, 54, 38)
    for y in (1.0, 2.6, 4.2, 5.6):
        m.box((0, y, -29.18), (6.9, .34, .12), wood)
    for sgn in (-1, 1):
        ng_ribbon(m, (0, 3.2, -29.12), (sgn, 1.15), 7.2, .36, (66, 48, 34))
    for y in (1.0, 2.6, 4.2, 5.6):
        for x in (-2.7, 0, 2.7):
            m.box((x, y, -29.10), (.10, .10, .06), (150, 140, 120))
    return m


def ng_build_runes(rng, bright=1.0):
    """Ky tu co phat sang xanh quanh cua."""
    m = Mesh()
    z = -29.0
    col = (120, 224, 255)
    em = 1.6
    for ring_r, nseg in ((2.9, 40), (2.2, 30)):
        for i in range(nseg):
            a = 2 * math.pi * i / nseg
            cx, cy = math.cos(a) * ring_r, 3.2 + math.sin(a) * ring_r * 1.05
            ng_ribbon(m, (cx, cy, z), (-math.sin(a), math.cos(a)),
                   2 * math.pi * ring_r / nseg * .72, .06, col, em)
    for row in range(6):
        for colm in range(9):
            x = -2.9 + colm * .72
            y = .45 + row * 1.06
            if rng.random() < .22:
                continue
            for k in range(rng.randint(2, 4)):
                dx, dy = rng.uniform(-1, 1), rng.uniform(-1, 1)
                ng_ribbon(m, (x + rng.uniform(-.14, .14), y + rng.uniform(-.2, .2), z + .01 * k),
                       (dx, dy), rng.uniform(.18, .38), .05, col, em)
    return m


def ng_build_gate_frame():
    m = Mesh()
    for s in (-1, 1):
        m.box((s * 3.8, 3.7, -29.7), (1.4, 7.4, 1.4), NG_STONE)
        m.box((s * 3.8, 7.5, -29.7), (1.7, .3, 1.7), NG_STONE_D)
        m.box((s * 3.8, .2, -29.7), (1.8, .4, 1.8), NG_STONE_D)
    m.box((0, 6.85, -29.7), (9.4, .95, 1.4), NG_STONE)
    m.box((0, 7.4, -29.7), (4.0, .8, 1.2), NG_STONE_D)
    return m


# =============================================================================
# 4. THE GIOI
# =============================================================================
class NgWorld:
    def __init__(self):
        self.rng = random.Random(18)
        self.nodes = []          # tinh, bi cat theo khoang cach
        self.always = []         # phat sang manh -> luon ve
        self.boxes = []          # (x0, x1, z0, z1, top)
        self.lamps = []          # (Light, cuong do goc, pha)
        self.keep = []           # (x, z, r) vung cam dat vat
        self.N = {}              # node co ten
        self.door_box = None
        self.bones = []
        self.build()

    # ---- tien ich
    def add(self, mesh, pos=(0, 0, 0), yaw=0.0, always=False, name=None):
        nd = Node(mesh, pos, yaw)
        (self.always if always else self.nodes).append(nd)
        if name:
            self.N[name] = nd
        return nd

    def solid(self, x0, x1, z0, z1, top):
        b = (x0, x1, z0, z1, top)
        self.boxes.append(b)
        return b

    def wall(self, x0, x1, z0, z1, h=2.6, col=(84, 86, 96)):
        L = max(x1 - x0, z1 - z0)
        n = max(1, int(math.ceil(L / 4.0)))
        for i in range(n):
            if x1 - x0 >= z1 - z0:
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                c, d = z0, z1
            else:
                a, b = x0, x1
                c, d = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            m = Mesh()
            m.box(((a + b) / 2, h / 2, (c + d) / 2), (b - a, h, d - c), col)
            m.box(((a + b) / 2, h + .07, (c + d) / 2), (b - a + .16, .14, d - c + .16), NG_STONE_D)
            self.add(m)
        self.solid(x0, x1, z0, z1, h)

    def free(self, x, z, r):
        for (kx, kz, kr) in self.keep:
            if (x - kx) ** 2 + (z - kz) ** 2 < (r + kr) ** 2:
                return False
        return True

    def overlap(self, b, x, z, r):
        return x + r > b[0] and x - r < b[1] and z + r > b[2] and z - r < b[3]

    def blocked(self, x, z, y):
        for b in self.boxes:
            if self.overlap(b, x, z, NG_BODY_R) and y < b[4] - NG_STEP:
                return True
        return False

    def ground_at(self, x, z, y):
        g = 0.0
        for b in self.boxes:
            if b[4] > g and b[4] <= y + NG_STEP + .001 and self.overlap(b, x, z, NG_FOOT_R):
                g = b[4]
        return g

    # ---- xay dung
    def build(self):
        rng = self.rng
        self.build_ground()
        # tuong bao quanh
        self.wall(NG_X0 - 1, NG_X0, NG_Z0 - 7, NG_Z1 + 1)
        self.wall(NG_X1, NG_X1 + 1, NG_Z0 - 7, NG_Z1 + 1)
        self.wall(NG_X0, NG_X1, NG_Z1, NG_Z1 + 1)
        self.wall(NG_X0, -3.1, NG_Z0 - 1, NG_Z0)
        self.wall(3.1, NG_X1, NG_Z0 - 1, NG_Z0)
        # phong sau cong (hien ra khi cong mo)
        self.wall(-3.2, -3.1, NG_Z0 - 7, NG_Z0, h=6)
        self.wall(3.1, 3.2, NG_Z0 - 7, NG_Z0, h=6)
        self.wall(-3.2, 3.2, NG_Z0 - 7.4, NG_Z0 - 7, h=6)
        self.build_entrance()
        self.build_gate()
        self.build_altar()
        self.build_landmarks()
        self.build_lights()
        self.build_trees()
        self.build_graves()
        self.build_bones()

    def build_ground(self):
        rng = self.rng
        T = 2.0
        txs = range(-13, 13)
        tzs = range(-18, 9)
        for cx in range(-13, 13, 4):
            for cz in range(-18, 9, 4):
                m = Mesh()
                for tx in range(cx, min(cx + 4, 13)):
                    for tz in range(cz, min(cz + 4, 9)):
                        x, z = tx * T, tz * T
                        mx = x + 1
                        base = np.array((60, 74, 58), np.float32)
                        if rng.random() < .22:
                            base = np.array((78, 66, 52), np.float32)      # dat tran
                        base *= rng.uniform(.82, 1.12)
                        if -2.0 <= mx <= 2.0 and NG_Z0 + 8 < z + 1 < NG_Z1:      # loi di
                            base = np.array((104, 94, 80), np.float32) * rng.uniform(.9, 1.08)
                        if z + 1 < NG_Z0:
                            base = np.array((70, 70, 80), np.float32)
                        m.quad((x, 0, z), (x + T, 0, z), (x + T, 0, z + T), (x, 0, z + T), base)
                self.add(m)
        # (da bo vong tron nghi le duoi dat)

    def build_entrance(self):
        m = Mesh()
        for s in (-1, 1):
            m.box((s * 2.7, 1.7, NG_Z1 + .5), (1.1, 3.4, 1.1), NG_STONE)
            m.box((s * 2.7, 3.55, NG_Z1 + .5), (1.4, .26, 1.4), NG_STONE_D)
        m.box((0, 3.4, NG_Z1 + .5), (6.0, .5, .8), NG_STONE)
        self.add(m)
        self.solid(-2.2, 2.2, NG_Z1, NG_Z1 + 1, 5)
        self.doors = []
        for s in (-1, 1):
            d = Mesh()
            iron = (30, 30, 36)
            d.box((s * 1.1, 2.4, 0), (2.2, .10, .08), iron)
            d.box((s * 1.1, .3, 0), (2.2, .10, .08), iron)
            d.box((s * 2.2, 1.35, 0), (.10, 2.2, .08), iron)
            for i in range(9):
                d.box((s * (.2 + i * .23), 1.35, 0), (.05, 2.1, .05), iron)
            for i in range(0, 9, 2):
                d.tri((s * (.2 + i * .23) - .03, 2.4, 0), (s * (.2 + i * .23) + .03, 2.4, 0),
                      (s * (.2 + i * .23), 2.62, 0), iron)
            # (truoc day cong nam lot trong buc tuong z 17..18 nen khong ai thay)
            nd = self.add(d, (s * 2.2 * -1 + s * 0, 0, NG_Z1 - .08))
            nd.pos[0] = -s * 2.2
            nd.pos[0] = -2.2 if s == 1 else 2.2
            nd.yaw = 0.0
            nd.visible = False            # chi hien ra khi cong do hoa thanh cong sat
            self.doors.append((nd, s))
        # doors: s==1 -> hinge at x=-2.2 extending +x ; s==-1 -> hinge at x=+2.2 extending -x

    def build_gate(self):
        rng = random.Random(5)
        self.add(ng_build_gate_frame())
        self.N['door'] = self.add(ng_build_door_closed(rng))
        self.N['runes'] = self.add(ng_build_runes(rng), always=True)
        self.door_box = self.solid(-3.1, 3.1, NG_Z0 - .2, NG_Z0 + .8, 7)
        bm = Mesh()
        bm.box((0, 3.2, -36.8), (6.4, 6.4, .2), (255, 240, 200), em=2.3)
        # cong trang: mat sang trang ngay o nguong cong (gan nen suong khong lam xam di)
        bm.quad((-3.0, 0, NG_Z0 - .6), (3.0, 0, NG_Z0 - .6), (3.0, 6.1, NG_Z0 - .6),
                (-3.0, 6.1, NG_Z0 - .6), (255, 250, 236), em=3.0)
        self.N['beam'] = self.add(bm, always=True)
        self.N['beam'].visible = False
        self.keep.append((0, NG_Z0, 6))

    def build_altar(self):
        # cot da khac chu co (thay cho cai be): dau lau dat len dinh cot
        m = Mesh()
        zc = NG_SKULL_XZ[1]
        m.box((0, .15, zc), (1.3, .30, 1.3), NG_STONE_D)
        m.box((0, .95, zc), (.80, 1.30, .80), NG_STONE)
        m.box((0, 1.66, zc), (1.00, .12, 1.00), NG_STONE_D)
        rr = random.Random(25)
        for (nx, nz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):        # chu co khac bon mat cot
            for k in range(7):
                y = .48 + k * .15
                u = rr.uniform(-.26, .26)
                ln = rr.uniform(.07, .2)
                px_, pz_ = (u, nz * .405) if nx == 0 else (nx * .405, u)
                dx_, dz_ = (ln, 0) if nx == 0 else (0, ln)
                m.quad((px_ - dx_ / 2, y, zc + pz_ - dz_ / 2), (px_ + dx_ / 2, y, zc + pz_ + dz_ / 2),
                       (px_ + dx_ / 2, y + .045, zc + pz_ + dz_ / 2), (px_ - dx_ / 2, y + .045, zc + pz_ - dz_ / 2),
                       (120, 224, 255), em=.7)
        self.add(m)
        self.solid(-.65, .65, zc - .65, zc + .65, 1.72)
        # be chi con cai be da: dau lau lan duoi dat giua nghia trang
        sk = self.add(ng_build_skull(), (NG_DAU_DAT[0], .12, NG_DAU_DAT[1]), always=True)
        sk.yaw, sk.pitch = 2.2, .45
        self.N['skull'] = sk
        jw = self.add(ng_build_jaw(), (NG_DAU_DAT[0] + .22, .03, NG_DAU_DAT[1] + .18), always=True)
        jw.yaw = 1.1
        self.N['jaw'] = jw
        self.keep.append((NG_DAU_DAT[0], NG_DAU_DAT[1], 1.6))
        # mui ten mau: mot cai ngay cho buoc ra, mot cai chi ve phia dau lau
        self.add(ng_build_mui_ten_mau(0.0, 10.3, 0.0), always=True)
        self.add(ng_build_mui_ten_mau(.5, 2.6, math.atan2(-(NG_DAU_DAT[0] - .5),
                                                          NG_DAU_DAT[1] - 2.6) + math.pi),
                 always=True)
        self.keep.append((.5, 2.6, 1.2))
        # cong do o loi vao (minh vua buoc ra tu do), lat nua hoa thanh cong sat
        fr, gl = build_gate()
        k = .66
        self.N['cong_do'] = self.add(_scale_mesh(fr, k), (0, 0, NG_Z1 - .02), yaw=math.pi,
                                     always=True)
        self.N['cong_do_gl'] = self.add(_scale_mesh(gl, k), (0, 0, NG_Z1 - .02), yaw=math.pi,
                                        always=True)
        lm = Mesh()                                   # long cong: xoay do tham tu phat sang
        hw, hh = (GATE_W - .36) * k, GATE_H * k
        lm.quad((-hw, .02, 0), (hw, .02, 0), (hw, hh, 0), (-hw, hh, 0), (54, 6, 10), em=.9)
        for i, r in enumerate((.95, .70, .45, .22)):
            lm.disc_vert((0, hh * .52, -.01 - .005 * i), r * hw,
                         ((150, 20, 24), (40, 2, 6), (190, 36, 30), (20, 0, 4))[i], 20,
                         em=1.0, plane='xy')
        self.N['cong_do_long'] = self.add(lm, (0, 0, NG_Z1 - .07), always=True)
        self.khoi = []
        for i in range(40):
            nd = self.add(ng_build_khoi(), (0, -20, 0), always=True)
            nd.visible = False
            self.khoi.append(nd)
        self.keep.append((NG_ALTAR_C[0], NG_ALTAR_C[1], 5.6))
        self.keep.append((0, NG_SKULL_XZ[1], 3))

    def build_landmarks(self):
        # lang mo da (trai)
        self.add(ng_build_mausoleum(), (-15, 0, -15))
        self.solid(-17.7, -12.3, -17.3, -12.7, 3.3)
        self.solid(-17.0, -13.0, -12.7, -12.2, .4)
        self.solid(-17.0, -13.0, -12.2, -11.7, .2)
        m = Mesh()
        m.box((0, .2, -12.45), (4.0, .4, .5), NG_STONE)
        m.box((0, .1, -11.95), (4.0, .2, .5), NG_STONE)
        self.add(m, (-15, 0, 0))
        self.keep.append((-15, -14, 5.2))
        # gieng (phai)
        self.add(ng_build_well(), (14, 0, -8))
        self.solid(12.9, 15.1, -9.1, -6.9, 1.0)
        self.keep.append((14, -8, 3.2))
        # tuong thien than (giua)
        self.add(ng_build_statue(), (3.6, 0, -9.0))
        self.solid(3.0, 4.2, -9.6, -8.4, 2.6)
        self.keep.append((3.6, -9, 3.0))
        # mo moi dao (phai sau)
        self.add(ng_build_grave_open(), (17, 0, -17))
        self.solid(16.15, 17.85, -18.6, -15.4, .30)
        self.keep.append((17, -17, 4.2))

    def build_lights(self):
        """Da bo het cot den va den long: nghia trang toi om, phai dua vao den pin."""
        return

    def build_trees(self):
        rng = self.rng
        spots = [(-17, -4), (-8, 8), (9, 6), (20, 2), (-21, 6), (-6, -17), (7.5, -17), (21, -8),
                 (-22, -14), (-10, -24), (12, -26), (-2.5, -13), (23, 12), (-23, 14)]
        for (x, z) in spots:
            if not self.free(x, z, 1.0):
                continue
            self.add(ng_build_tree(rng), (x, 0, z), rng.uniform(0, 6.2))
            self.solid(x - .32, x + .32, z - .32, z + .32, 6)
            self.keep.append((x, z, 1.4))

    def build_graves(self):
        rng = self.rng
        placed = []
        tries = 0
        for b in NG_BONES:
            if b.get('giu', True):
                self.keep.append((b['at'][0], b['at'][1], 2.0))
        while len(placed) < 52 and tries < 1500:
            tries += 1
            x = rng.uniform(-23.5, 23.5)
            z = rng.uniform(-27, 13)
            if abs(x) < 2.8 and z > -20:
                continue
            if z > 12 and abs(x) < 6:
                continue
            if not self.free(x, z, .8):
                continue
            if any((x - px) ** 2 + (z - pz) ** 2 < 3.0 ** 2 for px, pz in placed):
                continue
            kind = rng.choice((0, 0, 0, 1, 2))
            h = rng.uniform(.75, 1.35)
            g = rng.uniform(.82, 1.08)
            col = (96 * g, 100 * g, 104 * g)
            yaw = rng.uniform(-.22, .22)
            self.add(ng_build_gravestone(kind, h, col), (x, 0, z), yaw)
            self.solid(x - .38, x + .38, z - .16, z + .16, h + .1)
            placed.append((x, z))

    def build_bones(self):
        for b in NG_BONES:
            x, z = b['at']
            y = self.ground_at(x, z, 10.0)
            nd = self.add(ng_build_bone(b['mesh']), (x, y + .02, z), random.Random(b['id']).uniform(-1.2, 1.2))
            rec = dict(b)
            rec.update(node=nd, state='field', y=y)
            self.bones.append(rec)
            for k in range(len(nd.E)):
                nd.E[k] = 0.30


# =============================================================================
# 5. AM THANH (don gian, tu tong hop)
# =============================================================================
class NgSfx:
    def __init__(self):
        self.ok = False
        self.s = {}
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
            pygame.mixer.init()
            self.sr, _, self.ch = pygame.mixer.get_init()
            rng = np.random.default_rng(3)
            sr = self.sr

            def mk(a, vol=1.0):
                a = (np.clip(a, -1, 1) * 30000 * vol).astype(np.int16)
                if self.ch == 2:
                    a = np.stack([a, a], axis=1)
                return pygame.sndarray.make_sound(np.ascontiguousarray(a))

            def lp(x, k):
                return np.convolve(x, np.ones(k) / k, mode='same')
            t = np.arange(int(sr * .13)) / sr
            self.s['step'] = mk(lp(rng.normal(0, 1, len(t)), 14) * np.exp(-t * 38) * 2.2, .55)
            t = np.arange(int(sr * .9)) / sr
            self.s['chime'] = mk((np.sin(2 * np.pi * 660 * t) + .6 * np.sin(2 * np.pi * 990 * t)
                                  + .3 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 4.2) * .4, .8)
            t = np.arange(int(sr * 2.4)) / sr
            self.s['place'] = mk((np.sin(2 * np.pi * 110 * t) + .7 * np.sin(2 * np.pi * 165 * t)
                                  + .5 * np.sin(2 * np.pi * 220 * t * (1 + .01 * np.sin(t * 9)))) * np.exp(-t * 1.5) * .45, .8)
            t = np.arange(int(sr * 5.0)) / sr
            rum = lp(rng.normal(0, 1, len(t)), 90) * 9 * (0.5 + .5 * np.sin(t * 7))
            self.s['rumble'] = mk(rum * np.minimum(1, t * 2) * np.minimum(1, (5 - t) * 2), .9)
            t = np.arange(int(sr * 6.0)) / sr
            w = lp(rng.normal(0, 1, len(t)), 60) * 4.5
            w *= (.55 + .45 * np.sin(t * 2 * np.pi / 6.0 * 1.0) ** 2)
            fade = np.minimum(1, np.minimum(t, 6 - t) * 6)
            self.s['wind'] = mk(w * fade, .30)
            t = np.arange(int(sr * .12)) / sr
            self.s['jump'] = mk(lp(rng.normal(0, 1, len(t)), 30) * np.exp(-t * 30) * 2, .35)
            self.ok = True
            self.s['wind'].play(-1)
        except Exception:
            self.ok = False

    def play(self, k, vol=1.0):
        if self.ok and k in self.s:
            try:
                self.s[k].set_volume(vol)
                self.s[k].play()
            except Exception:
                pass


# =============================================================================
# 6. TAY NGUOI CHOI (viewmodel)
# =============================================================================
def ng_forearm(m, x, y, z):
    m.box((x, y, z), (.088, .088, .30), NG_SLEEVE, em=NG_EM_VM * .8)
    m.box((x, y + .004, z - .178), (.098, .098, .075), NG_SKIN, em=NG_EM_VM)


def ng_vm_left():
    m = Mesh()
    x = -NG_VM_X
    ng_forearm(m, x, -.200, -.355)
    m.box((x, -.185, -.487), (.106, .108, .120), NG_SKIN, em=NG_EM_VM)
    ng_prism(m, (x, -.16, -.52), (x, -.27, -.58), .006, .006, (30, 30, 34))
    for sx in (-1, 1):
        for sz in (-1, 1):
            ng_prism(m, (x + sx * .05, -.36, -.58 + sz * .05), (x + sx * .05, -.24, -.58 + sz * .05),
                  .008, .008, (30, 30, 34), em=.3)
    m.box((x, -.30, -.58), (.085, .11, .085), (255, 196, 110), em=2.0)
    m.box((x, -.37, -.58), (.12, .02, .12), (30, 30, 34), em=.3)
    m.box((x, -.235, -.58), (.12, .02, .12), (30, 30, 34), em=.3)
    return m


def ng_vm_right():
    m = Mesh()
    x = NG_VM_X
    ng_forearm(m, x, -.215, -.355)
    m.box((x, -.205, -.487), (.106, .112, .120), NG_SKIN, em=NG_EM_VM)
    for i in range(3):
        m.box((x + .040, -.165, -.515 + i * .036), (.032, .028, .032), (168, 130, 100), em=NG_EM_VM)
    return m


def ng_vm_bone():
    m = Mesh()
    x = NG_VM_X
    ng_prism(m, (x, -.17, -.46), (x, -.17, -.70), .016, .016, NG_BONE_C, em=.5)
    m.box((x, -.17, -.45), (.05, .05, .05), NG_BONE_C, em=.5)
    m.box((x, -.17, -.71), (.05, .05, .05), NG_BONE_C, em=.5)
    return m


# =============================================================================
# 7. TRO CHOI
# =============================================================================
def ng_rot2(R):
    return R


def ng_smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ng_lau_nhai(txt):
    """Noi het cau nay mat khoang bao nhieu giay.
    Truoc day ham cu nhai suot thoi gian cau thoai nam tren man hinh - ma
    thoai thi doi bam E, nen dung doc lau bao nhieu la no nhai bay nhieu,
    nhin rat buon cuoi. Gio nhai dung do dai cau noi roi ngam mieng lai."""
    return max(0.8, min(5.2, 0.40 + len(txt or "") * 0.052))


class Chapter2:
    """Chuong 2. Cung giao dien voi Game (mo dau) va Chapter (chuong 1)."""

    area = 'graveyard'

    def __init__(self, rw=448, rh=252, fov=76, inv=None):
        self.R = Renderer(rw, rh, fov)
        self.W = NgWorld()
        self.events = []
        self.eyelid = 0.0
        self.opt = {'fog': True}
        self.next_chapter = False
        # --- do mang theo tu chuong 1
        self.inv = dict(torch=False, batt=0, gun=False, ammo=0, box=0)
        if inv:
            for k in self.inv:
                if k in inv:
                    self.inv[k] = inv[k]
        self.torch_on = bool(self.inv['torch'])
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['gun'] else None
        self.torch_batt = float(inv.get('torch_batt', 150.0)) if inv else 150.0
        self.recoil = 0.0
        self.muzzle = 0.0
        self.note = ""
        self.note_t = 0.0
        self.sfx = NgSfx()
        self.pos = np.array([NG_SPAWN[0], 0.0, NG_SPAWN[1]], np.float32)
        self.yaw, self.pitch = 0.0, -0.06
        self.vel_y = 0.0
        self.on_ground = True
        self.coyote = NG_COYOTE
        self.jump_buf = 0.0
        self.crouch = False
        self.eye_h = NG_EYE_STAND
        self.bob = 0.0
        self.step_t = 0.0
        self.step_cd = 0.0
        self.total = 0.0
        self.t = 0.0
        self.phase = 'INTRO'
        self._mo_noi = {}
        self.fade = 1.0
        self.white = 0.0
        self.flash = 0.0
        self.shake = 0.0
        self.met = False
        self.carried = []
        self.placed = 0
        self.dlg = None
        self.sub = None
        self.prompt = ""
        self.objective = "Đến cánh cổng ở cuối nghĩa trang"
        self.nap = 0.0            # con bao nhieu giay nua moi nap xong
        self.nap_i = 0
        self.talk = 0.0           # con bao nhieu giay nua thi ngam mieng
        self.talk_key = None      # dang noi cau nao, de biet luc nao sang cau moi
        self.done = False
        self.ritual = []
        self.ritual_i = 0
        self.rt = 0.0
        self.door_y = 0.0
        self.opening = False
        self.wisp_t = 0.0
        # --- bo xuong tu rap lai
        self.skel_root = np.array([0.0, 0.0, NG_ALTAR_C[1] + 0.6], np.float32)
        self.skel_k = 0.0          # 0 = con nam duoi dat, 1 = da rap xong
        self.skel_from = {}
        self.skull_from = None
        self.skull_k = 0.0
        self.walk_i = -1
        self.walk_t = 0.0
        self.skel_gone = False
        self.skel_step = 0.0
        self.skel_yaw = 0.0
        self.neck = Node(ng_build_neck())
        self.neck.visible = False
        self.W.always.append(self.neck)
        # den cua nguoi choi + den khac
        self.lantern = Light((0, 1, 0), (255, 190, 120), 1.15, 4.6)
        self.skull_light = Light((0, 2.0, NG_SKULL_XZ[1] + 1.0), (120, 255, 210), 0.9, 6.0)
        self.gate_light = Light((0, 3, NG_Z0 + 2.5), (140, 200, 255), 0.9, 9.0)
        self.flash_light = Light((NG_ALTAR_C[0], 1.4, NG_ALTAR_C[1]), (190, 170, 255), 0.0, 7.0)
        self.beam_light = Light((0, 2.5, NG_Z0 - 3.5), (255, 236, 190), 0.0, 10.0)
        # tay
        self.vmL = Node(ng_vm_left())
        self.vmR = Node(ng_vm_right())
        self.vmB = Node(ng_vm_bone())
        self.vmB.visible = False
        # --- den pin va sung mang tu chuong 1
        self.vmTorch = Node(vm_torch(-1))
        self.vmLens = Node(vm_torch_lens(-1))
        self.vmGun = Node(vm_gun(1))
        self.vmBang = Node(vm_bang_dan(1))
        self.vmFlash = Node(vm_muzzle(1))
        self.vms = [self.vmL, self.vmR, self.vmB,
                    self.vmTorch, self.vmLens, self.vmGun, self.vmFlash,
                    self.vmBang]
        self.torch_light = Light((0, 0, 0), (255, 246, 216), 0.0, 7.0,
                                 direction=(0, 0, -1), inner_deg=15, outer_deg=33)
        self.flash_gun = Light((0, 0, 0), (255, 238, 196), 0.0, 9.0)
        self.pending_sub = None
        self.intro_sub_done = False
        self.dau = 'dat'          # dau lau: 'dat' duoi dat, 'cam' dang cam, 'be' tren be
        self.nghe_keu = False
        self.rune_sang = False
        self.objective = ""
        self.cong_do_light = Light((0, 1.6, NG_Z1 - 1.0), (236, 60, 42), 0.0, 7.0)
        # --- xep xuong bang tay
        self.dong = []             # xuong da bo vao dong truoc cot da
        self.xep_i = 0
        self.xep_anim = None
        self.xep_tay = 0.0         # tay dang voi ra dat xuong (0..1)
        self.xep_nham = 0          # 0 chua, 1 dang dat nham, 2 da bi che "chan giua"
        self.xep_nham_t = 0.0
        self.lui = None
        self.nhin_nguoi = False
        self.mo_rt = 21.0
        self.o_sang = Node(ng_build_o_sang())
        self.o_sang.visible = False
        self.W.always.append(self.o_sang)

    # ------------------------------------------------------------ khoi
    def khoi_tick(self, tam, rx, ry, dam, bay=0.0):
        """Xep cac cum khoi quanh `tam`: dam 0..1 la do day, bay = khoi tan
        bay len va loang ra (0..1)."""
        for i, nd in enumerate(self.W.khoi):
            if dam <= .01:
                nd.visible = False
                continue
            nd.visible = True
            a = i * 2.39996 + self.total * (.45 + .02 * (i % 7))
            r = .92 + .12 * math.sin(i * 1.7 + self.total * 1.3)       # cuon sat vien cong
            nd.pos[:] = (tam[0] + math.cos(a) * rx * r * (1 + bay),
                         tam[1] + math.sin(a) * ry * r + bay * (1.2 + i % 5 * .3),
                         tam[2] - .25 + math.sin(a * 1.3 + i) * .25 * (1 + bay))
            nd.Rm = rot_y(self.yaw) * (dam * (1.0 + .9 * bay) * (.75 + .3 * (i % 3)))

    # ------------------------------------------------------------ mo dau
    def mo_dau(self, dt):
        """Quay lai: cong do co khoi cuon quanh, hoa thanh cong sat cua nghia
        trang va noi cam on. Roi cui nhin mui ten mau, tu buoc vai buoc."""
        t = self.t
        W = self.W
        e = ng_smooth
        self.fade = max(0.0, 1.0 - t / 1.6)
        if self.inv['torch']:
            self.torch_on = True
        hoa = 6.2
        if t < 1.0:
            self.yaw, self.pitch = 0.0, -.05
            self.pos[2] = NG_MO_Z
        elif t < 2.8:                                           # quay nguoi lai
            self.yaw = math.pi * e((t - 1.0) / 1.8)
            self.pitch = -.05 + .12 * e((t - 1.0) / 1.8)
        tam = (0.0, 1.55, NG_Z1 - .35)
        if t < hoa:
            dam = min(1.0, .35 + max(0.0, t - 3.6) / 2.0)
            self.khoi_tick(tam, 1.15, 1.55, dam)
            self.cong_do_light.intensity = .75 + .15 * math.sin(self.total * 9)
            W.N['cong_do_gl'].E[:] = 1.2 + .4 * math.sin(self.total * 3)
        elif t < hoa + 1.6:                                     # cong do bien mat, khoi tan
            if W.N['cong_do'].visible:
                W.N['cong_do'].visible = W.N['cong_do_gl'].visible = False
                W.N['cong_do_long'].visible = False
                for nd, s_ in W.doors:
                    nd.visible = True
                self.sfx.play('rumble', .8)
                self.flash = .35
            self.khoi_tick(tam, 1.15, 1.55, 1.0 - (t - hoa) / 1.6, bay=(t - hoa) / 1.6)
            self.cong_do_light.intensity = max(0.0, .75 * (1 - (t - hoa) / .6))
        else:
            self.khoi_tick(tam, 0, 0, 0)
            self.cong_do_light.intensity = 0.0
        if t > 4.2 and not self._mo_noi.get('cam_on'):
            self._mo_noi['cam_on'] = True
            self.say_timed("Cổng", "Cảm ơn đã giúp ta được giải thoát.", 3.6)
        if 8.0 <= t < 9.6:                                      # quay lai, cui nhin mui ten
            k = e((t - 8.0) / 1.6)
            self.yaw = math.pi * (1 - k)
            self.pitch = .07 * (1 - k) - .72 * k
        if t > 9.8 and not self._mo_noi.get('mau'):
            self._mo_noi['mau'] = True
            self.say_timed("", "Máu à! Chỉ đi đâu vậy?", 2.8)
        if 12.6 <= t < 14.4:                                    # tu buoc vai buoc
            k = e((t - 12.6) / 1.8)
            self.pos[2] = NG_MO_Z - 2.0 * k
            self.pitch = -.72 * (1 - k) - .04 * k
            self.bob = 1.0
            self.step_t += dt
            self.step_cd -= dt
            if self.step_cd <= 0:
                self.step_cd = .55
                self.sfx.play('step', .5)
        if 14.4 <= t < 16.6:                                    # nhin quanh
            self.yaw = .62 * math.sin((t - 14.4) / 2.2 * 2 * math.pi)
            self.bob *= .9
        if t > 14.7 and not self._mo_noi.get('nt'):
            self._mo_noi['nt'] = True
            self.say_timed("", "Nghĩa trang?", 2.4)
        if t >= NG_MO_DAU:
            self.phase = 'PLAY'
            self.yaw = 0.0
            self.objective = self.obj_text()

    # ------------------------------------------------------------ loi thoai
    def say_timed(self, who, text, dur, delay=0.0):
        self.sub = (who, text, self.total + delay + dur, self.total + delay)

    def start_dialog(self, lines, then=None):
        if not lines:                 # chua co cau nao (cho Khoi viet sau): chay tiep luon
            if then:
                then()
            return
        self.dlg = dict(lines=lines, i=0, then=then)
        self.sfx.play('chime', .5)

    def doi_do(self, inp):
        """Lan chuot hoac bam 1-4 de doi do o tay phai. Truoc day chuong 2
        thieu han hai cach nay, chi doi duoc bang Q va trong ba lo."""
        slots, _ = self.thanh_do()
        co = [st['id'] for st in slots if st['have']]
        if inp.get('slot'):
            k = inp['slot'] - 1
            if 0 <= k < len(slots) and (slots[k]['have'] or k == 0):
                m = slots[k]['id']
                m = None if m == 'tay' else m
                if m != self.hL:
                    self.hR = m
            return
        d = 1 if inp['scroll'] > 0 else -1
        i = co.index(self.hR) if self.hR in co else 0
        for _ in range(len(co)):
            i = (i + d) % len(co)
            m = None if co[i] == 'tay' else co[i]
            if m != self.hL:
                self.hR = m
                return

    def nhip_nhai(self):
        """Sang cau moi thi bat dau mot luot nhai moi, dai bang cau do.
        Cau cu da noi xong thi ngam mieng, du chu van con tren man hinh."""
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            key = ('dlg', id(self.dlg), self.dlg['i'])
        elif self.sub:
            who, txt = self.sub[0], self.sub[1]
            key = ('sub', who, txt)
        else:
            who, txt, key = None, "", None
        if key != self.talk_key:
            self.talk_key = key
            self.talk = ng_lau_nhai(txt) if who else 0.0

    def advance_dialog(self):
        d = self.dlg
        d['i'] += 1
        if d['i'] >= len(d['lines']):
            self.dlg = None
            self.talk = 0.0
            self.talk_key = None
            if d['then']:
                d['then']()
        else:
            self.sfx.play('chime', .25)

    # ------------------------------------------------------------ tuong tac
    def skull_dist(self):
        return math.hypot(float(self.pos[0]) - NG_SKULL_XZ[0], float(self.pos[2]) - NG_SKULL_XZ[1])

    def remaining(self):
        return [b for b in self.W.bones if b['state'] != 'placed']

    def meet_lines(self):
        S = "Đầu Lâu"
        return [(S, "…Cuối cùng cũng có kẻ sống bước vào nơi này."),
                (S, "Cánh cổng phía sau ta đã bị phong ấn từ rất lâu. Chỉ ta mới mở được nó."),
                (S, "Nhưng thân thể ta đã bị Chúa Tể xé ra, vứt rải rác khắp nghĩa địa này."),
                (S, "Hãy tìm lại từng phần xương, mang về đặt trước mặt ta. Ta sẽ tự đọc phép, thân thể sẽ lành lại."),
                (S, "Khi đó ta sẽ mở cổng cho ngươi. Và nếu sau này ngươi cần, ta sẽ còn giúp ngươi thêm nữa."),
                (S, "Có tám phần tất cả. Đi đi… và đừng ở ngoài trời tối quá lâu.")]

    def after_meet(self):
        self.met = True
        self.objective = self.obj_text()

    def obj_text(self):
        if self.dau == 'dat':
            return "Tìm người vừa kêu cứu" if self.nghe_keu else "Đi theo mũi tên máu"
        if self.dau == 'cam':
            return "Đặt đầu lâu lên cột đá khắc chữ"
        if not self.met:
            return "Nói chuyện với đầu lâu"
        return f"Tìm xương mang về cho đầu lâu: {self.placed}/{len(self.W.bones)}"

    def hint_lines(self):
        S = "Đầu Lâu"
        rem = self.remaining()
        if not rem:
            return []
        field = [b for b in rem if b['state'] == 'field']
        out = []
        if field:
            b = field[0]
            out.append((S, f"Ta còn thiếu {len(rem)} phần. Ta cảm nhận được một phần {b['hint']}."))
        else:
            out.append((S, "Ngươi đang cầm đủ rồi. Đặt chúng xuống trước mặt ta."))
        return out

    def deposit(self):
        n = len(self.carried)
        for b in self.carried:
            b['state'] = 'placed'          # nam trong dong xuong truoc cot da
            nd = b['node']
            r = random.Random(b['id'] + 'dong')
            i = len(self.dong)
            nd.pos[:] = (NG_DONG[0] + r.uniform(-.16, .16), .02 + .032 * i,
                         NG_DONG[1] + r.uniform(-.16, .16))
            nd.yaw = r.uniform(-3.1, 3.1)
            nd.pitch = r.uniform(-.12, .12)
            nd.Rm = None
            nd.visible = True
            self.dong.append(b)
            self.placed += 1
        self.carried = []
        self.sfx.play('place', .9)
        self.flash_light.intensity = 3.2
        self.flash = 0.35
        self.objective = self.obj_text()
        S = "Đầu Lâu"
        if self.placed >= len(self.W.bones):
            self.phase = 'XEP'
            self.xep_i = 0
            self.objective = self.xep_muc()
            self.start_dialog([(S, "Đủ cả rồi. Giờ xếp từng khúc lại cho ta, đúng chỗ đất đang sáng.")])
            return
        self.start_dialog([(S, f"Ahh… ta cảm thấy {n} phần trở về. Còn {len(self.remaining())} phần nữa.")]
                          + self.hint_lines())

    def interact(self, pressed):
        self.prompt = ""
        if self.dlg or self.phase not in ('PLAY', 'OPEN'):
            return
        px, pz = float(self.pos[0]), float(self.pos[2])
        if self.dau == 'dat':
            sk = self.W.N['skull']
            if math.hypot(px - float(sk.pos[0]), pz - float(sk.pos[2])) < 1.8:
                self.prompt = "[E]  Nhặt đầu lâu"
                if pressed:
                    self.dau = 'cam'
                    self.sfx.play('chime', .7)
                    self.objective = self.obj_text()
                return
        elif self.dau == 'cam':
            if self.skull_dist() < 3.0:
                self.prompt = "[E]  Đặt đầu lâu lên cột đá"
                if pressed:
                    self.dat_dau_len_be()
                return
        best, bd = None, 1.8
        for b in self.W.bones:
            if b['state'] == 'field':
                d = math.hypot(px - b['at'][0], pz - b['at'][1])
                if d < bd:
                    best, bd = b, d
        if best is not None:
            self.prompt = f"[E]  Nhặt {best['name']}"
            if pressed:
                best['state'] = 'held'
                best['node'].visible = False
                self.carried.append(best)
                self.sfx.play('chime', .7)
                self.flash = .25
                self.objective = self.obj_text() + f"   (đang cầm {len(self.carried)})"
            return
        if self.skull_dist() < 4.6 and self.phase == 'PLAY' and self.dau == 'be':
            if not self.met:
                self.prompt = "[E]  Lại gần đầu lâu"
                if pressed:
                    self.start_dialog(self.meet_lines(), self.after_meet)
            elif self.carried:
                self.prompt = f"[E]  Đặt {len(self.carried)} phần xương trước đầu lâu"
                if pressed:
                    self.deposit()
            else:
                self.prompt = "[E]  Nói chuyện với đầu lâu"
                if pressed:
                    self.start_dialog(self.hint_lines())

    def dat_dau_len_be(self):
        sk, jw = self.W.N['skull'], self.W.N['jaw']
        sp = (NG_SKULL_XZ[0], 1.86, NG_SKULL_XZ[1] + .05)
        sk.visible = jw.visible = True
        sk.pos[:] = sp
        sk.yaw, sk.pitch = 0.0, 0.0
        jw.pos[:] = (sp[0], sp[1] - .064, sp[2])
        jw.yaw, jw.pitch = 0.0, 0.0
        sk.Rm = jw.Rm = None
        self.dau = 'be'
        self.sfx.play('place', .9)
        self.flash = .3
        self.objective = self.obj_text()
        self.start_dialog(self.meet_lines(), self.after_meet)

    def cam_dau(self, eye):
        """Dau lau dang cam tren tay: nam truoc mat, hoi lech phai."""
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        sk, jw = self.W.N['skull'], self.W.N['jaw']
        p = eye + R @ np.array([.02, -.27, -.72], np.float32)     # giua hai tay
        Rs = R @ rot_y(math.pi) * .52
        sk.Rm, jw.Rm = Rs, Rs
        sk.pos[:] = p
        jw.pos[:] = p + Rs @ np.array([0, -.064, 0], np.float32)

    # ------------------------------------------------------------ ba lo
    TEN_DO = {'den': 'Đèn pin', 'sung': 'Súng', 'dau_lau': 'Đầu lâu', 'xuong': 'Xương'}

    O_DO = (('den', lambda g: g.inv['torch']), ('sung', lambda g: g.inv['gun']),
            ('dau_lau', lambda g: g.dau == 'cam'), ('xuong', lambda g: bool(g.carried)))

    def thanh_do(self):
        """Dung ra danh sach o do cho thanh hai tay o cuoi man hinh.
        Thu tu o cung la thu tu phim 1-4."""
        slots = [dict(id='tay', label='Trống', have=True)]
        for k, co in self.O_DO:
            slots.append(dict(id=k, label=self.TEN_DO.get(k, k), have=bool(co(self))))
            if k == 'xuong':
                slots[-1]['so'] = len(self.carried)        # dang mang bao nhieu khuc
        idx = {st['id']: i for i, st in enumerate(slots)}
        return slots, {'L': idx.get(self.hL or 'tay', 0),
                       'R': idx.get(self.hR or 'tay', 0)}

    def pack_view(self):
        tay = [(self.TEN_DO.get(self.hL), self.hL or 'tay'),
               (self.TEN_DO.get(self.hR), self.hR or 'tay')]
        do = []
        for k in ('den', 'sung'):
            co = self.inv['torch'] if k == 'den' else self.inv['gun']
            if co and self.hL != k and self.hR != k:
                do.append((self.TEN_DO[k], k))
        for b in self.carried:
            do.append((b['name'], None))
        if self.inv['batt']:
            do.append((f"Pin dự phòng  x{self.inv['batt']}", None))
        if self.inv['box']:
            do.append((f"Hộp đạn  x{self.inv['box']}", None))
        return dict(tay=tay, do=do, ten="BA LÔ")

    def pack_unequip(self, hand):
        if hand == 'L':
            self.hL = None
        else:
            self.hR = None

    def pack_equip(self, item_id):
        if item_id not in ('den', 'sung'):
            return
        if self.hR is None:
            self.hR = item_id
        elif self.hL is None:
            self.hL = item_id
        else:
            self.hR = item_id

    def toast(self, text, dur=2.6):
        self.note, self.note_t = text, self.total + dur

    def du_tru(self):
        return self.inv.get('le', 0) + self.inv['box'] * NG_BANG

    def nap_uu_tien(self, inp):
        """R vua nap dan vua thay pin: cam sung va bang chua day thi uu tien
        nap dan, thay pin de cho nut G."""
        return (bool(inp.get('reload')) and self.inv['gun'] and self.nap <= 0
                and (self.hL == 'sung' or self.hR == 'sung')
                and self.inv['ammo'] < NG_BANG and self.du_tru() > 0)

    def nap_dan(self):
        """Nap dan that: mat NG_NAP_LAU giay, trong luc do khong ban duoc."""
        if self.nap > 0 or not self.inv['gun']:
            return False
        if self.inv['ammo'] >= NG_BANG:
            self.toast("Băng đạn đã đầy.")
            return False
        if self.du_tru() <= 0:
            self.toast("Không còn viên nào để nạp.")
            return False
        self.nap = NG_NAP_LAU
        self.nap_i = 0
        return True

    def nap_xong(self):
        self.nap = 0.0
        can = NG_BANG - self.inv['ammo']
        self.inv.setdefault('le', 0)
        while self.inv['le'] < can and self.inv['box'] > 0:
            self.inv['box'] -= 1
            self.inv['le'] += NG_BANG
        lay = min(can, self.inv['le'])
        self.inv['le'] -= lay
        self.inv['ammo'] += lay
        self.toast(f"Nạp xong. {self.inv['ammo']} viên trong băng.")

    def shoot(self):
        if self.nap > 0:
            return
        if self.inv['ammo'] <= 0:
            if self.du_tru() > 0:
                self.toast("Hết băng. Đang nạp...")
                self.nap_dan()
            else:
                self.toast("Hết đạn.")
            return
        self.inv['ammo'] -= 1
        self.recoil = 1.0
        self.muzzle = 0.075
        self.sfx.play('rumble', .35)
        self.flash = max(self.flash, .18)

    # ------------------------------------------------------------ xep xuong
    def xep_muc(self):
        return f"Xếp xương vào chỗ đất sáng: {self.xep_i}/{len(NG_XEP_THU)}"

    def xuong(self, bid):
        for b in self.W.bones:
            if b['id'] == bid:
                return b

    def tay_xuong(self, eye):
        """Khuc xuong sap dat dang cam tren tay phai."""
        if self.phase != 'XEP' or self.xep_anim or self.xep_nham == 2 or self.xep_i >= len(NG_XEP_THU):
            return
        nd = self.xuong(NG_XEP_THU[self.xep_i])['node']
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        nd.pos[:] = eye + R @ np.array([.15, -.22, -.55], np.float32)
        nd.Rm = (R @ rot_y(.9)) * .5

    def ban_dat(self):
        """Tam ngam cham dat o dau (None neu dang nhin len troi / qua xa)."""
        e = self.eye_pos()
        f = self.forward()
        if f[1] > -.04:
            return None
        t = -float(e[1]) / float(f[1])
        if t > 6.0:
            return None
        return float(e[0] + f[0] * t), float(e[2] + f[2] * t)

    def xep_bat_dau(self, b, p0, y0, s0, dich, xong, x0=0.0):
        y1 = y0 + ((0.0 - y0 + math.pi) % (2 * math.pi) - math.pi)
        self.xep_anim = dict(b=b, t=0.0, dur=1.5, p0=np.array(p0, np.float32),
                             p1=np.array((dich[0], .03, dich[1]), np.float32),
                             y0=y0, y1=y1, s0=s0, x0=x0, xong=xong)
        self.prompt = ""

    def xep_tick(self, dt, click):
        if self.phase != 'XEP':
            return
        o = self.o_sang
        if self.xep_anim:                           # tay tu tu dat khuc xuong xuong dat
            A = self.xep_anim
            A['t'] += dt
            k = min(1.0, A['t'] / A['dur'])
            e = ng_smooth(k)
            self.xep_tay = math.sin(math.pi * min(1.0, k * 1.15))
            nd = A['b']['node']
            p = A['p0'] * (1 - e) + A['p1'] * e
            p[1] += math.sin(math.pi * e) * .10
            nd.pos[:] = p
            nd.Rm = (rot_y(A['y0'] * (1 - e) + A['y1'] * e) @ rot_x(A['x0'] * (1 - e))
                     * (A['s0'] * (1 - e) + e))
            if k >= 1.0:
                nd.Rm = None
                nd.yaw, nd.pitch = 0.0, 0.0
                nd.pos[:] = A['p1']
                self.xep_anim = None
                self.xep_tay = 0.0
                self.sfx.play('place', .6)
                A['xong']()
            return
        if self.dlg or self.xep_i >= len(NG_XEP_THU):
            return
        if self.xep_nham == 2 and self.total < self.xep_nham_t:
            o.visible = False
            return
        bid = NG_XEP_THU[self.xep_i]
        b = self.xuong(bid)
        sx, sz = NG_XEP_O[bid]
        w, l = NG_XEP_KT[bid]
        o.visible = True
        o.pos[:] = (sx, 0.0, sz)
        o.Rm = np.diag([w + .06, 1.0, l + .06]).astype(np.float32)
        o.E[:] = .32 + .12 * math.sin(self.total * 2.6)
        self.objective = self.xep_muc()
        hit = self.ban_dat()
        px, pz = float(self.pos[0]), float(self.pos[2])
        cuoi = self.xep_i == len(NG_XEP_THU) - 1
        if hit is None:
            trung = False
        elif cuoi and self.xep_nham == 0:            # dat dau cung bi "nham" thanh chan giua
            trung = math.hypot(hit[0] - px, hit[1] - pz) < 4.0
        else:
            trung = (math.hypot(sx - px, sz - pz) < 3.6
                     and ((hit[0] - sx) / (w + .3)) ** 2 + ((hit[1] - sz) / (l + .3)) ** 2 < 1.0)
        self.prompt = f"[Chuột]  Đặt {b['name']}" if trung else ""
        if not (trung and click):
            return
        nd = b['node']
        if self.xep_nham == 2:                       # nhat chan giua len, dat lai cho dung
            p0, y0, s0 = nd.pos.copy(), 0.0, 1.0
        else:
            p0, y0, s0 = nd.pos.copy(), self.yaw + .9, .5
        if cuoi and self.xep_nham == 0:
            self.xep_nham = 1

            def nham():
                self.xep_nham = 2
                self.xep_nham_t = self.total + 2.4
                self.say_timed("Đầu Lâu", "Ể. Đặt nhầm rồi kìa. Chân giữa?", 3.6)
            self.xep_bat_dau(b, p0, y0, s0, NG_CHAN_GIUA, nham, x0=self.pitch)
            return

        def dung():
            self.xep_i += 1
            self.xep_nham = 0 if cuoi else self.xep_nham
            if self.xep_i >= len(NG_XEP_THU):
                self.bat_dau_lui()
        self.xep_bat_dau(b, p0, y0, s0, (sx, sz), dung,
                         x0=0.0 if self.xep_nham == 2 else self.pitch)

    def bat_dau_lui(self):
        """Xep xong: tu buoc ra mot doan roi quay lai nhin bo xuong."""
        self.phase = 'LUI'
        self.o_sang.visible = False
        self.prompt = ""
        self.objective = ""
        px, pz = float(self.pos[0]), float(self.pos[2])
        pts = []
        if pz < NG_SKULL_XZ[1] + .9 and abs(px) < 1.2:      # dang dung sau cot da: vong ra
            pts.append((1.6 if px >= 0 else -1.6, pz))
        pts.append(NG_LUI_TOI)
        self.lui = dict(pts=pts, i=0)

    def lui_tick(self, dt):
        L = self.lui
        if L is None:
            return
        quay = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
        px, pz = float(self.pos[0]), float(self.pos[2])
        if L['i'] < len(L['pts']):
            tx, tz = L['pts'][L['i']]
            dx, dz = tx - px, tz - pz
            d = math.hypot(dx, dz)
            if d < .06:
                L['i'] += 1
                return
            dy = quay(math.atan2(-dx, -dz) - self.yaw)
            self.yaw += max(-2.6 * dt, min(2.6 * dt, dy))
            self.pitch += (-.05 - self.pitch) * min(1.0, dt * 4)
            if abs(dy) < .7:
                st = min(d, NG_SPD_WALK * dt)
                self.pos[0] += dx / d * st
                self.pos[2] += dz / d * st
                self.bob = 1.0
                self.step_t += dt
                self.step_cd -= dt
                if self.step_cd <= 0:
                    self.step_cd = .55
                    self.sfx.play('step', .5)
            return
        e = self.eye_pos()                                  # quay lai nhin bo xuong
        tx, ty, tz = NG_ALTAR_C[0], .55, NG_ALTAR_C[1] + .3
        wy = math.atan2(-(tx - float(e[0])), -(tz - float(e[2])))
        wp = math.atan2(ty - float(e[1]), math.hypot(tx - float(e[0]), tz - float(e[2])))
        dy = quay(wy - self.yaw)
        self.yaw += max(-2.2 * dt, min(2.2 * dt, dy))
        self.pitch += max(-1.2 * dt, min(1.2 * dt, wp - self.pitch))
        if abs(dy) < .02 and abs(wp - self.pitch) < .02:
            self.lui = None
            self.start_ritual()

    # ------------------------------------------------------------ nghi le
    def start_ritual(self):
        S = "Đầu Lâu"          # luc nay van moi la cai dau lau
        X = "Bộ Xương"         # rap xong, dung day duoc roi thi goi dung ten
        self.phase = 'RITUAL'
        self.rt = 0.0
        self.ritual_i = 0
        self.objective = "Đứng yên nghe đầu lâu đọc phép"
        self.ritual = [
            (0.0, lambda: self.say_timed(S, "Đủ rồi… tám phần đã về đủ. Đứng yên, hãy nghe ta đọc phép.", 4.2)),
            (4.4, lambda: (self.say_timed(S, "{CHU}", 3.8),          # thần chú: chữ chạy loạn
                           self.glow(1.0), setattr(self, 'rune_sang', True))),
            (8.4, lambda: (self.say_timed(S, "Xương về với xương, tro về với tro… LÀNH LẠI!", 3.6),
                           self.sfx.play('rumble', .9), self.glow(2.0),
                           self.begin_assemble())),
            (12.6, lambda: self.begin_skull()),
            (14.6, lambda: setattr(self, 'nhin_nguoi', True)),      # quay mat sang nguoi choi
            (15.4, lambda: (self.say_timed(X, "Cảm ơn cậu rất nhiều.", 3.4),
                            self.glow(1.4))),
            (19.2, lambda: (setattr(self, 'opening', True), setattr(self, 'mo_rt', self.rt),
                            self.sfx.play('rumble', .7))),
            (22.6, lambda: (setattr(self, 'walk_i', 0), self.finish_ritual())),
        ]

    # --- rap xuong
    def begin_assemble(self):
        self.skel_from = {}
        for b in self.W.bones:
            nd = b['node']
            self.skel_from[b['id']] = (nd.pos.copy(), nd.yaw, nd.pitch)
        self.skel_k = 0.0001
        self.sfx.play('place', .9)

    def begin_skull(self):
        sk = self.W.N['skull']
        self.skull_from = sk.pos.copy()
        self.skull_k = 0.0001
        self.sfx.play('chime', .9)

    def skel_at(self, off):
        """Doi toa do cuc bo cua bo xuong ra toa do the gioi (co tinh huong quay)."""
        v = np.asarray(off, np.float32)
        return self.skel_root + (rot_y(self.skel_yaw) @ v)

    def skel_pose(self, bid, k):
        off, yw, pt = NG_SKEL[bid]
        p0, y0, t0 = self.skel_from[bid]
        tgt = self.skel_at(off)
        lift = math.sin(min(1.0, k) * math.pi) * 0.9      # bay vong len roi ha xuong
        p = p0 * (1 - k) + tgt * k
        p[1] += lift
        return p, y0 * (1 - k) + (yw + self.skel_yaw) * k, t0 * (1 - k) + pt * k

    def update_skeleton(self, dt):
        if self.skel_k <= 0:
            return
        if self.skel_k < 1.0:
            self.skel_k = min(1.0, self.skel_k + dt / 3.4)
        k = ng_smooth(self.skel_k)
        # --- di chuyen ca bo xuong theo duong ra cong
        # doan cuoi: dung truoc cong cho nguoi choi lai gan roi moi cung di vao
        if (self.walk_i == len(NG_WALK) - 1 and not getattr(self, 'xuong_di', False)
                and math.hypot(float(self.pos[0] - self.skel_root[0]),
                               float(self.pos[2] - self.skel_root[2])) < 4.0):
            self.xuong_di = True
        cho = self.walk_i == len(NG_WALK) - 1 and not getattr(self, 'xuong_di', False)
        if self.walk_i >= 0 and not self.skel_gone and not cho:
            tx, tz = NG_WALK[self.walk_i]
            dx, dz = tx - self.skel_root[0], tz - self.skel_root[2]
            d = math.hypot(dx, dz)
            if d < .12:
                self.walk_i += 1
                if self.walk_i >= len(NG_WALK):
                    self.skel_gone = True
            else:
                sp = 1.45 * dt
                self.skel_root[0] += dx / d * sp
                self.skel_root[2] += dz / d * sp
                self.skel_step += dt * 5.2
        # quay nguoi lai truoc khi buoc di
        if self.walk_i >= 0 and not self.skel_gone:
            tx, tz = NG_WALK[min(self.walk_i, len(NG_WALK) - 1)]
            want = math.atan2(tx - self.skel_root[0], tz - self.skel_root[2])
            d = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += d * min(1.0, dt * 2.2)
        elif self.nhin_nguoi and not self.skel_gone:
            want = math.atan2(float(self.pos[0] - self.skel_root[0]), float(self.pos[2] - self.skel_root[2]))
            d = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += d * min(1.0, dt * 2.2)
        swing = math.sin(self.skel_step) * (0.42 if self.walk_i >= 0 and not self.skel_gone else 0.0)
        for b in self.W.bones:
            nd = b['node']
            if self.skel_gone:
                nd.visible = False
                continue
            p, yw, pt = self.skel_pose(b['id'], k)
            nd.pos[:] = p
            nd.yaw = yw
            extra = 0.0
            if b['id'] in ('legL', 'armR'):
                extra = swing
            elif b['id'] in ('legR', 'armL'):
                extra = -swing
            nd.pitch = pt + extra * k
            if self.walk_i >= 0 and not self.skel_gone:
                nd.pos[1] += abs(math.sin(self.skel_step)) * .035
        # --- so gan len co
        if self.skull_k > 0:
            self.skull_k = min(1.0, self.skull_k + dt / 1.8)
            kk = ng_smooth(self.skull_k)
            sk, jw = self.W.N['skull'], self.W.N['jaw']
            tgt = self.skel_root + np.array(NG_SKULL_ON, np.float32)
            p = self.skull_from * (1 - kk) + tgt * kk
            p[1] += math.sin(kk * math.pi) * 0.7
            if self.skel_gone:
                sk.visible = jw.visible = False
                self.neck.visible = False
            else:
                sk.pos[:] = p
                jw.pos[:] = (p[0], p[1] - .064, p[2])
                sk.yaw = jw.yaw = self.skel_yaw
                self.neck.visible = kk > 0.25
                self.neck.pos[:] = self.skel_at(NG_NECK_AT)
                self.neck.yaw = self.skel_yaw

    def glow(self, k):
        self.flash_light.intensity = 2.6 * k
        self.flash = .4
        for b in self.W.bones:
            for q in range(len(b['node'].E)):
                b['node'].E[q] = .7 * k

    def finish_ritual(self):
        self.phase = 'OPEN'
        self.objective = "Cùng bộ xương bước qua cánh cổng trắng"

    # ------------------------------------------------------------ cap nhat
    def look(self, rel):
        self.yaw -= rel[0] * NG_MOUSE_SENS
        self.pitch = max(-1.35, min(1.35, self.pitch - rel[1] * NG_MOUSE_SENS))

    def hud(self):
        return []

    def snapshot(self):
        d = dict(self.inv)
        d['torch_batt'] = float(self.torch_batt)
        return {'stage': 'graveyard', 'inv': d}

    def restore(self, snap):
        inv = (snap or {}).get('inv') or {}
        for k in self.inv:
            if k in inv:
                self.inv[k] = inv[k]
        self.torch_batt = float(inv.get('torch_batt', self.torch_batt))
        self.torch_on = bool(self.inv['torch'])
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['gun'] else None

    def update(self, dt, inp):
        dt = min(dt, 0.05)
        self.events = []
        inp = dict(inp)
        inp.setdefault('click', inp.get('shoot', False))
        self.total += dt
        self.t += dt
        self.talk = max(0.0, self.talk - dt)
        W = self.W
        px = float(self.pos[0])
        if self.phase not in ('INTRO', 'LUI'):
            self.look(inp['look'])
        if self.phase == 'INTRO':
            self.mo_dau(dt)
        if self.phase == 'LUI':
            self.lui_tick(dt)
        dlg_truoc = self.dlg is not None

        locked = self.dlg is not None or self.phase in ('RITUAL', 'END', 'INTRO', 'LUI')
        if self.phase == 'END':
            self.white = min(1.0, self.white + dt * .5)
            if self.white >= 1.0 and inp['interact']:
                self.done = True
                self.next_chapter = True        # -> chuong 3: den cua Chua Te
            return

        # --- nghi le
        if self.phase == 'RITUAL':
            self.rt += dt
            while self.ritual_i < len(self.ritual) and self.rt >= self.ritual[self.ritual_i][0]:
                self.ritual[self.ritual_i][1]()
                self.ritual_i += 1
            if self.rune_sang and not self.opening:          # ki tu tren cong sang dan len
                k = min(1.0, (self.rt - 4.4) / 7.0)
                W.N['runes'].E[:] = 1.6 + 2.6 * k
                self.gate_light.intensity = .9 + 2.2 * k
            if self.opening:                                  # cong hoa khoi roi bien mat
                k = min(1.0, (self.rt - self.mo_rt) / 3.0)
                tam = (0.0, 3.0, NG_Z0 + 1.7)            # truoc mat tam cua da
                if k < .45:
                    self.khoi_tick(tam, 3.0, 3.0, k / .45)
                else:
                    if W.N['door'].visible:
                        W.N['door'].visible = W.N['runes'].visible = False
                        self.door_y = -6.5
                        if W.door_box in W.boxes:
                            W.boxes.remove(W.door_box)
                        self.flash = .4
                        self.sfx.play('rumble', .8)
                    kk = (k - .45) / .55
                    self.khoi_tick(tam, 3.0, 3.0, 1.0 - kk, bay=kk)
                    W.N['beam'].visible = True
                    self.beam_light.intensity = 2.6 * kk
                self.shake = .015 * (1 - k)
        self.nhip_nhai()
        self.update_skeleton(dt)

        # --- loi thoai
        if self.dlg:
            if inp['interact'] or inp.get('click'):
                self.advance_dialog()

        # --- di chuyen
        mx, mz = inp['move']
        if locked:
            mx = mz = 0
        want_c = bool(inp['crouch']) and not locked
        self.crouch = want_c
        run = bool(inp['sprint']) and not self.crouch and mz > 0
        spd = NG_SPD_CROUCH if self.crouch else (NG_SPD_RUN if run else NG_SPD_WALK)
        moving = bool(mx or mz)
        if moving:
            n = math.hypot(mx, mz)
            mx, mz = mx / n, mz / n
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
            vx = (fx * mz + rx * mx) * spd * dt
            vz = (fz * mz + rz * mx) * spd * dt
            if not W.blocked(self.pos[0] + vx, self.pos[2], self.pos[1]):
                self.pos[0] += vx
            if not W.blocked(self.pos[0], self.pos[2] + vz, self.pos[1]):
                self.pos[2] += vz
            self.bob = min(1.0, self.bob + dt * 5)
            self.step_t += dt * (1.9 if run else (.55 if self.crouch else 1.0))
        else:
            self.bob *= .90
        tgt = NG_EYE_CROUCH if self.crouch else NG_EYE_STAND
        self.eye_h += (tgt - self.eye_h) * min(1.0, dt * 12)

        if inp['jump'] and not locked:
            self.jump_buf = NG_JUMP_BUF
        self.jump_buf = max(0.0, self.jump_buf - dt)
        self.coyote = max(0.0, self.coyote - dt)
        if self.jump_buf > 0 and self.coyote > 0:
            self.vel_y = NG_JUMP_V
            self.on_ground = False
            self.coyote = 0.0
            self.jump_buf = 0.0
            self.sfx.play('jump', .5)
        self.vel_y -= NG_GRAV * dt
        self.pos[1] += self.vel_y * dt
        g = W.ground_at(float(self.pos[0]), float(self.pos[2]), float(self.pos[1]))
        if self.pos[1] <= g + .001 and self.vel_y <= 0:
            if not self.on_ground and self.vel_y < -4.0:
                self.sfx.play('step', 1.0)
            self.pos[1] = g
            self.vel_y = 0.0
            self.on_ground = True
            self.coyote = NG_COYOTE
        else:
            self.on_ground = False

        self.step_cd -= dt
        if moving and self.on_ground and self.step_cd <= 0 and not self.crouch:
            self.step_cd = .33 if run else .55
            self.sfx.play('step', .8 if run else .5)

        # --- den pin, sung mang tu chuong 1
        self.recoil = max(0.0, self.recoil - dt * 7.0)
        self.muzzle = max(0.0, self.muzzle - dt)
        if self.note and self.total > self.note_t:
            self.note = ""
        if self.hL == 'den' or self.hR == 'den':
            if inp.get('torch'):
                if self.torch_batt > 0:
                    self.torch_on = not self.torch_on
                else:
                    self.toast("Đèn hết pin. Nhấn R để thay.")
            if inp.get('battery'):
                if self.inv['batt'] > 0 and self.torch_batt < 30:
                    self.inv['batt'] -= 1
                    self.torch_batt = 210.0
                    self.toast("Đã thay pin mới.")
                elif self.inv['batt'] <= 0:
                    self.toast("Không còn viên pin nào.")
            if self.torch_on:
                self.torch_batt -= dt
                if self.torch_batt <= 0:
                    self.torch_batt = 0.0
                    self.torch_on = False
                    self.toast("Đèn pin tắt ngóm.")
        if inp.get('hand_l') and not locked:
            self.hL, self.hR = (None, self.hR) if self.hL else (self.hR, None)
        if inp.get('swap') and not locked:
            self.hL, self.hR = self.hR, self.hL
        if not locked and (inp.get('scroll') or inp.get('slot')):
            self.doi_do(inp)
        if self.nap > 0:
            self.nap = max(0.0, self.nap - dt)
            while (self.nap_i < len(NG_NAP_TIENG)
                   and 1.0 - self.nap / NG_NAP_LAU >= NG_NAP_TIENG[self.nap_i][0]):
                self.sfx.play(NG_NAP_TIENG[self.nap_i][1], .85)
                self.nap_i += 1
            if self.nap <= 0:
                self.nap_xong()
        elif inp.get('reload') and not locked and self.phase != 'XEP':
            if self.hL == 'sung' or self.hR == 'sung':
                self.nap_dan()
        if (inp.get('shoot') and (self.hL == 'sung' or self.hR == 'sung')
                and not locked and self.phase != 'XEP'):
            self.shoot()

        # --- dau lau keu cuu khi minh lai gan lan dau
        sk = W.N['skull']
        if (self.dau == 'dat' and not self.nghe_keu and self.phase == 'PLAY'
                and math.hypot(float(self.pos[0] - sk.pos[0]),
                               float(self.pos[2] - sk.pos[2])) < NG_KEU_XA):
            self.nghe_keu = True
            self.say_timed("???", "Hình như có người đến hả. Cứuu!!", 3.6)
            self.talk = 2.0
            self.objective = self.obj_text()
        if self.dau == 'cam':                     # dau lau nam trong tui do, khong cam truoc mat
            W.N['skull'].visible = W.N['jaw'].visible = False
        # --- tuong tac va dieu kien
        self.interact(bool(inp['interact']) and not self.dlg and not locked)
        self.xep_tick(dt, bool(inp.get('click')) and not dlg_truoc)
        if self.phase in ('PLAY', 'OPEN') and self.pos[2] < NG_Z0 - 3.2 and 'door' and self.door_y < -4:
            self.phase = 'END'
            self.objective = ""
        # --- hieu ung
        self.flash = max(0.0, self.flash - dt)
        self.flash_light.intensity = max(0.0, self.flash_light.intensity - dt * 4.0)
        if self.talk and self.sfx.ok is None:
            pass
        # ham duoi
        jaw = W.N['jaw']
        # nhai nho dan roi ngam han lai, khong tat cai bup
        k = min(1.0, self.talk / 0.30) if self.talk > 0 else 0.0
        if self.dau == 'be':
            jaw.pitch = 0.30 * k * abs(math.sin(self.total * 13.0))
        if self.dau != 'be' and self.skull_k <= 0:            # den mat so di theo cai dau
            self.skull_light.pos = sk.pos + np.array([0, .6, 0], np.float32)
        sk = W.N['skull']
        # den mat so nhap nhay
        self.skull_light.intensity = (.8 + .25 * math.sin(self.total * 3.1)
                                      + (.5 if self.talk > 0 else 0))
        if not self.rune_sang:
            self.gate_light.intensity = .8 + .2 * math.sin(self.total * 1.7) if self.door_y > -1 else .0
        elif self.door_y < -1:
            self.gate_light.intensity = 0.0
        for (L, base, ph) in W.lamps:
            L.intensity = base * (1 + .07 * math.sin(self.total * 7 + ph) + .05 * math.sin(self.total * 13 + ph * 2))
        # cap nhat tay
        if self.sub and self.total > self.sub[2]:
            self.sub = None

    # ------------------------------------------------------------ ve
    def eye_pos(self):
        e = self.pos.copy()
        e[1] += self.eye_h
        if self.on_ground:
            e[1] += math.sin(self.step_t * 9.0) * .022 * self.bob
        return e

    def forward(self):
        cp = math.cos(self.pitch)
        return np.array([-math.sin(self.yaw) * cp, math.sin(self.pitch),
                         -math.cos(self.yaw) * cp], np.float32)

    def sync_hands(self, eye):
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        b = self.bob
        bx = math.sin(self.step_t * 9.0) * .013 * b
        by = -abs(math.cos(self.step_t * 9.0)) * .011 * b + .042
        if not self.on_ground:
            by -= .02
        base = eye + R @ np.array([bx, by, 0.0], np.float32)
        # dang nap dan thi nang sung len va keo vao giua cho de nhin
        nk = math.sin(math.pi * (1.0 - self.nap / NG_NAP_LAU)) if self.nap > 0 else 0.0
        f_nap = (1.0 - self.nap / NG_NAP_LAU) if self.nap > 0 else 1.0
        bang_hien, bang_dy = ng_nap_bang(f_nap) if self.nap > 0 else (False, 0.0)
        gun_base = eye + R @ np.array([bx - nk * .030,
                                       by - self.recoil * .012 + nk * .100,
                                       self.recoil * .075 + nk * .055], np.float32)
        sd = -1.0 if self.hL == 'sung' else 1.0
        for nd in self.vms:
            g = nd in (self.vmGun, self.vmFlash, self.vmBang)
            if g:
                dy = bang_dy if nd is self.vmBang else 0.0
                nd.pos = gun_base + R @ np.array([-nk * .055 * sd, dy, 0.0],
                                                 np.float32)
            else:
                nd.pos = base
            nd.yaw = self.yaw + (nk * .030 if g else 0.0)
            nd.pitch = self.pitch
        co_den = (self.hL == 'den' or self.hR == 'den')
        sang = co_den and self.torch_on and self.torch_batt > 0
        co_sung = (self.hL == 'sung' or self.hR == 'sung')
        cam_xuong = False                         # xuong nam trong tui do, khong cam tren tay
        self.vmTorch.visible = co_den
        self.vmLens.visible = sang
        self.vmL.visible = not co_den and not self.inv['torch']   # den long cu
        self.vmB.visible = cam_xuong
        self.vmGun.visible = co_sung
        self.vmBang.visible = co_sung and bang_hien
        self.vmFlash.visible = self.muzzle > 0 and self.nap <= 0
        self.vmR.visible = not cam_xuong and not co_sung and co_den
        if self.phase == 'XEP':                  # hai tay ranh de xep xuong
            self.vmGun.visible = self.vmBang.visible = self.vmFlash.visible = False
            self.vmR.visible = True
            k = self.xep_tay
            self.vmR.pos = base + R @ np.array([-.03 * k, -.10 * k, -.26 * k], np.float32)
            self.vmR.pitch = self.pitch - .5 * k

    def pick_nodes(self, eye, fwd):
        out = []
        ex, ey, ez = float(eye[0]), float(eye[1]), float(eye[2])
        fx, fy, fz = float(fwd[0]), float(fwd[1]), float(fwd[2])
        for lst, dist_cull in ((self.W.nodes, True), (self.W.always, False)):
            for n in lst:
                if not n.visible:
                    continue
                cx = float(n.pos[0] + n.bc[0]) - ex
                cy = float(n.pos[1] + n.bc[1]) - ey
                cz = float(n.pos[2] + n.bc[2]) - ez
                d2 = cx * cx + cz * cz
                br = n.br
                if dist_cull and d2 > (NG_CULL + br) ** 2:
                    continue
                dist = math.sqrt(d2 + cy * cy)
                dot = cx * fx + cy * fy + cz * fz
                if dot < dist * 0.58 - 1.25 * br - .5:
                    continue
                out.append(n)
        return out

    def lights(self, eye):
        px, pz = float(self.pos[0]), float(self.pos[2])
        near = sorted(self.W.lamps, key=lambda t: (t[0].pos[0] - px) ** 2 + (t[0].pos[2] - pz) ** 2)[:5]
        out = [t[0] for t in near]
        f = self.forward()
        R = rot_y(self.yaw)
        right = R @ np.array([1, 0, 0], np.float32)
        if self.hL == 'den' or self.hR == 'den':
            if self.torch_on and self.torch_batt > 0:
                w = max(.25, min(1.0, self.torch_batt / 25.0))
                self.torch_light.intensity = 1.18 * w * (1 + .05 * math.sin(self.total * 31) * (1.2 - w))
                self.torch_light.aim(eye + f * 0.15, f)
                out.append(self.torch_light)
            # da co den pin thi khong them den long nua, keo tay bi chay sang
        else:
            self.lantern.pos = eye + f * .45 - right * .22 + np.array([0, -.18, 0], np.float32)
            # cat den pin vao ba lo thi toi gan nhu hoan toan
            self.lantern.intensity = (0.10 if self.inv['torch']
                                      else 1.15 * (1 + .05 * math.sin(self.total * 9)))
            out.append(self.lantern)
        if self.muzzle > 0:
            self.flash_gun.pos = eye + f * 0.6
            self.flash_gun.intensity = 7.5 * (self.muzzle / 0.075)
            out.append(self.flash_gun)
        if self.skel_k > 0 and not self.skel_gone:
            self.skull_light.pos = np.array(
                [self.skel_root[0], self.skel_root[1] + 1.15, self.skel_root[2]], np.float32)
        if abs(px - NG_SKULL_XZ[0]) < 30 and abs(pz - NG_SKULL_XZ[1]) < 24:
            out.append(self.skull_light)
        if self.gate_light.intensity > 0:
            out.append(self.gate_light)
        if self.flash_light.intensity > 0.01:
            out.append(self.flash_light)
        if self.beam_light.intensity > 0.01:
            out.append(self.beam_light)
        if self.cong_do_light.intensity > 0.01:
            out.append(self.cong_do_light)
        return out

    def frame(self):
        eye = self.eye_pos()
        self.sync_hands(eye)
        self.tay_xuong(eye)
        fwd = self.forward()
        nodes = self.pick_nodes(eye, fwd) + self.vms
        yaw, pitch = self.yaw, self.pitch
        if self.shake:
            yaw += math.sin(self.total * 51) * self.shake
            pitch += math.sin(self.total * 43) * self.shake
        amb = NG_AMB
        if self.flash > 0:
            k = self.flash * 40
            amb = (NG_AMB[0] + k, NG_AMB[1] + k, NG_AMB[2] + k * 1.3)
        fog = NG_FOG if self.opt.get('fog', True) else (0.012, NG_FOG[1])
        return self.R.render(nodes, eye, yaw, pitch, self.lights(eye),
                             ambient=amb, fog=fog, grain=1.8)




    # ------------------------------------------------------------ giao dien
    def draw_hud(self, screen, ui, text_out, wrap):
        """Chuong 2 tu ve HUD vi co he thoai rieng."""
        W, H = screen.get_size()
        sc = H / 720.0
        ui.ve_tam_ngam(screen, self.hL == 'sung' or self.hR == 'sung')
        if self.objective:
            ui.ve_muc_tieu(screen, self.objective)
        if self.prompt and not self.dlg:
            ui.ve_nhac(screen, self.prompt)
        entry = None
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            entry = (who, txt, True)
        elif self.sub and self.total >= self.sub[3]:
            entry = (self.sub[0], self.sub[1], False)
        if entry:
            txt = entry[1]
            if '{CHU}' in txt:                     # than chu: ki tu loang ngoang chay lien tuc
                r = random.Random(int(self.total * 13.0))
                txt = " ".join("".join(r.choice(GLYPH_CONG) for _ in range(r.randint(3, 6)))
                               for _ in range(4))
            ui.ve_thoai(screen, entry[0], txt, cho_bam=entry[2])
        bits = []
        if self.hL == 'den' or self.hR == 'den':
            pct = int(self.torch_batt / 210 * 100)
            bits.append(f"Đèn {'BẬT' if self.torch_on else 'tắt'} · pin {max(0, pct)}%"
                        f" · dự phòng {self.inv['batt']}")
        if self.hL == 'sung' or self.hR == 'sung':
            if self.nap > 0:
                n = int(round((1.0 - self.nap / NG_NAP_LAU) * 10))
                bits.append("Nạp đạn  " + "█" * n + "·" * (10 - n))
            else:
                bits.append(f"Súng  {self.inv['ammo']}/{NG_BANG} viên  "
                            f"(dự trữ {self.du_tru()})  ·  R nạp đạn")
        ui.ve_goc(screen, bits)
        ui.ve_thanh_do(screen, *self.thanh_do())
        if self.note:
            ui.ve_ghi_chu(screen, self.note)
        if self.fade > 0:
            s = pygame.Surface((W, H))
            s.fill((0, 0, 0))
            s.set_alpha(int(255 * min(1.0, self.fade)))
            screen.blit(s, (0, 0))
        if self.white > 0:
            s = pygame.Surface((W, H))
            s.fill((255, 244, 214))
            s.set_alpha(int(255 * min(1.0, self.white)))
            screen.blit(s, (0, 0))
            if self.white >= 1.0:
                if hasattr(ui, 'chu_mau'):
                    ui.chu_mau(screen, text_out, "CHƯA BỎ CUỘC SAO?")
                else:
                    text_out(screen, ui.f_big, "CHƯA BỎ CUỘC SAO?", (158, 10, 14),
                             W // 2, int(H * .40))
                text_out(screen, ui.f_sub, "Chúa Tể đang đợi ở phía trước…",
                         (70, 56, 40), W // 2, int(H * .52))
                text_out(screen, ui.f_small, "Nhấn E để tiếp", (90, 76, 60), W // 2, int(H * .64))


# =============================================================================
# 8. CHUONG 3    - den cua Chua Te
# =============================================================================

# =============================================================================
# 1. THONG SO
# =============================================================================
DN_GRAV, DN_JUMP_V = 17.0, 6.6
DN_SPD_CROUCH, DN_SPD_WALK, DN_SPD_RUN = 1.30, 2.60, 4.20
DN_EYE_STAND, DN_EYE_CROUCH = 1.66, 1.02
DN_BODY_R, DN_FOOT_R = 0.24, 0.34
DN_COYOTE, DN_JUMP_BUF = 0.16, 0.18
DN_MOUSE_SENS = 0.0026
DN_STEP = 0.35
DN_CULL = 16.5
DN_CULL_XA = 34.0        # suong day den muc xa hon the la den thui
DN_AMB = (9, 8, 14)
DN_TI_AMB = (26, 25, 36)
DN_FOG = (0.090, (10, 8, 13))          # khong khi den, hoi tim

DN_X0, DN_X1 = -30.0, 30.0          # den rong hon (truoc: -22..22, -34..16)
DN_Z0, DN_Z1 = -46.0, 16.0
DN_GIUA = 12.0                        # gian giua |x| < 12, hai ben la cac gian phong
DN_PHONG_Z = [(-4.0, 16.0), (-26.0, -4.0), (-46.0, -26.0)]   # ba gian moi ben (z0, z1)
DN_WALL_H = 9.0
DN_SPAWN = (0.0, 13.2)
DN_CIRCLE = (0.0, -16.0)                # vong tron: cho bon tia sang gop lai, cot bua moc len
DN_THRONE = (0.0, -36.5)                # bo tuong lon (con quai dung canh day luc dau)
DN_EXIT_Z = -44.6                       # cong khong lo sau bo tuong
DN_GIAY_QUY = (1.7, 11.0)               # to giay vang khoanh mau ngay cua vao

# --- mau
DN_STONE = (74, 70, 86)
DN_STONE_D = (48, 45, 58)
DN_STONE_L = (98, 93, 112)
DN_TILE = (88, 83, 100)
DN_TILE2 = (74, 70, 86)
DN_BLOOD = (78, 14, 20)
DN_GOLD = (214, 176, 96)
DN_RUNE = (255, 108, 72)                 # chu khac phat sang do cam
DN_HOLY = (226, 236, 255)                # anh sang trang cua bo xuong
DN_FLESH = (76, 28, 34)                  # thit con quai
DN_FLESH_D = (46, 15, 21)
DN_GORE = (124, 26, 30)                  # cho thit roc ra, do tuoi
DN_BLOOD_W = (158, 14, 20)               # mau uot, hoi phat sang
DN_EYE = (255, 46, 36)
DN_EM_VM = 0.40
DN_VM_X = 0.175

# --- boss
DN_LORD_H = 4.30                         # cao bao nhieu met
DN_LORD_SPD = 2.34                       # cham hon nguoi chay, nhanh hon nguoi di
DN_LORD_SPD_MAD = 3.42                   # luc dien tiet
DN_LORD_GRAB = 1.22                      # bat duoc nguoi choi trong tam nay
DN_LORD_SEE = 7.6                        # tam cam nhan khi tat den
DN_LORD_STUN = 2.70                      # moi hai phat sung thi chun lai bao lau
DN_CROSS_R = 3.30                        # trong tam nay thi thanh gia day duoc no ra
DN_CROSS_SEE = 6.00                      # cu gio ra la ton suc, du no chua lai sat
DN_CROSS_HOLD = 3.60                     # giu no duoc bao lau roi thanh gia nguoi di
DN_BANG = 15                             # mot bang dan duoc 15 vien
DN_NAP_LAU = 1.75                        # nap xong het bao nhieu giay
DN_NAP_TIENG = ((0.02, 'nap_ra'), (0.78, 'nap_vao'), (0.92, 'nap_len'))


def nap_bang(f):
    """Bang dan dang o dau trong lan nap (f = 0..1).
    Tra ve (co_thay_khong, lech xuong bao nhieu met)."""
    if f < 0.32:
        return True, -(f / 0.32) * 0.075
    if f < 0.46:
        return False, 0.0
    if f < 0.82:
        return True, -0.075 * (1.0 - (f - 0.46) / 0.36)
    return False, 0.0
DN_CROSS_COOL = 11.0

# --- tam chu co giau duoi lop bui tren bon bang da
DN_CHU_TEN = ["ZAR", "KETH", "OMU", "VAEL", "THUN", "IRR", "NAKH", "SOL"]
DN_CHU_NET = [
    [(-.6, 1, -.6, -1), (-.6, 1, .6, .4), (-.6, -.1, .4, -.1)],
    [(-.7, .8, .7, -1), (.7, .8, -.7, -1), (-.8, 1, .8, 1)],
    [(0, 1, -.8, 0), (-.8, 0, 0, -1), (0, -1, .8, 0), (.8, 0, 0, 1), (0, .35, 0, -.35)],
    [(-.7, 1, 0, -.4), (.7, 1, 0, -.4), (0, -.4, 0, -1), (-.45, .2, .45, .2)],
    [(-.8, 1, .8, 1), (0, 1, 0, -1), (0, -1, .65, -.45)],
    [(-.65, 1, -.65, -1), (0, .65, 0, -1), (.65, 1, .65, -.35), (-.75, 1, .75, 1)],
    [(-.6, -1, -.6, 1), (-.6, 1, .6, -1), (.6, -1, .6, 1), (-.6, 0, .6, 0)],
    [(-.8, .35, .8, .35), (0, 1, 0, -1), (-.5, -.85, .5, -.85), (-.3, 1, .3, 1)],
]

# --- bon bang chu, moi bang hai chu
DN_PRY_TIME = 3.10                       # giu E bao lau thi nay duoc mot tru
DN_SEALS = [                              # bon COT QUY, moi cot giau hai chu co
    dict(id='dong', chu=(0, 1), at=(-21.0, 6.0), yaw=math.pi / 2,
         ten="Cột quỷ gian trái, gần cửa", goi="ở gian bên trái, gần cửa vào"),
    dict(id='tay', chu=(2, 3), at=(21.0, -15.0), yaw=-math.pi / 2,
         ten="Cột quỷ gian phải, giữa đền", goi="ở gian bên phải, giữa đền"),
    dict(id='bac', chu=(4, 5), at=(-21.0, -36.0), yaw=math.pi / 2,
         ten="Cột quỷ gian trái, sâu nhất", goi="ở gian bên trái, sâu nhất"),
    dict(id='nam', chu=(6, 7), at=(21.0, -36.0), yaw=-math.pi / 2,
         ten="Cột quỷ gian phải, sâu nhất", goi="ở gian bên phải, sâu nhất"),
]

# --- lu lua: moi cai mot vung sang, dung trong vung sang la bi nhin thay
DN_BRAZ = [(-10.0, 9.0), (10.0, 9.0), (-10.0, -4.0), (10.0, -4.0),
           (-10.0, -27.0), (10.0, -27.0), (-4.5, -33.0), (4.5, -33.0)]
DN_BRAZ_R = 3.10

# --- do vat nam trong den
DN_ITEMS = [
    dict(id='pin1', ten="Pin dự phòng", at=(22.0, 9.0), y=0.34, kind='batt'),
    dict(id='pin2', ten="Pin dự phòng", at=(-24.0, -20.0), y=0.34, kind='batt'),
    dict(id='dan1', ten="Hộp đạn", at=(25.0, 3.0), y=0.34, kind='ammo'),
]

# --- tien phong hai canh cong, nam tach han phia sau den (z duong)
DN_TI_X0, DN_TI_X1 = -9.0, 9.0
DN_TI_Z0, DN_TI_Z1 = 19.0, 33.0
DN_TI_SPAWN = (0.0, 30.2)
DN_CONG_XUONG = (-4.3, 19.6)             # cong cua bo xuong
DN_CONG_TA = (4.3, 19.6)                 # cong cua nguoi choi
DN_SKEL_STAND = (0.0, 21.7)              # bo xuong dung truoc bang chu la tinh
DN_BANG_LA_TINH = (0.0, 19.75)            # bang chu la tinh, sat tuong giua hai cong
# Con duong do chuong 3 = dung y vuc + cau da cua chuong 1, doi sang day:
# bo ben kia (z -21.5) nam sat cong trang tien phong (z 33.9).
DN_CAU_DZ = DN_TI_Z1 + .9 + 21.5
DN_CAU_SPAWN = (0.0, 10.5 + DN_CAU_DZ)     # dung cho chuong 1 tha minh xuong lan quay lai


# =============================================================================
# 2. TIEN ICH TAO HINH
# =============================================================================
# "Chu la tinh": loai ki tu dac biet chay loan luc dau lau doc phep (GLYPH_CONG).
# Day la cung loai chu do, nhung khac co dinh len bang - khong chay nua.
# Moi chu la vai net thang trong o vuong 0..1.
LA_TINH_NET = {
    'Λ': [((0, 0), (.5, 1)), ((.5, 1), (1, 0))],
    'Δ': [((0, 0), (.5, 1)), ((.5, 1), (1, 0)), ((0, 0), (1, 0))],
    'Ξ': [((0, 1), (1, 1)), ((.15, .5), (.85, .5)), ((0, 0), (1, 0))],
    'Ψ': [((.5, 0), (.5, 1)), ((0, 1), (.1, .55)), ((.1, .55), (.5, .4)),
          ((.5, .4), (.9, .55)), ((.9, .55), (1, 1))],
    'Ω': [((.05, 0), (.35, 0)), ((.35, 0), (.12, .4)), ((.12, .4), (.25, .85)),
          ((.25, .85), (.5, 1)), ((.5, 1), (.75, .85)), ((.75, .85), (.88, .4)),
          ((.88, .4), (.65, 0)), ((.65, 0), (.95, 0))],
    'Σ': [((1, 1), (0, 1)), ((0, 1), (.5, .5)), ((.5, .5), (0, 0)), ((0, 0), (1, 0))],
    'Γ': [((0, 0), (0, 1)), ((0, 1), (1, 1))],
    'Φ': [((.5, 0), (.5, 1)), ((.1, .5), (.5, .8)), ((.5, .8), (.9, .5)),
          ((.9, .5), (.5, .2)), ((.5, .2), (.1, .5))],
    'Θ': [((.5, 0), (.9, .3)), ((.9, .3), (.9, .7)), ((.9, .7), (.5, 1)),
          ((.5, 1), (.1, .7)), ((.1, .7), (.1, .3)), ((.1, .3), (.5, 0)),
          ((.28, .5), (.72, .5))],
    'Π': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0))],
    '/': [((0, 0), (1, 1))],
    '\\': [((0, 1), (1, 0))],
    '|': [((.5, 0), (.5, 1))],
    '~': [((0, .42), (.33, .6)), ((.33, .6), (.66, .4)), ((.66, .4), (1, .58))],
    '^': [((0, .35), (.5, .9)), ((.5, .9), (1, .35))],
    '<': [((1, 1), (0, .5)), ((0, .5), (1, 0))],
    '>': [((0, 1), (1, .5)), ((1, .5), (0, 0))],
}


def dn_build_bang_la_tinh():
    """Tam bang da dung tren hai chan, khac kin chu la tinh. Mat bang huong +z."""
    m = Mesh()
    W2, y0, y1 = 1.25, .55, 2.45
    for sx in (-1, 1):                                   # hai chan bang
        m.box((sx * (W2 - .18), y0 / 2, 0), (.16, y0, .16), (52, 44, 40))
    m.box((0, (y0 + y1) / 2, 0), (2 * W2, y1 - y0, .14), (46, 42, 50))       # mat bang
    m.box((0, y1 + .05, 0), (2 * W2 + .14, .10, .22), (30, 26, 30))           # vien tren
    m.box((0, y0 - .05, 0), (2 * W2 + .14, .10, .22), (30, 26, 30))           # vien duoi
    r = random.Random(1971)
    chu = list(LA_TINH_NET)
    s_, net = .17, .022
    zf = .075
    for hang in range(6):
        y = y1 - .22 - hang * .29
        x = -W2 + .16
        while True:
            k = r.choice(chu)
            if x + s_ * .8 > W2 - .14:
                break
            for (a, b) in LA_TINH_NET[k]:
                ax, ay = x + a[0] * s_ * .8, y - s_ + a[1] * s_
                bx_, by = x + b[0] * s_ * .8, y - s_ + b[1] * s_
                dx, dy = bx_ - ax, by - ay
                L = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / L * net, dx / L * net
                m.quad((ax - nx, ay - ny, zf), (bx_ - nx, by - ny, zf),
                       (bx_ + nx, by + ny, zf), (ax + nx, ay + ny, zf),
                       (226, 204, 150), em=.75)
            x += s_ * .8 + (.07 if r.random() < .75 else .17)
    return m


def dn_rune3d(m, cx, cy, cz, idx, s=0.30, col=(255, 226, 150), em=2.0):
    """Khac mot chu co len mat phang XY bang cac thanh nho."""
    for (x0, y0, x1, y1) in DN_CHU_NET[idx]:
        ax, ay = cx + x0 * s, cy + y0 * s
        bx, by = cx + x1 * s, cy + y1 * s
        mx, my = (ax + bx) / 2, (ay + by) / 2
        w, h = abs(bx - ax), abs(by - ay)
        if w < .02:
            m.box((mx, my, cz), (s * .16, h + s * .14, s * .12), col, em)
        elif h < .02:
            m.box((mx, my, cz), (w + s * .14, s * .16, s * .12), col, em)
        else:
            n = 4
            for i in range(n):
                t = (i + .5) / n
                m.box((ax + (bx - ax) * t, ay + (by - ay) * t, cz),
                      (s * .22, s * .22, s * .12), col, em)


def dn_glyph(m, cx, cy, cz, am, s=0.10, col=DN_RUNE, em=1.9):
    """Ve chu bang cac vach nho tren mat phang XY (chu khac phat sang)."""
    nets = {
        'VA': [(0, 2, 1, 0), (2, 2, 1, 0), (1, 0, 0, 0)],
        'EL': [(0, 0, 0, 2), (0, 2, 1, 0), (0, 1, 1, 0), (0, 0, 1, 0)],
        'AEL': [(0, 0, 0, 2), (1, 2, 1, 0), (0, 1, 2, 0)],
        'THAR': [(0, 2, 2, 0), (1, 0, 0, 2), (0, 1, 2, 0)],
    }
    for (gx, gy, w, h) in nets.get(am, []):
        x = cx + (gx - 1) * s
        y = cy + (gy - 1) * s
        if h:
            m.box((x, y - (h - 1) * s / 2, cz), (s * .34, s * (h + .4), s * .3), col, em)
        else:
            m.box((x + (w - 1) * s / 2, y, cz), (s * (w + .4), s * .34, s * .3), col, em)


def dn_pillar(h=DN_WALL_H, r=0.92):
    """Cot da trong gian giua. Dem tam giac: renderer chay theo tung tam giac
    nen cot nao cung phai that re - ca gian giua co muoi may cai."""
    m = Mesh()
    m.box((0, .22, 0), (r * 2.5, .44, r * 2.5), DN_STONE_D)
    m.box((0, .52, 0), (r * 2.1, .22, r * 2.1), DN_STONE)
    m.cyl((0, .62, 0), r, h - 1.5, DN_STONE, segs=6)
    for y in (2.1, 5.2):
        m.box((0, y, 0), (r * 1.9, .14, r * 1.9), DN_STONE_D)
    m.box((0, h - .88, 0), (r * 2.2, .3, r * 2.2), DN_STONE)
    m.box((0, h - .55, 0), (r * 2.5, .36, r * 2.5), DN_STONE_L)
    return m


def dn_build_seal(chu=(0, 1), xong=False):
    """Tru da mang bang chu co. Mat truoc huong +Z."""
    m = Mesh()
    m.box((0, .30, 0), (1.5, .60, 1.2), DN_STONE_D)
    m.box((0, .44, 0), (1.3, .20, 1.0), DN_STONE)
    m.box((0, 1.62, 0), (1.06, 2.16, .88), DN_STONE)
    m.box((0, 2.80, 0), (1.26, .26, 1.08), DN_STONE_L)
    m.box((0, 3.02, 0), (.52, .32, .46), DN_STONE_D)
    for s_ in (-1, 1):
        m.box((s_ * .48, 1.74, .48), (.09, 1.56, .10), (96, 58, 40))
    m.box((0, 2.54, .48), (1.04, .10, .10), (96, 58, 40))
    m.box((0, .96, .48), (1.04, .10, .10), (96, 58, 40))
    if xong:
        m.box((0, 1.74, .47), (.86, 1.42, .06), (26, 22, 26))
        for i, c in enumerate(chu):
            dn_rune3d(m, -.20 + i * .40, 1.74, .53, c, s=.17)
    else:
        # bui phu day, khong doc noi chu nao
        m.box((0, 1.74, .47), (.86, 1.42, .06), (104, 96, 82))
        rng = random.Random(sum(chu) * 7 + 3)
        for _ in range(16):
            m.box((rng.uniform(-.38, .38), rng.uniform(1.12, 2.38), .505),
                  (rng.uniform(.06, .22), rng.uniform(.05, .16), .02),
                  (122, 114, 96))
        for _ in range(6):
            m.box((rng.uniform(-.36, .36), rng.uniform(1.15, 2.35), .508),
                  (.05, .05, .02), (70, 64, 54))
    return m


def dn_build_cot_quy(chu=(0, 1), xong=False):
    """COT QUY: cot da den do cao, dau quy co sung, mat truoc (+Z) co tam bang
    phu bui - lau sach thi hien hai chu co sang do."""
    m = Mesh()
    DEN, DEN2, SUNG = (34, 20, 24), (52, 30, 34), (70, 54, 48)
    m.box((0, .25, 0), (1.9, .5, 1.6), DEN2)
    m.box((0, 2.0, 0), (1.15, 3.1, 1.0), DEN)
    for y in (.75, 3.35):
        m.box((0, y, 0), (1.35, .16, 1.2), DEN2)
    # dau quy tren dinh: mat hoc sau, mieng nhe rang, hai sung cong
    m.box((0, 3.95, .02), (.92, .85, .86), DEN2)
    for sx in (-1, 1):
        m.box((sx * .22, 4.08, .45), (.16, .10, .04), (200, 30, 24), em=1.4)   # mat do
        ng_prism(m, (sx * .38, 4.30, 0), (sx * .80, 5.05, -.12), .12, .03, SUNG)
    m.box((0, 3.70, .45), (.52, .12, .04), (14, 6, 8))
    for k in range(5):
        m.box((-.20 + k * .10, 3.72, .47), (.035, .08, .02), (210, 200, 180))
    # tam bang mat truoc
    if xong:
        m.box((0, 2.0, .51), (.86, 1.5, .05), (18, 10, 12))
        for i, c in enumerate(chu):
            dn_rune3d(m, -.20 + i * .40, 2.0, .56, c, s=.17, col=(255, 70, 50))
    else:
        m.box((0, 2.0, .51), (.86, 1.5, .05), (104, 96, 82))
        rng = random.Random(sum(chu) * 7 + 3)
        for _ in range(16):
            m.box((rng.uniform(-.38, .38), rng.uniform(1.35, 2.65), .54),
                  (rng.uniform(.06, .22), rng.uniform(.05, .16), .02), (122, 114, 96))
    return m


def dn_build_tia():
    """Tia sang tu dinh cot ban xuong dat: cao 1 m (keo dai bang Rm), goc o tren."""
    m = Mesh()
    m.box((0, -.5, 0), (.34, 1.0, .34), (255, 120, 80), em=3.0)
    m.box((0, -.5, 0), (.14, 1.0, .14), (255, 236, 200), em=3.5)
    return m


def dn_build_cot_bua():
    """Cot moc len o cho bon tia gop lai, tren dinh la la bua."""
    m = Mesh()
    m.box((0, .2, 0), (1.5, .4, 1.5), (40, 26, 30))
    m.box((0, 1.6, 0), (.8, 2.6, .8), (52, 30, 34))
    m.box((0, 2.95, 0), (1.1, .14, 1.1), (90, 40, 40), em=.4)
    for y in (.9, 1.6, 2.3):
        m.box((0, y, .41), (.5, .06, .02), (255, 90, 60), em=1.6)
    return m


def dn_build_bua():
    """La bua: giay vang dai, chu bua do (to gap ruoi cho de thay)."""
    return _scale_mesh(_dn_bua_goc(), 1.5)


def _dn_bua_goc():
    m = Mesh()
    m.quad((-.10, -.22, 0), (.10, -.22, 0), (.10, .22, 0), (-.10, .22, 0), (236, 206, 96), em=.9)
    m.quad((-.10, -.22, -.001), (-.10, .22, -.001), (.10, .22, -.001), (.10, -.22, -.001),
           (236, 206, 96), em=.9)
    for k in range(5):
        y = -.16 + k * .08
        m.quad((-.05, y, .002), (.05, y, .002), (.05, y + .035, .002), (-.05, y + .035, .002),
               (190, 20, 20), em=1.2)
    m.quad((-.012, -.2, .003), (.012, -.2, .003), (.012, .2, .003), (-.012, .2, .003),
           (190, 20, 20), em=1.2)
    return m


def dn_build_khoa_den():
    m = Mesh()
    G = (226, 190, 96)
    m.box((0, .03, 0), (.05, .03, .36), G, em=1.0)
    m.box((0, .03, -.20), (.16, .03, .12), G, em=1.0)
    m.box((.06, .03, .12), (.10, .03, .04), G, em=1.0)
    m.box((.06, .03, .17), (.08, .03, .04), G, em=1.0)
    return m


def dn_build_seal_glow(col=DN_RUNE):
    """Vet sang bay lo lung tren dau tru - de tim thay trong bong toi."""
    m = Mesh()
    m.box((0, 0, 0), (.16, .16, .16), col, em=2.4)
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        m.box((math.cos(a) * .30, .02, math.sin(a) * .30), (.07, .07, .07), col, em=1.8)
    ng_prism(m, (0, -.9, 0), (0, .0, 0), .012, .035, col, em=1.4)
    return m


def dn_build_brazier():
    m = Mesh()
    m.box((0, .10, 0), (.88, .20, .88), DN_STONE_D)
    for s in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        m.box((s[0] * .17, .58, s[1] * .17), (.10, .90, .10), (62, 58, 70))
    m.cyl((0, 1.00, 0), .52, .34, (58, 54, 64), segs=7)
    m.disc((0, 1.33, 0), .46, (36, 20, 18), segs=7)
    return m


def dn_build_flame(col=(255, 150, 62)):
    m = Mesh()
    for i in range(5):
        r = .30 - i * .05
        y = i * .16
        m.box((0, y, 0), (r, .20, r), col, em=2.1 + i * .12)
    m.box((0, .80, 0), (.08, .14, .08), (255, 226, 170), em=2.6)
    return m


def dn_build_cross():
    """Thanh gia go nam tren be."""
    m = Mesh()
    m.box((0, .34, 0), (.09, .68, .055), (132, 96, 58), em=.30)
    m.box((0, .46, 0), (.40, .085, .055), (132, 96, 58), em=.30)
    m.box((0, .46, .035), (.36, .05, .02), (186, 150, 96), em=.55)
    m.box((0, .34, .035), (.05, .60, .02), (186, 150, 96), em=.55)
    return m


def dn_build_pedestal():
    m = Mesh()
    m.box((0, .12, 0), (1.0, .24, 1.0), DN_STONE_D)
    m.box((0, .56, 0), (.56, .66, .56), DN_STONE)
    m.box((0, .95, 0), (.84, .14, .84), DN_STONE_L)
    return m


def dn_build_batt():
    m = Mesh()
    m.cyl((0, 0, 0), .07, .22, (182, 150, 54), segs=8, em=.35)
    m.cyl((0, .22, 0), .035, .03, (206, 200, 186), segs=6, em=.4)
    return m


def dn_build_ammo():
    m = Mesh()
    m.box((0, .11, 0), (.40, .22, .26), (64, 72, 58), em=.30)
    m.box((0, .23, 0), (.42, .04, .28), (84, 92, 76), em=.30)
    for i in range(3):
        m.box((-.1 + i * .1, .25, 0), (.045, .06, .045), (188, 152, 74), em=.45)
    return m


def dn_build_bench():
    """Hang ghe cau nguyen muc nat."""
    m = Mesh()
    m.box((0, .40, 0), (2.6, .10, .36), (72, 52, 38))
    m.box((0, .66, -.20), (2.6, .42, .08), (62, 44, 32))
    m.box((0, .20, 0), (2.5, .40, .22), (54, 38, 28))
    return m


def dn_build_statue_lord():
    """Tuong Chua Te sau ngai - to, khong co mat."""
    m = Mesh()
    m.box((0, .36, 0), (4.6, .72, 3.0), DN_STONE_D)
    m.box((0, .86, 0), (3.8, .34, 2.4), DN_STONE)
    ng_prism(m, (0, 1.0, 0), (0, 5.4, 0), 1.5, .72, DN_STONE, sides=8)
    m.box((0, 5.9, 0), (1.5, 1.0, 1.2), DN_STONE_L)
    m.box((0, 6.5, 0), (1.1, .4, 1.0), DN_STONE_L)
    for i in range(7):
        a = -1.0 + i * .33
        ng_prism(m, (math.sin(a) * .5, 6.6, math.cos(a) * .4),
                 (math.sin(a) * 1.0, 7.9 - abs(i - 3) * .22, math.cos(a) * .8),
                 .10, .03, DN_STONE_L, sides=4)
    for s in (-1, 1):
        ng_prism(m, (s * 1.1, 4.6, .2), (s * 2.3, 2.4, 1.1), .26, .16, DN_STONE)
        m.box((s * 2.4, 2.2, 1.2), (.46, .30, .60), DN_STONE_L)
    m.box((0, 5.86, .62), (.9, .16, .10), (140, 26, 22), em=1.0)
    return m


def dn_build_throne():
    m = Mesh()
    m.box((0, .24, 0), (3.4, .48, 2.6), DN_STONE_D)
    m.box((0, .72, -.9), (3.0, .96, .5), DN_STONE)
    m.box((0, 2.2, -1.1), (2.8, 3.0, .34), DN_STONE)
    for s in (-1, 1):
        m.box((s * 1.4, 1.3, 0), (.34, 1.7, 2.2), DN_STONE)
        ng_prism(m, (s * 1.4, 2.1, -1.0), (s * 1.7, 4.3, -1.0), .17, .05, DN_STONE_L)
    for i in range(5):
        m.box((-1.0 + i * .5, 3.4 + (i % 2) * .3, -1.25), (.14, .5, .12), (140, 30, 24), em=.8)
    return m


def dn_build_gate(h=5.4, w=3.2, col=DN_STONE):
    """Khung cua da hinh vong cung."""
    m = Mesh()
    for s in (-1, 1):
        m.box((s * (w / 2 + .5), h / 2, 0), (1.0, h, 1.2), col)
        m.box((s * (w / 2 + .5), h + .2, 0), (1.3, .4, 1.5), DN_STONE_D)
    m.box((0, h + .2, 0), (w + 2.0, .4, 1.3), col)
    m.box((0, h + .66, 0), (w + 1.2, .5, 1.0), DN_STONE_D)
    return m


def dn_build_door(h=5.2, w=3.0):
    """Canh cua dac bit duong di - tut xuong dat khi mo."""
    m = Mesh()
    m.box((0, h / 2, 0), (w, h, .40), (54, 40, 44))
    for i in range(6):
        m.box((0, .5 + i * (h - 1) / 5, .22), (w - .3, .13, .08), (86, 60, 52))
    m.box((0, h / 2, .24), (.9, h - .9, .06), (40, 26, 30))
    return m


def dn_build_cuon():
    """Cuon giay co phat sang, lo lung ngoai doi."""
    m = Mesh()
    m.cyl((-.30, -.055, 0), .075, .11, (168, 142, 92), segs=7, em=1.0)
    m.cyl((.22, -.055, 0), .075, .11, (168, 142, 92), segs=7, em=1.0)
    m.box((0, 0, 0), (.52, .17, .035), (250, 244, 214), em=1.6)
    for i in range(3):
        m.box((-.14 + i * .14, 0, .026), (.055, .105, .01), (210, 150, 60), em=1.6)
    for s_ in (-1, 1):
        m.box((s_ * .33, 0, 0), (.07, .20, .07), (142, 110, 52), em=.9)
    return m


def dn_vm_cuon(side=1):
    """Ban tay cam cuon giay dua ra truoc."""
    m = Mesh()
    x = DN_VM_X * side
    ng_forearm(m, x, -.200, -.350)
    m.box((x, -.186, -.482), (.110, .112, .122), NG_SKIN, em=.55)
    m.box((x, -.140, -.575), (.360, .130, .030), (250, 244, 214), em=2.1)
    m.cyl((x - .20, -.196, -.575), .055, .11, (236, 226, 178), segs=6, em=1.8)
    m.cyl((x + .17, -.196, -.575), .055, .11, (236, 226, 178), segs=6, em=1.8)
    for i in range(3):
        m.box((x - .09 + i * .09, -.140, -.592), (.038, .080, .008),
              (214, 156, 66), em=1.7)
    return m


def dn_build_light_door():
    """Vang sang trang hien ra sau khi cua mo."""
    m = Mesh()
    m.quad((-1.5, .02, 0), (1.5, .02, 0), (1.5, 5.0, 0), (-1.5, 5.0, 0),
           DN_HOLY, em=2.6)
    m.quad((-1.1, .02, .35), (1.1, .02, .35), (1.1, 4.4, .35), (-1.1, 4.4, .35),
           (255, 255, 255), em=2.9)
    return m


# --------------------------------------------------------------- CHUA TE
def dn_lord_body():
    """Than con quai: mot bao thit gu ve truoc, da roc, noi tang long thong."""
    m = Mesh()
    F, D, G = DN_FLESH, DN_FLESH_D, DN_GORE
    # bao thit, gu dan ve phia truoc khi len cao
    ng_prism(m, (0, .80, -.05), (0, 1.60, .02), .58, .74, D, sides=7)
    ng_prism(m, (0, 1.60, .02), (0, 2.40, .14), .74, .80, F, sides=7)
    ng_prism(m, (0, 2.40, .14), (0, 3.05, .30), .80, .60, F, sides=7)
    ng_prism(m, (0, 3.05, .30), (0, 3.38, .22), .60, .30, D, sides=6)
    # buou thit tren lung
    for i, (hy, hz, r) in enumerate(((2.05, -.52, .30), (2.62, -.48, .25),
                                     (1.62, -.46, .22))):
        ng_prism(m, (0, hy, hz), (0, hy + .30, hz - .18), r, r * .55, D, sides=5)
    # da roc truoc nguc, ho thit do
    for i in range(5):
        y = 1.55 + i * .33
        w = .62 - abs(i - 2) * .11
        m.box((0, y, .70 + .05 * (i % 2)), (w, .15, .09), G, em=.26)
    # gan thit cang doc than
    for i in range(5):
        a = -1.0 + i * .5
        ng_prism(m, (math.sin(a) * .52, 1.30, math.cos(a) * .48),
                 (math.sin(a) * .50, 2.95, math.cos(a) * .42), .04, .03, G, em=.20)
    # noi tang long thong duoi bung, dau mut dinh mau
    rng = random.Random(5)
    for i in range(5):
        a = -1.25 + i * .62
        x, z = math.sin(a) * .46, math.cos(a) * .44
        h = rng.uniform(.35, .95)
        ng_prism(m, (x, 1.00, z), (x * 1.3, 1.00 - h, z * 1.3), .065, .028, G,
                 em=.22, sides=4)
    return m


def dn_lord_head():
    """Khong co dau: mot chum mat do gan trong hoc thit, duoi la mieng doc."""
    m = Mesh()
    F, D, G = DN_FLESH, DN_FLESH_D, DN_GORE
    # hoc thit chua chum mat
    ng_prism(m, (0, -.40, -.18), (0, .42, .06), .56, .46, D, sides=6)
    m.box((0, .10, .30), (.92, .76, .22), G, em=.20)
    # chin con mat, to nho lech nhau
    MAT = ((0, .18, .150), (-.30, .06, .105), (.30, .07, .100),
           (-.16, .36, .085), (.18, .37, .080), (-.38, -.14, .070),
           (.37, -.13, .072), (-.05, -.12, .095), (.14, -.26, .062))
    for (dx, dy, r) in MAT:
        q = r * 1.4
        m.quad((dx - q, dy - q, .425), (dx + q, dy - q, .425),
               (dx + q, dy + q, .425), (dx - q, dy + q, .425), (46, 8, 10))
        m.quad((dx - r, dy - r, .440), (dx + r, dy - r, .440),
               (dx + r, dy + r, .440), (dx - r, dy + r, .440), DN_EYE, em=3.0)
    # mieng doc duoi chum mat
    m.box((0, -.62, .30), (.30, .46, .16), (20, 5, 7))
    for i in range(6):
        sx = -1 if i % 2 else 1
        y = -.44 - (i // 2) * .15
        ng_prism(m, (sx * .14, y, .38), (sx * .02, y - .08, .44),
                 .024, .005, (236, 224, 200), sides=3)
    for i in range(3):
        m.box((-.07 + i * .07, -.98 - (i % 2) * .14, .34),
              (.032, .40, .03), DN_BLOOD_W, em=.45)
    return m


def dn_lord_arm(side=1):
    """Xuc tu lon chong xuong dat nhu tay vuon. Goc toa do = khop vai."""
    m = Mesh()
    F, D, G = DN_FLESH, DN_FLESH_D, DN_GORE
    P = [(0, 0, 0), (side * .46, -.62, .30), (side * .74, -1.42, .62),
         (side * .70, -2.22, .86), (side * .52, -2.70, 1.06)]
    R = (.26, .215, .165, .105, .05)
    for i in range(4):
        ng_prism(m, P[i], P[i + 1], R[i], R[i + 1], D if i < 2 else F, sides=6)
    for i in range(4):                       # bat hut chay doc xuc tu
        k = (i + .5) / 4.0
        j = min(3, int(k * 4))
        a, b = P[j], P[j + 1]
        t = k * 4 - j
        m.box((a[0] + (b[0] - a[0]) * t + side * .10,
               a[1] + (b[1] - a[1]) * t,
               a[2] + (b[2] - a[2]) * t + .10),
              (.075, .075, .075), DN_BLOOD_W, em=.32)
    m.box((side * .52, -2.74, 1.08), (.11, .09, .11), (238, 228, 204), em=.38)
    return m


def dn_lord_tent():
    """Xuc tu cao vong len khoi lung - cai lam nen bong cua no."""
    m = Mesh()
    F, D, G = DN_FLESH, DN_FLESH_D, DN_GORE
    ng_prism(m, (0, 0, 0), (0, .62, -.26), .145, .115, D, sides=5)
    ng_prism(m, (0, .62, -.26), (0, 1.18, -.18), .115, .080, F, sides=5)
    ng_prism(m, (0, 1.18, -.18), (0, 1.52, .16), .080, .045, F, sides=5)
    ng_prism(m, (0, 1.52, .16), (0, 1.58, .54), .045, .014, G, em=.22, sides=4)
    m.box((0, .74, -.12), (.07, .07, .07), DN_BLOOD_W, em=.30)
    return m


def dn_lord_leg(i=0):
    """Xuc tu chan: no bo tren mot chum xuc tu chu khong co chan."""
    m = Mesh()
    a = 2 * math.pi * i / 6
    dx, dz = math.cos(a), math.sin(a)
    ng_prism(m, (0, 0, 0), (dx * .40, -.46, dz * .40), .155, .110, DN_FLESH_D)
    ng_prism(m, (dx * .40, -.46, dz * .40), (dx * .86, -.90, dz * .86),
             .110, .045, DN_FLESH)
    return m


def dn_lord_shadow():
    """Vung mau loang duoi chan - cho de thay no dang den gan."""
    m = Mesh()
    for i, r in enumerate((2.0, 1.45, .92)):
        ng_annulus(m, 0 if i == 2 else r * .72, r, .012 + i * .004,
                   (26, 4, 8) if i else (14, 2, 4), 16)
    return m


# =============================================================================
# 3. THE GIOI
# =============================================================================
class DnWorld:
    def __init__(self):
        self.rng = random.Random(33)
        self.nodes = []
        self.always = []
        self.boxes = []          # (x0, x1, z0, z1, top)
        self.blockers = []       # (x0, x1, z0, z1, y0, y1) cho Nav
        self.lamps = []          # (Light, cuong do goc, pha)
        self.N = {}
        self._zone = 'den'
        self.seals = []
        self.items = []
        self.door_box = None
        self.build()

    # ---- tien ich
    def add(self, mesh, pos=(0, 0, 0), yaw=0.0, always=False, name=None):
        nd = Node(mesh, pos, yaw)
        nd.zone = self._zone
        (self.always if always else self.nodes).append(nd)
        if name:
            self.N[name] = nd
        return nd

    def solid(self, x0, x1, z0, z1, top, nav=True):
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        b = (x0, x1, z0, z1, top)
        self.boxes.append(b)
        if nav:
            self.blockers.append((x0, x1, z0, z1, 0.0, top))
        return b

    def wall(self, x0, x1, z0, z1, h=DN_WALL_H, col=DN_STONE, seg=4.5, cap=True):
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        L = max(x1 - x0, z1 - z0)
        n = max(1, int(math.ceil(L / seg)))
        for i in range(n):
            if x1 - x0 >= z1 - z0:
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                c, d = z0, z1
            else:
                a, b = x0, x1
                c, d = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            m = Mesh()
            m.box(((a + b) / 2, h / 2, (c + d) / 2), (b - a, h, d - c), col)
            if cap:
                m.box(((a + b) / 2, h + .10, (c + d) / 2),
                      (b - a + .20, .20, d - c + .20), DN_STONE_D)
            self.add(m)
        self.solid(x0, x1, z0, z1, h)

    def set_lamp(self, L, base):
        for i, (Lp, _, ph) in enumerate(self.lamps):
            if Lp is L:
                self.lamps[i] = (Lp, base, ph)
        L.intensity = base

    def overlap(self, b, x, z, r):
        return x + r > b[0] and x - r < b[1] and z + r > b[2] and z - r < b[3]

    def blocked(self, x, z, y):
        for b in self.boxes:
            if self.overlap(b, x, z, DN_BODY_R) and y < b[4] - DN_STEP:
                return True
        return False

    def ground_at(self, x, z, y):
        g = 0.0
        for b in self.boxes:
            if b[4] > g and b[4] <= y + DN_STEP + .001 and self.overlap(b, x, z, DN_FOOT_R):
                g = b[4]
        return g

    # ---- dung den
    def build(self):
        self.build_tien_phong()
        self.build_cau()
        self.build_floor()
        self.build_shell()
        self.build_colonnade()
        self.build_chapels()
        self.build_throne()
        self.build_braziers()
        self.build_dress()
        self.build_cua_phong()
        self.build_den_moi()

    def build_tien_phong(self):
        """Gian phong truoc den: hai canh cong, moi nguoi mot cai."""
        self._zone = 'tien'
        X0, X1, Z0, Z1, H = DN_TI_X0, DN_TI_X1, DN_TI_Z0, DN_TI_Z1, 7.0
        m = Mesh()
        rng = random.Random(91)
        for tx in range(int(X0), int(X1), 2):
            for tz in range(int(Z0), int(Z1), 2):
                c = np.array((70, 66, 80), np.float32) * rng.uniform(.86, 1.12)
                m.quad((tx, 0, tz), (tx + 2, 0, tz), (tx + 2, 0, tz + 2),
                       (tx, 0, tz + 2), c)
        m.quad((X1, H, Z0), (X0, H, Z0), (X0, H, Z1), (X1, H, Z1), (24, 20, 28))
        self.add(m)
        self.wall(X0 - 1, X0, Z0 - 1, Z1 + 1, h=H)
        self.wall(X1, X1 + 1, Z0 - 1, Z1 + 1, h=H)
        self.wall(X0, -1.7, Z1, Z1 + 1, h=H)          # chua lo o giua: cong trang
        self.wall(1.7, X1, Z1, Z1 + 1, h=H)
        for a, b in ((X0, -6.1), (-2.5, 2.5), (6.1, X1)):
            self.wall(a, b, Z0 - 1, Z0, h=H)
        # hai canh cong
        for ten, (gx, gz) in (('xuong', DN_CONG_XUONG), ('ta', DN_CONG_TA)):
            self.dat_cong(gx, gz, 4.6, 2.8)
            mm = Mesh()
            mm.quad((gx - 1.4, .02, gz), (gx + 1.4, .02, gz),
                    (gx + 1.4, 4.5, gz), (gx - 1.4, 4.5, gz), (26, 28, 54), em=1.0)
            for i in range(7):          # vien sang chay quanh khung cong
                y = .4 + i * .62
                for sx in (-1.45, 1.45):
                    mm.quad((gx + sx - .06, y - .17, gz + .05),
                            (gx + sx + .06, y - .17, gz + .05),
                            (gx + sx + .06, y + .17, gz + .05),
                            (gx + sx - .06, y + .17, gz + .05),
                            (120, 134, 210), em=1.5)
            mm.quad((gx - 1.5, 4.50, gz + .05), (gx + 1.5, 4.50, gz + .05),
                    (gx + 1.5, 4.62, gz + .05), (gx - 1.5, 4.62, gz + .05),
                    (120, 134, 210), em=1.5)
            nd = self.add(mm, always=True, name='mat_cong_' + ten)
            self.solid(gx - 1.5, gx + 1.5, gz - .25, gz + .25, 4.6)
            L = Light((gx, 2.4, gz + .8), (150, 160, 220), 1.05, 7.5)
            self.lamps.append((L, 1.05, gx))
            self.N['den_cong_' + ten] = L
        # cong trang di tu nghia trang sang, dong lai sau lung
        mm = Mesh()
        mm.quad((-1.6, .02, Z1 - .02), (1.6, .02, Z1 - .02),
                (1.6, 4.6, Z1 - .02), (-1.6, 4.6, Z1 - .02), DN_HOLY, em=2.4)
        self.N['cong_den_tu'] = self.add(mm, always=True, name='cong_den_tu')
        self.dat_cong(0, Z1, 5.0, 3.0)
        # hai lu lua cho de nhin
        bo, fl = dn_build_brazier(), dn_build_flame((190, 170, 255))
        for sx in (-1, 1):
            x, z = sx * 6.4, 27.5
            self.add(bo, (x, 0, z))
            self.add(fl, (x, 1.32, z), always=True)
            self.solid(x - .5, x + .5, z - .5, z + .5, 1.3)
            L = Light((x, 2.0, z), (150, 150, 210), 1.15, 6.5)
            self.lamps.append((L, 1.15, x))
        # bang chu la tinh: bo xuong dung doc luc minh vua toi
        bx, bz = DN_BANG_LA_TINH
        self.add(dn_build_bang_la_tinh(), (bx, 0, bz), name='bang_la_tinh')
        self.solid(bx - 1.35, bx + 1.35, bz - .25, bz + .25, 2.6)
        L = Light((bx, 2.2, bz + 1.4), (200, 180, 140), .8, 4.5)
        self.lamps.append((L, .8, 3.3))
        # chu khac tren nen giua phong
        mm = Mesh()
        ng_annulus(mm, 1.5, 1.68, .02, (120, 126, 180), 28, em=.9, c=(0.0, 25.0))
        self.add(mm, always=True)
        self._zone = 'den'

    def build_cau(self):
        """Con duong do tu cho dung luc dau toi cong trang cua tien phong.
        Dung LAI y nguyen vuc + cau da cua chuong 1 (build_chasm), chi bo
        cot da, cai cong co va vach da sau cong."""
        self._zone = 'tien'
        dz = DN_CAU_DZ
        d = build_chasm(bridge=True, tuong_sau=False)
        for k, nd in d['nodes'].items():
            if k.startswith('pil') or k in ('cong', 'conggl'):
                continue
            nd.pos[2] += dz
            nd.zone = 'tien'
            self.nodes.append(nd)
        # anh sang y nhu chuong 1: tia lot tu tren, hai bat lua tren tay tuong than,
        # anh do hat ra o cuoi cau
        for i, (pos, col, cd, tam) in enumerate((
                ((0.0, 15.0, 11.0), (170, 168, 180), 2.4, 10.5),
                ((-4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
                ((4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
                ((0.0, 2.3, -18.5), (236, 60, 42), 1.5, 8.0))):
            L = Light((pos[0], pos[1], pos[2] + dz), col, cd, tam)
            self.lamps.append((L, cd, 20 + i))
        # vat chan vo hinh: khong roi khoi cau, khong buoc ra mep bo
        bw = 1.75
        ax0, ax1, az0, az1, _ = LEDGE_A
        bx0, bx1, bz0, bz1, _ = LEDGE_B
        cz0, cz1 = bz1 - .2 + dz, az0 + .2 + dz
        for sx in (-1, 1):
            self.solid(sx * (bw - .15), sx * (bw + .45), cz0, cz1, 1.2, nav=False)
            self.solid(sx * ax1, sx * (ax1 + .4), az0 + dz, az1 + dz, 1.2, nav=False)
            self.solid(sx * bw, sx * ax1, az0 + dz - .3, az0 + dz, 1.2, nav=False)
            self.solid(sx * bx1, sx * (bx1 + .4), bz0 + dz - .6, bz1 + dz, 1.2, nav=False)
            self.solid(sx * bw, sx * bx1, bz1 + dz, bz1 + dz + .3, 1.2, nav=False)
        self.solid(ax0, ax1, az1 + dz, az1 + dz + .4, 1.2, nav=False)
        self._zone = 'den'

    def lamp(self, L, base, pha=0.0):
        self.lamps.append((L, base, pha))
        return L

    def build_cua_phong(self):
        """Moi gian phong mot phien cua da troi len tu duoi san, mot can gat
        ben trong canh cua, va (cho cac gian khong co xac) mot ban tho nho."""
        self.phong = []
        cua = dn_build_cua_phong()
        de = dn_build_can_de()
        bt = dn_build_ban_tho()
        for sx in (-1, 1):
            tay = dn_build_can_tay(sx)
            for (z0, z1) in DN_PHONG_Z:
                zc = (z0 + z1) / 2
                nd = self.add(cua, (sx * DN_GIUA, DN_CUA_MO_Y, zc), always=True)
                self.add(de, (sx * (DN_GIUA + .34), 1.35, zc + 2.4))
                hd = self.add(tay, (sx * (DN_GIUA + .38), 1.35, zc + 2.4), always=True)
                hd.Rm = rot_z(sx * .75)
                ban = self.add(bt, (sx * 21.0, 0, zc), always=True)
                ban.visible = False
                L = Light((sx * 21.0, 1.3, zc), (255, 160, 80), 0.0, 4.0)
                self.lamps.append((L, 0.0, zc))
                self.phong.append(dict(sx=sx, z0=z0, z1=z1, zc=zc, cua=nd, can=hd, ban=ban,
                                       den=L, dong=False, cua_y=DN_CUA_MO_Y, box=None,
                                       vo=False, dap=0.0, rung=0.0, gat_g=.75))

    def build_den_moi(self):
        """Cai xac, khau shotgun, cuon nhat ki, goc cot do."""
        self.xac = self.add(dn_build_xac(), (0, -50, 0), always=True, name='xac')
        self.xac.visible = False
        self.sg_dat = self.add(dn_build_sg_dat(), (0, -50, 0), always=True)
        self.sg_dat.visible = False
        self.dan_dat = self.add(dn_build_dan_sg(), (0, -50, 0), always=True)
        self.dan_dat.visible = False
        self.den_xac = Light((0, -50, 0), (150, 176, 150), 0.0, 6.5)
        self.lamps.append((self.den_xac, 0.0, 7.7))
        x, z = DN_NHAT_KI
        self.nhat_ki = self.add(dn_build_nhat_ki(), (x, 0, z), yaw=.4, always=True)
        self.nhat_ki.visible = False
        self.den_nk = Light((x, .9, z), (230, 200, 150), 0.0, 3.4)
        self.lamps.append((self.den_nk, 0.0, 2.2))
        self.goc_cot = self.add(dn_build_goc_cot(), (DN_COT_DO[0], 0, DN_COT_DO[1]),
                                always=True)
        self.goc_cot.visible = False

    def build_floor(self):
        rng = self.rng
        T = 2.0
        tx0, tx1 = int(DN_X0 / T), int(DN_X1 / T)
        tz0, tz1 = int(DN_Z0 / T), int(DN_Z1 / T)
        for cx in range(tx0, tx1, 4):
            for cz in range(tz0, tz1, 4):
                m = Mesh()
                for tx in range(cx, min(cx + 4, tx1)):
                    for tz in range(cz, min(cz + 4, tz1)):
                        x, z = tx * T, tz * T
                        mx, mz = x + 1, z + 1
                        base = np.array(DN_TILE if (tx + tz) % 2 else DN_TILE2, np.float32)
                        base = base * rng.uniform(.88, 1.10)
                        if abs(mx) < 3.0:                       # loi di giua
                            base = np.array((116, 106, 124), np.float32) * rng.uniform(.9, 1.07)
                        if abs(mx) > DN_GIUA:                   # cac gian phong: toi hon
                            base = base * .72
                        if mz < -32:                            # san truoc bo tuong
                            base = np.array((80, 56, 62), np.float32) * rng.uniform(.9, 1.1)
                        m.quad((x, 0, z), (x + T, 0, z), (x + T, 0, z + T), (x, 0, z + T),
                               base)
                        if rng.random() < .05:                  # vung mau kho
                            r = rng.uniform(.3, .8)
                            m.quad((mx - r, .012, mz - r), (mx + r, .012, mz - r),
                                   (mx + r, .012, mz + r), (mx - r, .012, mz + r),
                                   np.array(DN_BLOOD, np.float32) * rng.uniform(.7, 1.1))
                self.add(m)
        for cx in range(int(DN_X0), int(DN_X1), 12):          # tran
            for cz in range(int(DN_Z0), int(DN_Z1), 10):
                m = Mesh()
                z1 = min(cz + 10, int(DN_Z1))
                m.quad((cx + 12, DN_WALL_H, cz), (cx, DN_WALL_H, cz),
                       (cx, DN_WALL_H, z1), (cx + 12, DN_WALL_H, z1), (26, 22, 30))
                self.add(m)
        for z in range(int(DN_Z0) + 2, int(DN_Z1) - 1, 6):    # dam ngang
            m = Mesh()
            m.box((0, DN_WALL_H - .45, z), (DN_GIUA * 2, .55, .9), (40, 34, 44))
            self.add(m)

    def dat_cong(self, x, z, h, w, yaw=0.0):
        """Dat mot khung cong KEM va cham cho hai cot da hai ben."""
        self.add(dn_build_gate(h, w), (x, 0, z), yaw)
        for sx in (-1, 1):
            cx = x + sx * (w / 2 + .5)
            self.solid(cx - .55, cx + .55, z - .65, z + .65, h)

    def build_shell(self):
        self.wall(DN_X0 - 1, DN_X0, DN_Z0 - 1, DN_Z1 + 1)
        self.wall(DN_X1, DN_X1 + 1, DN_Z0 - 1, DN_Z1 + 1)
        self.wall(DN_X0, DN_X1, DN_Z0 - 1, DN_Z0)
        # tuong truoc + cua vao (dong sap lai sau lung)
        self.wall(DN_X0, -2.0, DN_Z1, DN_Z1 + 1)
        self.wall(2.0, DN_X1, DN_Z1, DN_Z1 + 1)
        self.dat_cong(0, DN_Z1 + .5, 5.4, 3.2)
        self.N['cua_vao'] = self.add(dn_build_door(5.2, 3.0), (0, 6.0, DN_Z1 + .5))
        self.solid(-2.0, 2.0, DN_Z1, DN_Z1 + 1, 5.2)
        # cong khong lo sau bo tuong (mo bang chia khoa)
        self.dat_cong(0, DN_EXIT_Z, 8.4, 5.0)
        self.N['cua_ra'] = self.add(dn_build_door(8.2, 4.8), (0, 0, DN_EXIT_Z))
        self.door_box = self.solid(-2.5, 2.5, DN_EXIT_Z - .3, DN_EXIT_Z + .3, 8.2)
        nd = self.add(dn_build_light_door(), (0, 0, DN_EXIT_Z - .25), always=True,
                      name='sang_ra')
        nd.visible = False
        nd = self.add(dn_build_cuon(), (0, -50, 0), always=True, name='cuon')
        nd.visible = False

    def build_colonnade(self):
        mesh = dn_pillar()
        for s in (-1, 1):
            for z in range(-30, 12, 7):
                nd = self.add(mesh, (s * 6.6, 0, z))
                b = self.solid(s * 6.6 - .95, s * 6.6 + .95, z - .95, z + .95, DN_WALL_H)
                if (s * 6.6, float(z)) == DN_COT_DO:       # cot bi nem vao, se do
                    self.cot_do, self.cot_do_box = nd, b

    def build_chapels(self):
        """Hai ben gian giua la sau gian phong toi, moi gian mot loi vao.
        Tuong chan tam nhin: con quai len lai gan sau tuong ma khong ai thay."""
        for sx in (-1, 1):
            xw = sx * DN_GIUA
            for (z0, z1) in DN_PHONG_Z:
                zc = (z0 + z1) / 2
                # tuong ngan giua gian giua va phong, chua loi vao rong 3 m
                self.wall(xw - .3, xw + .3, z0, zc - 1.5, h=6.0, col=DN_STONE_D, seg=6.0)
                self.wall(xw - .3, xw + .3, zc + 1.5, z1, h=6.0, col=DN_STONE_D, seg=6.0)
                m = Mesh()                                   # mi cua
                m.box((xw, 5.2, zc), (.7, 1.6, 3.2), DN_STONE)
                self.add(m)
            for zb in (-4.0, -26.0):                         # tuong giua hai phong
                x0, x1 = (DN_X0, -DN_GIUA) if sx < 0 else (DN_GIUA, DN_X1)
                self.wall(x0, x1, zb - .3, zb + .3, h=6.0, col=DN_STONE_D, seg=6.0)

    def build_circle(self):
        """Vong tron goi ten o giua den."""
        cx, cz = DN_CIRCLE
        m = Mesh()
        for r0, r1 in ((0, 1.1), (1.1, 2.2), (2.2, 3.1)):
            ng_annulus(m, r0, r1, .02, (44, 40, 54), 28, c=(cx, cz))
        ng_annulus(m, 3.10, 3.24, .03, DN_RUNE, 36, em=1.25, c=(cx, cz))
        ng_annulus(m, 2.05, 2.14, .03, DN_RUNE, 30, em=1.0, c=(cx, cz))
        for i in range(8):
            a = 2 * math.pi * i / 8
            m.box((cx + math.cos(a) * 2.62, .04, cz + math.sin(a) * 2.62),
                  (.26, .03, .26), (255, 150, 90), em=1.3)
        nd = self.add(m, always=True, name='vong')
        nd.visible = False                       # chi hien khi cot bua moc len

    def build_throne(self):
        """Bo tuong Chua Te khong lo, sau lung la cong khong lo."""
        st = _scale_mesh(dn_build_statue_lord(), 1.9)
        self.add(st, (DN_THRONE[0], 0, DN_THRONE[1]), yaw=0.0)
        self.solid(-2.6, 2.6, DN_THRONE[1] - 2.0, DN_THRONE[1] + 2.0, 3.0)
        for i in range(3):                                   # bac thang len be tuong
            m = Mesh()
            y = .2 * (i + 1)
            m.box((0, y / 2, -32.5 - i * .9), (16.0, y, .9), DN_STONE_D)
            self.add(m)
            self.solid(-8.0, 8.0, -32.95 - i * .9, -32.05 - i * .9, y, nav=False)
        rng = self.rng
        m = Mesh()
        for _ in range(30):                                  # xuong nguoi vun quanh tuong
            x = rng.uniform(-9.0, 9.0)
            z = rng.uniform(-40.0, -33.0)
            if abs(x) < 2.8:
                continue
            ng_prism(m, (x, .07, z), (x + rng.uniform(-.5, .5), .07, z + rng.uniform(-.5, .5)),
                     .05, .04, (156, 148, 128), em=.22)
        self.add(m)

    def build_seals(self):
        for sd in DN_SEALS:
            x, z = sd['at']
            nd = self.add(dn_build_cot_quy(sd['chu']), (x, 0, z), sd['yaw'],
                          name='seal_' + sd['id'])
            xo = self.add(dn_build_cot_quy(sd['chu'], xong=True), (x, 0, z), sd['yaw'],
                          name='xong_' + sd['id'])
            xo.visible = False
            gl = self.add(dn_build_seal_glow(), (x, 5.6, z), always=True,
                          name='glow_' + sd['id'])
            self.solid(x - .95, x + .95, z - .85, z + .85, 5.0)
            L = Light((x, 2.0, z + (.9 if sd['yaw'] > 0 else -.9)),
                      (255, 120, 80), .70, 4.2)
            self.lamps.append((L, .70, x))
            self.seals.append(dict(sd, node=nd, vo=xo, glow=gl, light=L,
                                   state='bui', da_xem=False,
                                   bui=np.ones((DN_LAU_NX, DN_LAU_NY), bool)))

    def build_braziers(self):
        bo = dn_build_brazier()
        fl = dn_build_flame()
        for i, (x, z) in enumerate(DN_BRAZ):
            self.add(bo, (x, 0, z))
            self.add(fl, (x, 1.32, z), always=True, name=f'lua{i}')
            self.solid(x - .5, x + .5, z - .5, z + .5, 1.3)
            L = Light((x, 1.9, z), (255, 158, 78), 1.55, 5.4)
            self.lamps.append((L, 1.55, i * 1.7))
        # hai lu lua truoc ngai chay to hon, dat hai ben loi di
        for i, s in enumerate((-1, 1)):
            L = self.lamps[-2 + i][0]
            L.color = np.array((255, 120, 70), np.float32) / 255.0
            L.intensity = 1.95
            L.radius = 7.0
            self.lamps[-2 + i] = (L, 1.95, 4.4 + i)

    def build_items(self):
        ped = dn_build_pedestal()
        for it in DN_ITEMS:
            x, z = it['at']
            if it['kind'] == 'cross':
                self.add(ped, (x, 0, z))
                self.solid(x - .5, x + .5, z - .5, z + .5, 1.0)
                mesh = dn_build_cross()
            elif it['kind'] == 'batt':
                mesh = dn_build_batt()
            else:
                mesh = dn_build_ammo()
            nd = self.add(mesh, (x, it['y'], z), always=True, name='do_' + it['id'])
            self.items.append(dict(it, node=nd, taken=False))

    def build_dress(self):
        """Ghe cau nguyen, nen chay, vai treo - cho den do trong."""
        bench = dn_build_bench()
        for z in (7.0, 4.6, 2.2, -8.0, -10.4):
            for s in (-1, 1):
                self.add(bench, (s * 3.4, 0, z))
                self.solid(s * 3.4 - 1.3, s * 3.4 + 1.3, z - .25, z + .25, .78)
        rng = self.rng
        m = Mesh()
        for _ in range(30):                       # nen chay dang do
            x = rng.uniform(-28, 28)
            z = rng.uniform(-44, 14)
            if abs(x) < 4.5 or abs(x) > DN_GIUA - 1.0:      # cac gian phong de trong
                continue
            h = rng.uniform(.12, .34)
            m.cyl((x, 0, z), .055, h, (206, 198, 176), segs=5, em=.30)
            m.box((x, h + .05, z), (.05, .09, .05), (255, 190, 110), em=2.0)
        self.add(m, always=True)
        for s in (-1, 1):                          # vai do treo tren tuong gian giua
            m = Mesh()
            for i in range(6):
                z = 10.0 - i * 8.0
                m.quad((s * (DN_GIUA - .35), 7.6, z - 1.1), (s * (DN_GIUA - .35), 7.6, z + 1.1),
                       (s * (DN_GIUA - .7), 6.2, z + .9), (s * (DN_GIUA - .7), 6.2, z - .9),
                       (86, 22, 26))
            self.add(m)


# =============================================================================
# 4. CHUA TE
# =============================================================================
DN_SHO = (0.62, 2.72, 0.16)          # goc hai xuc tu lon
DN_NECK = (0.0, 2.72, 0.46)          # goc chum mat, nho ra phia truoc
DN_TENT = [(-.46, 2.70, -.44), (.46, 2.70, -.44),
           (-.62, 2.16, -.40), (.62, 2.16, -.40)]
DN_LEGS = [(math.cos(2 * math.pi * i / 6) * .44, .92,
            math.sin(2 * math.pi * i / 6) * .44) for i in range(6)]


class DnLord:
    """Chua Te. Khong mu nhu con quai chuong 1 - no NHIN, va anh sang hut no den."""

    def __init__(self, nav, home):
        self.nav = nav
        self.body = Node(dn_lord_body())
        self.head = Node(dn_lord_head())
        self.armL = Node(dn_lord_arm(-1))
        self.armR = Node(dn_lord_arm(1))
        self.shadow = Node(dn_lord_shadow())
        self.tents = [Node(dn_lord_tent()) for _ in range(4)]
        self.legs = [Node(dn_lord_leg(i)) for i in range(6)]
        self.nodes = ([self.body, self.head, self.armL, self.armR, self.shadow]
                      + self.tents + self.legs)
        self.home = (float(home[0]), float(home[1]))
        self.pos = np.array([home[0], 0.0, home[1]], np.float32)
        self.yaw = 0.0
        self.state = 'ngu'
        self.target = None
        self.path = None
        self.repath = 0.0
        self.walk = 0.0
        self.sway = 0.0
        self.stun = 0.0
        self.mad = 0.0
        self.fear = 0.0
        self.hits = 0
        self.lean = 0.0
        self.roar_cd = 3.0
        self.seen = False
        self.lost = 0.0

    @property
    def xz(self):
        return (float(self.pos[0]), float(self.pos[2]))

    def dist_to(self, xz):
        return math.hypot(xz[0] - self.pos[0], xz[1] - self.pos[2])

    def wake(self, at, ev):
        if self.state != 'ngu':
            return
        self.state = 'hunt'
        self.target = at
        self.path = None
        self.mad = 6.0
        ev.append(('roar', 1.0))

    def alarm(self, at, mad=0.0):
        """Biet nguoi choi o dau."""
        if self.state in ('ngu', 'chet', 'kich'):
            return
        self.target = (float(at[0]), float(at[1]))
        self.path = None
        self.lost = 0.0
        if mad:
            self.mad = max(self.mad, mad)
        if self.state == 'wander':
            self.state = 'hunt'

    def shot(self, ev):
        if self.state in ('ngu', 'chet', 'kich'):
            return 'none'
        self.hits += 1
        if self.hits % 4 == 0:
            self.stun = max(1.60, DN_LORD_STUN - 0.16 * (self.hits // 4 - 1))
            self.state = 'khuyu'
            ev.append(('roar', .65))
            return 'stun'
        ev.append(('hit', .8))
        return 'hit'

    def scare(self, at):
        """Thanh gia: no khong dam lai gan."""
        if self.state in ('ngu', 'chet', 'kich'):
            return
        self.fear = max(self.fear, 0.95)
        self.target = None
        self.path = None
        self.state = 'so'
        dx, dz = self.pos[0] - at[0], self.pos[2] - at[1]
        d = math.hypot(dx, dz) or 1.0
        self.flee = (float(self.pos[0] + dx / d * 7.0), float(self.pos[2] + dz / d * 7.0))

    def wander_pt(self):
        for _ in range(40):
            i = random.randrange(self.nav.nx)
            j = random.randrange(self.nav.nz)
            if self.nav.g[i, j]:
                return self.nav.world(i, j)
        return self.xz

    def update(self, dt, player_xz, thay, ev):
        """thay = nguoi choi dang bi nhin thay hay khong."""
        if self.state in ('ngu', 'chet'):
            self.sway += dt
            self.sync()
            return
        if self.state == 'kich':                 # dang trong canh dau nhau
            self.sync()
            return
        self.mad = max(0.0, self.mad - dt)
        if self.stun > 0:
            self.stun -= dt
            self.lean += (0.42 - self.lean) * min(1.0, dt * 5)
            if self.stun <= 0:
                self.state = 'hunt'
                self.target = player_xz if thay else self.wander_pt()
                self.path = None
            self.sync()
            return
        if self.fear > 0:
            self.fear -= dt
            if self.fear <= 0:
                self.state = 'hunt'
                self.target = None
                self.path = None

        d_pl = self.dist_to(player_xz)
        if thay:
            self.alarm(player_xz)
            self.state = 'so' if self.fear > 0 else 'hunt'
            self.lost = 0.0
        else:
            self.lost += dt
            if self.lost > 7.0 and self.state == 'hunt':
                self.state = 'wander'
                self.target = None
        if d_pl < 2.6 and self.fear <= 0:         # sat suon thi no biet
            self.alarm(player_xz)
            self.state = 'hunt'

        # --- dich den
        if self.state == 'so':
            self.target = getattr(self, 'flee', self.wander_pt())
        if self.target is None:
            self.target = self.wander_pt()
            self.path = None
        self.repath -= dt
        if self.path is None or self.repath <= 0:
            self.repath = 0.6
            self.path = self.nav.path(self.xz, self.target, budget=9000)

        spd = (DN_LORD_SPD_MAD if self.mad > 0 else DN_LORD_SPD)
        if self.state == 'wander':
            spd = 1.25
        elif self.state == 'so':
            spd = DN_LORD_SPD * 1.15
        moving = False
        if not self.path and d_pl < 3.4 and self.state == 'hunt':
            dx, dz = player_xz[0] - self.pos[0], player_xz[1] - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd > .05:
                self.pos[0] += dx / dd * spd * dt
                self.pos[2] += dz / dd * spd * dt
                self.yaw = math.atan2(dx, dz)
                moving = True
        if self.path:
            tx, tz = self.path[0]
            dx, dz = tx - self.pos[0], tz - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd < .20:
                self.path.pop(0)
                if not self.path:
                    self.target = None
            else:
                self.pos[0] += dx / dd * spd * dt
                self.pos[2] += dz / dd * spd * dt
                moving = True
                want = math.atan2(dx, dz)
                dy = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
                self.yaw += dy * min(1.0, dt * 5.0)
        self.moving = moving
        if moving:
            self.walk += dt * (7.4 if self.mad > 0 else 5.4)
        self.sway += dt
        self.lean += ((-0.13 if moving else 0.0) - self.lean) * min(1.0, dt * 4)
        self.pos[1] = abs(math.sin(self.walk)) * .035 if moving else 0.0

        self.roar_cd -= dt
        if self.roar_cd <= 0:
            self.roar_cd = random.uniform(2.6, 5.2) if self.mad > 0 else random.uniform(6.0, 11.0)
            ev.append(('growl', max(.12, min(1.0, 1.3 - d_pl / 18.0))))
        self.sync()

    def hide(self):
        for nd in self.nodes:
            nd.visible = False

    def sync(self):
        ngoi = (self.state == 'ngu')
        R = rot_y(self.yaw)
        base = self.pos.copy()
        if ngoi:
            base[1] += 1.10                       # dang ngoi tren ngai
        self.body.pos[:] = base
        self.body.yaw = self.yaw
        self.body.pitch = (0.30 if ngoi else self.lean)
        self.shadow.pos[:] = (self.pos[0], 0.0, self.pos[2])
        self.shadow.visible = not ngoi
        hyaw = self.yaw + (0.0 if ngoi else .16 * math.sin(self.sway * 1.1))
        self.head.pos[:] = base + (R @ np.array(DN_NECK, np.float32))
        self.head.yaw = hyaw
        self.head.pitch = (0.44 if ngoi else -0.14)
        amp = (0.70 if self.mad > 0 else 0.46) if getattr(self, 'moving', False) else 0.0
        sw = math.sin(self.walk) * amp
        for nd, sx, mul in ((self.armL, -1, -1.0), (self.armR, 1, 1.0)):
            off = np.array([sx * DN_SHO[0], DN_SHO[1], DN_SHO[2]], np.float32)
            nd.pos[:] = base + (R @ off)
            nd.yaw = self.yaw + sx * .10
            nd.pitch = (0.70 if ngoi else sw * mul * .55 + .08)
        Rh = rot_y(hyaw)
        for i, nd in enumerate(self.tents):
            nd.pos[:] = base + (Rh @ np.array(DN_TENT[i], np.float32))
            nd.yaw = hyaw + .55 * math.sin(self.sway * 2.3 + i * 1.3)
            nd.pitch = .42 * math.sin(self.sway * 1.7 + i * 1.9)
        # chum xuc tu chan: no bo chu khong buoc, nen moi cai nhun lech pha nhau
        for i, nd in enumerate(self.legs):
            off = np.array(DN_LEGS[i], np.float32)
            nd.pos[:] = base + (R @ off)
            nd.pos[1] = base[1] + DN_LEGS[i][1]
            nd.yaw = self.yaw + .30 * math.sin(self.walk * .8 + i * 2.1)
            nd.pitch = (.55 if ngoi else .22 * math.sin(self.walk + i * 1.05))


# --- con quai trong den: nhin vao no thi no dung im, quay di la no tien lai
DN_QUY_SPD = 2.00             # m/giay khi khong ai nhin (nguoi di bo 2.6, chay 4.2) - da chay thu can bang
DN_QUY_SPD_XA = 3.40          # con xa hon DN_QUY_XA thi no luot nhanh hon
DN_QUY_XA = 15.0
DN_QUY_BAT = 1.40             # sat lung hon chung nay ma khong nhin -> bi be co
DN_QUY_H = 4.50               # cao bao nhieu (de tan tu dau xuong chan) - van la con Chua Te cu
DN_NHIN_COS = 0.80            # nhin lech it hon ~37 do so voi tam man hinh la "dang nhin"
DN_NHIN_DU = 1.5              # bi nhin chang chang lau hon chung nay thi luc quay di no chun lai,
DN_QUY_LUI = 2.6              # lui vao bong toi voi toc do nay
DN_LUI_LAU = 1.6              # trong chung nay giay, roi moi tien len lai


class DnQuyHon:
    """Con quai trong den. Ai nhin vao no thi no dung im nhu tuong. Quay di
    la no luot toi gan, sat lung roi thi be co."""

    def __init__(self, nav, home):
        self.nav = nav
        # ngoai hinh giu nguyen con Chua Te cu (than to, chum mat do, xuc tu)
        self.ve = DnLord(nav, home)
        self.ve.state = 'hunt'               # khong ngoi tren ngai: dung han
        self.nodes = self.ve.nodes
        self.body = self.ve.body
        self.head = self.ve.head
        self.shadow = self.ve.shadow
        self.home = (float(home[0]), float(home[1]))
        self.pos = np.array([home[0], 0.0, home[1]], np.float32)
        self.yaw = 0.0
        self.state = 'ngu'                   # ngu / san / tan / chet
        self.path = None
        self.repath = 0.0
        self.da_di = 0.0                     # di duoc bao xa tu lan cuoi bi nhin
        self.mad = 0.0
        self.sway = 0.0
        self.so_t = 0.0
        self.buoc_cd = 0.0
        self.dang_di = False
        self.nhin_lien = 0.0                 # bi nhin lien tuc bao lau roi
        self.lui_t = 0.0
        self.sync()

    @property
    def xz(self):
        return (float(self.pos[0]), float(self.pos[2]))

    def dist_to(self, xz):
        return math.hypot(xz[0] - self.pos[0], xz[1] - self.pos[2])

    def wake(self, at=None, ev=None):
        if self.state == 'ngu':
            self.state = 'san'

    def alarm(self, at, mad=0.0):
        self.wake()

    def shot(self, ev):
        """Ban khong ten tuoi gi: dan xuyen qua nhu ban vao da."""
        ev.append(('hit', .4))
        return None

    def scare(self, at):
        """Thanh gia: day no lui lai mot doan, dung khung vai giay."""
        dx, dz = self.pos[0] - at[0], self.pos[2] - at[1]
        d = math.hypot(dx, dz) or 1.0
        if self.so_t <= 0:
            self.pos[0] += dx / d * 2.5
            self.pos[2] += dz / d * 2.5
            self.path = None
        self.so_t = 2.0
        self.sync()

    def update(self, dt, player_xz, bi_nhin, ev):
        self.dang_di = False
        if self.state != 'san':
            self.sync()
            return
        if self.so_t > 0:
            self.so_t -= dt
            return
        if bi_nhin:                          # dang bi nhin: dung im nhu tuong, xuc tu cung dung
            self.nhin_lien += dt
            self.ve.moving = False
            return
        self.sway += dt
        d_pl = self.dist_to(player_xz)
        # bi nhin thang mat du lau (no ghet bi nhin thay): quay di thi no chun lai, lui vao bong toi
        if self.nhin_lien >= DN_NHIN_DU:
            self.lui_t = DN_LUI_LAU
        self.nhin_lien = 0.0
        if self.lui_t > 0:
            self.lui_t -= dt
            if d_pl > .01:
                bx = self.pos[0] + (self.pos[0] - player_xz[0]) / d_pl * DN_QUY_LUI * dt
                bz = self.pos[2] + (self.pos[2] - player_xz[1]) / d_pl * DN_QUY_LUI * dt
                i, j = self.nav.cell_of(bx, bz)
                if 0 <= i < self.nav.nx and 0 <= j < self.nav.nz and self.nav.g[i, j]:
                    self.pos[0], self.pos[2] = bx, bz
                    self.da_di += DN_QUY_LUI * dt
            self.path = None
            self.sync()
            return
        self.repath -= dt
        if self.path is None or self.repath <= 0:
            self.repath = .5
            self.path = self.nav.path(self.xz, player_xz, budget=9000)
        spd = DN_QUY_SPD_XA if d_pl > DN_QUY_XA else DN_QUY_SPD
        buoc = spd * dt
        if self.path:
            tx, tz = self.path[0]
            dx, dz = tx - self.pos[0], tz - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd < .2:
                self.path.pop(0)
            else:
                self.pos[0] += dx / dd * buoc
                self.pos[2] += dz / dd * buoc
                self.da_di += buoc
                self.dang_di = True
        elif d_pl > .5:
            dx, dz = player_xz[0] - self.pos[0], player_xz[1] - self.pos[2]
            self.pos[0] += dx / d_pl * buoc
            self.pos[2] += dz / d_pl * buoc
            self.da_di += buoc
            self.dang_di = True
        # luon quay mat ve phia nguoi choi
        self.yaw = math.atan2(player_xz[0] - self.pos[0], player_xz[1] - self.pos[2])
        self.buoc_cd -= dt
        if self.dang_di and self.buoc_cd <= 0 and d_pl < 11:
            self.buoc_cd = .62                # tieng da keo le sat sat sau lung
            ev.append(('step', max(.10, .55 - d_pl / 22)))
        self.sync()

    def hide(self):
        for nd in self.nodes:
            nd.visible = False

    def sync(self):
        v = self.ve
        v.pos[:] = self.pos
        v.yaw = self.yaw
        v.moving = self.dang_di
        if self.dang_di:
            v.walk += .034 * 5.4
        v.sway = self.sway
        v.mad = 0.0
        v.lean = -.13 if self.dang_di else 0.0
        v.sync()


# =============================================================================
# 4b. DEN LAM LAI: cua phong + can gat, xac thoi rua, shotgun, ban tho,
#     nhat ki, xuc tu dai, hinh thai kinh di cua con quai
# =============================================================================
DN_COT_DO = (6.6, -23.0)                # cot bi nem vao, do vo vun
DN_MU_HOME = (0.0, -32.9)               # con quai dung day luc minh vao den
DN_KEO_TOI = (0.0, -28.3)               # bi keo toi day, treo lo lung truoc mat no
DN_CHAM_COT = (5.42, 1.0, -24.18)       # dap lung vao cot o day
DN_NGA_O = (3.9, -25.8)                 # roi xuong san o day
DN_MU_SPD = 2.9                         # nguoi di bo 2.6, chay 4.2
DN_MU_SPD_XA = 3.5                      # con xa thi no lao nhanh hon
DN_MU_DAM_R = 1.95                      # sat hon chung nay la bi xuc tu dam
DN_MU_DAM_CD = 1.0                      # moi giay dam mot lan
DN_MU_DAM = 10                          # moi lan mat 10 mau
DN_HP = 100
DN_MU_CHOANG = 3.0                      # choang bao lau
DN_MU_SUNG_LUC = 7                      # sung luc: 7 vien moi choang, shotgun 1 vien
DN_SG_BANG = 2                          # shotgun hai nong
DN_SG_DAN = 6                           # sau vien nam san canh xac
DN_SG_NAP = 1.6
DN_SG_NAP_TIENG = ((0.05, 'nap_ra'), (0.45, 'nap_vao'), (0.70, 'nap_vao'), (0.92, 'nap_len'))
DN_CUA_H = 4.4                          # phien da chan loi vao gian phong
DN_CUA_MO_Y = -(DN_CUA_H + .05)
DN_CUA_VO_LAU = 6.0                     # cua phong thuong bi dap bao lau thi vo
DN_NHAT_KI = (-3.2, -41.3)              # cuon nhat ki nam o duong sau cai ghe
DN_GO_SPD = 0.36                        # luc hien hinh thai kinh di, no tien that cham
DN_GO_XA = 6.6
DN_GO_O = (.5, .815, .40, .085)         # o go chu, dung cho thoai hay hien (ti le man hinh)
DN_GO_MA = 'f491f8386b4a8e468714300417cd15d3f1a7decbfb62ec4dc074d275832ba5b0'
DN_NK_TRANG = [
    "Xin lỗi vì đã quá chủ quan. Em xin lỗi vì em quá yếu đuối. Em xin lỗi vì em "
    "không thể bảo vệ bản thân. Không biết anh đã ra sao, không biết anh đã như thế nào.",
    "Em nhớ anh lắm, em rất nhớ anh. Từ cái lúc em bị bắt đi đấy. Em chỉ mong được "
    "nhìn thấy anh lần cuối.",
    "Nơi đây là nơi nào? Em đã phải vượt qua rất nhiều thử thách, gặp một người đàn ông "
    "to lớn, nhưng hắn lại không cho em về với anh. Em nhớ anh lắm.",
    "", "", "", "", "",
    "Chắc thời gian đã làm anh thay đổi. Nói yêu em đi.",
]
DN_TENT2 = [(-.52, 2.95, -.36), (.52, 2.95, -.36), (-.80, 2.45, -.22),
            (.80, 2.45, -.22), (-.30, 3.15, -.50), (.30, 3.15, -.50)]


def dn_chu_chuan(s):
    """Bo dau, bo khoang trang, bo dau sao: 'Yêu em' -> 'yeuem'."""
    import unicodedata
    s = (s or "").lower().replace('đ', 'd')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ''.join(c for c in s if c.isalnum())


def dn_dung_chu(s):
    import hashlib
    n = dn_chu_chuan(s)
    return n == 'yeuem' or hashlib.sha256(n.encode()).hexdigest() == DN_GO_MA


def dn_build_cua_phong():
    """Phien da chan loi vao gian phong, troi len tu duoi san khi gat can."""
    m = Mesh()
    H = DN_CUA_H
    m.box((0, H / 2, 0), (.46, H, 3.0), (66, 58, 66))
    for i in range(5):
        y = .45 + i * (H - .9) / 4
        m.box((0, y, 0), (.54, .12, 2.86), (46, 40, 48))
    for s in (-1, 1):
        m.box((s * .25, H / 2, 0), (.04, H - .7, .9), (40, 30, 34))
        m.box((s * .27, H * .56, 0), (.03, .46, .46), DN_RUNE, em=.9)
    return m


def dn_build_can_de():
    m = Mesh()
    m.box((0, 0, 0), (.08, .66, .42), (58, 52, 60))
    m.box((0, -.22, 0), (.12, .08, .30), (40, 36, 44))
    m.box((0, .22, 0), (.12, .08, .30), (40, 36, 44))
    return m


def dn_build_can_tay(sx):
    m = Mesh()
    ng_prism(m, (0, 0, 0), (sx * .52, 0, 0), .035, .03, (104, 98, 106), sides=5)
    m.box((sx * .56, 0, 0), (.12, .12, .12), (150, 40, 34), em=.5)
    m.box((0, 0, 0), (.10, .10, .10), (60, 56, 64))
    return m


def dn_build_ban_tho():
    """Ban tho nho cam ba nen nhang."""
    m = Mesh()
    m.box((0, .28, 0), (1.0, .08, .60), (70, 40, 30))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * .42, .12, sz * .22), (.07, .24, .07), (54, 30, 22))
    m.cyl((0, .32, 0), .11, .13, (92, 84, 76), segs=8)
    m.disc((0, .452, 0), .095, (130, 120, 104), segs=8)
    for a in (-.05, 0.0, .05):
        ng_prism(m, (a, .45, 0), (a * 2.2, .80, a * .4), .008, .006, (150, 40, 30), sides=3)
        m.box((a * 2.2, .805, a * .4), (.018, .022, .018), (255, 140, 60), em=3.0)
    m.box((.32, .33, .12), (.12, .01, .09), (196, 170, 90), em=.25)
    m.box((-.30, .33, -.10), (.10, .01, .08), (196, 170, 90), em=.25)
    return m


def dn_build_xac():
    """Cai xac thoi rua. Dung o tu the nam ngua; nam sap thi xoay rot_z(pi)."""
    m = Mesh()
    DA, DA_D = (104, 108, 84), (70, 72, 54)
    AO, XUONG = (50, 44, 40), (206, 198, 174)
    m.box((0, 0, 0), (.44, .22, .62), AO)                         # than
    m.box((0, .115, -.12), (.30, .02, .30), DA_D)                 # nguc ho ra
    for i in range(4):                                            # suon lo ra
        m.box((0, .128, -.24 + i * .075), (.30, .018, .025), XUONG, em=.15)
    m.box((0, .125, .14), (.24, .02, .14), (90, 30, 26))         # bung thoi
    m.box((0, .02, -.45), (.20, .19, .22), DA)                    # dau
    for s in (-1, 1):
        m.box((s * .05, .115, -.48), (.05, .02, .045), (12, 8, 8))   # hoc mat
    m.box((0, .113, -.40), (.09, .02, .05), (20, 10, 10))        # mieng ha
    for i in range(4):
        m.box((-.03 + i * .02, .121, -.385), (.012, .012, .012), XUONG)
    m.box((0, -.07, -.46), (.23, .08, .25), (30, 24, 22))        # toc bet phia sau
    for s in (-1, 1):
        m.box((s * .29, 0, -.05), (.10, .10, .52), AO)            # canh tay ao
        m.box((s * .29, 0, .30), (.08, .08, .20), DA)             # cang tay
        m.box((s * .29, -.01, .45), (.09, .05, .10), DA_D)        # ban tay
        m.box((s * .12, -.02, .62), (.16, .16, .62), (44, 40, 46))   # chan
        m.box((s * .12, -.02, .97), (.12, .14, .14), (36, 30, 28))
    m.box((.06, -.118, -.05), (.18, .02, .20), (60, 70, 40))     # moc tren lung
    m.box((-.10, -.118, .12), (.12, .02, .12), (78, 20, 22))
    return m


def dn_build_sg_dat():
    """Khau shotgun hai nong nam duoi dat (bang o phia +z)."""
    m = Mesh()
    GO_, THEP = (96, 62, 38), (58, 58, 64)
    m.box((0, .035, .36), (.07, .07, .30), GO_, em=.25)
    m.box((0, .040, .12), (.075, .08, .18), THEP, em=.25)
    m.box((0, .030, -.06), (.06, .05, .20), GO_, em=.25)
    for s in (-1, 1):
        m.box((s * .017, .055, -.30), (.03, .03, .55), THEP, em=.3)
    return m


def dn_build_dan_sg():
    """Sau vien dan shotgun vo do, de bac."""
    m = Mesh()
    for i in range(6):
        x, z = (i % 3) * .07, (i // 3) * .11
        m.box((x, .024, z), (.046, .046, .075), (176, 34, 30), em=.4)
        m.box((x, .024, z + .046), (.048, .048, .02), (200, 170, 80), em=.5)
    return m


def dn_build_nhat_ki():
    m = Mesh()
    m.box((0, .025, 0), (.24, .045, .32), (88, 34, 30), em=.25)
    m.box((.004, .026, 0), (.225, .036, .30), (214, 200, 170), em=.3)
    m.box((-.118, .026, 0), (.012, .05, .32), (60, 22, 20), em=.2)
    m.box((0, .049, 0), (.24, .006, .32), (96, 38, 32), em=.25)
    return m


def dn_build_goc_cot(r=.92):
    """Goc cot con lai sau khi do."""
    m = Mesh()
    m.box((0, .22, 0), (r * 2.5, .44, r * 2.5), DN_STONE_D)
    m.box((0, .52, 0), (r * 2.1, .22, r * 2.1), DN_STONE)
    m.cyl((0, .62, 0), r, .75, DN_STONE, segs=6)
    rng = random.Random(8)
    for i in range(6):
        a = i * math.pi / 3
        m.box((math.cos(a) * r * .55, 1.45 + rng.uniform(0, .3), math.sin(a) * r * .55),
              (.55, .45 + rng.uniform(0, .45), .55), DN_STONE_L)
    return m


def dn_build_manh(seed, k=1.0, col=DN_STONE):
    rng = random.Random(seed)
    m = Mesh()
    m.box((0, 0, 0), (rng.uniform(.4, .8) * k, rng.uniform(.3, .6) * k,
                      rng.uniform(.4, .8) * k), col)
    q = rng.uniform(.2, .4) * k
    m.box((rng.uniform(-.15, .15) * k, rng.uniform(.1, .22) * k, rng.uniform(-.15, .15) * k),
          (q, q, q), DN_STONE_L if col == DN_STONE else col)
    return m


def dn_build_giot():
    m = Mesh()
    m.box((0, 0, 0), (.06, .06, .06), DN_BLOOD_W, em=.55)
    return m


def dn_build_tia_lua():
    """Tia lua khi dan dap vao than no."""
    m = Mesh()
    for (a, b) in (((-.22, 0, 0), (.22, 0, 0)), ((0, -.22, 0), (0, .22, 0)),
                   ((-.15, -.15, 0), (.15, .15, 0)), ((-.15, .15, 0), (.15, -.15, 0))):
        ng_prism(m, a, b, .018, .018, (255, 236, 160), em=3.0, sides=3)
    return m


def dn_xt_doan(r0, r1):
    """Mot khuc xuc tu dai, tu (0,0,0) toi (0,0,-1)."""
    m = Mesh()
    ng_prism(m, (0, 0, 0), (0, 0, -1), r0, r1, DN_FLESH, sides=6)
    m.box((0, r0 * .85, -.5), (r0 * .7, r0 * .45, .16), DN_BLOOD_W, em=.3)
    return m


def dn_vm_shotgun(side=1):
    """Tay cam shotgun hai nong."""
    m = Mesh()
    x = DN_VM_X * side
    ng_forearm(m, x, -.226, -.355)
    m.box((x, -.212, -.487), (.106, .116, .120), NG_SKIN, em=DN_EM_VM)
    GO_, THEP = (112, 74, 46), (64, 64, 72)
    m.box((x, -.205, -.40), (.07, .09, .26), GO_, em=DN_EM_VM * .8)
    m.box((x, -.172, -.56), (.08, .085, .16), THEP, em=DN_EM_VM * .8)
    m.box((x, -.192, -.70), (.075, .06, .18), GO_, em=DN_EM_VM * .8)
    for s in (-1, 1):
        m.box((x + s * .019, -.146, -.82), (.034, .034, .52), THEP, em=DN_EM_VM * .8)
    m.box((x, -.126, -1.06), (.012, .02, .02), (150, 150, 156), em=DN_EM_VM)
    return m


def dn_vm_sg_chop(side=1):
    m = Mesh()
    x, y, z = DN_VM_X * side, -.146, -1.10
    for r, c in ((.05, (255, 236, 160)), (.095, (255, 150, 50))):
        m.quad((x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z),
               c, em=2.2)
    m.box((x, y, z - .06), (.06, .06, .12), (255, 206, 110), em=2.0)
    return m


def dn_mu_toc():
    """Mai toc den dai ru xuong."""
    m = Mesh()
    rng = random.Random(41)
    for i in range(34):
        a = -2.3 + 4.6 * i / 33
        x0, z0 = math.sin(a) * .44, math.cos(a) * .40 + .46
        y0 = 3.42 + rng.uniform(-.05, .05)
        dai = rng.uniform(1.4, 2.4) if abs(a) > .55 else rng.uniform(.25, .45)
        x1 = x0 * 1.3 + rng.uniform(-.08, .08)
        z1 = z0 + (.14 if abs(a) < 1.3 else 0.0)
        ng_prism(m, (x0, y0, z0), (x1, y0 - dai, z1), .036, .012, (16, 12, 14), sides=3)
    m.box((0, 3.40, .40), (.86, .20, .76), (14, 10, 12))
    return m


def dn_mu_mat():
    """Khuon mat dan ba trang bech, mieng xe toac doc xuong."""
    m = Mesh()
    T, T_D = (214, 208, 196), (170, 162, 150)
    z = .97
    m.box((0, 3.06, z), (.46, .42, .10), T, em=.25)
    m.box((0, 2.75, z - .01), (.36, .24, .10), T_D, em=.2)
    for s in (-1, 1):
        m.box((s * .11, 3.01, z + .055), (.12, .14, .02), (6, 4, 6))
        m.box((s * .11, 3.01, z + .068), (.026, .026, .01), (255, 40, 30), em=3.2)
        m.box((s * .11, 2.80, z + .058), (.022, .27, .01), DN_BLOOD_W, em=.6)
    m.box((0, 2.42, z + .03), (.18, .64, .06), (10, 2, 4))
    for i in range(7):
        y = 2.68 - i * .085
        for s in (-1, 1):
            ng_prism(m, (s * .10, y, z + .06), (s * .035, y - .03, z + .075),
                     .018, .004, (236, 226, 204), sides=3)
    m.box((0, 2.05, z - .02), (.26, .12, .12), T_D, em=.2)
    return m


def dn_mu_bung():
    """Cai mieng doc doc giua nguc, rang lom chom."""
    m = Mesh()
    z = .95
    m.box((0, 1.95, z - .04), (.34, .80, .06), (120, 10, 16), em=.9)
    for s in (-1, 1):
        m.box((s * .21, 1.95, z), (.10, .86, .10), DN_FLESH_D)
        for i in range(8):
            y = 1.6 + i * .1
            ng_prism(m, (s * .17, y, z + .04), (s * .03, y - .02, z + .08),
                     .02, .004, (232, 222, 196), sides=3)
    return m


def dn_mu_cut():
    """Cho dau vua no tung: thit dap nat, mau."""
    m = Mesh()
    rng = random.Random(77)
    m.box((0, 2.80, .30), (.62, .16, .52), DN_GORE, em=.35)
    for i in range(9):
        m.box((rng.uniform(-.25, .25), 2.9 + rng.uniform(0, .18), .3 + rng.uniform(-.2, .2)),
              (.09, rng.uniform(.08, .22), .09), DN_BLOOD_W if i % 2 else DN_FLESH, em=.4)
    m.box((.05, 2.95, .32), (.08, .1, .08), (226, 214, 190))
    return m


class DnMu:
    """Con quai trong den, lam lai: duoi theo nguoi choi, xuc tu dam, dan
    ban vao chi nghe coong coong nhu dap vao thep."""

    def __init__(self, nav, home):
        self.nav = nav
        self.ve = DnLord(nav, home)
        self.ve.state = 'hunt'
        self.toc = Node(dn_mu_toc())
        self.mat = Node(dn_mu_mat())
        self.bung = Node(dn_mu_bung())
        self.cut = Node(dn_mu_cut())
        tm = _scale_mesh(dn_lord_tent(), 1.7)
        self.tent2 = [Node(tm) for _ in DN_TENT2]
        self.kd = [self.toc, self.mat, self.bung] + self.tent2
        for nd in self.kd + [self.cut]:
            nd.visible = False
        self.nodes = self.ve.nodes + self.kd + [self.cut]
        self.body, self.head, self.shadow = self.ve.body, self.ve.head, self.ve.shadow
        self.home = (float(home[0]), float(home[1]))
        self.pos = np.array([home[0], 0.0, home[1]], np.float32)
        self.yaw = 0.0
        self.state = 'dung'            # dung / san / dap / choang / im / chet
        self.path = None
        self.repath = 0.0
        self.sway = 0.0
        self.dang_di = False
        self.buoc_cd = 0.0
        self.choang = 0.0
        self.trung = 0
        self.lean = 0.0
        self.kinh_di = False
        self.mat_dau = False
        self.nga = 0.0
        self.sync()

    @property
    def xz(self):
        return (float(self.pos[0]), float(self.pos[2]))

    def dist_to(self, xz):
        return math.hypot(xz[0] - self.pos[0], xz[1] - self.pos[2])

    def wake(self, *a, **k):
        if self.state == 'dung':
            self.state = 'san'

    def alarm(self, *a, **k):
        pass

    def scare(self, *a, **k):
        pass

    def hide(self):
        for nd in self.nodes:
            nd.visible = False

    def shot(self, ev, manh=False):
        """Dan dap vao nghe coong. Shotgun mot phat la choang, sung luc
        bay phat moi choang."""
        ev.append(('cong', 1.0 if manh else .75))
        if self.state in ('chet', 'im', 'choang'):
            return 'cong'
        self.trung += DN_MU_SUNG_LUC if manh else 1
        if self.trung >= DN_MU_SUNG_LUC:
            self.trung = 0
            self.state = 'choang'
            self.choang = DN_MU_CHOANG
            self.path = None
            ev.append(('roar', .8))
            return 'choang'
        return 'cong'

    def quay_ve(self, xz, dt, toc=5.0):
        want = math.atan2(xz[0] - self.pos[0], xz[1] - self.pos[2])
        dy = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += dy * min(1.0, dt * toc)

    def di_toi(self, dich, dt, spd):
        """Theo luoi tim duong toi dich. True neu da toi."""
        if self.dist_to(dich) < .35:
            self.path = None
            return True
        self.repath -= dt
        if self.path is None or self.repath <= 0:
            self.repath = .45
            self.path = self.nav.path(self.xz, dich, budget=7000)
        buoc = spd * dt
        if self.path:
            tx, tz = self.path[0]
            dx, dz = tx - self.pos[0], tz - self.pos[2]
            dd = math.hypot(dx, dz)
            if dd < .2:
                self.path.pop(0)
            else:
                b = min(buoc, dd)
                self.pos[0] += dx / dd * b
                self.pos[2] += dz / dd * b
                self.dang_di = True
                self.quay_ve((tx, tz), dt)
        return False

    def sync(self):
        v = self.ve
        v.pos[:] = self.pos
        v.yaw = self.yaw
        v.moving = self.dang_di
        if self.dang_di:
            v.walk += .034 * 6.2
        v.sway = self.sway
        v.mad = 1.0 if self.kinh_di else 0.0
        v.lean = self.lean
        v.sync()
        R = rot_y(self.yaw)
        base = self.pos.copy()
        Rh = rot_y(v.head.yaw)
        co = np.array(DN_NECK, np.float32)
        for nd in (self.toc, self.mat):
            nd.pos[:] = base + R @ co - Rh @ co
            nd.Rm = Rh
            nd.visible = self.kinh_di and not self.mat_dau
        self.bung.pos[:] = base
        self.bung.Rm = R
        self.bung.visible = self.kinh_di
        self.cut.pos[:] = base
        self.cut.Rm = R
        self.cut.visible = self.mat_dau
        v.head.visible = not self.mat_dau
        dung = self.state == 'im'
        for i, nd in enumerate(self.tent2):
            off = np.array(DN_TENT2[i], np.float32)
            nd.pos[:] = base + R @ off
            s = 0.0 if dung else self.sway
            nd.Rm = (rot_y(self.yaw + (-.5 if off[0] < 0 else .5) + .6 * math.sin(s * 2.1 + i * 1.7))
                     @ rot_x(-.35 + .5 * math.sin(s * 1.6 + i * 2.3)))
            nd.visible = self.kinh_di
        for nd in v.tents:
            if dung:
                nd.yaw = self.yaw
        if self.nga > 0:
            self._nga()

    def _nga(self):
        """Nga ngua ra sau quanh goc chan."""
        Rf = rot_y(self.yaw) @ rot_x(-1.45 * ng_smooth(self.nga)) @ rot_y(-self.yaw)
        pv = np.array([self.pos[0], 0.0, self.pos[2]], np.float32)
        for nd in self.nodes:
            if nd is self.shadow:
                continue
            M = getattr(nd, 'Rm', None)
            if M is None or nd in self.ve.nodes:
                M = rot_y(nd.yaw) @ rot_x(nd.pitch) if nd.pitch else rot_y(nd.yaw)
            nd.Rm = (Rf @ M).astype(np.float32)
            nd.pos[:] = pv + Rf @ (nd.pos - pv)


# =============================================================================
# 4c. KI UC CUA CON QUAI: doi nam nu o cong vien, tang qua, ngam hoang hon,
#     le cuoi, bi bat coc, phong giam, nghi le moc mat. Game tu quay camera,
#     rieng doan cuoi nguoi choi dieu khien chang trai cam gay sat.
KU_DA = (214, 170, 134)
KU_DA_T = (186, 140, 106)
KU_TOC = (30, 26, 28)
KU_HIP = .86                  # hong cach dat
KU_THAN = .60                 # hong -> co
KU_VAI = (.25, .53)           # khop vai so voi hong
KU_DUI = .44
KU_TAY = .58
KU_DOI = .58                  # khoang cach hai nguoi khi nam tay nhau
KU_MAT = 1.62                 # tam mat nguoi choi trong ki uc

# ao, quan cho khach du le cuoi
KU_AO_KHACH = [(86, 108, 150), (150, 92, 98), (96, 130, 104), (170, 150, 112),
               (120, 104, 150), (64, 66, 74), (182, 174, 160), (138, 80, 62),
               (90, 118, 128), (160, 120, 140)]
KU_QUAN_KHACH = [(48, 50, 60), (60, 56, 50), (36, 38, 46), (84, 80, 74)]
KU_TOC_KHACH = [(30, 26, 28), (60, 42, 30), (24, 22, 24), (96, 92, 90), (78, 56, 36)]

# cac canh ki uc: (ten, thoi gian). Canh 'danh' la nguoi choi dieu khien.
KU_CANH = [('cv_di', 13.0), ('cv_qua', 13.5), ('hoang_hon', 11.5), ('le_cuoi', 15.0),
           ('duong', 17.0), ('giam', 25.0), ('nghi_le', 10.0)]
KU_DANH_LAU = 26.0            # danh nhau toi da chung nay giay thi bi vay kin
KU_DANH_TRUNG = 10            # hoac bi dam chung nay cu
KU_GAY_CD = .50
KU_GAY_TAM = 2.15
KU_AC_SPD = 2.0
KU_AC_MAX = 14


def ku_nhin(eye, at):
    dx, dy, dz = at[0] - eye[0], at[1] - eye[1], at[2] - eye[2]
    return math.atan2(-dx, -dz), math.atan2(dy, math.hypot(dx, dz))


def ku_huong(dx, dz):
    """yaw de mat nguoi nhin theo huong (dx, dz)."""
    return math.atan2(-dx, -dz)


def ku_e(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ku_lerp(a, b, k):
    return a + (b - a) * k


def ku_build_nguoi(kieu, seed=0):
    """Mesh tung khop cua mot nguoi. Mat quay ve -z. Moi mesh goc o khop."""
    r = random.Random(seed * 7 + 3)
    da, toc = KU_DA, KU_TOC
    ao, quan, giay = (222, 220, 212), (58, 64, 86), (42, 36, 34)
    vay = None            # vay ngan
    dai = None            # ao dai toi dat (vay cuoi, ao chung)
    toc_dai = False
    mat_na = False
    mu = None
    if kieu == 'nam':
        ao, quan = (226, 224, 214), (58, 66, 92)
    elif kieu == 'nu':
        ao, vay, toc_dai, giay = (236, 214, 208), (192, 70, 86), True, (150, 60, 64)
        toc = (44, 30, 26)
    elif kieu == 'chu_re':
        ao, quan, giay = (36, 36, 44), (32, 32, 40), (20, 20, 22)
    elif kieu == 'co_dau':
        ao, dai, toc_dai, giay = (248, 246, 240), (246, 244, 236), True, (230, 226, 220)
        toc = (44, 30, 26)
    elif kieu == 'cha':
        ao, dai, quan, toc = (30, 28, 32), (30, 28, 32), (30, 28, 32), (150, 148, 146)
    elif kieu == 'khach':
        ao = r.choice(KU_AO_KHACH)
        quan = r.choice(KU_QUAN_KHACH)
        toc = r.choice(KU_TOC_KHACH)
        if r.random() < .45:
            vay = tuple(max(0, c - 30) for c in r.choice(KU_AO_KHACH))
            toc_dai = True
    elif kieu == 'ac':
        ao = (46 + r.randint(-6, 6), 42 + r.randint(-6, 6), 40 + r.randint(-4, 4))
        quan, giay, mat_na = (32, 30, 32), (24, 22, 22), True
    elif kieu == 'gac':
        ao, quan, mu = (82, 76, 58), (52, 50, 40), (60, 56, 42)
    m = {}
    # --- than (goc o hong)
    t = Mesh()
    rong = .36 if toc_dai else .42
    t.box((0, .30, 0), (rong, .58, .23), ao)
    if dai is None:
        t.box((0, .02, 0), (rong + .01, .07, .24), quan if vay is None else vay)
    if vay is not None:
        t.box((0, -.13, -.04), (.46, .32, .27), vay)
    if dai is not None:
        t.box((0, -.16, 0), (.50, .40, .38), dai)
        t.box((0, -.58, 0), (.64, .48, .52), dai)
    zf = -.117
    if kieu == 'chu_re':                     # ao so mi trang + ca vat
        t.quad((-.07, .58, zf), (.07, .58, zf), (0, .30, zf), (0, .30, zf), (236, 234, 230))
        t.box((0, .46, zf - .005), (.04, .22, .01), (150, 30, 40))
        t.box((.14, .50, zf - .005), (.05, .05, .01), (240, 240, 236), em=.3)
    if kieu == 'cha':                        # co ao trang + day deo
        t.box((0, .57, -.005), (.16, .05, .24), (236, 236, 232))
        t.box((0, .25, zf - .006), (.07, .5, .01), (150, 30, 36))
    if kieu == 'co_dau':
        t.box((0, .40, zf - .004), (.30, .05, .01), (230, 220, 196))
    if kieu == 'gac':
        t.box((.16, .02, -.04), (.06, .10, .06), (120, 110, 80))
    m['than'] = t
    # --- dau (goc o chan co)
    d = Mesh()
    d.box((0, .04, 0), (.11, .10, .11), da)
    if mat_na:
        d.box((0, .21, 0), (.235, .28, .235), (34, 32, 34))
    else:
        d.box((0, .21, 0), (.23, .27, .23), da)
        d.box((0, .35, .005), (.245, .065, .245), toc)
        d.box((0, .25, .06), (.245, .20, .12), toc)
    if toc_dai and not mat_na:
        d.box((0, .10, .085), (.27, .44, .11), toc)
        for s in (-1, 1):
            d.box((s * .124, .16, .02), (.03, .30, .18), toc)
        d.box((0, .31, -.112), (.22, .05, .02), toc)
    if mu is not None:
        d.box((0, .375, 0), (.26, .07, .26), mu)
        d.box((0, .35, -.16), (.22, .02, .10), mu)
    if kieu == 'co_dau':                     # khan voan
        d.box((0, .02, .16), (.32, .62, .03), (246, 246, 244), em=.15)
        d.box((0, .37, .05), (.28, .04, .22), (246, 246, 244), em=.15)
        d.box((.11, .34, -.06), (.05, .05, .05), (226, 160, 170))
    zf = -.118

    def phang(x, y, w, h, c, z=zf):
        d.quad((x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z),
               (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z), c)

    if mat_na:
        phang(0, .232, .17, .05, da)
        phang(-.045, .232, .04, .026, (20, 18, 20), zf - .002)
        phang(.045, .232, .04, .026, (20, 18, 20), zf - .002)
    else:
        phang(-.052, .232, .046, .030, (26, 22, 26))
        phang(.052, .232, .046, .030, (26, 22, 26))
        phang(-.054, .276, .058, .013, toc)
        phang(.054, .276, .058, .013, toc)
        phang(0, .126, .07, .014, (176, 76, 84) if toc_dai else (128, 70, 68))
    m['dau'] = d
    # --- tay (goc o vai, chi xuong duoi)
    a = Mesh()
    a.box((0, -.25, 0), (.11, .50, .12), ao)
    a.box((0, -.55, -.005), (.09, .11, .11), da)
    m['tay'] = a
    # --- dui (goc o khop hong) va cang chan (goc o dau goi)
    chan = da if (vay is not None or dai is not None) else quan
    u = Mesh()
    u.box((0, -.22, 0), (.15 if chan is da else .16, .44, .17), chan)
    m['dui'] = u
    c = Mesh()
    c.box((0, -.19, 0), (.13 if chan is da else .15, .38, .15), chan)
    c.box((0, -.405, -.045), (.15, .07, .25), giay)
    m['cang'] = c
    return m


class KuNguoi:
    """Nguoi trong ki uc: than, dau, hai tay, dui va cang chan quay duoc."""

    def __init__(self, kieu, seed=0, cao=1.0, pos=(0, 0, 0), yaw=0.0):
        m = ku_build_nguoi(kieu, seed)
        self.kieu = kieu
        self.n = {'than': Node(m['than']), 'dau': Node(m['dau']),
                  'tayL': Node(m['tay']), 'tayR': Node(m['tay']),
                  'duiL': Node(m['dui']), 'duiR': Node(m['dui']),
                  'cangL': Node(m['cang']), 'cangR': Node(m['cang'])}
        self.nodes = list(self.n.values())
        self.c = float(cao)
        self.pos = np.array(pos, np.float32)
        self.yaw = float(yaw)
        self.visible = True
        self.tu_the()
        self.buoc = random.Random(seed).uniform(0, 6.3)
        self.di = 0.0
        self._tay = {}
        self.sync()

    def tu_the(self):
        """Ve dang dung thang binh thuong."""
        self.nga = 0.0            # >0 ngua ra sau, <0 chui ve truoc (quanh goc chan)
        self.nghieng = 0.0
        self.y = 0.0
        self.than_x = self.than_z = 0.0
        self.dau_x = self.dau_y = self.dau_z = 0.0
        self.tay = {'L': [0.0, 0.0, .06], 'R': [0.0, 0.0, .06]}
        self.dui = {'L': 0.0, 'R': 0.0}
        self.cang = {'L': 0.0, 'R': 0.0}
        self.ngoi = 0.0
        self.quy = 0.0
        self.tay_huong = {'L': None, 'R': None}
        self.vung_tay = True

    def xz(self):
        return float(self.pos[0]), float(self.pos[2])

    def huong_ve(self, x, z, dt=None, toc=6.0):
        want = ku_huong(x - self.pos[0], z - self.pos[2])
        if dt is None:
            self.yaw = want
            return
        dy = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += dy * min(1.0, dt * toc)

    def sync(self):
        for nd in self.nodes:
            nd.visible = self.visible
        if not self.visible:
            return
        c = self.c
        a = self.di
        w = self.buoc
        sw = math.sin(w) * .55 * a
        bob = abs(math.cos(w)) * .035 * min(1.0, a)
        ngoi = self.ngoi
        quy = self.quy
        y_off = self.y - ngoi * (KU_HIP * c - .52) - quy * (KU_HIP * c - .50)
        Rr = rot_y(self.yaw) @ rot_x(self.nga) @ rot_z(self.nghieng)
        P = self.pos + np.array([0.0, y_off, 0.0], np.float32)
        hip = np.array([0.0, KU_HIP * c + bob, 0.0], np.float32)
        Rt = rot_x(self.than_x - quy * .12) @ rot_z(self.than_z)

        def dat(nd, p, R):
            nd.pos[:] = P + Rr @ p
            nd.Rm = (Rr @ R * c).astype(np.float32)

        dat(self.n['than'], hip, Rt)
        co = hip + Rt @ np.array([0.0, KU_THAN * c, 0.0], np.float32)
        self._co = P + Rr @ co
        Rd = Rt @ rot_y(self.dau_y) @ rot_x(self.dau_x) @ rot_z(self.dau_z)
        dat(self.n['dau'], co, Rd)
        self._dau = P + Rr @ (co + Rd @ np.array([0, .21 * c, 0], np.float32))
        for s, k in ((-1, 'L'), (1, 'R')):
            vai = hip + Rt @ np.array([s * KU_VAI[0] * c, KU_VAI[1] * c, 0.0], np.float32)
            nd = self.n['tay' + k]
            tx, ty, tz = self.tay[k]
            vung = (sw if k == 'L' else -sw) * .9 if self.vung_tay else 0.0
            h = self.tay_huong[k]
            if h is not None:
                Ra_w = huong_toi(h) @ rot_x(math.pi / 2)
                nd.pos[:] = P + Rr @ vai
                nd.Rm = (Ra_w * c).astype(np.float32)
                self._tay[k] = (nd.pos.copy(), Ra_w)
            else:
                Ra = Rt @ rot_y(ty) @ rot_x(tx + vung) @ rot_z(s * tz)
                dat(nd, vai, Ra)
                self._tay[k] = (nd.pos.copy(), Rr @ Ra)
            du = self.dui[k] + (sw if k == 'R' else -sw) + ngoi * math.pi / 2 + quy * .15
            ca = self.cang[k] - max(0.0, math.sin(w + (0 if k == 'R' else math.pi))) * .7 * a \
                - ngoi * math.pi / 2 - quy * 1.72
            hj = np.array([s * .11 * c, KU_HIP * c + bob, 0.0], np.float32)
            R1 = rot_x(du)
            dat(self.n['dui' + k], hj, R1)
            goi = hj + R1 @ np.array([0.0, -KU_DUI * c, 0.0], np.float32)
            dat(self.n['cang' + k], goi, R1 @ rot_x(ca))

    def ban_tay(self, k, d=None):
        """Vi tri ban tay k ('L'/'R') ngoai the gioi."""
        p, R = self._tay[k]
        d = KU_TAY if d is None else d
        return p + R @ np.array([0.0, -d * self.c, 0.0], np.float32)

    def dau(self):
        return self._dau

    def tay_toi(self, k, dich):
        """Chia canh tay k thang toi diem dich."""
        p, _ = self._tay[k]
        self.tay_huong[k] = np.asarray(dich, np.float32) - p

    def buoc_di(self, dt, toc=1.0):
        self.di = min(1.0, self.di + dt * 4) if toc > 0 else max(0.0, self.di - dt * 4)
        self.buoc += dt * (5.2 * max(toc, .3))


# ------------------------------------------------------------- do vat ki uc
def ku_build_qua(col, no):
    m = Mesh()
    m.box((0, 0, 0), (.20, .14, .16), col)
    m.box((0, 0, 0), (.21, .145, .03), no)
    m.box((0, 0, 0), (.03, .145, .17), no)
    m.box((-.03, .09, 0), (.06, .04, .03), no)
    m.box((.03, .09, 0), (.06, .04, .03), no)
    return m


def ku_build_chia_chum():
    """Chum chia khoa dong: vong to + 4 chia, hoi phat sang cho de thay."""
    m = Mesh()
    DONG = (250, 236, 170)
    m.box((0, 0, 0), (.13, .018, .018), DONG, em=.55)
    m.box((0, 0, 0), (.018, .018, .13), DONG, em=.55)
    m.box((0, 0, 0), (.10, .02, .10), (200, 170, 90), em=.45)
    for i, a in enumerate((-.75, -.25, .25, .75)):
        x = math.sin(a) * .06
        m.box((x, -.09, 0), (.022, .15, .016), DONG, em=.9)
        m.box((x + .016, -.15, 0), (.022, .025, .016), DONG, em=.9)
    return m


def ku_build_gay_vm():
    """Tay phai cam gay sat (goc o nam tay)."""
    m = Mesh()
    m.box((0, 0, 0), (.08, .09, .085), KU_DA, em=.30)                  # nam tay
    m.box((0, .36, 0), (.034, .92, .034), (92, 94, 104), em=.30)       # gay sat
    m.box((-.018, .36, 0), (.004, .88, .02), (170, 172, 182), em=.45)
    m.box((0, -.09, 0), (.045, .05, .045), (60, 62, 68), em=.2)
    return m


def ku_build_tay_moc():
    """Ban tay ten ac thoc vao mat: 2 ngon chia ra."""
    m = Mesh()
    m.box((0, 0, 0), (.10, .10, .05), KU_DA_T)
    for s in (-1, 1):
        m.box((s * .025, .085, 0), (.022, .10, .024), KU_DA)
        m.box((s * .025, .14, 0), (.020, .02, .022), (222, 190, 170))
    m.box((-.06, .03, 0), (.02, .06, .022), KU_DA)
    return m


def ku_build_gan():
    m = Mesh()
    m.box((-.05, 0, 0), (.16, .07, .11), (104, 34, 30), em=.4)
    m.box((.07, -.005, 0), (.10, .055, .09), (92, 28, 26), em=.4)
    m.box((0, .03, -.02), (.08, .02, .05), (132, 52, 46), em=.5)
    return m


def ku_cay(m, x, z, h, r, seed=0):
    rr = random.Random(seed)
    m.box((x, h * .3, z), (.26, h * .6, .26), (86, 64, 46))
    for i in range(2):
        s = (1.0 - i * .3) * r
        g = rr.randint(-10, 10)
        m.box((x + rr.uniform(-.2, .2), h * .55 + i * h * .2, z + rr.uniform(-.2, .2)),
              (s * 2, h * .28, s * 2), (62 + g, 112 + g, 58 + g // 2))


def ku_ghe(m, x, z, yaw=0.0):
    g = Mesh()
    go, sat = (132, 92, 58), (54, 52, 50)
    for i in range(3):
        g.box((0, .45, -.16 + i * .14), (1.6, .04, .11), go)
    for i in range(2):
        g.box((0, .70 + i * .16, .26), (1.6, .10, .04), go)
    for s in (-1, 1):
        g.box((s * .70, .22, 0), (.06, .44, .46), sat)
        g.box((s * .70, .62, .26), (.05, .40, .05), sat)
    m.extend(g, (x, 0, z), yaw)


def ku_den_cot(m, x, z, h=3.2, em=1.0):
    m.box((x, h / 2, z), (.10, h, .10), (40, 40, 44))
    m.box((x, h + .1, z), (.32, .26, .32), (250, 226, 160), em=em)
    m.box((x, h + .27, z), (.38, .06, .38), (36, 36, 40))


def ku_san(m, x0, x1, z0, z1, col, n=8, y=0.0, col2=None):
    """Mat san chia luoi de suong mu chuyen muot."""
    nx = max(1, int((x1 - x0) / n))
    nz = max(1, int((z1 - z0) / n))
    m.grid_quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), col, nx, nz, checker=col2)


# ------------------------------------------------------------- tung canh
def ku_build_cong_vien():
    m = Mesh()
    ku_san(m, -40, 40, -40, 40, (92, 132, 70), 8, col2=(98, 138, 74))
    ku_san(m, -40, 40, -1.3, 1.3, (196, 178, 140), 4, y=.01)
    m.box((0, .03, -1.35), (80, .06, .08), (150, 140, 120))
    m.box((0, .03, 1.35), (80, .06, .08), (150, 140, 120))
    r = random.Random(11)
    for i in range(28):
        x = r.uniform(-34, 34)
        z = r.uniform(3.0, 30) * r.choice((-1, 1))
        if abs(x - 8) < 3 and abs(z) < 5:
            continue
        ku_cay(m, x, z, r.uniform(3.2, 5.4), r.uniform(.9, 1.5), i)
    ku_cay(m, 8.0, -3.6, 6.0, 1.8, 99)            # cay to canh cho tang qua
    for x in (-14, -4, 14, 22):
        ku_ghe(m, x, -2.1, math.pi)
    for x in (-9, 3, 18):
        ku_ghe(m, x, 2.1, 0.0)
    for x in range(-30, 34, 9):
        ku_den_cot(m, x, -1.9 if (x // 9) % 2 else 1.9, 3.2, em=.5)
    for i in range(9):                           # bon hoa
        x, z = r.uniform(-24, 24), r.uniform(1.8, 4) * r.choice((-1, 1))
        for k in range(3):
            m.box((x + r.uniform(-.5, .5), .12, z + r.uniform(-.3, .3)), (.14, .16, .14),
                  r.choice([(220, 90, 110), (240, 210, 90), (236, 236, 240), (200, 120, 200)]))
    return m


def ku_build_hoang_hon():
    m = Mesh()
    ku_san(m, -40, 40, -70, 20, (70, 84, 50), 9)
    for i, (x, z, h) in enumerate(((-6, -2, 4.5), (-9, 4, 5), (7, 2, 4.2), (10, -6, 5.5),
                                   (-14, -10, 5.0), (15, 6, 5))):
        ku_cay(m, x, z, h, 1.3, i + 40)
    ku_ghe(m, 0, 0, 0.0)
    m.disc_vert((0, 4.2, -66), 7.0, (255, 206, 126), segs=24, em=1.2)
    for i, (y, w, c) in enumerate(((9, 60, (214, 120, 120)), (13, 46, (176, 104, 140)),
                                  (6.5, 40, (236, 150, 100)))):
        m.box((-8 + i * 9, y, -62), (w, .7, .2), c, em=.9)
    return m


def ku_build_nha_tho():
    m = Mesh()
    DA = (150, 140, 128)
    ku_san(m, -8, 8, -10, 16, (122, 112, 102), 4, col2=(132, 122, 110))
    ku_san(m, -1.0, 1.0, -4, 15, (150, 36, 44), 3, y=.012)          # tham do
    for s in (-1, 1):
        m.box((s * 8.2, 4, 3), (.4, 8, 26), DA)
        for z in (-6, -1, 4, 9, 14):                                 # cot
            m.box((s * 7.6, 3.5, z), (.7, 7, .7), (170, 160, 146))
        for z in (-3.5, 1.5, 6.5, 11.5):                             # cua so kinh mau
            m.box((s * 7.98, 4.2, z), (.05, 3.0, 1.4), (70, 110, 180), em=.8)
            m.box((s * 7.97, 4.2, z), (.05, .2, 1.4), (230, 190, 90), em=.8)
    m.box((0, 4, -10.2), (16.4, 8, .4), DA)
    m.box((0, 8.1, 3), (16.4, .3, 26.4), (82, 70, 62))
    m.box((0, 4.6, -9.95), (3.0, 5.0, .05), (190, 70, 70), em=.85)  # cua so hoa hong
    for i in range(6):
        a = i / 6 * math.pi * 2
        m.box((math.cos(a) * .9, 4.6 + math.sin(a) * .9 + .3, -9.92), (.5, .5, .04),
              [(70, 110, 190), (230, 190, 90), (120, 170, 90)][i % 3], em=.9)
    m.box((0, .15, -6.5), (8, .3, 5), (170, 156, 136))               # bac thang ban tho
    m.box((0, .45, -6.6), (3.6, .3, 4.2), (182, 168, 148))
    m.box((0, 1.05, -8.2), (2.6, .9, .9), (226, 220, 206))           # ban tho
    m.box((0, 1.52, -8.2), (2.7, .04, 1.0), (240, 236, 226))
    for s in (-1, 1):
        m.box((s * 1.0, 1.75, -8.2), (.06, .42, .06), (236, 230, 210))
        m.box((s * 1.0, 2.0, -8.2), (.05, .1, .05), (255, 220, 140), em=1.4)
        m.box((s * 3.0, .6, -4.2), (.5, 1.2, .5), (230, 230, 228))   # binh hoa
        for k in range(5):
            m.box((s * 3.0 + (k - 2) * .1, 1.32 + (k % 2) * .1, -4.2), (.14, .14, .14),
                  (240, 240, 244) if k % 2 else (236, 170, 186))
    m.box((0, 3.2, -8.7), (.18, 2.6, .18), (200, 170, 90), em=.5)    # thanh gia
    m.box((0, 3.8, -8.7), (1.2, .18, .18), (200, 170, 90), em=.5)
    ghe = []
    for row in range(6):
        z = 11.5 - row * 2.1
        for s in (-1, 1):
            g = Mesh()
            g.box((0, .45, 0), (3.6, .08, .5), (112, 74, 46))
            g.box((0, .80, .27), (3.6, .66, .07), (100, 66, 40))
            for sx in (-1, 1):
                g.box((sx * 1.76, .5, 0), (.08, 1.0, .6), (92, 60, 36))
            m.extend(g, (s * 3.4, 0, z), 0.0)
            ghe.append((s * 3.4, z))
    return m, ghe


def ku_build_duong():
    m = Mesh()
    ku_san(m, -3, 3, -40, 20, (52, 52, 58), 5)
    for z in range(-38, 20, 5):
        m.box((0, .012, z), (.14, .01, 2.2), (190, 186, 150))
    for s in (-1, 1):
        ku_san(m, s * 3 if s > 0 else -5, 5 if s > 0 else -3, -40, 20, (120, 116, 112), 5, y=.12)
        m.box((s * 3.0, .06, -10), (.16, .14, 60), (150, 146, 140))
        ku_san(m, 5.0 if s > 0 else -16, 16 if s > 0 else -5.0, -40, 20, (46, 62, 40), 6, y=.02)
    r = random.Random(5)
    for s in (-1, 1):                                                  # bui cay hai ben
        z = -36.0
        while z < 18:
            g = r.randint(-8, 8)
            h = r.uniform(1.1, 1.6)
            m.box((s * r.uniform(5.6, 6.4), h / 2, z), (r.uniform(1.1, 1.7), h, r.uniform(1.4, 2.0)),
                  (44 + g, 76 + g, 40 + g))
            z += r.uniform(1.1, 1.6)
        for z in range(-36, 18, 9):                                    # nha ben kia
            hh = r.uniform(5, 8)
            m.box((s * 11, hh / 2, z), (5, hh, 7.5), r.choice([(94, 84, 78), (110, 96, 86),
                                                               (80, 82, 90)]))
            for wy in (1.6, 4.0):
                for wz in (-2, 1.5):
                    if wy < hh - 1:
                        lit = r.random() < .6
                        m.box((s * 8.48, wy, z + wz), (.04, 1.0, .9),
                              (255, 214, 140) if lit else (40, 44, 56), em=1.1 if lit else 0)
        for z in range(-34, 18, 10):
            ku_den_cot(m, s * 3.6, z, 4.0)
    return m


def ku_build_giam():
    m = Mesh()
    DA = (88, 84, 80)
    ku_san(m, -8, 8, -5, 4, (70, 66, 62), 2, col2=(76, 72, 68))
    m.box((0, 1.75, -4.6), (16, 3.5, .4), DA)
    m.box((0, 1.75, 3.6), (16, 3.5, .4), DA)
    m.box((0, 3.6, -.5), (16, .3, 8.6), (52, 50, 48))
    for x in (-2.15, 2.15):                                            # vach ngan phong giam
        m.box((x, 1.75, -2.8), (.3, 3.5, 3.6), DA)
    for x in (-6.4, 6.4):
        m.box((x, 1.75, -2.8), (.3, 3.5, 3.6), DA)
    m.box((-4.3, .2, -3.8), (1.0, .4, 1.6), (90, 70, 50))              # giuong go phong ben
    m.box((-1.4, .25, -3.7), (1.0, .4, 1.6), (90, 70, 50))             # giuong go phong nay
    for x in [i * .2 - 2.0 for i in range(21)]:                        # chan song sat
        if -.62 < x < .62:
            continue
        m.box((x, 1.5, -1.0), (.05, 3.0, .05), (64, 64, 70))
    for x in [i * .2 - 6.3 for i in range(20)]:
        m.box((x, 1.5, -1.0), (.05, 3.0, .05), (64, 64, 70))
    for x in [i * .2 + 2.3 for i in range(20)]:
        m.box((x, 1.5, -1.0), (.05, 3.0, .05), (64, 64, 70))
    m.box((0, 2.9, -1.0), (16, .1, .08), (60, 60, 66))
    m.box((0, .12, -1.0), (16, .08, .08), (60, 60, 66))
    for x in (-5, 0, 5):                                               # duoc tren tuong
        m.box((x, 2.2, 3.35), (.1, .5, .1), (80, 60, 40))
        m.box((x, 2.55, 3.32), (.16, .2, .16), (255, 170, 80), em=1.4)
    m.box((-3.0, .6, 2.6), (1.0, .8, .6), (96, 72, 48))               # ban ten gac
    return m


def ku_build_cua_giam():
    """Canh cua song sat, goc o ban le ben trai (x=-.6)."""
    m = Mesh()
    for i in range(6):
        m.box((.1 + i * .2, 1.45, 0), (.05, 2.8, .05), (70, 70, 76))
    m.box((.6, 2.8, 0), (1.22, .09, .08), (64, 64, 70))
    m.box((.6, .15, 0), (1.22, .09, .08), (64, 64, 70))
    m.box((.6, 1.5, 0), (1.22, .07, .07), (64, 64, 70))
    m.box((1.12, 1.05, .07), (.14, .2, .08), (96, 90, 70))             # o khoa
    return m


def ku_build_nghi_le():
    m = Mesh()
    DA = (78, 70, 70)
    ku_san(m, -8, 8, -8, 14, (64, 58, 58), 2, col2=(70, 62, 62))
    m.box((0, 2.75, -8.2), (16.4, 5.5, .4), DA)
    m.box((-8.2, 2.75, 3), (.4, 5.5, 22.4), DA)
    m.box((8.2, 2.75, 3), (.4, 5.5, 22.4), DA)
    m.box((-4.6, 2.75, 7.2), (7.2, 5.5, .4), DA)
    m.box((4.6, 2.75, 7.2), (7.2, 5.5, .4), DA)
    m.box((0, 4.9, 7.2), (2.0, 1.2, .4), DA)
    m.box((0, 5.6, 3), (16.4, .3, 22.4), (40, 36, 36))
    m.box((-2.0, 2.75, 10.6), (.4, 5.5, 7.2), DA)                     # hanh lang vao
    m.box((2.0, 2.75, 10.6), (.4, 5.5, 7.2), DA)
    # vong tron do + chu
    segs = 40
    for i in range(segs):
        a0, a1 = i / segs * 6.283, (i + 1) / segs * 6.283
        for r0, r1 in ((2.45, 2.62), (1.7, 1.78)):
            p = [(math.cos(a) * r, .015, math.sin(a) * r) for a, r in
                 ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]
            m.quad(p[0], p[1], p[2], p[3], (190, 20, 26), em=.9)
    r = random.Random(2)
    for i in range(18):
        a = i / 18 * 6.283
        cx, cz = math.cos(a) * 2.1, math.sin(a) * 2.1
        w = r.uniform(.12, .22)
        m.quad((cx - w, .016, cz - .04), (cx + w, .016, cz - .04), (cx + w, .016, cz + .04),
               (cx - w, .016, cz + .04), (170, 16, 22), em=.8)
    for i in range(3):                                                 # tia sao noi 3 ban
        a, b = KU_BAN[i], KU_BAN[(i + 1) % 3]
        d = np.array([b[0] - a[0], b[1] - a[1]]) / 3.0
        for k in range(3):
            p = (a[0] + d[0] * k, a[1] + d[1] * k)
            q = (p[0] + d[0], p[1] + d[1])
            nx, nz = -d[1] * .02, d[0] * .02
            m.quad((p[0] + nx, .014, p[1] + nz), (q[0] + nx, .014, q[1] + nz),
                   (q[0] - nx, .014, q[1] - nz), (p[0] - nx, .014, p[1] - nz), (150, 14, 20), em=.7)
    for (x, z) in KU_BAN:                                              # 3 ban tho
        m.box((x, .45, z), (.8, .9, .6), (96, 86, 82))
        m.box((x, .92, z), (.9, .06, .7), (112, 100, 96))
        m.box((x + .3, 1.05, z - .2), (.06, .22, .06), (230, 220, 200))
        m.box((x + .3, 1.2, z - .2), (.05, .07, .05), (255, 180, 90), em=1.4)
    for i in range(8):                                                 # nen quanh vong
        a = i / 8 * 6.283 + .2
        x, z = math.cos(a) * 3.1, math.sin(a) * 3.1
        m.box((x, .15, z), (.08, .3, .08), (226, 214, 190))
        m.box((x, .33, z), (.05, .07, .05), (255, 170, 80), em=1.4)
    for x in (-7.8, 7.8):                                              # duoc
        for z in (-4, 3):
            m.box((x, 2.4, z), (.1, .5, .1), (80, 60, 40))
            m.box((x, 2.75, z), (.16, .2, .16), (255, 160, 70), em=1.4)
    return m


KU_BAN = [(0.0, -3.4), (2.94, 1.7), (-2.94, 1.7)]       # 3 ban tho: tim, gan, trong


class KiUc:
    """Doan ki uc cua con quai. Tu chay tung canh; cuoi cung nguoi choi lam
    chang trai cam gay sat danh nhau roi bi moc mat."""

    def __init__(self, sfx):
        self.sfx = sfx
        self.canh_i = -1
        self.t = 0.0
        self.tong = 0.0
        self.xong = False
        self.den = 1.0                   # man den phu len (chuyen canh)
        self.loi = None                  # (ai, chu, het luc)
        self.eye = np.array([0, KU_MAT, 0], np.float32)
        self.yaw = self.pitch = 0.0
        self.lac = 0.0
        self.mau = []                    # vet mau tren man hinh (x, y, r, a)
        self.mau_do = 0.0
        self.mo = 0.0                    # do mo man hinh
        self.choi = False                # nguoi choi dang dieu khien
        self.muc = ""
        self.chim_t = 1.0
        self.vo_tay_t = -1.0
        self.sang = []
        self.amb = (90, 90, 90)
        self.fog = (0.02, (120, 140, 170))
        self.nodes = []
        self.dong = []
        self.nguoi = []
        self.sang_canh = []
        self.qua = {}
        self.sfx_ki = 1.0
        self.sang_canh = []
        self.ki_uc_nhac(1.0)
        self.sang_canh_moi(0)

    # ------------------------------------------------------------ tien ich
    def ki_uc_nhac(self, v):
        try:
            self.sfx.ki_uc(v, nen=True)
        except Exception:
            pass

    def noi(self, ai, chu, lau):
        self.loi = (ai, chu, self.tong + lau)

    def them(self, mesh, pos=(0, 0, 0), yaw=0.0):
        nd = Node(mesh, pos=pos, yaw=yaw)
        self.nodes.append(nd)
        return nd

    def nguoi_moi(self, kieu, seed=0, cao=1.0, pos=(0, 0, 0), yaw=0.0):
        p = KuNguoi(kieu, seed, cao, pos, yaw)
        self.nguoi.append(p)
        return p

    def den_moi(self, pos, col, i, r):
        L = Light(pos, col, i, r)
        self.sang.append(L)
        return L

    def cam(self, eye, at):
        self.eye[:] = eye
        self.yaw, self.pitch = ku_nhin(eye, at)

    def cam_muot(self, eye, at, dt, toc=3.0):
        k = min(1.0, dt * toc)
        self.eye += (np.asarray(eye, np.float32) - self.eye) * k
        y, p = ku_nhin(self.eye, at)
        dy = (y - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += dy * k
        self.pitch += (p - self.pitch) * k

    # ------------------------------------------------------------ dung canh
    def sang_canh_moi(self, i):
        self.canh_i = i
        self.t = 0.0
        self.nodes, self.nguoi, self.sang, self.qua = [], [], [], {}
        self.loi = None
        ten = KU_CANH[i][0] if i < len(KU_CANH) else 'danh'
        getattr(self, 'dung_' + ten)()
        self.ten = ten

    def dung_cv_di(self):
        self.them(ku_build_cong_vien())
        self.amb = (118, 116, 104)
        self.fog = (0.016, (156, 186, 214))
        self.den_moi((30, 60, 40), (255, 244, 214), 1.15, 160)
        self.nam = self.nguoi_moi('nam', 1, 1.0, (-10.5, 0, .40), ku_huong(1, 0))
        self.nu = self.nguoi_moi('nu', 2, .93, (-10.5, 0, -.40), ku_huong(1, 0))
        self.cam((1.5, KU_MAT, 5.2), (-6, 1.2, 0))

    def dung_cv_qua(self):
        self.them(ku_build_cong_vien())
        self.amb = (118, 116, 104)
        self.fog = (0.016, (156, 186, 214))
        self.den_moi((30, 60, 40), (255, 244, 214), 1.15, 160)
        self.nam = self.nguoi_moi('nam', 1, 1.0, (7.50, 0, -.6), ku_huong(1, 0))
        self.nu = self.nguoi_moi('nu', 2, .93, (8.50, 0, -.6), ku_huong(-1, 0))
        self.qua['do'] = self.them(ku_build_qua((190, 40, 54), (236, 200, 96)))
        self.qua['xanh'] = self.them(ku_build_qua((60, 96, 170), (240, 240, 236)))
        for q in self.qua.values():
            q.visible = False
        self.cam((8.6, 1.55, 3.4), (8.0, 1.25, -.6))

    def dung_hoang_hon(self):
        self.them(ku_build_hoang_hon())
        self.amb = (60, 44, 46)
        self.fog = (0.012, (226, 130, 92))
        self.den_moi((0, 5, -40), (255, 170, 110), 1.5, 70)
        self.den_moi((3, 3, 6), (180, 120, 160), .35, 12)
        self.nam = self.nguoi_moi('nam', 1, 1.0, (.33, 0, -.05), 0.0)
        self.nu = self.nguoi_moi('nu', 2, .93, (-.31, 0, -.05), 0.0)
        for p in (self.nam, self.nu):
            p.ngoi = 1.0
            p.vung_tay = False
        self.cam((2.0, 1.45, 3.2), (0, .9, -4))

    def dung_le_cuoi(self):
        m, ghe = ku_build_nha_tho()
        self.them(m)
        self.amb = (66, 58, 52)
        self.fog = (0.035, (30, 24, 22))
        self.den_moi((0, 4.6, -8.5), (255, 150, 150), 1.5, 9)
        self.den_moi((0, 6.5, -3), (255, 230, 190), 1.2, 9)
        self.den_moi((0, 6.5, 5), (255, 230, 190), 1.0, 9)
        self.den_moi((-7, 4, 4), (140, 170, 255), .6, 6)
        self.den_moi((7, 4, -1), (140, 170, 255), .6, 6)
        self.nam = self.nguoi_moi('chu_re', 1, 1.0, (.42, .6, -5.2), 0.0)
        self.nu = self.nguoi_moi('co_dau', 2, .93, (-.42, .6, -5.2), 0.0)
        self.cha = self.nguoi_moi('cha', 3, 1.0, (0, .6, -7.2), math.pi)
        self.sach = self.them(ku_build_qua((70, 30, 30), (200, 170, 90)))
        r = random.Random(8)
        self.khach = []
        for i, (x, z) in enumerate(ghe):
            for k in (-1, 0, 1):
                if r.random() < .82 and z < 12:
                    p = self.nguoi_moi('khach', 20 + i * 3 + k, r.uniform(.9, 1.02),
                                       (x + k * 1.05, 0, z - .05), 0.0)
                    p.ngoi = 1.0
                    p.vung_tay = False
                    p.dau_y = r.uniform(-.15, .15)
                    self.khach.append(p)
        for i, x in enumerate((-5.2, -4.2, 4.4, 5.4)):
            p = self.nguoi_moi('khach', 90 + i, r.uniform(.92, 1.02), (x, 0, 13.8), 0.0)
            p.vung_tay = False
            self.khach.append(p)
        self.cam((0, KU_MAT, 14.5), (0, 1.6, -6))
        self.sfx.play('chuong', .9)

    def dung_duong(self):
        self.them(ku_build_duong())
        self.amb = (46, 46, 62)
        self.fog = (0.045, (30, 34, 56))
        for z in range(-34, 18, 10):
            for s in (-1, 1):
                self.den_moi((s * 3.6, 3.8, z), (255, 214, 150), 1.1, 6)
        self.nam = self.nguoi_moi('nam', 1, 1.0, (.29, 0, 8.0), math.pi * 0)
        self.nu = self.nguoi_moi('nu', 2, .93, (-.29, 0, 8.0), 0.0)
        r = random.Random(4)
        self.ac = []
        for i, (x, z) in enumerate(((-7.5, -8.6), (-7.6, -9.6), (7.4, -5.5), (7.5, -3.8),
                                    (-7.4, -2.6), (7.5, -1.0), (-7.5, -4.6), (7.4, -7.4))):
            p = self.nguoi_moi('ac', 40 + i, r.uniform(.98, 1.06), (x, 0, z), ku_huong(-x, 0))
            p.quy = 1.0 if i >= 2 else .25
            p.than_x = -.45 if i >= 2 else -.22
            p.vung_tay = False
            self.ac.append(p)
        self.cam((2.4, KU_MAT, 13.0), (0, 1.2, 8))
        self.ki_uc_nhac(.35)

    def dung_giam(self):
        self.them(ku_build_giam())
        self.amb = (30, 26, 26)
        self.fog = (0.06, (8, 6, 6))
        for x in (-5, 0, 5):
            self.den_moi((x, 2.5, 3.0), (255, 160, 80), 1.4, 4.5)
        self.cua = self.them(ku_build_cua_giam(), (-.6, 0, -1.0), 0.0)
        self.nam = self.nguoi_moi('nam', 1, 1.0, (.1, 0, -1.30), math.pi)
        self.nam.vung_tay = False
        self.gac = self.nguoi_moi('gac', 7, 1.04, (-1.30, 0, -.40), math.pi)
        self.chia = self.them(ku_build_chia_chum())
        self.cam((2.9, 1.55, 2.6), (0, 1.4, -1.0))
        self.ki_uc_nhac(0.0)

    def dung_nghi_le(self):
        self.them(ku_build_nghi_le())
        self.amb = (34, 26, 28)
        self.fog = (0.05, (10, 6, 6))
        self.den_moi((0, 1.6, 0), (255, 50, 40), 1.3, 5)
        self.den_moi((-7.6, 2.7, -.5), (255, 160, 70), 1.0, 7)
        self.den_moi((7.6, 2.7, -.5), (255, 160, 70), 1.0, 7)
        self.den_moi((0, 2.5, 6), (255, 160, 70), .8, 6)
        self.tim = self.them(build_tim(), (KU_BAN[0][0], 1.08, KU_BAN[0][1]))
        self.tim.Rm = (np.eye(3) * 1.8).astype(np.float32)
        self.gan = self.them(ku_build_gan(), (KU_BAN[1][0], 1.0, KU_BAN[1][1]))
        self.nu = self.nguoi_moi('nu', 2, .93, (0, .02, .9), 0.0)
        self.nu.nga = math.pi / 2
        self.nu.y = .12
        self.nu.vung_tay = False
        self.nu.tay = {'L': [0, 0, .25], 'R': [0, 0, .25]}
        self.nu.dau_y = .5
        r = random.Random(6)
        self.ac = []
        cho = [(1.4, -2.3), (-1.8, -2.0), (2.9, -.4), (-3.2, -.2), (.8, 2.9), (-1.2, 3.0)]
        for i, (x, z) in enumerate(cho):
            p = self.nguoi_moi('ac', 60 + i, r.uniform(.98, 1.06), (x, 0, z), ku_huong(-x, -z))
            p.vung_tay = False
            self.ac.append(p)
        self.ac[0].quy = 1.0                    # dang ve vong tron
        self.cam((0, KU_MAT, 11.5), (0, 1.5, 0))
        self.buoc_cam = 0.0

    # ------------------------------------------------------------ chay canh
    def tick(self, dt, inp):
        self.tong += dt
        self.t += dt
        self.lac = max(0.0, self.lac - dt * .5)
        lau = KU_CANH[self.canh_i][1] if self.canh_i < len(KU_CANH) else 1e9
        # chuyen canh: toi dan 0.8s cuoi, sang dan 0.8s dau
        if self.ten != 'danh':
            self.den = max(ku_e(1.0 - self.t / .9), ku_e((self.t - (lau - .9)) / .9))
        getattr(self, 'chay_' + self.ten)(dt, inp)
        for p in self.nguoi:
            p.sync()
        if self.ten in ('cv_di', 'cv_qua'):
            self.chim_t -= dt
            if self.chim_t <= 0:
                self.chim_t = random.uniform(1.2, 3.5)
                self.sfx.play('chim', random.uniform(.25, .5))
        if self.ten != 'danh' and self.t >= lau:
            if self.canh_i + 1 < len(KU_CANH):
                self.sang_canh_moi(self.canh_i + 1)
            else:
                self.bat_dau_danh()

    def chay_cv_di(self, dt, inp):
        t = self.t
        x = -10.5 + t * 1.05
        for p, z in ((self.nam, .40), (self.nu, -.40)):
            p.pos[:] = (x, 0, z)
            p.buoc_di(dt, 1.0)
            p.buoc = self.nam.buoc + (math.pi if p is self.nu else 0)
        self.nam.tay['L'] = [.05, 0, .22]           # hai ban tay vua cham nhau o giua
        self.nu.tay['R'] = [.05, 0, .26]
        self.nam.vung_tay = self.nu.vung_tay = True
        # hai nguoi thinh thoang quay sang nhin nhau
        nh = max(0.0, math.sin(t * .9)) ** 2
        self.nam.dau_y = .55 * nh
        self.nu.dau_y = -.6 * nh
        self.nu.dau_z = -.12 * nh
        cx = x
        self.cam_muot((ku_lerp(1.5, 3.0, t / 13), KU_MAT, 5.2), (cx, 1.25, 0), dt, 2.2)

    def chay_cv_qua(self, dt, inp):
        t = self.t
        nam, nu = self.nam, self.nu
        nam.tu_the(); nu.tu_the()
        nam.vung_tay = nu.vung_tay = False
        # dung cach nhau 1 m luc tang qua; tang xong anh buoc lai gan de xoa dau
        gan = ku_e((t - 7.3) / .8)
        nam.pos[0] = ku_lerp(7.50, 7.86, gan)
        nam.buoc_di(dt, 1.0 if 7.3 < t < 8.1 else 0.0)
        q1, q2 = self.qua['do'], self.qua['xanh']
        # 1.2-4.6: co ay dua qua do; 4.6-8: anh dua qua xanh; 8.4-12: xoa dau
        a = ku_e((t - 1.2) / 1.0) * (1 - ku_e((t - 4.2) / .6))
        nu.tay['L'] = [1.05 * a, 0, -.30 * a + .06]
        nu.tay['R'] = [1.05 * a, 0, -.30 * a + .06]
        b = max(ku_e((t - 3.2) / .8) * (1 - ku_e((t - 4.6) / .6)),
                ku_e((t - 5.0) / .9) * (1 - ku_e((t - 7.4) / .6)))
        nam.tay['L'] = [1.0 * b, 0, -.28 * b + .06]
        nam.tay['R'] = [1.0 * b, 0, -.28 * b + .06]
        d = ku_e((t - 6.4) / .8)
        if d > a:
            nu.tay['L'] = [.55 * d, 0, -.30 * d + .06]
            nu.tay['R'] = [.55 * d, 0, -.30 * d + .06]
        nam.sync(); nu.sync()
        if 1.2 < t < 4.4:                         # qua do trong tay co ay -> tay anh
            q1.visible = True
            h = (nu.ban_tay('L') + nu.ban_tay('R')) / 2 if t < 3.9 else \
                (nam.ban_tay('L') + nam.ban_tay('R')) / 2
            q1.pos[:] = h + np.array([0, .03, 0], np.float32)
            if t > 3.9 and self.qua.get('nhan') is None:
                self.qua['nhan'] = True
        elif t >= 4.4:
            q1.visible = True
            q1.pos[:] = (nam.pos[0] - .22, .92, nam.pos[2] - .25)     # anh cam mot tay
        if 5.2 < t < 6.9:
            q2.visible = True
            q2.pos[:] = (nam.ban_tay('L') + nam.ban_tay('R')) / 2 + np.array([0, .03, 0], np.float32)
        elif t >= 6.9:
            q2.visible = True
            q2.pos[:] = (nu.ban_tay('L') + nu.ban_tay('R')) / 2 + np.array([0, .03, 0], np.float32)
        # xoa dau
        e = ku_e((t - 8.0) / .9)
        if e > 0:
            vo = math.sin((t - 8.6) * 7.0) * .10 * ku_e((t - 8.8) / .3)
            nam.tay['R'] = [ku_lerp(nam.tay['R'][0], 2.32 + vo, e), 0, ku_lerp(.06, -.36, e)]
            nam.than_x = -.10 * e
            nam.dau_x = .18 * e
            nu.dau_x = -.22 * e
            nu.dau_z = .10 * e
            nu.than_x = .04 * e
        nam.dau_x += .1 * ku_e((t - 1.4) / .5) * (1 - ku_e((t - 7.5) / .5))
        nu.dau_x += .08
        self.cam_muot((ku_lerp(8.6, 8.2, t / 13), 1.5, ku_lerp(3.4, 2.5, t / 13)),
                      (8.0, 1.3, -.6), dt, 2.0)

    def chay_hoang_hon(self, dt, inp):
        t = self.t
        nam, nu = self.nam, self.nu
        k = ku_e((t - 1.5) / 2.0)
        nu.than_z = -.16 * k
        nu.dau_z = -.42 * k
        nu.dau_x = .05 * k
        nu.pos[0] = -.31 + .07 * k
        nam.dau_z = .14 * ku_e((t - 3.5) / 1.5)
        nam.tay['L'] = [.25, 0, .55]
        nu.tay['R'] = [.6, 0, -.2]
        nu.tay['L'] = [.5, 0, .1]
        nam.tay['R'] = [.45, 0, 0]
        self.cam_muot((ku_lerp(2.0, 1.05, t / 11.5), ku_lerp(1.45, 1.3, t / 11.5),
                       ku_lerp(3.2, 2.4, t / 11.5)), (0, .9, -6), dt, 1.6)

    def chay_le_cuoi(self, dt, inp):
        t = self.t
        nam, nu, cha = self.nam, self.nu, self.cha
        # cha giu sach tay trai, tay phai gio len lam phep
        cha.tay['L'] = [1.15, 0, -.25]
        k = ku_e((t - 3.0) / 1.2)
        cha.tay['R'] = [ku_lerp(.1, 2.45, k) + math.sin(t * 1.4) * .08 * k, 0, ku_lerp(.06, .15, k)]
        cha.dau_x = .2 - .3 * k
        self.sach.pos[:] = cha.ban_tay('L') + np.array([0, .04, 0], np.float32)
        # 8.5: hai nguoi quay sang nhin nhau, nam tay
        q = ku_e((t - 8.5) / 1.2)
        nam.yaw = ku_lerp(0.0, -math.pi / 2 + .25, q)
        nu.yaw = ku_lerp(0.0, math.pi / 2 - .25, q)
        nam.tay['L'] = nam.tay['R'] = [.7 * q, 0, -.2 * q + .06]
        nu.tay['L'] = nu.tay['R'] = [.7 * q, 0, -.2 * q + .06]
        nu.dau_x = .12 * q
        for p in self.khach:
            p.dau_x = -.05 + .02 * math.sin(t * .7 + p.buoc)
        if t > 11.3:                               # khach vo tay
            if self.vo_tay_t < 0:
                self.vo_tay_t = 0.0
                self.sfx.play('vo_tay', .8)
                self.sfx.play('chuong', .7)
            for p in self.khach:
                v = abs(math.sin(t * 13 + p.buoc * 3))
                p.tay['L'] = [1.0, 0, -.18 - .12 * v]
                p.tay['R'] = [1.0, 0, -.18 - .12 * v]
        z = ku_lerp(14.5, 3.6, ku_e(t / 15.0))
        self.cam_muot((0, KU_MAT, z), (0, 1.55, -6), dt, 2.0)

    def chay_duong(self, dt, inp):
        t = self.t
        nam, nu = self.nam, self.nu
        nam.vung_tay = nu.vung_tay = True
        z = 8.0 - min(t, 10.2) * .9
        di = t < 10.2
        for p, x in ((nam, .29), (nu, -.29)):
            p.pos[0], p.pos[2] = x, z
            p.buoc_di(dt, 1.0 if di else 0.0)
            if di:
                p.buoc = nam.buoc + (math.pi if p is nu else 0)
        if t < 10.4:
            nam.tay['L'] = [.05, 0, .30]
            nu.tay['R'] = [.05, 0, .30]
        cx = (nam.pos[0] + nu.pos[0]) / 2
        if t < 4.6:
            self.cam_muot((2.4, KU_MAT, z + 5.0), (cx, 1.25, z), dt, 2.0)
        elif t < 8.6:
            # cam quay sang bui cay ben trai: hai ten dang ban
            self.cam_muot((-4.6, 1.9, -6.2), (-7.5, 1.45, -9.1), dt, 1.8)
            if self.t - dt < 5.6 <= self.t:
                self.noi("Gã lạ mặt", "Hai con mồi này ngon này.", 2.8)
            for p in self.ac[:2]:
                p.huong_ve(cx, z, dt, 2.0)
                p.dau_x = -.12
        elif t < 10.2:
            self.cam_muot((2.4, KU_MAT, z + 5.0), (cx, 1.25, z), dt, 2.0)
        # 10.2: ca bon lao ra bao vay
        if t >= 10.2:
            if not hasattr(self, 'vay_o'):
                self.vay_o = [(math.cos(a) * 1.35 + cx, math.sin(a) * 1.35 + z)
                              for a in [i / len(self.ac) * 6.283 + .4 for i in range(len(self.ac))]]
                self.sfx.play('vut', .8)
            for p, (vx, vz) in zip(self.ac, self.vay_o):
                p.quy = max(0.0, p.quy - dt * 4)
                p.than_x = min(0.0, p.than_x + dt * 3)
                dx, dz = vx - p.pos[0], vz - p.pos[2]
                d = math.hypot(dx, dz)
                if d > .08:
                    b = min(d, 4.2 * dt)
                    p.pos[0] += dx / d * b
                    p.pos[2] += dz / d * b
                    p.huong_ve(vx, vz, dt, 8)
                    p.buoc_di(dt, 1.7)
                    p.vung_tay = True
                else:
                    p.buoc_di(dt, 0.0)
                    p.huong_ve(cx, z, dt, 6)
            # nhin quanh, anh dung chan truoc co ay
            nhin = math.sin((t - 10.2) * 3.2) * .7
            nam.dau_y = nhin
            nu.dau_y = -nhin
            nam.tay['L'] = [.2, 0, .6]
            nu.tay['R'] = [.3, 0, .3]
            nu.tay['L'] = [.9, 0, -.1]
            self.cam_muot((2.6, KU_MAT, z + 4.2), (cx, 1.2, z), dt, 2.0)
        if t >= 13.0:                       # tum lay hai nguoi
            if self.t - dt < 13.0:
                self.sfx.play('dap', .7)
                self.lac = .05
            for i, p in enumerate(self.ac[:4]):
                dich = nam if i < 2 else nu
                ox = (-.45 if i % 2 else .45)
                tx, tz = dich.pos[0] + ox, dich.pos[2] + .15
                dx, dz = tx - p.pos[0], tz - p.pos[2]
                d = math.hypot(dx, dz)
                if d > .05:
                    b = min(d, 3.0 * dt)
                    p.pos[0] += dx / d * b
                    p.pos[2] += dz / d * b
                p.huong_ve(dich.pos[0], dich.pos[2], dt, 8)
                p.tay['L'] = p.tay['R'] = [1.25, 0, -.2]
                p.vung_tay = False
            g = math.sin(t * 17) * .2
            nam.tay['L'] = [-.35 + g, 0, .2]
            nam.tay['R'] = [-.35 - g, 0, .2]
            nu.tay['L'] = [-.3 - g, 0, .15]
            nu.tay['R'] = [-.3 + g, 0, .15]
            nam.than_x = .08 * math.sin(t * 11)
            nu.than_z = .10 * math.sin(t * 13)
            self.lac = max(self.lac, .012)

    def chay_giam(self, dt, inp):
        t = self.t
        nam, gac = self.nam, self.gac
        nam.tu_the()
        gac.tu_the()
        nam.vung_tay = False
        nam.yaw = math.pi
        nghe = t - dt
        # 0-7: anh nam chat song sat, het len; ten cai nguc dung gac ben canh
        if t < 12.4:
            nam.pos[:] = (.1, 0, -1.30)
            nam.tay['L'] = [1.32, 0, -.06]
            nam.tay['R'] = [1.32, 0, -.06]
            if 1.6 < t < 6.6:
                nam.pos[0] += math.sin(t * 23) * .015
                nam.dau_x = -.1 + math.sin(t * 9) * .05
                if int(t * 3) != int(nghe * 3) and t < 3.2:
                    self.sfx.play('cong', .35)
            elif t >= 7.0:                      # binh tinh lai, ghe mat sat song sat
                k = ku_e((t - 7.0) / .8)
                nam.pos[2] = -1.30 + .06 * k
                nam.dau_z = .12 * k
                nam.dau_x = .06 * k
        if nghe < 1.8 <= t:
            self.noi("Chàng trai", "Chúng mày làm gì thì làm chứ chúng mày đụng "
                                   "đến người tao yêu là chúng mày chết rồi.", 4.8)
        if nghe < 7.4 <= t:
            self.noi("Chàng trai", "Tao có mẹo cho mày kiếm được nhiều hơn "
                                   "cả công việc này gấp ba lần cơ.", 4.2)
        if nghe < 11.8 <= t:
            self.noi("Chàng trai", "Mẹo mày bé rồi.", 2.2)
        # ten gac: dung canh phong giam, nghe xong thi sich lai gan, ghe tai vao
        if t < 14.0:
            k = ku_e((t - 10.0) / 1.4)
            gac.pos[:] = (ku_lerp(-1.30, -.10, k), 0, ku_lerp(-.40, -.60, k))
            gac.buoc_di(dt, .7 if 10.0 < t < 11.3 else 0.0)
            gac.vung_tay = True
            quay = ku_e((t - 9.8) / .9)
            gac.yaw = math.pi * (1 - quay)
            if t < 10.0:
                gac.tay['L'] = [.15, 0, .12]
                gac.tay['R'] = [.15, 0, .12]
                ng = ku_e((t - 3.0) / .4) * (1 - ku_e((t - 4.2) / .4)) \
                    + ku_e((t - 8.6) / .5)
                gac.dau_y = -.9 * min(1.0, ng)        # liec sang phong giam
            ghe = ku_e((t - 11.1) / .6)
            gac.than_x = -.30 * ghe
            gac.dau_y = gac.dau_y * (1 - ghe) + .25 * ghe
        # 12.4-13.3: thoc hai tay qua song, tum dau ten gac
        if t >= 12.4:
            nam.pos[:] = (-.08, 0, -1.30)
        if 12.4 <= t < 14.6:
            gac.sync()
            nam.sync()
            dich = gac.dau() + np.array([0, -.02, 0], np.float32)
            k = ku_e((t - 12.4) / .8)
            for s, kk in ((-1, 'L'), (1, 'R')):
                p, _ = nam._tay[kk]
                tg = dich + np.array([s * .10, 0, 0], np.float32)
                nghi = p + np.array([0, -.6, 0], np.float32)
                nam.tay_huong[kk] = (nghi + (tg - nghi) * k) - p
        # 13.4-14.0: giat manh dau vao song sat
        if 13.4 <= t < 14.0:
            k = ku_e((t - 13.4) / .5)
            gac.pos[:] = (-.10, 0, ku_lerp(-.60, -.74, k))
            gac.nga = -.20 * k
            gac.than_x = -.30 - .15 * k
            gac.tay['L'] = [.7 * k, 0, .3]
            gac.tay['R'] = [.7 * k, 0, .3]
        if nghe < 13.9 <= t:
            self.sfx.play('cong', 1.0)
            self.sfx.play('dap', .7)
            self.lac = .05
        # 14.0-15.2: khuyu goi xuong, guc dau tua vao song sat, bat tinh
        if t >= 14.0:
            k = ku_e((t - 14.0) / 1.2)
            gac.yaw = 0.0
            gac.pos[:] = (-.10 - .15 * k, 0, -.74 + .26 * k)
            gac.quy = k
            gac.nga = -.20 + .06 * k
            gac.than_x = -.45 + .20 * k
            gac.nghieng = .12 * k
            gac.dau_z = .45 * k
            gac.tay['L'] = [.15 + .2 * (1 - k), 0, .12]
            gac.tay['R'] = [.15 + .2 * (1 - k), 0, .12]
        # chum chia deo ben hong ten gac
        chia = self.chia
        gac.sync()
        that = gac.n['than']
        that_hong = that.pos + that.Rm @ np.array([.30, .04, .0], np.float32) / gac.c
        if t < 16.4:                            # nam trong tui quan ten gac
            chia.pos[:] = that_hong
            chia.yaw = gac.yaw
            chia.visible = False
        elif t < 21.0:
            chia.visible = True
        # 14.6-17.6: quy xuong, thoc tay ra rut chum chia o hong no
        if 14.6 <= t < 17.6:
            nam.tay_huong['L'] = nam.tay_huong['R'] = None
            k = ku_e((t - 14.6) / 1.0)
            nam.quy = .85 * k * (1 - ku_e((t - 16.9) / .7))
            nam.than_x = -.18 * k * (1 - ku_e((t - 16.9) / .7))
            nam.pos[:] = (.10, 0, -1.32)
            nam.sync()
            p, _ = nam._tay['R']
            kk = ku_e((t - 15.2) / 1.0) * (1 - ku_e((t - 16.7) / .5))
            nghi = p + np.array([0, -.58, 0], np.float32)
            nam.tay_huong['R'] = (nghi + (that_hong - nghi) * kk) - p
            if 15.9 < t < 16.4:                 # luc loi trong tui
                nam.tay_huong['R'] = nam.tay_huong['R'] + np.array(
                    [math.sin(t * 30) * .03, math.sin(t * 23) * .03, 0], np.float32)
            nam.tay['L'] = [.25, 0, .1]
            if t >= 16.4:
                nam.sync()
                chia.pos[:] = nam.ban_tay('R') + np.array([0, -.04, 0], np.float32)
                chia.yaw = math.sin(t * 11) * .6
            if nghe < 16.4 <= t:
                self.sfx.play('leng', 1.0)
        # 17.2-18.4: dung day, gio chum chia len truoc mat nhin
        if 17.2 <= t < 18.4:
            nam.pos[:] = (.10, 0, -1.20)
            nam.quy = 0.0
            nam.sync()
            p, _ = nam._tay['R']
            kk = ku_e((t - 17.2) / .6)
            truoc = np.array([.02, 1.36, -.93], np.float32)       # sat song sat, truoc nguc
            nghi = p + np.array([0, -.58, 0], np.float32)
            nam.tay_huong['R'] = (nghi + (truoc - nghi) * kk) - p
            nam.dau_x = .35 * kk
            nam.sync()
            chia.pos[:] = nam.ban_tay('R') + np.array([0, -.07 + .03 * math.sin(t * 16) * kk, 0], np.float32)
            chia.yaw = math.sin(t * 9) * .5
            if nghe < 17.7 <= t:
                self.sfx.play('leng', .8)
        # 18.4-21: thoc tay ra mo khoa
        if 18.4 <= t < 21.0:
            nam.pos[:] = (.30, 0, -1.30)
            nam.sync()
            khoa = np.array([.52, 1.05, -.88], np.float32)
            p, _ = nam._tay['R']
            kk = ku_e((t - 18.4) / 1.0)
            nghi = p + np.array([0, -.58, 0], np.float32)
            nam.tay_huong['R'] = (nghi + (khoa - nghi) * kk) - p
            nam.sync()
            chia.pos[:] = nam.ban_tay('R')
            chia.yaw = 0.0
            if nghe < 19.4 <= t:
                self.sfx.play('gat', 1.0)
            if nghe < 20.0 <= t:
                self.sfx.play('cua', .7)
        mo = ku_e((t - 20.0) / 1.2)
        self.cua.yaw = -1.75 * mo
        # 21: chay ra
        if t >= 21.0:
            nam.tay_huong['R'] = None
            chia.visible = False
            k = t - 21.0
            if k < .7:
                nam.pos[:] = (ku_lerp(.30, .0, k / .7), 0, ku_lerp(-1.30, .2, k / .7))
                nam.huong_ve(0, 1.0)
            else:
                nam.pos[:] = (-(k - .7) * 4.4, 0, .6)
                nam.yaw = ku_huong(-1, 0)
            nam.vung_tay = True
            nam.buoc_di(dt, 1.8)
            nam.tay['L'] = [0, 0, .1]
            nam.tay['R'] = [0, 0, .1]
            if int(t * 3.2) != int(nghe * 3.2):
                self.sfx.play('step', .7)
        # camera
        if t < 11.2:
            self.cam_muot((2.9, 1.55, 2.6), (-.2, 1.35, -.9), dt, 1.6)
        elif t < 14.6:
            self.cam_muot((2.1, 1.3, 1.3), (-.1, 1.15, -.8), dt, 2.0)
        elif t < 17.2:
            self.cam_muot((1.75, 1.25, .45), (.05, .60, -.80), dt, 2.2)
        elif t < 18.4:
            if t < 17.45:
                self.cam_muot((.95, 1.50, -.05), (.20, 1.45, -.95), dt, 3.0)
            else:                               # can canh chum chia trong tay
                self.cam((.42, 1.36, -.12), (.02, 1.22, -.95))
        elif t < 21.0:
            self.cam_muot((2.3, 1.4, 1.4), (.4, 1.1, -1.0), dt, 2.0)
        else:
            self.cam_muot((2.6, 1.55, 1.9), (float(nam.pos[0]), 1.3, float(nam.pos[2])), dt, 3.0)

    def chay_nghi_le(self, dt, inp):
        t = self.t
        # chang trai chay vao (goc nhin cua anh ta)
        z = ku_lerp(12.5, 5.4, ku_e(t / 3.4))
        bob = math.sin(t * 13) * .04 * (1 - ku_e((t - 2.8) / .6))
        if t < 3.4 and int(t * 3.4) != int((t - dt) * 3.4):
            self.sfx.play('step', .8)
        if t < 4.6:
            at = (0, .4, .9)
        elif t < 6.2:
            at = (ku_lerp(0, KU_BAN[1][0], ku_e((t - 4.6) / .8)), .9,
                  ku_lerp(.9, KU_BAN[1][1], ku_e((t - 4.6) / .8)))
            if t > 5.4:
                at = (ku_lerp(KU_BAN[1][0], KU_BAN[0][0], ku_e((t - 5.4) / .8)), 1.0,
                      ku_lerp(KU_BAN[1][1], KU_BAN[0][1], ku_e((t - 5.4) / .8)))
        else:
            at = (self.ac[1].pos[0] * .5, 1.6, self.ac[1].pos[2] * .5)
        self.cam_muot((0, KU_MAT + bob, z), at, dt, 4.0)
        # ten dang ve vong tron
        a0 = self.ac[0]
        a0.tay['R'] = [.9 + math.sin(t * 6) * .25, math.sin(t * 3) * .4, .1]
        a0.than_x = -.4
        # 5.6: ca bon quay lai nhin
        for i, p in enumerate(self.ac):
            if t > 5.6 + i * .15:
                p.huong_ve(0, z, dt, 5)
                if i == 0:
                    a0.quy = max(0.0, a0.quy - dt * 1.4)
                    a0.than_x = -.4 * a0.quy
        if self.t - dt < 6.4 <= self.t:
            self.noi("Tên cầm đầu", "Mày đến đúng lúc ghê, đang tiện thiếu đôi mắt.", 3.4)
        if t > 8.2:
            for p in self.ac:
                p.huong_ve(0, z, dt, 6)
                dx, dz = 0 - p.pos[0], z - p.pos[2]
                d = math.hypot(dx, dz)
                if d > 2.4:
                    p.pos[0] += dx / d * dt * 1.2
                    p.pos[2] += dz / d * dt * 1.2
                    p.buoc_di(dt, .8)
                    p.vung_tay = True

    # ------------------------------------------------------------ danh nhau
    def bat_dau_danh(self):
        """Nguoi choi lam chang trai: cam gay sat danh bon chung."""
        self.ten = 'danh'
        self.canh_i = len(KU_CANH)
        self.choi = True
        self.den = 0.0
        self.t = 0.0
        self.muc = "Đánh bọn chúng"
        self.vm = Node(ku_build_gay_vm())
        self.vung = -1.0
        self.vung_cd = 0.0
        self.trung = 0
        self.spawn_t = 2.0
        self.vay = False
        self.vay_t = 0.0
        self.pos = np.array([0.0, 0.0, float(self.eye[2])], np.float32)
        self.eye_h = KU_MAT
        self.giot = []
        self.giot_mesh = Mesh()
        self.giot_mesh.box((0, 0, 0), (.05, .05, .05), (150, 8, 12), em=.6)
        self.tay_moc = Node(ku_build_tay_moc())
        self.tay_moc.visible = False
        self.nodes.append(self.tay_moc)
        for p in self.ac:
            self.ac_moi(p)

    def ac_moi(self, p):
        p.tt = 'toi'
        p.cd = random.uniform(.6, 1.4)
        p.nga_t = 0.0
        p.dam_t = -1.0
        p.vung_tay = True
        p.tu_the()
        p.vung_tay = True
        p.spd = random.uniform(.85, 1.15) * KU_AC_SPD

    def danh_tick(self, dt, inp):
        t = self.t
        if not self.vay:
            # --- di chuyen + nhin
            rel = inp.get('look', (0, 0))
            self.yaw -= rel[0] * DN_MOUSE_SENS
            self.pitch = max(-1.3, min(1.3, self.pitch - rel[1] * DN_MOUSE_SENS))
            mx, mz = inp.get('move', (0, 0))
            if mx or mz:
                n = math.hypot(mx, mz)
                mx, mz = mx / n, mz / n
                fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
                rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
                spd = 4.0 if inp.get('sprint') else 2.8
                nx = self.pos[0] + (fx * mz + rx * mx) * spd * dt
                nz = self.pos[2] + (fz * mz + rz * mx) * spd * dt
                nx = max(-7.6, min(7.6, nx))
                nz = max(-7.6, min(6.6 if abs(nx) > .7 else 12.0, nz))
                for (bx, bz) in KU_BAN:
                    dx, dz = nx - bx, nz - bz
                    d = math.hypot(dx, dz)
                    if d < .85:
                        nx, nz = bx + dx / max(d, 1e-3) * .85, bz + dz / max(d, 1e-3) * .85
                self.pos[0], self.pos[2] = nx, nz
                self.buoc_cam += dt * (11 if inp.get('sprint') else 8)
            # --- vung gay
            self.vung_cd = max(0.0, self.vung_cd - dt)
            if (inp.get('shoot') or inp.get('click')) and self.vung_cd <= 0:
                self.vung = 0.0
                self.vung_cd = KU_GAY_CD
                self.sfx.play('vut', .6)
            if t >= KU_DANH_LAU or self.trung >= KU_DANH_TRUNG:
                self.bat_dau_vay()
        if self.vung >= 0:
            v0 = self.vung
            self.vung += dt / .34
            if v0 < .38 <= self.vung:
                self.gay_trung()
            if self.vung >= 1.0:
                self.vung = -1.0
        # --- them ten ac tu cua vao
        if not self.vay:
            self.spawn_t -= dt
            if self.spawn_t <= 0 and len(self.ac) < KU_AC_MAX:
                self.spawn_t = 2.3
                r = random.Random(len(self.ac) * 13)
                p = self.nguoi_moi('ac', 70 + len(self.ac), r.uniform(.98, 1.06),
                                   (r.uniform(-.6, .6), 0, 11.5), math.pi * 0)
                self.ac.append(p)
                self.ac_moi(p)
        px, pz = float(self.pos[0]), float(self.pos[2])
        for i, p in enumerate(self.ac):
            self.ac_tick(p, i, dt, px, pz)
        # tach nhau ra cho khoi chong len nhau
        for i, a in enumerate(self.ac):
            for b in self.ac[i + 1:]:
                if a.tt == 'nam' or b.tt == 'nam':
                    continue
                dx, dz = b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]
                d = math.hypot(dx, dz)
                if 1e-3 < d < .62:
                    k = (.62 - d) / 2 / d
                    a.pos[0] -= dx * k; a.pos[2] -= dz * k
                    b.pos[0] += dx * k; b.pos[2] += dz * k
        # giot mau
        for gd in self.giot[:]:
            nd = gd['nd']
            gd['v'][1] -= 9.8 * dt
            nd.pos += gd['v'] * dt
            if nd.pos[1] < .02:
                nd.pos[1] = .02
                gd['v'][:] = 0
            gd['t'] -= dt
            if gd['t'] <= 0:
                self.giot.remove(gd)
                if nd in self.nodes:
                    self.nodes.remove(nd)
        if self.vay:
            self.vay_tick(dt)
        # mat
        bob = math.sin(self.buoc_cam) * .035
        self.eye[:] = (self.pos[0], self.eye_h + bob, self.pos[2])
        self.sync_gay()

    def ac_tick(self, p, i, dt, px, pz):
        dx, dz = px - p.pos[0], pz - p.pos[2]
        d = math.hypot(dx, dz)
        if p.tt == 'nam':                    # dang nam duoi dat
            p.nga_t += dt
            k = ku_e(p.nga_t / .55)
            p.nga = 1.45 * k
            p.y = .12 * k
            p.tay['L'] = [.4 * k, 0, .8 * k]
            p.tay['R'] = [.6 * k, 0, .9 * k]
            p.buoc_di(dt, 0.0)
            if p.nga_t > p.nam_lau and not self.vay:
                p.tt = 'day'
                p.nga_t = 0.0
            return
        if p.tt == 'day':                    # lom com dung day
            p.nga_t += dt
            k = 1 - ku_e(p.nga_t / 1.1)
            p.nga = 1.45 * k
            p.y = .12 * k
            if p.nga_t > 1.1:
                p.tu_the()
                p.vung_tay = True
                p.tt = 'toi'
            return
        if self.vay:
            return
        p.huong_ve(px, pz, dt, 6)
        if p.tt == 'toi':
            if d > 1.05:
                b = min(d - 1.0, p.spd * dt)
                p.pos[0] += dx / d * b
                p.pos[2] += dz / d * b
                p.buoc_di(dt, 1.4)
                p.tay['R'] = [0, 0, .06]
            else:
                p.buoc_di(dt, 0.0)
                p.cd -= dt
                if p.cd <= 0:
                    p.tt = 'dam'
                    p.dam_t = 0.0
        elif p.tt == 'dam':                  # dam mot cu
            p.dam_t += dt
            k = p.dam_t
            p.vung_tay = False
            p.tay['R'] = [ku_lerp(.3, -.5, ku_e(k / .35)) if k < .35 else
                          ku_lerp(-.5, 1.55, ku_e((k - .35) / .12)), 0, .1]
            if k - dt < .47 <= k:
                if d < 1.45:
                    self.bi_dam()
            if k > .8:
                p.tt = 'toi'
                p.cd = random.uniform(1.1, 1.8)
                p.tay['R'] = [0, 0, .06]
                p.vung_tay = True

    def gay_trung(self):
        """Gay sat dap trung ten gan nhat truoc mat: toe mau, nga ra."""
        f = np.array([-math.sin(self.yaw), 0, -math.cos(self.yaw)], np.float32)
        best, bd = None, 9.0
        for p in self.ac:
            if p.tt in ('nam', 'day'):
                continue
            v = np.array([p.pos[0] - self.pos[0], 0, p.pos[2] - self.pos[2]], np.float32)
            d = float(np.linalg.norm(v))
            if d < KU_GAY_TAM and (d < .5 or float(v @ f) / d > .55) and d < bd:
                best, bd = p, d
        if best is None:
            return
        best.tt = 'nam'
        best.nga_t = 0.0
        best.nam_lau = random.uniform(3.2, 5.0)
        best.yaw = ku_huong(self.pos[0] - best.pos[0], self.pos[2] - best.pos[2])
        best.pos[0] += f[0] * .25
        best.pos[2] += f[2] * .25
        self.sfx.play('dam', 1.0)
        self.sfx.play('toe', .7)
        self.lac = max(self.lac, .025)
        best.sync()
        h = best.dau()
        for i in range(16):
            nd = Node(self.giot_mesh)
            nd.pos[:] = h + np.random.uniform(-.08, .08, 3).astype(np.float32)
            v = np.array([f[0] * random.uniform(1, 3) + random.uniform(-1.2, 1.2),
                          random.uniform(.5, 3.2),
                          f[2] * random.uniform(1, 3) + random.uniform(-1.2, 1.2)], np.float32)
            self.nodes.append(nd)
            self.giot.append(dict(nd=nd, v=v, t=random.uniform(2.5, 5.0)))

    def bi_dam(self):
        self.trung += 1
        self.sfx.play('dam', .9)
        self.lac = max(self.lac, .04)
        self.mau_do = min(1.0, self.mau_do + .10)
        if len(self.mau) < 9:
            self.mau.append((random.choice((random.uniform(.03, .3), random.uniform(.7, .97))),
                             random.uniform(.05, .85), random.uniform(.03, .07)))

    # ------------------------------------------------------------ bi vay kin
    def bat_dau_vay(self):
        self.vay = True
        self.vay_t = 0.0
        self.muc = ""
        self.vung = -1.0
        n = 9
        while len(self.ac) < n:
            r = random.Random(len(self.ac) * 31)
            p = self.nguoi_moi('ac', 80 + len(self.ac), r.uniform(.98, 1.06),
                               (r.uniform(-.6, .6), 0, 9.0), 0.0)
            self.ac.append(p)
            self.ac_moi(p)
        song = [p for p in self.ac]
        a0 = self.yaw
        for i, p in enumerate(song):
            a = a0 + i / len(song) * 6.283
            p.vay_o = (self.pos[0] - math.sin(a) * 1.5, self.pos[2] - math.cos(a) * 1.5)
            p.tt = 'vay'
        self.ac_moc = song[0]                 # ten dung ngay truoc mat se moc mat

    def vay_tick(self, dt):
        self.vay_t += dt
        t = self.vay_t
        px, pz = float(self.pos[0]), float(self.pos[2])
        for i, p in enumerate(self.ac):
            if p.tt != 'vay':
                p.tt = 'vay'
                p.tu_the()
            vx, vz = p.vay_o
            dx, dz = vx - p.pos[0], vz - p.pos[2]
            d = math.hypot(dx, dz)
            if d > .05:
                b = min(d, 3.4 * dt)
                p.pos[0] += dx / d * b
                p.pos[2] += dz / d * b
                p.buoc_di(dt, 1.4)
            else:
                p.buoc_di(dt, 0.0)
            p.nga = max(0.0, p.nga - dt * 3)
            p.y = max(0.0, p.y - dt)
            p.huong_ve(px, pz, dt, 8)
            p.vung_tay = False
            cui = ku_e((t - 1.0) / 1.2)
            p.than_x = -.28 * cui
            p.dau_x = -.50 * cui
            if p is not self.ac_moc or t < 3.6:
                k = (t * 3.1 + i * .37) % 1.0
                p.tay['R'] = [ku_lerp(.4, 1.9, ku_e(k / .4)) if k < .5 else 1.9 - 1.5 * (k - .5) * 2,
                              0, -.2]
                p.tay['L'] = [1.0 + .5 * math.sin(t * 7 + i), 0, -.2]
        # nguoi choi khuyu xuong, nam ngua ra nhin len
        self.eye_h = ku_lerp(KU_MAT, .40, ku_e(t / 1.3))
        if t < 5.8:
            self.pitch += (ku_lerp(.0, .62, ku_e(t / 1.6)) - self.pitch) * min(1.0, dt * 4)
        if t < 4.4 and int(t * 3.3) != int((t - dt) * 3.3):
            self.bi_dam()
            self.mau_do = min(1.0, self.mau_do + .03)
        self.mo = ku_e((t - 2.2) / 3.0) * .5
        # ten truoc mat quy xuong, thoc tay vao mat
        p = self.ac_moc
        if t >= 3.0:                          # ten truoc mat bo lai gan
            a = math.atan2(p.vay_o[0] - px, p.vay_o[1] - pz)
            r = ku_lerp(1.5, 1.05, ku_e((t - 3.0) / 1.0))
            p.vay_o = (px + math.sin(a) * r, pz + math.cos(a) * r)
        if t >= 3.6:
            p.quy = ku_e((t - 3.6) / .8) * .8
            p.than_x = -.7
            p.sync()
            eye = self.eye.copy()
            f = np.array([-math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch),
                          -math.cos(self.yaw) * math.cos(self.pitch)], np.float32)
            k = ku_e((t - 4.2) / 1.6)
            p0, _ = p._tay['R']
            huong = (eye - p0) / max(1e-3, float(np.linalg.norm(eye - p0)))
            dich = eye - huong * ku_lerp(.9, .22, k)
            p.tay_huong['R'] = dich - p0
            p.tay_huong['L'] = (eye + f * .35 + np.array([0, .2, 0], np.float32)) - p._tay['L'][0]
            self.tay_moc.visible = k > .05
            self.tay_moc.pos[:] = dich
            self.tay_moc.Rm = (huong_toi(huong) @ rot_x(-math.pi / 2) * 1.4).astype(np.float32)
            self.pitch += (.30 - self.pitch) * min(1.0, dt * 2)
        if t - dt < 5.8 <= t:
            self.sfx.play('toe', 1.0)
            self.sfx.play('dam', .6)
        if t >= 5.8:
            self.den = 1.0
            self.tay_moc.visible = False
        if t >= 8.6:
            self.xong = True

    def chay_danh(self, dt, inp):
        self.danh_tick(dt, inp)

    def sync_gay(self):
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        v = self.vung
        if v < 0:
            a = 0.0
        else:
            a = ku_e(v / .32) if v < .4 else 1.0 - ku_e((v - .55) / .45)
        Rs = rot_z(.40 + .45 * a) @ rot_x(-.40 - 1.35 * a)
        off = np.array([.25 - .15 * a, -.25 + .02 * a, -.50 - .06 * a], np.float32)
        self.vm.pos[:] = self.eye + R @ off
        self.vm.Rm = (R @ Rs).astype(np.float32)
        self.vm.visible = not self.vay

    # ------------------------------------------------------------ ve
    def frame(self, Rd):
        nodes = list(self.nodes)
        for p in self.nguoi:
            nodes += p.nodes
        if self.choi and self.vm.visible:
            nodes.append(self.vm)
        yaw, pitch = self.yaw, self.pitch
        if self.lac:
            yaw += math.sin(self.tong * 51) * self.lac
            pitch += math.sin(self.tong * 43) * self.lac
        f = np.array([-math.sin(yaw) * math.cos(pitch), math.sin(pitch),
                      -math.cos(yaw) * math.cos(pitch)], np.float32)
        sang = sorted(self.sang, key=lambda L: float(np.sum((L.pos - self.eye) ** 2)))[:6]
        return Rd.render(nodes, self.eye, yaw, pitch, sang, ambient=self.amb,
                         fog=self.fog, grain=2.2)

    def ve(self, screen, ui, text_out):
        W, H = screen.get_size()
        # mau phim cu: am vang nhe + toi goc
        if not hasattr(self, '_phim') or self._phim.get_size() != (W, H):
            self._phim = pygame.Surface((W, H))
            self._phim.fill((255, 236, 206))
            w2, h2 = W // 8, H // 8
            yy, xx = np.mgrid[0:h2, 0:w2]
            r = np.sqrt(((xx - w2 / 2) / (w2 / 2)) ** 2 + ((yy - h2 / 2) / (h2 / 2)) ** 2)
            a = (np.clip((r - .55) / .75, 0, 1) ** 1.6 * 200).astype(np.uint8)
            nho = pygame.Surface((w2, h2), pygame.SRCALPHA)
            nho.fill((0, 0, 0, 0))
            pa = pygame.surfarray.pixels_alpha(nho)
            pa[:, :] = a.T
            del pa
            self._goc = pygame.transform.smoothscale(nho, (W, H))
        screen.blit(self._phim, (0, 0), special_flags=pygame.BLEND_MULT)
        screen.blit(self._goc, (0, 0))
        if self.mo > .02:                                  # mo dan
            k = 1 + int(self.mo * 9)
            nho = pygame.transform.smoothscale(screen, (max(8, W // (k * 2)), max(8, H // (k * 2))))
            screen.blit(pygame.transform.smoothscale(nho, (W, H)), (0, 0))
            tt = pygame.Surface((W, H))
            tt.fill((0, 0, 0))
            tt.set_alpha(int(150 * self.mo))
            screen.blit(tt, (0, 0))
        if self.mau_do > 0:
            do = pygame.Surface((W, H), pygame.SRCALPHA)
            a = int(min(.5, self.mau_do) * 120)
            do.fill((120, 0, 0, a))
            screen.blit(do, (0, 0))
            lop = pygame.Surface((W, H), pygame.SRCALPHA)
            for i, (x, y, r) in enumerate(self.mau):
                rg = random.Random(i * 97 + int(x * 1000))
                rr = int(r * H)
                cx, cy = int(x * W), int(y * H)
                for _ in range(7):
                    dx, dy = rg.uniform(-1, 1) * rr, rg.uniform(-1, 1) * rr * .7
                    pygame.draw.circle(lop, (118, 6, 10, 190), (int(cx + dx), int(cy + dy)),
                                       max(2, int(rr * rg.uniform(.25, .6))))
                for _ in range(3):
                    dx = int(rg.uniform(-.7, .7) * rr)
                    w_ = max(2, int(rr * .12))
                    h_ = int(rr * rg.uniform(.8, 2.2))
                    pygame.draw.rect(lop, (100, 4, 8, 190), (cx + dx, cy, w_, h_))
                    pygame.draw.circle(lop, (100, 4, 8, 190), (cx + dx + w_ // 2, cy + h_), w_)
            screen.blit(lop, (0, 0))
        if self.choi and not self.vay:
            ui.ve_tam_ngam(screen, False)
            slots = [dict(id='tay', label='Trống', have=True),
                     dict(id='gay_sat', label='Gậy sắt', have=True)]
            ui.ve_thanh_do(screen, slots, {'L': 0, 'R': 1})
        if self.muc:
            ui.ve_muc_tieu(screen, self.muc)
        if self.loi and self.tong < self.loi[2]:
            ui.ve_thoai(screen, self.loi[0], self.loi[1])
        if self.den > 0:
            s = pygame.Surface((W, H))
            s.fill((0, 0, 0))
            s.set_alpha(int(255 * min(1.0, self.den)))
            screen.blit(s, (0, 0))

DN_LUA_CAO = 1.0                         # dom lua con lai cua con quai
DN_CUA_KHOA = (0.0, 1.30, DN_EXIT_Z + .34)   # lo khoa tren cong sau ghe
DN_SK_CONG = (-.55, DN_EXIT_Z + 1.05)    # cho bo xuong dung truoc cong
DN_SK_VAI_R = _tl((.53, 3.28, .10))
DN_SK_VAI_L = _tl((-.53, 3.28, .10))
DN_SK_HONG_R = _tl((.30, 1.93, .10))
DN_SK_HONG_L = _tl((-.30, 1.93, .10))


def dn_build_lua_nho():
    """Dom lua nho con lai sau khi con quai tan bien."""
    m = Mesh()
    m.box((0, 0, 0), (.16, .16, .16), (255, 120, 80), em=1.6)
    m.box((0, .10, 0), (.11, .14, .11), (255, 170, 100), em=1.7)
    m.box((0, .20, 0), (.06, .10, .06), (255, 220, 150), em=1.8)
    m.box((0, .02, 0), (.08, .08, .08), (255, 246, 220), em=2.0)
    for a in range(4):
        x, z = math.cos(a * 1.57) * .09, math.sin(a * 1.57) * .09
        m.box((x, .05, z), (.05, .09, .05), (255, 100, 70), em=1.5)
    return m


# =============================================================================
# 5. AM THANH
# =============================================================================

class DnSfx:
    def __init__(self):
        self.ok = False
        self.s = {}
        self.master = 1.0
        self.ch_nhac = None
        self.ch_cang = None
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
            pygame.mixer.init()
            self.sr, _, self.ch = pygame.mixer.get_init()
            rng = np.random.default_rng(9)
            sr = self.sr

            def mk(a, vol=1.0):
                a = (np.clip(a, -1, 1) * 30000 * vol).astype(np.int16)
                if self.ch == 2:
                    a = np.stack([a, a], axis=1)
                return pygame.sndarray.make_sound(np.ascontiguousarray(a))

            def lp(x, k):
                return np.convolve(x, np.ones(k) / k, mode='same')

            t = np.arange(int(sr * .13)) / sr
            self.s['step'] = mk(lp(rng.normal(0, 1, len(t)), 16) * np.exp(-t * 36) * 2.1, .50)
            t = np.arange(int(sr * .12)) / sr
            self.s['jump'] = mk(lp(rng.normal(0, 1, len(t)), 30) * np.exp(-t * 30) * 2, .35)
            t = np.arange(int(sr * .8)) / sr
            self.s['chime'] = mk((np.sin(2 * np.pi * 540 * t) + .5 * np.sin(2 * np.pi * 810 * t))
                                 * np.exp(-t * 4.6) * .4, .75)
            t = np.arange(int(sr * 1.5)) / sr
            self.s['crack'] = mk((lp(rng.normal(0, 1, len(t)), 5) * np.exp(-t * 9) * 3.2
                                  + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 3)) * .5, .9)
            t = np.arange(int(sr * .30)) / sr
            self.s['lau'] = mk(lp(rng.normal(0, 1, len(t)), 22)
                               * np.sin(np.pi * t / t[-1]) * 3.0, .30)
            t = np.arange(int(sr * 2.6)) / sr
            g = (np.sin(2 * np.pi * 52 * t * (1 + .04 * np.sin(t * 5)))
                 + .6 * np.sin(2 * np.pi * 31 * t)) * np.exp(-t * 1.1)
            self.s['growl'] = mk(g * .55, .85)
            t = np.arange(int(sr * 3.4)) / sr
            r = (np.sin(2 * np.pi * 44 * t) + .7 * np.sin(2 * np.pi * 66 * t)
                 + lp(rng.normal(0, 1, len(t)), 40) * 3.0)
            self.s['roar'] = mk(r * np.exp(-t * .7) * .55, 1.0)
            t = np.arange(int(sr * .5)) / sr
            self.s['hit'] = mk((lp(rng.normal(0, 1, len(t)), 6) * np.exp(-t * 12) * 2.4
                                + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 14)) * .6, .8)
            t = np.arange(int(sr * .26)) / sr               # rut bang dan ra
            self.s['nap_ra'] = mk((lp(rng.normal(0, 1, len(t)), 3) * np.exp(-t * 34) * 1.2
                                   + np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 44) * .30
                                   + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 26) * .18), .42)
            t = np.arange(int(sr * .30)) / sr               # dong bang vao
            self.s['nap_vao'] = mk((lp(rng.normal(0, 1, len(t)), 6) * np.exp(-t * 26) * 1.5
                                    + np.sin(2 * np.pi * 150 * t) * np.exp(-t * 17) * .75
                                    + np.sin(2 * np.pi * 760 * t) * np.exp(-t * 38) * .22), .52)
            t = np.arange(int(sr * .22)) / sr               # len nong
            self.s['nap_len'] = mk((lp(rng.normal(0, 1, len(t)), 2) * np.exp(-t * 40) * 1.3
                                    + np.sin(2 * np.pi * 2550 * t) * np.exp(-t * 60) * .34
                                    + np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 48) * .26), .40)
            t = np.arange(int(sr * 4.5)) / sr
            self.s['rumble'] = mk(lp(rng.normal(0, 1, len(t)), 95) * 9
                                  * np.minimum(1, t * 2) * np.minimum(1, (4.5 - t) * 2), .9)
            t = np.arange(int(sr * 2.0)) / sr
            self.s['holy'] = mk((np.sin(2 * np.pi * 320 * t) + .6 * np.sin(2 * np.pi * 480 * t)
                                 + .4 * np.sin(2 * np.pi * 640 * t))
                                * np.exp(-t * 1.5) * .40, .85)
            t = np.arange(int(sr * .9)) / sr
            self.s['die'] = mk((np.sin(2 * np.pi * 140 * np.exp(-t * 2) * t) * 2
                                + lp(rng.normal(0, 1, len(t)), 20) * 2) * np.exp(-t * 2.4) * .6, .9)
            # --- den lam lai
            t = np.arange(int(sr * .55)) / sr               # xuc tu vut qua
            env = np.sin(np.pi * np.clip(t / .55, 0, 1)) ** 2
            self.s['vut'] = mk(lp(rng.normal(0, 1, len(t)), 9) * env * 2.6, .8)
            t = np.arange(int(sr * 1.1)) / sr               # dan vao vat sieu cung: coong
            c = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dk) * a
                    for f, dk, a in ((523, 3.2, .5), (1187, 4.5, .35), (1931, 6.0, .25),
                                     (2873, 8.0, .18)))
            c = c + lp(rng.normal(0, 1, len(t)), 2) * np.exp(-t * 60) * .8
            self.s['cong'] = mk(c * .75, .9)
            t = np.arange(int(sr * .45)) / sr               # xuc tu dam xuyen thit
            self.s['dam'] = mk((lp(rng.normal(0, 1, len(t)), 12) * np.exp(-t * 14) * 2.2
                                + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10) * .9) * .7, .95)
            t = np.arange(int(sr * 1.6)) / sr               # shotgun
            self.s['shotgun'] = mk((lp(rng.normal(0, 1, len(t)), 3) * np.exp(-t * 7) * 3.0
                                    + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 5) * 1.2
                                    + lp(rng.normal(0, 1, len(t)), 40) * np.exp(-t * 2.2) * 2.0)
                                   * .6, 1.0)
            t = np.arange(int(sr * 2.2)) / sr               # cua no tung
            self.s['no'] = mk((lp(rng.normal(0, 1, len(t)), 4) * np.exp(-t * 4) * 3.2
                               + lp(rng.normal(0, 1, len(t)), 60) * np.exp(-t * 1.4) * 5
                               + np.sin(2 * np.pi * 38 * t) * np.exp(-t * 2) * 1.2) * .6, 1.0)
            t = np.arange(int(sr * .5)) / sr                # dap vao cua da
            self.s['dap'] = mk((lp(rng.normal(0, 1, len(t)), 25) * np.exp(-t * 12) * 4
                                + np.sin(2 * np.pi * 48 * t) * np.exp(-t * 9) * 1.4) * .6, .95)
            t = np.arange(int(sr * 2.4)) / sr               # da do vo vun
            g_ = lp(rng.normal(0, 1, len(t)), 7) * (np.exp(-t * 2.2)
                                                   + .5 * np.exp(-np.abs(t - .5) * 9)
                                                   + .4 * np.exp(-np.abs(t - 1.0) * 10))
            self.s['go'] = mk((g_ * 2.6 + np.sin(2 * np.pi * 42 * t) * np.exp(-t * 2.6)) * .6, 1.0)
            t = np.arange(int(sr * .7)) / sr                # chum chia leng keng
            lk = np.zeros(len(t))
            for i, (t0, f) in enumerate(((0, 2900), (.07, 3700), (.15, 3200), (.26, 4100), (.38, 3500))):
                tt = np.clip(t - t0, 0, None)
                lk += (t >= t0) * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 28) * (1 - i * .12)
            self.s['leng'] = mk(lk * .35, .55)
            t = np.arange(int(sr * .35)) / sr               # can gat
            self.s['gat'] = mk((np.sin(2 * np.pi * 180 * t) * np.exp(-t * 20)
                                + lp(rng.normal(0, 1, len(t)), 3) * np.exp(-t * 40)) * .6, .7)
            t = np.arange(int(sr * .9)) / sr                # cua da troi len
            self.s['cua'] = mk(lp(rng.normal(0, 1, len(t)), 30) * np.minimum(1, t * 8)
                               * np.exp(-t * 2.5) * 3.0, .8)
            t = np.arange(int(sr * .3)) / sr                # lat trang giay
            self.s['lat'] = mk(lp(rng.normal(0, 1, len(t)), 4)
                               * np.sin(np.pi * t / t[-1]) ** 2 * 1.6, .4)
            t = np.arange(int(sr * 1.2)) / sr               # mau tung toe
            self.s['toe'] = mk(lp(rng.normal(0, 1, len(t)), 10) * np.exp(-t * 5) * 2.4, .8)
            t = np.arange(int(sr * .22)) / sr               # cai tat
            self.s['tat'] = mk((lp(rng.normal(0, 1, len(t)), 2) * np.exp(-t * 38) * 2.8
                                + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30)), .85)
            t = np.arange(int(sr * .32)) / sr               # chim hot
            f = 2900 + 700 * np.sin(2 * np.pi * 7 * t) - 900 * t
            self.s['chim'] = mk(np.sin(2 * np.pi * np.cumsum(f) / sr)
                                * np.sin(np.pi * t / t[-1]) ** 2
                                * (.55 + .45 * np.sin(2 * np.pi * 21 * t)), .35)
            t = np.arange(int(sr * 3.6)) / sr               # chuong nha tho
            ch = np.zeros(len(t))
            for k, a, d in ((.5, .6, 1.0), (1.0, 1.0, 1.6), (1.19, .5, 2.2), (1.5, .45, 2.6),
                            (2.0, .35, 3.0), (2.52, .2, 3.6), (3.0, .15, 4.4)):
                ch += np.sin(2 * np.pi * 392 * k * t) * a * np.exp(-t * d)
            self.s['chuong'] = mk(ch * .45, .8)
            t = np.arange(int(sr * 2.8)) / sr               # vo tay
            vt = np.zeros(len(t))
            for _ in range(260):
                i0 = int(rng.uniform(0, len(t) - sr * .05))
                n_ = int(sr * .04)
                vt[i0:i0 + n_] += lp(rng.normal(0, 1, n_), 2) * np.exp(-np.arange(n_) / sr * 90)
            vt *= np.minimum(1, t * 3) * np.minimum(1, (t[-1] - t) * 1.2)
            self.s['vo_tay'] = mk(vt * .5, .7)
            self.ok = True
            self.nhac(mk)
        except Exception:
            self.ok = False

    # ---------------------------------------------------------------- nhac nen
    def nhac(self, mk):
        """Hai lop nhac tu tong hop: lop nen luc nao cung chay, lop cang
        chi to dan len khi con quai lai gan."""
        sr = self.sr
        rng = np.random.default_rng(4)
        BAR = 8.0                      # moi hop am 8 giay
        HOP = [(146.83, 174.61, 220.00),      # Re thu
               (116.54, 146.83, 174.61),      # Si giang
               (98.00, 116.54, 146.83),       # Sol thu
               (110.00, 138.59, 164.81)]      # La
        n = int(sr * BAR * len(HOP))
        t = np.arange(n, dtype=np.float32) / sr
        nen = np.zeros(n, np.float32)

        # --- tieng ren tram chay suot ca ban
        for f, a in ((36.71, .15), (73.42, .10), (110.13, .04)):
            nen += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a
        nen *= (1 + .05 * np.sin(2 * np.pi * t / 11.0))

        # --- dan day keo hop am, moi hop am mo dan vao roi tat dan
        nb = int(sr * BAR)
        for i, hop in enumerate(HOP):
            i0 = i * nb
            tb = np.arange(nb, dtype=np.float32) / sr
            env = np.sin(np.pi * np.clip(tb / BAR, 0, 1)) ** 1.35
            lop = np.zeros(nb, np.float32)
            for f in hop:
                for det, g in ((1.0, 1.0), (1.003, .40), (0.997, .40), (2.0, .16)):
                    ph = rng.uniform(0, 6)
                    vib = 1 + .0012 * np.sin(2 * np.pi * (4.3 + g) * tb)
                    lop += np.sin(2 * np.pi * f * det * tb * vib + ph) * g
            lop /= 5.4
            nen[i0:i0 + nb] += lop * env * 1.05

        # --- vai tieng chuong roi rac theo thang Re thu
        THANG = [293.66, 329.63, 349.23, 392.00, 440.00, 466.16, 523.25,
                 587.33, 698.46]
        gio = 2.4
        while gio < BAR * len(HOP) - 2.0:
            f = THANG[rng.integers(0, len(THANG))]
            d = float(rng.uniform(1.8, 3.4))
            m = int(sr * d)
            tb = np.arange(m, dtype=np.float32) / sr
            v = (np.sin(2 * np.pi * f * tb) * np.exp(-tb * 1.9)
                 + .38 * np.sin(2 * np.pi * f * 2.01 * tb) * np.exp(-tb * 3.1)
                 + .16 * np.sin(2 * np.pi * f * 3.02 * tb) * np.exp(-tb * 4.6))
            i0 = int(sr * gio)
            m = min(m, n - i0)
            nen[i0:i0 + m] += v[:m] * float(rng.uniform(.16, .26))
            gio += float(rng.uniform(3.0, 6.5))

        # --- lop cang: hai not cach nhau nua cung, rung len
        cang = np.zeros(n, np.float32)
        for f, a in ((146.83, .5), (155.56, .5), (293.66, .22), (311.13, .22)):
            run = 1 + .55 * np.sin(2 * np.pi * 6.7 * t + f)
            cang += np.sin(2 * np.pi * f * t) * run * a
        cang += np.sin(2 * np.pi * 41 * t) * .35
        cang *= (.55 + .45 * np.sin(2 * np.pi * t / 6.0) ** 2)

        def vong(x, vol):
            """Chuan hoa roi noi dau voi duoi cho chay vong khong bi cop."""
            x = x / (np.abs(x).max() + 1e-6)
            k = int(sr * 2.0)
            f = np.linspace(0, 1, k, dtype=np.float32)
            x[:k] = x[:k] * f + x[-k:] * (1 - f)
            x = x[:-k]
            return mk(x, vol)

        self.s['nhac'] = vong(nen, .34)
        self.s['cang'] = vong(cang, .30)
        # --- nhac hop dan cho doan ki uc
        NOT = [659.25, 783.99, 1046.5, 987.77, 880.0, 783.99, 659.25, 783.99,
               698.46, 880.0, 1046.5, 880.0, 783.99, 659.25, 587.33, 659.25,
               659.25, 783.99, 1046.5, 1174.7, 1046.5, 987.77, 880.0, 783.99,
               698.46, 659.25, 587.33, 523.25, 587.33, 659.25, 523.25, 0.0]
        BASS = [261.63, 220.0, 174.61, 196.0, 261.63, 220.0, 174.61, 196.0]
        nt = .46
        m_ = int(sr * nt * len(NOT)) + int(sr * 2.5)
        ku = np.zeros(m_, np.float32)
        tb = np.arange(int(sr * 2.4), dtype=np.float32) / sr
        for i_, f in enumerate(NOT):
            if f <= 0:
                continue
            v = (np.sin(2 * np.pi * f * tb) + .3 * np.sin(2 * np.pi * f * 2.0 * tb) * np.exp(-tb * 3)
                 + .12 * np.sin(2 * np.pi * f * 3.01 * tb) * np.exp(-tb * 5)) * np.exp(-tb * 2.2)
            i0 = int(sr * nt * i_)
            ku[i0:i0 + len(v)] += v * .32
        for i_, f in enumerate(BASS):
            tb2 = np.arange(int(sr * nt * 4), dtype=np.float32) / sr
            v = np.sin(2 * np.pi * f * tb2) * np.sin(np.pi * tb2 / tb2[-1]) * .22
            i0 = int(sr * nt * 4 * i_)
            ku[i0:i0 + len(v)] += v
        self.s['kiuc'] = vong(ku, .30)
        self.ch_kiuc = None
        self.kiuc_v = 0.0
        self.nen_tat = False
        self.ch_nhac = self.s['nhac'].play(-1)
        self.ch_cang = self.s['cang'].play(-1)
        self.dat_am(1.0, 0.0)

    def dat_am(self, master=1.0, cang=0.0):
        """master = nut am luong trong cai dat, cang = 0..1 theo do no lai gan."""
        self.master = max(0.0, min(1.0, float(master)))
        if not self.ok:
            return
        try:
            tat = getattr(self, 'nen_tat', False)
            if self.ch_nhac:
                self.ch_nhac.set_volume(0.0 if tat else 0.62 * self.master)
            if self.ch_cang:
                self.ch_cang.set_volume(0.0 if tat else
                                        0.70 * self.master * max(0.0, min(1.0, cang)))
            if getattr(self, 'ch_kiuc', None):
                self.ch_kiuc.set_volume(.55 * self.master * self.kiuc_v)
        except Exception:
            pass

    def ki_uc(self, v=None, nen=None):
        """Nhac hop dan cua doan ki uc. nen=True thi tat nhac nen cua den."""
        if v is not None:
            self.kiuc_v = float(v)
        if nen is not None:
            self.nen_tat = bool(nen)
        if not self.ok:
            return
        try:
            if self.kiuc_v > 0 and self.ch_kiuc is None:
                self.ch_kiuc = self.s['kiuc'].play(-1)
            if self.kiuc_v <= 0 and self.ch_kiuc is not None and not self.nen_tat:
                self.ch_kiuc.stop()
                self.ch_kiuc = None
            self.dat_am(self.master, 0.0)
        except Exception:
            pass

    def play(self, k, vol=1.0):
        if self.ok and k in self.s and self.master > 0.001:
            try:
                self.s[k].set_volume(vol * self.master)
                self.s[k].play()
            except Exception:
                pass


# =============================================================================
# 6. TAY NGUOI CHOI
# =============================================================================
def dn_vm_hand(side=1):
    m = Mesh()
    x = DN_VM_X * side
    ng_forearm(m, x, -.215, -.355)
    m.box((x, -.205, -.487), (.106, .112, .120), NG_SKIN, em=DN_EM_VM)
    for i in range(3):
        m.box((x + .040 * side, -.165, -.515 + i * .036),
              (.032, .028, .032), (168, 130, 100), em=DN_EM_VM)
    return m


def dn_vm_cross(side=-1):
    """Ban tay nam thanh gia, dua ra truoc."""
    m = Mesh()
    x = DN_VM_X * side
    ng_forearm(m, x, -.200, -.350)
    m.box((x, -.186, -.482), (.108, .110, .120), NG_SKIN, em=DN_EM_VM)
    m.box((x, -.150, -.600), (.070, .330, .052), (132, 96, 58), em=.45)
    m.box((x, -.090, -.600), (.250, .070, .052), (132, 96, 58), em=.45)
    m.box((x, -.090, -.628), (.220, .046, .016), (190, 154, 100), em=.70)
    m.box((x, -.150, -.628), (.044, .290, .016), (190, 154, 100), em=.70)
    return m


def dn_vm_cross_glow(side=-1):
    """Thanh gia loe sang khi dang day Chua Te ra."""
    m = Mesh()
    x = DN_VM_X * side
    m.box((x, -.150, -.640), (.110, .400, .030), DN_HOLY, em=2.6)
    m.box((x, -.090, -.640), (.330, .110, .030), DN_HOLY, em=2.6)
    return m


# =============================================================================
# 7. TRO CHOI
# =============================================================================
DN_MESH_CUA = {'legL': 'leg', 'legR': 'leg', 'armL': 'arm', 'armR': 'arm',
               'pelvis': 'pelvis', 'spine': 'spine', 'ribs': 'ribs', 'vai': 'vai'}
DN_LAU_NX, DN_LAU_NY = 15, 10        # luoi bui tren bang chu
DN_LAU_CHOI = 1.75                   # ban kinh mieng gie lau, tinh theo o luoi
DN_LAU_XONG = 0.965                  # xoa duoc bao nhieu thi coi nhu sach


class Chapter3:
    """Chuong 3. Cung giao dien voi Game, Chapter va Chapter2."""

    area = 'temple'
    TEN_DO = {'den': 'Đèn pin', 'sung': 'Súng', 'thanh': 'Thánh giá',
              'cuon': 'Cuộn giấy', 'giay': 'Tờ giấy', 'bua': 'Lá bùa',
              'khoa_den': 'Chìa khoá cổng', 'shotgun': 'Shotgun'}

    def __init__(self, rw=448, rh=252, fov=76, inv=None):
        self.R = Renderer(rw, rh, fov)
        self.W = DnWorld()
        self.nav = Nav((DN_X0, DN_X1, DN_Z0, DN_Z1), self.W.blockers,
                       cell=0.40, pad=0.46)
        self.events = []
        self.eyelid = 0.0
        self.opt = {'fog': True, 'volume': 1.0}
        self._am = (-1.0, -1.0)
        self.next_chapter = False
        self.done = False
        self.inv = dict(torch=False, batt=0, gun=False, ammo=0, box=0, le=0,
                        cross=False, cuon=False, giay_quy=False, bua=False, khoa_den=False,
                        sg=False, sg_nap=0, sg_du=0)
        if inv:
            for k in self.inv:
                if k in inv:
                    self.inv[k] = inv[k]
        self.torch_batt = float((inv or {}).get('torch_batt', 150.0))
        self.torch_on = False
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['gun'] else None
        # --- nguoi choi, bat dau o dau con duong do, bo xuong di canh
        self.pos = np.array([DN_CAU_SPAWN[0], 0.0, DN_CAU_SPAWN[1]], np.float32)
        self.yaw, self.pitch = 0.0, -0.04
        self.vel_y = 0.0
        self.on_ground = True
        self.coyote = DN_COYOTE
        self.jump_buf = 0.0
        self.crouch = False
        self.eye_h = DN_EYE_STAND
        self.bob = 0.0
        self.step_t = 0.0
        self.step_cd = 0.0
        self.total = 0.0
        self.t = 0.0
        self.phase = 'CAU'
        self.fade = 1.0
        self.white = 0.0
        self.red = 0.0
        self.flash = 0.0
        self.shake = 0.0
        self.dread = 0.0
        self.deaths = 0
        self.chet_han = False
        self.chet_t = 0.0
        self.note = ""
        self.note_t = 0.0
        self.prompt = ""
        self.sub = None
        self.dlg = None
        self.talk = 0.0
        self.talk_key = None
        self.objective = ""
        self.recoil = 0.0
        self.muzzle = 0.0
        self.nap = 0.0
        self.nap_i = 0
        self.chu = []                   # cac chu co da lay duoc (so thu tu 0..7)
        self.cross_t = DN_CROSS_HOLD
        self.cross_cd = 0.0
        self.cross_on = False
        self.seen = False
        self.seen_t = 0.0
        self.ru = 0.0                   # no vua ru len
        self.sfx = DnSfx()
        # --- lau bui
        self.lau = None                 # tru dang lau
        self.lau_c = [0.5, 0.5]         # vi tri gie lau tren bang, 0..1
        self.lau_sang = 0.0             # dang khoe chu vua hien
        self.lau_sfx = 0.0
        self.cho_cuon = False
        # --- cuon giay
        self.ct = 0.0
        self.call_i = 0
        self.call_seq = []
        self.bay = []                   # 8 chu dang bay vao giua man hinh
        self.cuon_ra = False            # cuon giay da hien ra ngoai doi
        self.cuon_cam = False           # da nhat len tay
        self.tia = 0.0                  # tia nang luong dang ban
        self.door_y = 0.0
        # --- con quai
        self.zone = 'tien'
        self.lord = DnMu(self.nav, DN_MU_HOME)
        for nd in self.lord.nodes:
            nd.zone = 'den'
            self.W.always.append(nd)
        self.lord_woke = False
        self.lord_chet = False
        # --- bo xuong o tien phong
        self.skel = {}
        for bid, kind in DN_MESH_CUA.items():
            nd = Node(ng_build_bone(kind))
            nd.zone = 'tien'
            self.skel[bid] = nd
            self.W.always.append(nd)
        self.sk_skull = Node(ng_build_skull())
        self.sk_jaw = Node(ng_build_jaw())
        self.sk_neck = Node(ng_build_neck())
        for nd in (self.sk_skull, self.sk_jaw, self.sk_neck):
            nd.zone = 'tien'
            self.W.always.append(nd)
        self.skel_root = np.array([-1.0, 0.0, DN_CAU_SPAWN[1] - 1.0], np.float32)
        self.skel_theo = True            # dang di canh nguoi choi tren duong do
        self.skel_yaw = 0.0
        self.skel_step = 0.0
        self.skel_walk = False
        self.skel_gone = False
        # --- den
        self.torch_light = Light((0, 0, 0), (255, 246, 216), 0.0, 9.5,
                                 direction=(0, 0, -1), inner_deg=17, outer_deg=35)
        self.flash_gun = Light((0, 0, 0), (255, 238, 196), 0.0, 9.0)
        self.eye_light = Light((0, 2, 0), (255, 44, 34), 0.9, 5.5)
        self.holy_light = Light((0, 2, 0), DN_HOLY, 1.1, 8.0)
        self.cross_light = Light((0, 1, 0), DN_HOLY, 0.0, 6.0)
        self.cuon_light = Light((0, 1.3, 0), (236, 226, 170), 0.0, 10.0)
        self.exit_light = Light((0, 2.4, DN_EXIT_Z - 1.0), DN_HOLY, 0.0, 11.0)
        # --- tay
        self.vmHand = Node(dn_vm_hand(1))
        self.vmTorch = Node(vm_torch(-1))
        self.vmLens = Node(vm_torch_lens(-1))
        self.vmGun = Node(vm_gun(1))
        self.vmFlash = Node(vm_muzzle(1))
        self.vmCross = Node(dn_vm_cross(-1))
        self.vmCrossG = Node(dn_vm_cross_glow(-1))
        self.vmCuon = Node(dn_vm_cuon(1))
        self.vmBang = Node(vm_bang_dan(1))
        self.vmSg = Node(dn_vm_shotgun(1))
        self.vmSgChop = Node(dn_vm_sg_chop(1))
        self.vms = [self.vmHand, self.vmTorch, self.vmLens, self.vmGun,
                    self.vmFlash, self.vmCross, self.vmCrossG, self.vmCuon,
                    self.vmBang, self.vmSg, self.vmSgChop]
        self.cuon_pos = np.array([0.0, 1.25, 0.0], np.float32)
        # --- den moi: giay vang, tia sang, cot bua, la bua, chia khoa, khoi
        W = self.W
        W._zone = 'den'
        self.tia_nd = []
        for sd in W.seals:
            nd = W.add(dn_build_tia(), (sd['at'][0], 5.0, sd['at'][1]), always=True)
            nd.visible = False
            self.tia_nd.append(nd)
        self.cot_bua = W.add(dn_build_cot_bua(), (DN_CIRCLE[0], -3.2, DN_CIRCLE[1]), always=True)
        self.cot_bua.visible = False
        self.bua_nd = W.add(dn_build_bua(), (DN_CIRCLE[0], 3.45, DN_CIRCLE[1]), always=True)
        self.bua_nd.visible = False
        self.khoa_nd = W.add(dn_build_khoa_den(), (0, -50, 0), always=True)
        self.khoa_nd.visible = False
        self.khoi = []
        for i in range(30):
            nd = W.add(ng_build_khoi(), (0, -50, 0), always=True)
            nd.visible = False
            self.khoi.append(nd)
        self.bua_light = Light((DN_CIRCLE[0], 3.6, DN_CIRCLE[1]), (255, 210, 120), 0.0, 8.0)
        self.hop_t = self.tan_t = 0.0
        self.bua_ra = False
        self.beco_t = -1.0
        self.mo_cong = False
        self.doc_mo, self.doc_k = False, 0.0
        self.quy_tinh = -1.0
        self.den_init()
        self.sync_skeleton(0.0)

    # ------------------------------------------------------------ loi thoai
    def say(self, who, text, dur, delay=0.0):
        self.sub = (who, text, self.total + delay + dur, self.total + delay)

    def start_dialog(self, lines, then=None):
        if not lines:                 # chua co cau nao (cho Khoi viet sau): chay tiep luon
            if then:
                then()
            return
        self.dlg = dict(lines=lines, i=0, then=then)
        self.sfx.play('chime', .5)

    def nhip_nhai(self):
        """Sang cau moi thi bat dau mot luot nhai moi, dai bang cau do.
        Noi xong la ngam mieng, du chu van con tren man hinh doi bam E."""
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            key = ('dlg', id(self.dlg), self.dlg['i'])
        elif self.sub and self.total >= self.sub[3]:
            who, txt = self.sub[0], self.sub[1]
            key = ('sub', who, txt)
        else:
            who, txt, key = None, "", None
        if key != self.talk_key:
            self.talk_key = key
            self.talk = ng_lau_nhai(txt) if who else 0.0

    def advance_dialog(self):
        d = self.dlg
        d['i'] += 1
        if d['i'] >= len(d['lines']):
            self.dlg = None
            self.talk = 0.0
            if d['then']:
                d['then']()

    def toast(self, text, dur=2.6):
        self.note, self.note_t = text, self.total + dur

    # ------------------------------------------------------------ anh sang
    def trong_vung_sang(self):
        px, pz = float(self.pos[0]), float(self.pos[2])
        for (x, z) in DN_BRAZ:
            if (px - x) ** 2 + (pz - z) ** 2 < DN_BRAZ_R ** 2:
                return True
        return False

    def bi_nhin_thay(self):
        """Con nay khong mu: anh sang la thu keo no toi."""
        if self.lord.state in ('ngu', 'chet', 'kich') or self.lord_chet:
            return False
        if self.torch_on and self.torch_batt > 0 and self.co('den'):
            return True
        if self.lau is not None:
            return True
        if self.cross_on:
            return True
        if self.lord.dist_to((float(self.pos[0]), float(self.pos[2]))) < DN_LORD_SEE:
            return True
        return self.trong_vung_sang()

    # ------------------------------------------------------------ do dac
    def co(self, k):
        return self.hL == k or self.hR == k

    O_DO = (('den', lambda g: g.inv['torch']), ('sung', lambda g: g.inv['gun']),
            ('shotgun', lambda g: g.inv['sg']),
            ('thanh', lambda g: g.inv['cross']), ('giay', lambda g: g.inv['giay_quy']),
            ('bua', lambda g: g.inv['bua']), ('khoa_den', lambda g: g.inv['khoa_den']))

    def thanh_do(self):
        """Dung ra danh sach o do cho thanh hai tay o cuoi man hinh.
        Thu tu o cung la thu tu phim 1-4."""
        slots = [dict(id='tay', label='Trống', have=True)]
        for k, co in self.O_DO:
            slots.append(dict(id=k, label=self.TEN_DO.get(k, k), have=bool(co(self))))
            if k == 'xuong':
                slots[-1]['so'] = len(self.carried)        # dang mang bao nhieu khuc
        idx = {st['id']: i for i, st in enumerate(slots)}
        return slots, {'L': idx.get(self.hL or 'tay', 0),
                       'R': idx.get(self.hR or 'tay', 0)}

    def pack_view(self):
        tay = [(self.TEN_DO.get(self.hL), self.hL or 'tay'),
               (self.TEN_DO.get(self.hR), self.hR or 'tay')]
        do = []
        for k, c in (('den', 'torch'), ('sung', 'gun'), ('shotgun', 'sg'), ('thanh', 'cross'),
                     ('cuon', 'cuon')):
            if self.inv[c] and self.hL != k and self.hR != k:
                do.append((self.TEN_DO[k], k))
        if self.inv['batt']:
            do.append((f"Pin dự phòng  x{self.inv['batt']}", None))
        if self.inv['box']:
            do.append((f"Hộp đạn  x{self.inv['box']}", None))
        if self.inv['le']:
            do.append((f"Đạn lẻ  x{self.inv['le']}", None))
        if self.chu:
            do.append(("Chữ cổ: " + " ".join(self.ten_chu()), None))
        return dict(tay=tay, do=do, ten="BA LÔ")

    def pack_unequip(self, hand):
        if hand == 'L':
            self.hL = None
        else:
            self.hR = None

    def pack_equip(self, item_id):
        if item_id not in ('den', 'sung', 'shotgun', 'thanh', 'cuon'):
            return
        if self.hR == item_id or self.hL == item_id:
            return
        if self.hR is None:
            self.hR = item_id
        elif self.hL is None:
            self.hL = item_id
        else:
            self.hR = item_id

    def ds_do(self):
        out = [None]
        for k, c in (('den', 'torch'), ('sung', 'gun'), ('shotgun', 'sg'), ('thanh', 'cross'),
                     ('cuon', 'cuon')):
            if self.inv[c]:
                out.append(k)
        return out

    def doi_tay(self, hand, d=0, slot=0):
        ds = self.ds_do()
        cur = self.hL if hand == 'L' else self.hR
        if slot:
            if slot - 1 >= len(ds):
                return
            k = ds[slot - 1]
        else:
            i = ds.index(cur) if cur in ds else 0
            k = ds[(i + d) % len(ds)]
            if k is not None and ((self.hL == k and hand == 'R')
                                  or (self.hR == k and hand == 'L')):
                k = ds[(i + 2 * d) % len(ds)]
        other = self.hR if hand == 'L' else self.hL
        if k is not None and k == other:
            if hand == 'L':
                self.hR = None
            else:
                self.hL = None
        if hand == 'L':
            self.hL = k
        else:
            self.hR = k

    def swap_hands(self):
        self.hL, self.hR = self.hR, self.hL

    # ------------------------------------------------------------ chu co
    def ten_chu(self):
        return [DN_CHU_TEN[i] for i in sorted(self.chu)]

    def du_chu(self):
        return len(self.chu) >= 8

    # ------------------------------------------------------------ sung
    def nap_uu_tien(self, inp):
        """R vua nap dan vua thay pin: cam sung va bang chua day thi uu tien
        nap dan, thay pin de cho nut G."""
        return (bool(inp.get('reload')) and self.co('sung') and self.nap <= 0
                and self.inv['ammo'] < DN_BANG and self.du_tru() > 0)

    def du_tru(self):
        return self.inv['le'] + self.inv['box'] * DN_BANG

    def nap_dan(self):
        """Nap dan that: mat DN_NAP_LAU giay, trong luc do khong ban duoc.
        Tieng lach cach cung danh thuc no, nen dung nap khi no dang gan."""
        if self.nap > 0 or not self.inv['gun']:
            return False
        if self.inv['ammo'] >= DN_BANG:
            self.toast("Băng đạn đã đầy.")
            return False
        if self.du_tru() <= 0:
            self.toast("Không còn viên nào để nạp.")
            return False
        self.nap = DN_NAP_LAU
        self.nap_i = 0
        self.lord.alarm((float(self.pos[0]), float(self.pos[2])), mad=2.0)
        return True

    def nap_xong(self):
        self.nap = 0.0
        can = DN_BANG - self.inv['ammo']
        while self.inv['le'] < can and self.inv['box'] > 0:
            self.inv['box'] -= 1
            self.inv['le'] += DN_BANG
        lay = min(can, self.inv['le'])
        self.inv['le'] -= lay
        self.inv['ammo'] += lay
        self.toast(f"Nạp xong. {self.inv['ammo']} viên trong băng.")

    def shoot(self):
        if self.nap > 0:
            return
        if self.inv['ammo'] <= 0:
            if self.du_tru() > 0:
                self.toast("Hết băng. Đang nạp...")
                self.nap_dan()
            else:
                self.toast("Hết đạn.")
            return
        self.inv['ammo'] -= 1
        self.recoil = 1.0
        self.muzzle = .075
        self.flash = max(self.flash, .18)
        self.sfx.play('hit', .45)
        self.chop_ai = 'sung'
        if not self.lord_chet and self.phase == 'PLAY':
            p = self.ban_trung()
            if p is not None:                    # dan dap vao nghe coong, bay vien moi choang
                self.tia_ban(p)
                self.an_dan(False)

    # ------------------------------------------------------------ chet
    def die(self, ly_do):
        """Chet la het van. Khong hoi sinh tai cho nua - main.py se cho lam
        lai ca game tu dau."""
        if self.chet_han:
            return
        self.deaths += 1
        self.chet_han = True
        self.chet_t = 2.2
        self.red = 1.0
        self.sfx.play('die', 1.0)
        self.toast(ly_do, 3.0)

    def obj_text(self):
        if self.phase == 'CAU':
            return "Cùng bộ xương đi hết con đường đỏ"
        if self.phase == 'TIEN':
            return "Bước vào cánh cổng bên phải"
        if self.phase == 'OPEN' or self.mo_cong:
            return "Bước qua cánh cổng"
        if self.phase in ('KEO', 'NHATKI', 'GAP', 'GO', 'BAN', 'INTRO', 'CHIA', 'CHAM',
                          'KIUC', 'TINH', 'DACONG'):
            return ""
        if self.phase == 'LUA':
            if self.khoa_dat:
                return "Nhặt chìa khoá"
            if not self.loi_cong:
                return "Mở cánh cổng sau cái ghế"
            return "Chạm vào đốm lửa"
        if self.phase == 'DI':
            return "Đi tới cánh cổng cùng bộ xương"
        if self.inv['sg']:
            return "Ra đường sau cái ghế của nó"
        if self.sg_san:
            return "Nhặt khẩu shotgun"
        if self.p_xac is not None and not self.xac_noi and self.phong[self.p_xac]['dong']:
            return "Lại gần cái xác"
        if self.xac_noi:
            return ""
        p = self.phong_cua(float(self.pos[0]), float(self.pos[2]))
        if p is not None and not self.phong[p]['vo']:
            return "" if self.phong[p]['dong'] else "Kéo cần gạt cạnh cửa để đóng cửa lại"
        return "Chạy vào một gian phòng, kéo cần gạt đóng cửa lại"
        if self.inv['khoa_den']:
            return "Tra chìa khoá vào cánh cổng sau bức tượng"
        if self.lord_chet:
            return "Nhặt chìa khoá"
        if self.inv['bua']:
            return "Dán lá bùa lên con quái — nhìn thẳng vào nó"
        if self.bua_ra:
            return "Lấy lá bùa trên cột giữa đền"
        if self.phase == 'HOP':
            return ""
        n = sum(1 for s_ in self.W.seals if s_['state'] != 'bui')
        return f"Lau sạch bụi trên các cột quỷ:  {n}/4"

    # ------------------------------------------------------------ tuong tac
    def interact(self, dt, pressed, hold):
        self.prompt = ""
        px, pz = float(self.pos[0]), float(self.pos[2])
        if self.phase == 'TIEN':
            if self.skel_gone and math.hypot(px - DN_CONG_TA[0],
                                             pz - DN_CONG_TA[1]) < 2.2:
                self.prompt = "[E]  Bước vào cổng"
                if pressed:
                    self.vao_den()
            return
        if self.phase == 'CUON':
            if self.cuon_ra and not self.cuon_cam and \
                    math.hypot(px - self.cuon_pos[0], pz - self.cuon_pos[2]) < 2.2:
                self.prompt = "[E]  Nhặt cuộn giấy"
                if pressed:
                    self.nhat_cuon()
            elif self.cuon_cam and not self.lord_chet:
                self.prompt = "chuột trái  —  giải phóng nó"
            return
        self.nk_gan = False
        eye = self.eye_pos()
        f = self.forward()

        def ngam(x, y, z, cos_min, tam):
            v = np.array([x, y, z], np.float32) - eye
            d = float(np.linalg.norm(v))
            return .05 < d < tam and float(v @ f) / d >= cos_min

        if self.phase == 'LUA' and not self.dlg:
            lx, ly, lz = (float(v) for v in self.lua_o)
            if math.hypot(px - lx, pz - lz) < 2.0 and ngam(lx, ly, lz, .80, 2.6):
                self.prompt = "[E]  Chạm vào đốm lửa"
                self.nk_gan = True
                if pressed:
                    self.cham_lua()
                return
            if self.khoa_dat:
                kx, kz = float(self.khoa_nd.pos[0]), float(self.khoa_nd.pos[2])
                if math.hypot(px - kx, pz - kz) < 2.0 and ngam(kx, .05, kz, .78, 2.6):
                    self.prompt = "[E]  Nhặt chìa khoá"
                    if pressed:
                        self.nhat_chia()
                    return
            if pz < DN_EXIT_Z + 3.2 and abs(px) < 3.0 and ngam(0, 1.4, DN_EXIT_Z, .5, 4.0):
                if self.inv['khoa_den']:
                    self.prompt = "[E]  Tra chìa khoá"
                    if pressed:
                        self.cong_loi()
                else:
                    self.prompt = "Cổng khoá chặt"
                return
            return
        if self.phase not in ('PLAY', 'OPEN') or self.dlg:
            return

        W = self.W
        # khau shotgun lo ra duoi cai xac
        if self.sg_san:
            gx, gz = float(W.sg_dat.pos[0]), float(W.sg_dat.pos[2])
            if math.hypot(px - gx, pz - gz) < 3.0 and ngam(gx, .05, gz, .80, 3.5):
                self.prompt = "[E]  Nhặt khẩu shotgun"
                if pressed:
                    self.nhat_sg()
                return
        # cuon nhat ki o duong sau cai ghe
        if self.phase == 'PLAY' and W.nhat_ki.visible:
            x, z = DN_NHAT_KI
            if math.hypot(px - x, pz - z) < 2.4 and ngam(x, .05, z, .78, 2.9):
                self.prompt = "[E] / chuột  Mở cuốn nhật kí"
                self.nk_gan = True
                if pressed:
                    self.mo_nhat_ki()
                return
        # can gat trong moi gian phong
        for ph in self.phong:
            sx = ph['sx']
            lx, lz = sx * (DN_GIUA + .40), ph['zc'] + 2.4
            if sx * px > DN_GIUA + .1 and math.hypot(px - lx, pz - lz) < 2.2 \
                    and ngam(lx, 1.35, lz, .76, 2.6):
                if ph['vo']:
                    self.prompt = "Cần gạt kẹt cứng — cửa vỡ rồi"
                else:
                    self.prompt = "[E]  Kéo cần gạt"
                    if pressed:
                        self.gat_can(ph)
                return

    def nhat(self, it):
        it['taken'] = True
        it['node'].visible = False
        k = it['kind']
        if k == 'cross':
            self.inv['cross'] = True
            if self.hL is None:
                self.hL = 'thanh'
            elif self.hR is None:
                self.hR = 'thanh'
            self.toast("Thánh giá gỗ. Giơ ra là nó không dám lại gần.")
        elif k == 'batt':
            self.inv['batt'] += 1
            self.toast(f"Pin dự phòng. Đang có {self.inv['batt']} viên.")
        else:
            self.inv['box'] += 1
            self.toast(f"Hộp đạn. Đang có {self.inv['box']} hộp.")
        self.sfx.play('chime', .6)

    # ------------------------------------------------------------ tien phong
    def vao_den(self):
        """Buoc qua cong cua minh -> roi vao trong den. Vua vao la mot xuc tu
        tu tit sau trong den tum dau keo lai."""
        self.phase = 'KEO'
        self.zone = 'den'
        self.white = 1.0
        self.pos[:] = (DN_SPAWN[0], 0.0, DN_SPAWN[1])
        self.yaw, self.pitch = 0.0, -0.04
        self.bob = 0.0
        self.W.N['cua_vao'].pos[1] = 0.0
        self.sfx.play('holy', .8)
        self.sfx.play('rumble', .7)
        self.km_t = 0.0
        self.km_xong = set()
        self.objective = ""
        L = self.lord
        L.pos[:] = (DN_MU_HOME[0], 0.0, DN_MU_HOME[1])
        L.yaw = 0.0
        L.state = 'dung'
        L.sync()

    def skel_at(self, off):
        return self.skel_root + (rot_y(self.skel_yaw) @ np.asarray(off, np.float32))

    def sync_skeleton(self, dt):
        if self.skel_gone:
            return
        if self.skel_walk and not getattr(self, 'skel_theo', False):
            tx, tz = DN_CONG_XUONG
            dx, dz = tx - self.skel_root[0], tz - self.skel_root[2]
            d = math.hypot(dx, dz)
            if d > .35:
                self.skel_root[0] += dx / d * 2.0 * dt
                self.skel_root[2] += dz / d * 2.0 * dt
                self.skel_step += dt * 3.8
                want = math.atan2(dx, dz)
                dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
                self.skel_yaw += dy * min(1.0, dt * 3.0)
            else:
                self.skel_walk = False
        sw = math.sin(self.skel_step) * (.42 if self.skel_walk else 0.0)
        for bid, nd in self.skel.items():
            off, yw, pt = NG_SKEL[bid]
            nd.pos[:] = self.skel_at(off)
            if self.skel_walk:
                nd.pos[1] += abs(math.sin(self.skel_step)) * .045
            nd.yaw = yw + self.skel_yaw
            extra = sw if bid in ('legL', 'armR') else (
                -sw if bid in ('legR', 'armL') else 0.0)
            nd.pitch = pt + extra
        p = self.skel_at(NG_SKULL_ON)
        self.sk_skull.pos[:] = p
        self.sk_jaw.pos[:] = (p[0], p[1] - .064, p[2])
        self.sk_skull.yaw = self.sk_jaw.yaw = self.skel_yaw
        k = min(1.0, self.talk / 0.30) if self.talk > 0 else 0.0
        self.sk_jaw.pitch = .26 * k * abs(math.sin(self.total * 12.0))
        self.sk_neck.pos[:] = self.skel_at(NG_NECK_AT)
        self.sk_neck.yaw = self.skel_yaw
        self.holy_light.pos[:] = (self.skel_root[0], 1.30, self.skel_root[2])

    def skel_di(self):
        """Bo xuong buoc vao cong cua no."""
        self.skel_walk = True
        self.sfx.play('holy', .6)

    def skel_bien(self):
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw,
                                              self.sk_neck]:
            nd.visible = False
        self.skel_gone = True
        self.skel_walk = False
        self.holy_light.intensity = 0.0
        self.flash = .7
        self.sfx.play('holy', 1.0)
        self.W.set_lamp(self.W.N['den_cong_xuong'], 0.0)
        self.W.set_lamp(self.W.N['den_cong_ta'], 2.10)
        self.objective = self.obj_text()

    # ------------------------------------------------------------ lau bui
    def vao_lau(self, s):
        self.lau = s
        self.lau_c = [0.5, 0.5]
        self.lau_sang = 0.0
        self.sfx.play('chime', .4)
        s['da_xem'] = True

    def ra_lau(self):
        self.lau = None
        self.lau_sang = 0.0

    def update_lau(self, dt, inp):
        s = self.lau
        if s is None:
            return
        if self.lau_sang > 0:                   # dang khoe hai chu vua hien
            self.lau_sang -= dt
            if self.lau_sang <= 0:
                self.ra_lau()
                if self.cho_cuon:
                    self.cho_cuon = False
                    self.bat_dau_cuon()
            return
        rel = inp['look']
        self.lau_c[0] = max(0.0, min(1.0, self.lau_c[0] + rel[0] * 0.0019))
        self.lau_c[1] = max(0.0, min(1.0, self.lau_c[1] + rel[1] * 0.0030))
        if inp.get('hold_click'):
            cx = self.lau_c[0] * (DN_LAU_NX - 1)
            cy = self.lau_c[1] * (DN_LAU_NY - 1)
            g = s['bui']
            i0, i1 = max(0, int(cx - 2)), min(DN_LAU_NX, int(cx + 3))
            j0, j1 = max(0, int(cy - 2)), min(DN_LAU_NY, int(cy + 3))
            xo = 0
            for i in range(i0, i1):
                for j in range(j0, j1):
                    if g[i, j] and (i - cx) ** 2 + (j - cy) ** 2 <= DN_LAU_CHOI ** 2:
                        g[i, j] = False
                        xo += 1
            if xo:
                self.lau_sfx -= dt
                if self.lau_sfx <= 0:
                    self.lau_sfx = .22
                    self.sfx.play('lau', .5)
            if 1.0 - g.mean() >= DN_LAU_XONG:
                self.xong_bang(s)

    def xong_bang(self, s):
        s['bui'][:, :] = False
        s['state'] = 'xong'
        s['node'].visible = False
        s['vo'].visible = True
        s['glow'].visible = False
        s['light'].color = np.array((236, 226, 170), np.float32) / 255.0
        self.W.set_lamp(s['light'], 1.10)
        self.lau_sang = 2.4
        for c in s['chu']:
            if c not in self.chu:
                self.chu.append(c)
        self.sfx.play('chime', 1.0)
        self.sfx.play('crack', .5)
        self.flash = .35
        self.objective = self.obj_text()
        self.cho_cuon = all(s_['state'] != 'bui' for s_ in self.W.seals)

    # ------------------------------------------------------------ cuon giay
    def bat_dau_cuon(self):
        """Du bon cot: moi cot ban mot tia sang xuong dat, bon tia tu tu
        gop lai giua den, roi mot cot moi moc len, tren dinh la la bua."""
        self.phase = 'HOP'
        self.hop_t = 0.0
        self.lau = None
        self.lau_sang = 0.0
        self.sfx.play('holy', 1.0)
        self.sfx.play('rumble', .8)
        self.shake = .012
        self.objective = ""

    def hop_tick(self, dt):
        self.hop_t += dt
        t = self.hop_t
        e = ng_smooth
        cx, cz = DN_CIRCLE
        for nd, sd in zip(self.tia_nd, self.W.seals):
            x0, z0 = sd['at']
            if t < 5.3:
                nd.visible = True
                dai = 5.0 * e(min(1.0, t / 1.0))                  # ban tu dinh cot xuong dat
                k = e(max(0.0, min(1.0, (t - 1.6) / 3.4)))         # roi truot ve giua
                nd.pos[:] = (x0 + (cx - x0) * k, 5.0, z0 + (cz - z0) * k)
                nd.Rm = np.diag([1.0 + .6 * k, dai, 1.0 + .6 * k]).astype(np.float32)
            else:
                nd.visible = False
        if 5.0 <= t and not getattr(self, '_hop_flash', False):
            self._hop_flash = True
            self.flash = .8
            self.white = .35
            self.sfx.play('chime', 1.0)
            self.sfx.play('rumble', 1.0)
            self.cot_bua.visible = True
            self.bua_nd.visible = True
            self.W.N['vong'].visible = True      # vong ma phap hien ra cung cot bua
        if t >= 5.0:
            k = e(min(1.0, (t - 5.0) / 2.6))                       # cot moc len tu duoi dat
            self.cot_bua.pos[1] = -3.2 * (1 - k)
            self.bua_nd.pos[1] = 3.45 - 3.2 * (1 - k) + .06 * math.sin(self.total * 2)
            self.bua_nd.yaw = self.total * .8
            self.bua_light.intensity = 2.2 * k
            self.shake = .008 * (1 - k)
        if t >= 8.0:
            self.phase = 'PLAY'
            self.bua_ra = True
            self.objective = self.obj_text()

    # ------------------------------------------------------------ nhin con quai
    def nhin_quy(self):
        """Co dang nhin vao con quai khong. Dang lau cot, dang gio giay doc
        hay dang noi chuyen thi tinh la KHONG nhin."""
        if self.lau is not None or self.doc_k > .4 or self.dlg:
            return False
        L = self.lord
        eye = self.eye_pos()
        f = self.forward()
        for h in (3.1, 2.0, .7):                                    # dau, than, chan
            v = np.array([L.pos[0], h, L.pos[2]], np.float32) - eye
            d = float(np.linalg.norm(v))
            if d < .01:
                return True
            if float(v @ f) / d >= DN_NHIN_COS and self.thay_xuyen(eye, (L.pos[0], L.pos[2])):
                return True
        return False

    def thay_xuyen(self, eye, xz):
        """Giua mat minh va diem xz co buc tuong / cot nao che khong."""
        x0, z0 = float(eye[0]), float(eye[2])
        x1, z1 = float(xz[0]), float(xz[1])
        n = max(2, int(math.hypot(x1 - x0, z1 - z0) / .3))
        for i in range(1, n):
            t = i / n
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            for (a, b, c, d, top) in self.W.boxes:
                if top > 2.0 and a < x < b and c < z < d:
                    return False
        return True

    def be_co(self):
        """No toi sat lung: be ngoat co minh ra sau roi ngoam."""
        self.beco_t = 0.0
        self.beco_yaw = self.yaw
        self.lau = None
        self.doc_mo = False
        self.sfx.play('crack', 1.0)
        self.shake = .03

    def be_co_tick(self, dt):
        self.beco_t += dt
        t = self.beco_t
        L = self.lord
        if t < .28:                                     # rac: dau bi ve ngoat ra sau
            k = ng_smooth(t / .28)
            self.yaw = self.beco_yaw + 2.6 * k
            self.pitch = -.05 - .35 * k
        else:
            self.yaw = self.beco_yaw + 2.6
            f = self.forward()
            gan = 2.3 - .8 * ng_smooth(min(1.0, (t - .4) / .6))     # cui xuong, ap chum mat vao ngoam
            L.pos[0] = self.pos[0] + f[0] * gan
            L.pos[2] = self.pos[2] + f[2] * gan
            L.yaw = math.atan2(self.pos[0] - L.pos[0], self.pos[2] - L.pos[2])
            L.sync()
            hy = float(L.head.pos[1])
            self.pitch += (math.atan2(hy - (self.pos[1] + self.eye_h), gan) - self.pitch) * .35
            self.red = max(self.red, .25 * min(1.0, (t - .4) / .5))
            if t > .45 and not getattr(self, '_beco_ru', False):
                self._beco_ru = True
                self.sfx.play('roar', 1.0)
        if t > 1.25:
            self.beco_t = -1.0
            self.die("Rắc. Nó bẻ ngoặt cổ mình ra sau, rồi ngoạm.")

    # ------------------------------------------------------------ dan bua, tan bien
    def dan_bua(self):
        self.phase = 'TAN'
        self.tan_t = 0.0
        self.inv['bua'] = False
        if self.hR == 'bua':
            self.hR = None
        if self.hL == 'bua':
            self.hL = None
        L = self.lord
        L.state = 'tan'
        R = rot_y(L.yaw)
        self.bua_nd.visible = True
        self.bua_nd.pos[:] = L.head.pos + R @ np.array([0, .05, .50], np.float32)
        self.bua_nd.yaw = L.yaw
        self.sfx.play('holy', 1.0)
        self.flash = .5
        self.objective = ""

    def tan_tick(self, dt):
        """Tan thanh khoi tu dau xuong chan, khong qua nhanh."""
        self.tan_t += dt
        t = self.tan_t
        L = self.lord
        # lui lai vai buoc cho thay ca than no tan dan tu dau xuong
        dx, dz = float(self.pos[0] - L.pos[0]), float(self.pos[2] - L.pos[2])
        dd = math.hypot(dx, dz) or 1.0
        if dd < 5.2:
            lui = min(5.2 - dd, dt * 1.8)
            nx_, nz_ = self.pos[0] + dx / dd * lui, self.pos[2] + dz / dd * lui
            if not self.W.blocked(nx_, nz_, self.pos[1]):
                self.pos[0], self.pos[2] = nx_, nz_
        self.ngoanh((L.pos[0], 2.2, L.pos[2]), dt, 2.2)
        cat = DN_QUY_H * (1.0 - ng_smooth(min(1.0, max(0.0, t - .8) / 5.4)))
        for nd in L.nodes:
            nd.cat_y = cat
        if cat < float(self.bua_nd.pos[1]) - .1:
            self.bua_nd.visible = False
        for i, nd in enumerate(self.khoi):                     # khoi boc len tu duong cat
            if t < .8 or t > 7.4:
                nd.visible = False
                continue
            nd.visible = True
            a = i * 2.399 + self.total * .6
            bay = ((self.total * .5 + i * .13) % 1.0)
            nd.pos[:] = (L.pos[0] + math.cos(a) * (.5 + .7 * bay),
                         cat + bay * 1.6,
                         L.pos[2] + math.sin(a) * (.5 + .7 * bay))
            nd.Rm = rot_y(self.yaw) * ((.8 + .9 * bay) * (1.0 - bay * .7))
        if t > 1.6 and not getattr(self, '_tan_noi', False):
            self._tan_noi = True
            self.say("Con quái", "Cảm ơn… đã giải thoát tôi.", 4.2)
        if t > 7.6:
            L.state = 'chet'
            L.hide()
            self.lord_chet = True
            self.khoa_nd.pos[:] = (L.pos[0], .08, L.pos[2])
            self.khoa_nd.visible = True
            self.phase = 'PLAY'
            self.objective = self.obj_text()

    def mo_cua(self):
        self.W.N['sang_ra'].visible = True
        if self.W.door_box in self.W.boxes:
            self.W.boxes.remove(self.W.door_box)
        self.sfx.play('rumble', .8)

    def xong_den(self):
        self.phase = 'OPEN'
        self.objective = self.obj_text()

    # ============================================================ DEN LAM LAI
    def den_init(self):
        W = self.W
        self.hp = float(DN_HP)
        self.hp_ve = float(DN_HP)          # thanh mau tut tu tu theo sau
        self.hp_hien = False
        self.hp_lac = 0.0
        self.phong = W.phong
        self.p_xac = None                  # gian phong co cai xac
        self.xac_noi = False
        self.xac_lat_t = -1.0
        self.sg_san = False                # da lo khau shotgun, nhat duoc
        self.sg_nap_t = 0.0
        self.sg_nap_i = 0
        self.chop_ai = 'sung'
        self.km_t = 0.0
        self.km_xong = set()
        self.mu_cho = 0.0
        self.dam_cd = 0.0
        self.xt_dam = -1.0
        self.dap_cd = 0.0
        self.cot_t = -1.0
        self.manh, self.bui, self.giot, self.mau_2d = [], [], [], []
        self.manh_mesh = [dn_build_manh(i) for i in range(6)]
        self.manh_cua = [dn_build_manh(20 + i, .8, (66, 58, 66)) for i in range(4)]
        self.giot_mesh = dn_build_giot()
        self.nk_i = 0
        self.nk_hien = 0
        self.nk_lat = 0.0
        self.nk_mo = 0.0
        self.nk_gan = False
        self.gap_t = 0.0
        self.go_chu = False
        self.go_txt = ""
        self.go_focus = False
        self.go_sai = 0.0
        self.go_nhay = 0.0
        self.zoom = None
        self.ban_t = -1.0
        self.diem_luu = None
        self.xt = []
        n = 22
        for i in range(n):
            r0 = .17 * (1 - i / n) + .035
            r1 = .17 * (1 - (i + 1) / n) + .035
            nd = Node(dn_xt_doan(r0, r1))
            nd.zone = 'den'
            nd.visible = False
            self.xt.append(nd)
            W.always.append(nd)
        self.tia_nd = Node(dn_build_tia_lua())
        self.tia_nd.zone = 'den'
        self.tia_nd.visible = False
        self.tia_t = 0.0
        W.always.append(self.tia_nd)
        self.tayL = Node(dn_vm_hand(-1))
        self.tayR = Node(dn_vm_hand(1))
        self.tayL.visible = self.tayR.visible = False
        self.mu_light = Light((0, 2.6, 0), (190, 200, 224), 0.0, 7.0)
        # --- sau khi no dau: chia khoa, dom lua, ki uc
        self.lua_nd = Node(dn_build_lua_nho())
        self.lua_nd.zone = 'den'
        self.lua_nd.visible = False
        W.always.append(self.lua_nd)
        self.lua_light = Light((0, 1, 0), (255, 140, 100), 0.0, 6.0)
        self.loi_light = Light((0, 2.0, DN_EXIT_Z + 1.2), (255, 40, 30), 0.0, 6.0)
        self.lua_o = np.array([0, DN_LUA_CAO, 0], np.float32)
        self.chia_goc = np.zeros(3, np.float32)
        self.chia_t = 0.0
        self.khoa_dat = False
        self.loi_cong = False
        self.loi_t = 0.0
        self.da_xem = False
        self.ku = None
        self.ngoi_t = None
        self.tinh_t = 0.0
        self.da_t = 0.0
        self.skel_dich = []
        self.skel_cam_chia = False
        self.skel_cui = 0.0
        self.skel_nghieng = 0.0
        self.cua_rung = 0.0

    # ---------------------------------------------------------- tien ich nho
    def mot_lan(self, k):
        if k in self.km_xong:
            return False
        self.km_xong.add(k)
        return True

    def vai_quai(self):
        L = self.lord
        return L.pos + rot_y(L.yaw) @ np.array([1.05, 2.2, .3], np.float32)

    def dau_quai(self):
        L = self.lord
        return np.array([L.pos[0], 2.95, L.pos[2]], np.float32)

    def dau_nguoi(self):
        e = self.eye_pos()
        return e + np.array([0.0, .26, 0.0], np.float32) + self.forward() * .06

    def lam_nav(self):
        self.nav = Nav((DN_X0, DN_X1, DN_Z0, DN_Z1), self.W.blockers, cell=0.40, pad=0.46)
        self.lord.nav = self.nav
        self.lord.path = None

    def bo_hop(self, b):
        W = self.W
        if b in W.boxes:
            W.boxes.remove(b)
        bl = (b[0], b[1], b[2], b[3], 0.0, b[4])
        if bl in W.blockers:
            W.blockers.remove(bl)

    def phong_cua(self, x, z):
        """Dang dung trong gian phong nao (None = gian giua)."""
        if abs(x) < DN_GIUA + .05:
            return None
        sx = 1 if x > 0 else -1
        for i, ph in enumerate(self.phong):
            if ph['sx'] == sx and ph['z0'] < z < ph['z1']:
                return i
        return None

    def luu_moc(self, moc):
        d = dict(self.inv)
        d['torch_batt'] = float(self.torch_batt)
        self.diem_luu = {'stage': 'temple', 'inv': d, 'moc': moc,
                         'deaths': int(self.deaths), 'p_xac': self.p_xac}
        try:
            luu_tien_trinh(self.diem_luu)
        except Exception:
            pass

    # ---------------------------------------------------------- xuc tu dai
    def xt_dat(self, S, T):
        S = np.asarray(S, np.float32)
        T = np.asarray(T, np.float32)
        D = T - S
        L = float(np.linalg.norm(D))
        if L < .08:
            self.xt_an()
            return
        d = D / L
        up = np.array([0, 1, 0], np.float32)
        u = np.cross(d, up)
        nu = float(np.linalg.norm(u))
        u = u / nu if nu > 1e-3 else np.array([1, 0, 0], np.float32)
        v = np.cross(u, d)
        n = len(self.xt)
        k = min(1.0, L / 6.0)
        pts = []
        for i in range(n + 1):
            s = i / n
            env = math.sin(math.pi * s)
            w = math.sin(s * 9.0 - self.total * 7.0) * .28 * env * k
            w2 = math.cos(s * 6.0 - self.total * 5.0) * .20 * env * k
            sag = -env * min(1.4, L * .05)
            pts.append(S + D * s + u * w + v * w2 + up * sag)
        for i, nd in enumerate(self.xt):
            a, b = pts[i], pts[i + 1]
            f = b - a
            l = max(1e-3, float(np.linalg.norm(f)))
            nd.visible = True
            nd.pos[:] = a
            nd.Rm = (huong_toi(f) @ np.diag([1.0, 1.0, l])).astype(np.float32)
            nd.bc = (f * .5).astype(np.float32)
            nd.br = l * .5 + .3

    def xt_an(self):
        for nd in self.xt:
            nd.visible = False

    # ---------------------------------------------------------- manh vo, bui, mau
    def them_manh(self, p, v, mesh, w=None):
        nd = Node(mesh)
        nd.zone = 'den'
        nd.pos[:] = p
        nd.Rm = rot_y(random.uniform(0, 6.3))
        self.W.always.append(nd)
        self.manh.append(dict(nd=nd, v=np.array(v, np.float32),
                              w=w if w is not None else random.uniform(-7, 7),
                              a=random.uniform(0, 6.3), b=random.uniform(0, 6.3),
                              nam=False))

    def them_bui(self, p, n=10, toc=1.6, to=1.0):
        for nd in self.khoi:
            if n <= 0:
                break
            if nd.visible:
                continue
            nd.visible = True
            nd.pos[:] = p + np.array([random.uniform(-.8, .8), random.uniform(0, 1.2),
                                      random.uniform(-.8, .8)], np.float32)
            a = random.uniform(0, 6.3)
            self.bui.append(dict(nd=nd, v=np.array([math.cos(a) * toc * random.uniform(.3, 1),
                                                    random.uniform(.2, .9),
                                                    math.sin(a) * toc * random.uniform(.3, 1)],
                                                   np.float32),
                                 t=0.0, song=random.uniform(2.2, 3.6), to=to))
            n -= 1

    def vat_ly(self, dt):
        """Manh da, bui, giot mau."""
        G = 14.0
        for m in self.manh:
            if m['nam']:
                continue
            nd = m['nd']
            v = m['v']
            v[1] -= G * dt
            np_ = nd.pos + v * dt
            for (a, b, c, d, top) in self.W.boxes:      # dap vao tuong thi bat lai
                if top > 2.0 and a < np_[0] < b and c < np_[2] < d and np_[1] < top:
                    v[0] *= -.35
                    v[2] *= -.35
                    np_ = nd.pos.copy()
                    break
            nd.pos[:] = np_
            m['a'] += m['w'] * dt
            m['b'] += m['w'] * .6 * dt
            if nd.pos[1] < .22:
                nd.pos[1] = .22
                v[1] = -v[1] * .22
                v[0] *= .55
                v[2] *= .55
                m['w'] *= .5
                if abs(v[1]) < .6 and math.hypot(v[0], v[2]) < .35:
                    m['nam'] = True
            nd.Rm = (rot_y(m['b']) @ rot_x(m['a'])).astype(np.float32)
        for b in list(self.bui):
            b['t'] += dt
            nd = b['nd']
            nd.pos[:] = nd.pos + b['v'] * dt
            b['v'] *= (1 - dt * 1.2)
            k = b['t'] / b['song']
            s = b['to'] * (1.2 + 2.2 * k) * (1.0 - k * .85)
            nd.Rm = (rot_y(self.yaw) * s).astype(np.float32)
            if k >= 1.0:
                nd.visible = False
                self.bui.remove(b)
        for g in self.giot:
            if g['nam']:
                continue
            nd = g['nd']
            g['v'][1] -= 11.0 * dt
            nd.pos[:] = nd.pos + g['v'] * dt
            if nd.pos[1] < .015:
                nd.pos[1] = .015
                g['nam'] = True
                s = random.uniform(1.6, 4.2)
                nd.Rm = np.diag([s, .15, s * random.uniform(.6, 1.4)]).astype(np.float32)

    # ---------------------------------------------------------- cot do
    def cot_bat_do(self):
        W = self.W
        self.bo_hop(W.cot_do_box)
        x, z = DN_COT_DO
        W.goc_cot.visible = False
        W.solid(x - 1.0, x + 1.0, z - 1.0, z + 1.0, 1.7)
        self.lam_nav()
        self.cot_t = 0.0

    def cot_vo(self, ngay=False):
        """Cot gay vun: an cot, hien goc cot, tung manh da."""
        W = self.W
        x, z = DN_COT_DO
        W.cot_do.visible = False
        W.cot_do.Rm = None
        W.goc_cot.visible = True
        hx, hz = .62, .78
        rng = random.Random(5)
        for i in range(18):
            h = 1.6 + i * .42
            p = np.array([x + hx * h * .55, h * .78, z + hz * h * .55], np.float32)
            if ngay:
                p = np.array([x + hx * rng.uniform(1.2, 5.5) + rng.uniform(-.8, .8), .22,
                              z + hz * rng.uniform(1.2, 5.5) + rng.uniform(-.8, .8)], np.float32)
                self.them_manh(p, (0, 0, 0), self.manh_mesh[i % 6])
                self.manh[-1]['nam'] = True
                continue
            v = (hx * rng.uniform(1.5, 4.0) + rng.uniform(-1.4, 1.4), rng.uniform(-.5, 2.5),
                 hz * rng.uniform(1.5, 4.0) + rng.uniform(-1.4, 1.4))
            self.them_manh(p, v, self.manh_mesh[i % 6])
        if not ngay:
            self.them_bui(np.array([x + 1.5, .3, z + 2.0], np.float32), 22, 2.4, 1.4)
            self.sfx.play('go', 1.0)
            self.shake = max(self.shake, .05)

    def cot_tick(self, dt):
        if self.cot_t < 0:
            return
        self.cot_t += dt
        W = self.W
        x, z = DN_COT_DO
        a = math.atan2(.62, .78)
        k = min(1.0, self.cot_t / .85)
        goc = .95 * k * k
        W.cot_do.Rm = (rot_y(a) @ rot_x(goc) @ rot_y(-a)).astype(np.float32)
        if self.cot_t >= .85:
            self.cot_t = -1.0
            self.cot_vo()

    # ---------------------------------------------------------- canh mo dau trong den
    def keo_tick(self, dt):
        """Xuc tu tu sau trong den tum dau keo lai, no noi, quang vao cot,
        nga chong tay xuong san roi dung day."""
        self.km_t += dt
        t = self.km_t
        L = self.lord
        e = ng_smooth
        px, pz = float(self.pos[0]), float(self.pos[2])
        L.sway += dt
        L.dang_di = False
        if t < 11.6:
            L.quay_ve((px, pz), dt, 3.0)
        S = self.vai_quai()
        H = L.head.pos + np.array([0, .15, 0], np.float32)
        if t > .9 and self.mot_lan('gam'):
            self.sfx.play('growl', 1.0)
        if t < 1.6:
            pass
        elif t < 2.3:                                    # xuc tu phong ra tu bong toi
            if self.mot_lan('vut'):
                self.sfx.play('vut', 1.0)
            self.ngoanh(H, dt, 5.0)
            k = e((t - 1.6) / .7)
            self.xt_dat(S, S + (self.dau_nguoi() - S) * k)
        elif t < 4.75:                                   # tum dau, keo xenh xech lai
            if self.mot_lan('tum'):
                self.sfx.play('dam', .9)
                self.shake = .05
                self.red = max(self.red, .35)
            k = 0.0 if t < 2.55 else e((t - 2.55) / 2.2)
            if t >= 2.55 and self.mot_lan('keo'):
                self.sfx.play('vut', .9)
                self.sfx.play('rumble', .6)
            self.pos[0] = DN_SPAWN[0] + (DN_KEO_TOI[0] - DN_SPAWN[0]) * k
            self.pos[2] = DN_SPAWN[1] + (DN_KEO_TOI[1] - DN_SPAWN[1]) * k
            self.pos[1] = 1.15 * e(min(1.0, (t - 2.3) / 1.4))
            self.shake = max(self.shake, .014 * (1.0 - k))
            self.ngoanh(H, dt, 6.0)
            self.xt_dat(S, self.dau_nguoi())
        elif t < 11.6:                                   # treo lo lung truoc mat no
            self.pos[:] = (DN_KEO_TOI[0], 1.15 + .04 * math.sin(self.total * 2.0), DN_KEO_TOI[1])
            self.ngoanh(H, dt, 2.5)
            self.xt_dat(S, self.dau_nguoi())
            if t > 5.2 and self.mot_lan('n1'):
                self.say("Con quái", "Là anh sao.. Anh đến đón em sao..", 3.6)
            if t > 9.0 and self.mot_lan('n2'):
                self.say("Con quái", "Không. Không phải anh..", 2.6)
                self.sfx.play('growl', .7)
        elif t < 12.1:                                   # quang vao cot
            if self.mot_lan('nem'):
                self.sfx.play('vut', 1.0)
                self.sfx.play('roar', .8)
            k = (t - 11.6) / .5
            p0 = np.array([DN_KEO_TOI[0], 1.15, DN_KEO_TOI[1]], np.float32)
            p1 = np.array(DN_CHAM_COT, np.float32)
            p = p0 + (p1 - p0) * k
            p[1] += .9 * math.sin(math.pi * k)
            self.pos[:] = p
            self.ngoanh(H, dt, 8.0)
            if k < .35:
                self.xt_dat(S, self.dau_nguoi())
            else:
                kk = 1.0 - (k - .35) / .65
                T = self.dau_nguoi()
                self.xt_dat(S, S + (T - S) * kk)
        elif t < 13.6:                                   # dap vao cot, roi xuong, ngoanh nhin cot do
            if self.mot_lan('cham'):
                self.xt_an()
                self.cot_bat_do()
                self.sfx.play('crack', 1.0)
                self.sfx.play('dam', .8)
                self.shake = .07
                self.red = max(self.red, .6)
                self.flash = .3
            k = e(min(1.0, (t - 12.1) / .45))
            p1 = np.array(DN_CHAM_COT, np.float32)
            self.pos[0] = p1[0] + (DN_NGA_O[0] - p1[0]) * k
            self.pos[2] = p1[2] + (DN_NGA_O[1] - p1[2]) * k
            self.pos[1] = p1[1] * (1.0 - k * k)
            self.eye_h = DN_EYE_STAND + (.70 - DN_EYE_STAND) * k
            if k >= 1.0 and self.mot_lan('dat'):
                self.sfx.play('step', 1.0)
                self.sfx.play('jump', .6)
            cx, cz = DN_COT_DO
            self.ngoanh((cx + .62 * 2.4, 3.2 - 1.4 * e(min(1.0, (t - 12.1) / 1.2)),
                         cz + .78 * 2.4), dt, 6.0)
        elif t < 15.0:                                   # cui xuong, chong hai tay xuong san
            self.pos[:] = (DN_NGA_O[0], 0.0, DN_NGA_O[1])
            self.eye_h = .70 - .12 * e((t - 13.6) / .6)
            self.pitch += (-.80 + .04 * math.sin(self.total * 1.3) - self.pitch) * min(1.0, dt * 3)
        elif t < 16.6:                                   # ngoi day
            k = e((t - 15.0) / 1.6)
            self.eye_h = .58 + (DN_EYE_STAND - .58) * k
            self.ngoanh(H, dt, 1.2 + 2.0 * k)
        else:
            self.eye_h = DN_EYE_STAND
            self.phase = 'PLAY'
            self.pos[1] = 0.0
            self.on_ground = True
            self.vel_y = 0.0
            self.hp_hien = True
            L.state = 'dung'
            self.mu_cho = .6
            self.luu_moc('A')
            self.objective = self.obj_text()
        L.sync()

    def tay_san(self, eye):
        """Hai tay chong xuong san luc nga."""
        if self.phase == 'CHAM':
            return
        t = self.km_t
        hien = self.phase == 'KEO' and 13.55 < t < 15.6
        self.tayL.visible = self.tayR.visible = hien
        if not hien:
            return
        k = (ng_smooth((t - 13.55) / .35) if t < 15.0
             else 1.0 - ng_smooth((t - 15.0) / .6))
        R = rot_y(self.yaw)
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
        for nd, s in ((self.tayL, -1), (self.tayR, 1)):
            P = np.array([self.pos[0] + fx * .46 + rx * s * .24,
                          .06 + (1 - k) * .25,
                          self.pos[2] + fz * .46 + rz * s * .24], np.float32)
            Rm = R @ rot_x(-.45)
            nd.Rm = Rm.astype(np.float32)
            nd.pos[:] = P - Rm @ np.array([DN_VM_X * s, -.205, -.487], np.float32)

    # ---------------------------------------------------------- cac gian phong
    def dat_xac(self, i):
        """Gian phong dau tien minh buoc vao: cai xac nam sap o giua."""
        W = self.W
        self.p_xac = i
        ph = self.phong[i]
        sx, zc = ph['sx'], ph['zc']
        cx, cz = sx * 19.6, zc - .6
        self.xac_o = (cx, cz)
        W.xac.pos[:] = (cx, .13, cz)
        W.xac.Rm = rot_z(math.pi)
        W.xac.visible = True
        W.sg_dat.pos[:] = (cx - sx * .05, 0, cz + .05)
        W.sg_dat.visible = False
        W.dan_dat.pos[:] = (cx + sx * .55, 0, cz - .25)
        W.dan_dat.visible = False
        W.den_xac.pos[:] = (cx, 2.6, cz + .4)
        W.set_lamp(W.den_xac, .95)
        for j, p in enumerate(self.phong):
            if j != i:
                p['ban'].visible = True
                W.set_lamp(p['den'], .85)

    def gat_can(self, ph):
        W = self.W
        sx, zc = ph['sx'], ph['zc']
        ph['dong'] = not ph['dong']
        self.sfx.play('gat', 1.0)
        self.sfx.play('cua', .8)
        if ph['dong']:
            b = W.solid(sx * (DN_GIUA - .23), sx * (DN_GIUA + .23), zc - 1.5, zc + 1.5, DN_CUA_H)
            ph['box'] = b
            L = self.lord                                  # dang dung chan cua thi bi day ra ngoai
            if abs(L.pos[0] - sx * DN_GIUA) < 1.1 and abs(L.pos[2] - zc) < 1.9:
                L.pos[0] = sx * (DN_GIUA - 1.5)
            if abs(self.pos[0] - sx * DN_GIUA) < .5 and abs(self.pos[2] - zc) < 1.8:
                self.pos[0] = sx * (DN_GIUA + .55)
        else:
            if ph['box'] is not None:
                self.bo_hop(ph['box'])
                ph['box'] = None
            ph['dap'] = 0.0
        self.lam_nav()
        self.objective = self.obj_text()

    def cua_vo(self, ph, no=True, ngay=False):
        """Cua da vo tung vao trong phong."""
        W = self.W
        sx, zc = ph['sx'], ph['zc']
        ph['vo'] = True
        ph['dong'] = False
        ph['dap'] = 0.0
        if ph['box'] is not None:
            self.bo_hop(ph['box'])
            ph['box'] = None
        self.lam_nav()
        ph['cua'].visible = False
        ph['can'].Rm = rot_z(sx * -.2)
        rng = random.Random(int(zc * 7))
        for i in range(16 if no else 10):
            p = np.array([sx * (DN_GIUA + .2), rng.uniform(.4, 4.0), zc + rng.uniform(-1.3, 1.3)],
                         np.float32)
            if ngay:
                p = np.array([sx * (DN_GIUA + rng.uniform(1.0, 5.0)), .22,
                              zc + rng.uniform(-2.5, 2.5)], np.float32)
                self.them_manh(p, (0, 0, 0), self.manh_cua[i % 4])
                self.manh[-1]['nam'] = True
                continue
            tc = rng.uniform(6.0, 11.0) if no else rng.uniform(2.5, 5.0)
            self.them_manh(p, (sx * tc, rng.uniform(.5, 3.5), rng.uniform(-2.5, 2.5)),
                           self.manh_cua[i % 4])
        if ngay:
            return
        self.them_bui(np.array([sx * (DN_GIUA + 1.0), .5, zc], np.float32), 16, 3.0, 1.2)
        if no:
            self.sfx.play('no', 1.0)
            self.flash = max(self.flash, .65)
            self.shake = max(self.shake, .06)
        else:
            self.sfx.play('go', .9)
            self.shake = max(self.shake, .035)
        self.objective = self.obj_text()

    def phong_tick(self, dt, px, pz):
        W = self.W
        for ph in self.phong:                              # cua troi len / tut xuong, can gat
            if ph['vo']:
                continue
            muc = 0.0 if ph['dong'] else DN_CUA_MO_Y
            ph['cua_y'] += max(-dt * 7.5, min(dt * 7.5, muc - ph['cua_y']))
            ph['rung'] = max(0.0, ph.get('rung', 0.0) - dt)
            ph['cua'].pos[0] = ph['sx'] * DN_GIUA + math.sin(self.total * 70) * .035 * ph['rung'] * 4
            ph['cua'].pos[1] = ph['cua_y']
            g = ph.get('gat_g', .75)
            g += max(-dt * 6, min(dt * 6, (-.75 if ph['dong'] else .75) - g))
            ph['gat_g'] = g
            ph['can'].Rm = rot_z(ph['sx'] * g)
        if self.p_xac is None:                             # gian dau tien minh toi gan
            for i, ph in enumerate(self.phong):
                if math.hypot(px - ph['sx'] * DN_GIUA, pz - ph['zc']) < 5.5:
                    self.dat_xac(i)
                    break
        if self.p_xac is not None and not self.xac_noi and not self.dlg:
            ph = self.phong[self.p_xac]
            if (ph['dong'] and ph['cua_y'] > -.3 and self.phong_cua(px, pz) == self.p_xac
                    and math.hypot(px - self.xac_o[0], pz - self.xac_o[1]) < 2.6):
                self.xac_noi = True
                self.start_dialog([("Cái xác", "Cậu trai trẻ. May ta đã đặt niềm tin vào "
                                               "người ở sau.")], then=self.xac_lat)
        if self.xac_lat_t >= 0:                            # tu tu lat nguoi lai
            self.xac_lat_t += dt
            k = ng_smooth(self.xac_lat_t / 2.4)
            W.xac.Rm = rot_z(math.pi * (1.0 - k)).astype(np.float32)
            W.xac.pos[1] = .13 + .10 * math.sin(math.pi * k)
            sx = self.phong[self.p_xac]['sx']
            W.xac.pos[0] = self.xac_o[0] + sx * .62 * k
            if k > .3:
                W.sg_dat.visible = True
                W.dan_dat.visible = True
            if self.xac_lat_t >= 2.6:
                self.xac_lat_t = -1.0
                self.start_dialog([
                    ("Cái xác", "Ta không biết, nhưng ta đã thử đi xung quanh nơi này, và cái "
                                "chỗ con mụ nó bảo vệ nhất là ở đường sau cái ghế của nó."),
                    ("Cái xác", "Thêm được cái gì càng nhiều càng tốt, càng được tích thêm "
                                "cho người đến sau."),
                    ("Cái xác", "Trong đây đã chết rồi, không chết được nữa đâu, yên tâm. "
                                "Chỉ phế thôi."),
                ], then=self.xac_xong)

    def xac_lat(self):
        self.xac_lat_t = 0.0
        self.sfx.play('lau', .7)

    def xac_xong(self):
        self.sg_san = True
        self.objective = self.obj_text()

    def hien_nhat_ki(self):
        """Cuon nhat ki o duong sau cai ghe (cai xac chi duong toi do)."""
        self.W.nhat_ki.visible = True
        self.W.set_lamp(self.W.den_nk, .9)

    def nhat_sg(self):
        W = self.W
        self.sg_san = False
        self.inv['sg'] = True
        self.inv['sg_nap'] = DN_SG_BANG
        self.inv['sg_du'] = DN_SG_DAN - DN_SG_BANG
        W.sg_dat.visible = False
        W.dan_dat.visible = False
        self.hien_nhat_ki()
        if self.hR and self.hR != 'shotgun' and self.hL is None:
            self.hL = self.hR
        self.hR = 'shotgun'
        self.sfx.play('nap_len', 1.0)
        self.toast(f"Shotgun hai nòng. {DN_SG_DAN} viên.")
        self.luu_moc('B')
        self.objective = self.obj_text()

    # ---------------------------------------------------------- con quai duoi theo
    def mu_tick(self, dt, px, pz):
        L = self.lord
        L.sway += dt
        L.dang_di = False
        self.dam_cd = max(0.0, self.dam_cd - dt)
        if L.state == 'dung':
            self.mu_cho -= dt
            L.quay_ve((px, pz), dt)
            if self.mu_cho <= 0:
                L.state = 'san'
                self.sfx.play('roar', .9)
            L.sync()
            return
        if L.state == 'choang':
            L.choang -= dt
            L.lean += (.42 - L.lean) * min(1.0, dt * 5)
            if L.choang <= 0:
                L.state = 'san'
                L.path = None
            L.sync()
            return
        d_pl = L.dist_to((px, pz))
        p = self.phong_cua(px, pz)
        pm = self.phong_cua(L.pos[0], L.pos[2])
        ph = self.phong[p] if p is not None else None
        if ph is not None and ph['dong'] and pm != p:
            ngoai = (ph['sx'] * (DN_GIUA - 1.6), ph['zc'])
            if L.state == 'dap' or L.di_toi(ngoai, dt, DN_MU_SPD):
                L.state = 'dap'
                L.quay_ve((ph['sx'] * DN_GIUA, ph['zc']), dt)
                self.dap_tick(ph, dt, px, pz)
            else:
                L.state = 'san'
        else:
            if L.state == 'dap':
                L.state = 'san'
                L.path = None
            for q in self.phong:
                if not q['dong']:
                    q['dap'] = 0.0
            if d_pl > 1.45:
                L.di_toi((px, pz), dt, DN_MU_SPD_XA if d_pl > 14 else DN_MU_SPD)
            else:
                L.quay_ve((px, pz), dt)
        L.lean += ((-.13 if L.dang_di else 0.0) - L.lean) * min(1.0, dt * 4)
        L.buoc_cd -= dt
        if L.dang_di and L.buoc_cd <= 0 and d_pl < 14:
            L.buoc_cd = .5
            self.sfx.play('step', max(.12, .7 - d_pl / 20))
        if (d_pl < DN_MU_DAM_R and self.dam_cd <= 0 and L.state == 'san'
                and self.thay_xuyen((L.pos[0], 2.5, L.pos[2]), (px, pz))):
            self.bi_dam()
        L.sync()

    def dap_tick(self, ph, dt, px, pz):
        ph['dap'] += dt
        self.dap_cd -= dt
        if self.dap_cd <= 0:
            self.dap_cd = .8
            gan = math.hypot(px - ph['sx'] * DN_GIUA, pz - ph['zc'])
            self.sfx.play('dap', max(.35, 1.0 - gan / 16))
            self.shake = max(self.shake, .016 if gan < 6 else .006)
            ph['rung'] = .25
        xac = self.phong.index(ph) == self.p_xac
        if xac:
            if self.inv['sg'] and ph['dap'] > .9:
                self.cua_vo(ph, no=True)
        elif ph['dap'] > DN_CUA_VO_LAU:
            self.cua_vo(ph, no=False)

    def bi_dam(self, chet_ly_do="Xúc tu của nó xuyên qua người. Không đứng dậy nổi nữa."):
        self.dam_cd = DN_MU_DAM_CD
        self.hp = max(0.0, self.hp - DN_MU_DAM)
        self.red = max(self.red, .55)
        self.shake = max(self.shake, .03)
        self.hp_lac = .45
        self.xt_dam = 0.0
        self.sfx.play('dam', 1.0)
        if self.hp <= 0:
            self.die(chet_ly_do)

    def xt_dam_tick(self, dt):
        if self.xt_dam < 0:
            return
        self.xt_dam += dt
        t = self.xt_dam
        S = self.vai_quai()
        T = self.eye_pos() - np.array([0, .55, 0], np.float32)
        T = T + (S - T) / max(.1, float(np.linalg.norm(S - T))) * .35
        k = min(1.0, t / .12) if t < .12 else max(0.0, 1.0 - (t - .12) / .28)
        if t >= .4:
            self.xt_dam = -1.0
            self.xt_an()
            return
        self.xt_dat(S, S + (T - S) * k)

    # ---------------------------------------------------------- shotgun
    def nap_sg(self):
        if self.sg_nap_t > 0 or not self.inv['sg']:
            return False
        if self.inv['sg_nap'] >= DN_SG_BANG:
            self.toast("Hai nòng đã đầy.")
            return False
        if self.inv['sg_du'] <= 0:
            self.toast("Hết đạn shotgun.")
            return False
        self.sg_nap_t = DN_SG_NAP
        self.sg_nap_i = 0
        return True

    def nap_sg_xong(self):
        self.sg_nap_t = 0.0
        lay = min(DN_SG_BANG - self.inv['sg_nap'], self.inv['sg_du'])
        self.inv['sg_du'] -= lay
        self.inv['sg_nap'] += lay

    def ban_trung(self, them_r=0.0, tam=22.0):
        """Ban co trung con quai khong. Tra ve diem trung hoac None."""
        L = self.lord
        if L.state == 'chet' or not L.body.visible:
            return None
        eye = self.eye_pos()
        f = self.forward()
        for h, r in ((2.9, .55), (2.1, .80), (1.2, .70)):
            v = np.array([L.pos[0], h, L.pos[2]], np.float32) - eye
            d = float(np.linalg.norm(v))
            if d < .3 or d > tam:
                continue
            goc = math.acos(max(-1.0, min(1.0, float(v @ f) / d)))
            if goc < math.atan((r + them_r) / d) and self.thay_xuyen(eye, (L.pos[0], L.pos[2])):
                return eye + f * max(.4, d - .7)
        return None

    def tia_ban(self, p):
        self.tia_nd.pos[:] = p
        self.tia_nd.Rm = (rot_y(self.yaw) * random.uniform(.8, 1.3)).astype(np.float32)
        self.tia_nd.visible = True
        self.tia_t = .09

    def an_dan(self, manh):
        ev = []
        self.lord.shot(ev, manh=manh)
        for e in ev:
            self.sfx.play(e[0], e[1])

    def ban_sg(self):
        if self.sg_nap_t > 0:
            return
        if self.inv['sg_nap'] <= 0:
            if self.inv['sg_du'] > 0:
                self.nap_sg()
            else:
                self.toast("Hết đạn shotgun.")
            return
        self.inv['sg_nap'] -= 1
        self.chop_ai = 'sg'
        self.recoil = 1.7
        self.muzzle = .09
        self.flash = max(self.flash, .32)
        self.shake = max(self.shake, .028)
        self.sfx.play('shotgun', 1.0)
        p = self.ban_trung(them_r=.45, tam=16.0)
        if p is not None:
            self.tia_ban(p)
            self.an_dan(True)

    # ---------------------------------------------------------- nhat ki
    def mo_nhat_ki(self):
        self.phase = 'NHATKI'
        self.nk_i = self.nk_hien = 0
        self.nk_lat = 0.0
        self.nk_mo = 0.0
        self.nk_gan = False
        self.prompt = ""
        self.objective = ""
        self.W.nhat_ki.visible = False
        self.W.set_lamp(self.W.den_nk, 0.0)
        self.xt_an()
        self.xt_dam = -1.0
        self.sfx.play('lat', 1.0)

    def nhat_ki_tick(self, dt, inp):
        self.nk_mo = min(1.0, self.nk_mo + dt * 3.0)
        self.ngoanh((self.pos[0] + 6.0, .2, self.pos[2]), dt, 5.0)
        self.pitch += (-.85 - self.pitch) * min(1.0, dt * 6)
        if self.nk_lat > 0:
            self.nk_lat = max(0.0, self.nk_lat - dt / .32)
            if self.nk_lat < .5:
                self.nk_hien = self.nk_i
            return
        if (inp['click'] or inp['interact']) and self.nk_mo >= 1.0:
            if self.nk_i + 1 >= len(DN_NK_TRANG):
                self.gap_nhat_ki()
            else:
                self.nk_i += 1
                self.nk_lat = 1.0
                self.sfx.play('lat', 1.0)

    def gap_nhat_ki(self):
        """Gap so lai, ngang mat len: no dung ngay truoc mat."""
        self.phase = 'GAP'
        self.gap_t = 0.0
        self.sfx.play('lat', 1.0)
        L = self.lord
        self.yaw = -math.pi / 2
        L.pos[:] = (self.pos[0] + DN_GO_XA, 0.0, self.pos[2])
        L.yaw = math.atan2(self.pos[0] - L.pos[0], self.pos[2] - L.pos[2])
        L.state = 'im'
        L.kinh_di = True
        L.path = None
        L.lean = 0.0
        L.sync()

    def gap_tick(self, dt):
        self.gap_t += dt
        t = self.gap_t
        self.nk_mo = max(0.0, self.nk_mo - dt * 2.5)
        L = self.lord
        L.sway += dt
        if t > .5:
            self.ngoanh(self.dau_quai(), dt, 1.6)
        if t > .9 and self.mot_lan('thay'):
            self.sfx.play('roar', .9)
            self.shake = max(self.shake, .02)
        if t > 2.4:
            self.phase = 'GO'
            self.go_chu = True
            self.zoom = 'go'
            self.go_txt = ""
            self.go_focus = False
            L.state = 'san'
        L.sync()

    def go_tick(self, dt, inp):
        L = self.lord
        L.sway += dt
        L.dang_di = False
        px, pz = float(self.pos[0]), float(self.pos[2])
        self.dam_cd = max(0.0, self.dam_cd - dt)
        d = L.dist_to((px, pz))
        if d > 1.5:
            dx, dz = px - L.pos[0], pz - L.pos[2]
            L.pos[0] += dx / d * DN_GO_SPD * dt
            L.pos[2] += dz / d * DN_GO_SPD * dt
            L.dang_di = True
        L.quay_ve((px, pz), dt)
        if d < DN_MU_DAM_R and self.dam_cd <= 0:
            self.bi_dam("Nó ôm chặt lấy mình. Xúc tu xuyên qua ngực.")
        self.ngoanh(self.dau_quai(), dt, 2.0)
        self.go_sai = max(0.0, self.go_sai - dt)
        self.go_nhay = max(0.0, self.go_nhay - dt)
        mx, my = inp.get('mpos', (0.5, 0.5))
        cx, cy, w, h = DN_GO_O
        if inp['click']:
            self.go_focus = abs(mx - cx) < w / 2 and abs(my - cy) < h / 2
        txt = inp.get('text', "")
        if txt or inp.get('bksp') or inp.get('enter'):
            if not self.go_focus:
                self.go_nhay = .6
            else:
                for _ in range(int(inp.get('bksp', 0))):
                    self.go_txt = self.go_txt[:-1]
                self.go_txt = (self.go_txt + txt)[:28]
                if inp.get('enter') and self.go_txt.strip():
                    if dn_dung_chu(self.go_txt):
                        self.bat_dau_ban()
                    else:
                        self.go_sai = .55
                        self.go_txt = ""
        L.sync()

    def bat_dau_ban(self):
        self.phase = 'BAN'
        self.ban_t = 0.0
        self.go_chu = False
        self.zoom = None
        self.go_focus = False
        self.lord.state = 'im'
        self.lord.dang_di = False
        if self.hR != 'shotgun':
            if self.hR and self.hL is None:
                self.hL = self.hR
            self.hR = 'shotgun'
        self.inv['sg'] = True
        self.inv['sg_nap'] = 0
        self.sg_nap_t = DN_SG_NAP
        self.sg_nap_i = 0

    def ban_tick(self, dt):
        """Game tu nap dan, ban mot phat vao dau no."""
        self.ban_t += dt
        t = self.ban_t
        L = self.lord
        H = self.dau_quai()
        if t < 3.1:
            self.ngoanh(H, dt, 2.5 if t < 2.0 else 6.0)
        if self.sg_nap_t > 0:
            self.sg_nap_t = max(0.0, self.sg_nap_t - dt)
            while (self.sg_nap_i < len(DN_SG_NAP_TIENG)
                   and 1.0 - self.sg_nap_t / DN_SG_NAP >= DN_SG_NAP_TIENG[self.sg_nap_i][0]):
                self.sfx.play(DN_SG_NAP_TIENG[self.sg_nap_i][1], .9)
                self.sg_nap_i += 1
            if self.sg_nap_t <= 0:
                self.inv['sg_nap'] = DN_SG_BANG
        if t >= 3.1 and self.mot_lan('no_dau'):
            self.inv['sg_nap'] -= 1
            self.chop_ai = 'sg'
            self.recoil = 1.8
            self.muzzle = .10
            self.flash = 1.0
            self.shake = .06
            self.sfx.play('shotgun', 1.0)
            self.sfx.play('toe', 1.0)
            self.sfx.play('dam', 1.0)
            L.mat_dau = True
            hp = L.head.pos + np.array([0, .15, 0], np.float32)
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            for i in range(70):
                a = random.uniform(0, 6.3)
                tc = random.uniform(1.5, 6.5)
                v = np.array([math.cos(a) * tc * .6 + fx * random.uniform(1, 4),
                              random.uniform(.5, 5.5),
                              math.sin(a) * tc * .6 + fz * random.uniform(1, 4)], np.float32)
                nd = Node(self.giot_mesh)
                nd.zone = 'den'
                nd.pos[:] = hp + np.random.uniform(-.2, .2, 3).astype(np.float32)
                self.W.always.append(nd)
                self.giot.append(dict(nd=nd, v=v, nam=False))
            r = random.Random(3)
            for i in range(9):
                self.mau_2d.append((r.uniform(.15, .85), r.uniform(.1, .7),
                                    r.uniform(.012, .05), self.total))
        if 3.1 < t < 4.4:                                # dung khung khong dau, xuc tu giat
            L.sway += dt * 6 * (1 if int(t * 9) % 2 else -1)
        if t >= 4.4:
            L.nga = min(1.0, (t - 4.4) / 1.3)
            if L.nga >= 1.0 and self.mot_lan('nga_xuong'):
                self.sfx.play('go', .7)
                self.shake = max(self.shake, .025)
        L.sync()
        if t >= 6.2:
            self.bat_dau_chia()

    # ============================================================ SAU KHI NO DAU
    def bat_dau_chia(self):
        """Xac con quai nga xuong: mot xuc tu dua chia khoa ra cho nguoi choi."""
        self.phase = 'CHIA'
        self.chia_t = 0.0
        self.lord_chet = True
        self.objective = ""
        L = self.lord
        fx, fz = math.sin(L.yaw), math.cos(L.yaw)
        self.lua_o = np.array([L.pos[0] - fx * 1.6, DN_LUA_CAO, L.pos[2] - fz * 1.6], np.float32)
        self.chia_goc = np.array([L.pos[0] - fx * 1.5, .55, L.pos[2] - fz * 1.5], np.float32)
        self.chia_roi = None
        self.chia_v = 0.0

    def chia_dich(self):
        """Diem truoc mat nguoi choi, ngang nguc - noi xuc tu dua chia toi."""
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        return np.array([self.pos[0] + fx * 1.15, 1.10, self.pos[2] + fz * 1.15], np.float32)

    def chia_tick(self, dt):
        self.chia_t += dt
        t = self.chia_t
        L = self.lord
        S = self.chia_goc
        T = self.chia_dich()
        kn = self.khoa_nd
        if t < 1.5:
            self.ngoanh(S, dt, 2.0)
        if 1.5 <= t < 5.0:
            k = ng_smooth((t - 1.5) / 1.5)
            tip = S + (T - S) * k
            tip = tip + np.array([0, .04 * math.sin(self.total * 3), 0], np.float32) * (k >= 1)
            self.xt_dat(S, tip)
            kn.visible = k > .05
            kn.pos[:] = tip + np.array([0, -.05, 0], np.float32)
            kn.Rm = (rot_y(self.yaw + math.pi / 2) @ rot_x(.3)).astype(np.float32)
            self.ngoanh(tip * .6 + S * .4 if t < 3.0 else tip, dt, 2.5)
            if self.mot_lan('xt_chia'):
                self.sfx.play('growl', .5)
        if t >= 5.0:
            if self.chia_roi is None:                 # tha chia roi xuong dat
                self.chia_roi = np.array(kn.pos, np.float32)
                self.chia_v = 0.0
            if kn.pos[1] > .03:
                self.chia_v -= 9.8 * dt
                kn.pos[1] = max(.03, kn.pos[1] + self.chia_v * dt)
                if kn.pos[1] <= .03:
                    self.sfx.play('gat', .8)
                    kn.Rm = rot_y(self.yaw + 1.1).astype(np.float32)
            k = 1.0 - ng_smooth((t - 5.0) / 1.0)
            if k > .02:
                self.xt_dat(S, S + (self.chia_roi - S) * k)
            else:
                self.xt_an()
        # 6.0-8.4: con quai tan ra thanh khoi
        if t >= 6.0:
            if self.mot_lan('tan_quai'):
                self.sfx.play('rumble', .7)
            if int(t * 5) != int((t - dt) * 5) and t < 8.0:
                p = S + np.array([random.uniform(-1, 1), 0, random.uniform(-1, 1)], np.float32)
                self.them_bui(p, n=2, toc=.8, to=.7)
            k = (t - 6.0) / 1.6
            for nd in L.nodes:
                if nd is L.shadow:
                    continue
                nd.visible = random.random() > k
            if t >= 7.6 and self.mot_lan('ra_lua'):
                L.hide()
                L.state = 'chet'
                self.flash = .8
                self.sfx.play('holy', .9)
                self.them_bui(S, n=6, toc=1.2, to=.8)
                self.lua_nd.visible = True
                self.lua_k = 0.0
        if self.lua_nd.visible:
            self.ngoanh(self.lua_o, dt, 2.0)
        elif t >= 5.6:
            self.ngoanh(S + np.array([0, .5, 0], np.float32), dt, 2.0)
        if t >= 9.0:
            self.phase = 'LUA'
            self.khoa_dat = True
            self.luu_moc('C')
            self.objective = self.obj_text()

    def lua_tick(self, dt):
        """Dom lua nho lo lung, chap chon."""
        if not self.lua_nd.visible:
            self.lua_light.intensity = 0.0
            return
        self.lua_k = min(1.0, getattr(self, 'lua_k', 1.0) + dt * .8)
        k = self.lua_k * (1 + .12 * math.sin(self.total * 11) + .07 * math.sin(self.total * 23))
        p = self.lua_o + np.array([0, .06 * math.sin(self.total * 1.7), 0], np.float32)
        self.lua_nd.pos[:] = p
        self.lua_nd.Rm = (rot_y(self.total * 1.3) * k).astype(np.float32)
        self.lua_light.pos[:] = p
        self.lua_light.intensity = 1.5 * self.lua_k * (1 + .15 * math.sin(self.total * 13))

    def nhat_chia(self):
        self.khoa_dat = False
        self.khoa_nd.visible = False
        self.inv['khoa_den'] = True
        self.sfx.play('chime', .7)
        self.toast("Chìa khoá cổng.")
        self.objective = self.obj_text()

    def cong_loi(self):
        """Chua xem ki uc ma da tra chia: cong bao loi."""
        self.loi_cong = True
        self.loi_t = 1.2
        self.sfx.play('gat', 1.0)
        self.sfx.play('cong', .6)
        self.shake = max(self.shake, .02)
        self.toast("LỖI. Cánh cổng không nhận chìa.", 3.2)
        self.objective = self.obj_text()

    def cham_lua(self):
        self.phase = 'CHAM'
        self.cham_t = 0.0
        self.objective = ""
        self.prompt = ""

    def cham_tick(self, dt):
        self.cham_t += dt
        t = self.cham_t
        self.ngoanh(self.lua_o, dt, 3.0)
        nd = self.tayR
        nd.visible = True
        k = ng_smooth(t / 1.1)
        eye = self.eye_pos()
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        nd.Rm = R.astype(np.float32)
        nd.pos[:] = eye + R @ np.array([0, -.10 + .08 * k, .12 - .26 * k], np.float32)
        if t >= 1.0 and self.mot_lan('cham'):
            self.sfx.play('holy', 1.0)
            self.sfx.play('rumble', .5)
        if t >= 1.0:
            self.white = min(1.0, (t - 1.0) / .6)
        if t >= 1.7:
            nd.visible = False
            self.lua_nd.visible = False
            self.lua_light.intensity = 0.0
            self.white = 0.0
            self.phase = 'KIUC'
            self.ku = KiUc(self.sfx)

    # ============================================================ TINH DAY
    def tinh_day(self):
        """Het ki uc: mo mat ra, bo xuong dang vo vo vao mat."""
        self.ku = None
        try:
            self.sfx.ki_uc(0.0, nen=False)
        except Exception:
            pass
        self.da_xem = True
        self.phase = 'TINH'
        self.tinh_t = 0.0
        self.fade = 1.0
        self.eyelid = 1.0
        x, z = float(self.lua_o[0]), float(self.lua_o[2])
        self.pos[:] = (x, 0.0, z)
        self.eye_h = .22
        self.yaw = math.atan2(-(0.0 - x), -(DN_EXIT_Z - z))     # dau huong ve phia cong
        rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        self.skel_root[:] = (x + rx * 1.15 + fx * .40, 0.0, z + rz * 1.15 + fz * .40)
        self.skel_goc = self.skel_root.copy()
        self.skel_lui = np.array([rx * .45, 0.0, rz * .45], np.float32)
        self.note = ""
        self.skel_yaw = math.atan2(x - self.skel_root[0], z - self.skel_root[2])
        self.skel_gone = False
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw, self.sk_neck]:
            nd.visible = True
            nd.zone = 'den'
        self.holy_light.intensity = .55
        self.hR = 'shotgun' if self.inv['sg'] else self.hR
        self.skel_nghieng = .50
        self.skel_tu_the(self.skel_nghieng)
        self.ngoanh(self.sk_skull.pos, 1.0, 1.0)
        self.objective = ""

    def skel_tu_the(self, nghieng=0.0, tay_r=None, chan_r=None, buoc=0.0):
        """Dat bo xuong: nghieng ca nguoi, tay/chan phai xoay quanh vai/hong."""
        Rr = rot_y(self.skel_yaw) @ rot_x(nghieng)
        root = self.skel_root
        sw = math.sin(self.skel_step) * .42 * buoc
        for bid, nd in self.skel.items():
            off, yw, pt = NG_SKEL[bid]
            Rd = rot_y(yw) @ rot_x(pt)
            o = np.array(off, np.float32)
            Rj, pv = None, None
            if bid == 'armR' and tay_r is not None:
                Rj, pv = tay_r, DN_SK_VAI_R
            elif bid == 'legR' and chan_r is not None:
                Rj, pv = chan_r, DN_SK_HONG_R
            elif buoc and bid in ('legL', 'legR', 'armL', 'armR'):
                s = 1 if bid in ('legL', 'armR') else -1
                Rj = rot_x(s * sw)
                pv = {'legL': DN_SK_HONG_L, 'legR': DN_SK_HONG_R,
                      'armL': DN_SK_VAI_L, 'armR': DN_SK_VAI_R}[bid]
            if Rj is None:
                nd.Rm = (Rr @ Rd).astype(np.float32)
                nd.pos[:] = root + Rr @ o
            else:
                pv = np.array(pv, np.float32)
                nd.Rm = (Rr @ Rj @ Rd).astype(np.float32)
                nd.pos[:] = root + Rr @ (pv + Rj @ (o - pv))
            if buoc:
                nd.pos[1] += abs(math.sin(self.skel_step)) * .03
        p = root + Rr @ np.array(NG_SKULL_ON, np.float32)
        self.sk_skull.pos[:] = p
        self.sk_skull.Rm = Rr.astype(np.float32)
        k = min(1.0, self.talk / 0.30) if self.talk > 0 else 0.0
        self.sk_jaw.pos[:] = p + Rr @ np.array([0, -.064, 0], np.float32)
        self.sk_jaw.Rm = (Rr @ rot_x(.26 * k * abs(math.sin(self.total * 12.0)))).astype(np.float32)
        self.sk_neck.pos[:] = root + Rr @ np.array(NG_NECK_AT, np.float32)
        self.sk_neck.Rm = Rr.astype(np.float32)
        self.holy_light.pos[:] = (root[0], 1.30, root[2])

    def skel_tay(self, dich):
        """Xoay tay phai bo xuong chia ve diem dich (the gioi)."""
        Rr = rot_y(self.skel_yaw) @ rot_x(getattr(self, 'skel_nghieng', 0.0))
        vai = self.skel_root + Rr @ np.array(DN_SK_VAI_R, np.float32)
        d = Rr.T @ (np.asarray(dich, np.float32) - vai)
        d = d / max(1e-4, float(np.linalg.norm(d)))
        # tay mac dinh chi xuong (0,-1,0): xoay sao cho chi theo d
        return (huong_toi(d) @ rot_x(math.pi / 2)).astype(np.float32)

    def skel_ban_tay(self, Rj):
        Rr = rot_y(self.skel_yaw) @ rot_x(getattr(self, 'skel_nghieng', 0.0))
        pv = np.array(DN_SK_VAI_R, np.float32)
        return self.skel_root + Rr @ (pv + Rj @ np.array([0, -.62, 0], np.float32))

    def tinh_tick(self, dt, inp):
        self.tinh_t += dt
        t = self.tinh_t
        self.fade = max(0.0, 1.0 - t / 1.2)
        # chop mat may cai
        self.eyelid = max(0.0, 1.0 - t / 1.0) if t < 1.3 else (
            .8 * max(0.0, 1.0 - abs(t - 1.42) / .12))
        tay = None
        if self.dlg is None and getattr(self, 'ngoi_t', None) is None:
            # 1.4-1.8 tat cai thu nhat, 2.2-2.6 tat cai thu hai
            if 1.3 <= t < 3.0:
                if t < 2.1:
                    u = (t - 1.3) / .8
                    gio = ng_smooth(u / .45)
                    quet = .85 - 1.5 * ng_smooth((u - .45) / .25)
                else:
                    u = (t - 2.1) / .9
                    gio = 1.0 - ng_smooth((u - .7) / .3)
                    quet = -.65 + 1.5 * ng_smooth((u - .25) / .25)
                tay = rot_y(quet) @ rot_x(-1.25 * gio)
                if self.mot_lan('tat1') if t >= 1.62 else False:
                    self.tat_mat(.32)
                if self.mot_lan('tat2') if t >= 2.42 else False:
                    self.tat_mat(-.36)
            if t >= 3.1 and self.mot_lan('hoi_ngu'):
                self.start_dialog([
                    ("Bộ Xương", "Mày mệt quá ngủ quên à, hay say mê nhan sắc con mụ đó?"),
                ], then=self.tinh_ngoi)
        if self.dlg and (inp.get('interact') or inp.get('click')):
            self.advance_dialog()
        if getattr(self, 'ngoi_t', None) is not None:
            self.ngoi_t += dt
            k = ng_smooth(self.ngoi_t / 2.4)
            self.skel_nghieng = .50 * (1 - k)
            self.skel_root[:] = self.skel_goc + self.skel_lui * k
            self.eye_h = .22 + (DN_EYE_STAND - .22) * ng_smooth((self.ngoi_t - .3) / 2.2)
            if self.ngoi_t >= 2.6 and self.mot_lan('doc_thoai'):
                self.start_dialog([("", "Thì ra chúng có liên quan tới nhau.")],
                                  then=self.bat_dau_di)
        self.skel_tu_the(self.skel_nghieng, tay_r=tay)
        if self.phase == 'TINH':
            self.ngoanh(self.sk_skull.pos, dt, 4.0 if t < 3.0 else 2.0)

    def tat_mat(self, huong):
        self.yaw += huong
        self.shake = max(self.shake, .03)
        self.red = max(self.red, .18)
        self.sfx.play('tat', 1.0)

    def tinh_ngoi(self):
        self.ngoi_t = 0.0

    def bat_dau_di(self):
        self.ngoi_t = None
        self.phase = 'DI'
        self.eye_h = DN_EYE_STAND
        self.skel_nghieng = 0.0
        self.skel_dich = []
        if self.khoa_dat:
            kx, kz = float(self.khoa_nd.pos[0]), float(self.khoa_nd.pos[2])
            self.skel_dich.append(('chia', kx, kz))
        self.skel_dich.append(('cong', DN_SK_CONG[0], DN_SK_CONG[1]))
        self.skel_cam_chia = False
        self.skel_cui = 0.0
        self.objective = self.obj_text()

    def skel_di_tick(self, dt, px, pz, da=True):
        """Bo xuong tu di ra cong (nhat chia duoi dat neu nguoi choi chua nhat)."""
        buoc = 0.0
        if self.skel_dich and self.skel_dich[0][0] == 'chia' and not self.khoa_dat:
            self.skel_dich.pop(0)                    # nguoi choi nhat mat roi
        if self.skel_cui > 0:                        # dang cui nhat chia
            self.skel_cui -= dt
            k = math.sin(math.pi * max(0.0, min(1.0, 1 - self.skel_cui / 1.2)))
            self.skel_nghieng = .75 * k
            if self.skel_cui < .6 and self.khoa_dat:
                self.khoa_dat = False
                self.skel_cam_chia = True
                self.sfx.play('gat', .6)
        elif self.skel_dich:
            ten, tx, tz = self.skel_dich[0]
            dx, dz = tx - self.skel_root[0], tz - self.skel_root[2]
            d = math.hypot(dx, dz)
            if d > .3:
                self.skel_root[0] += dx / d * 1.7 * dt
                self.skel_root[2] += dz / d * 1.7 * dt
                self.skel_step += dt * 3.8
                want = math.atan2(dx, dz)
                dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
                self.skel_yaw += dy * min(1.0, dt * 4.0)
                buoc = 1.0
            else:
                self.skel_dich.pop(0)
                if ten == 'chia':
                    self.skel_cui = 1.2
        else:
            want = math.atan2(px - self.skel_root[0], pz - self.skel_root[2])
            dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += dy * min(1.0, dt * 2.0)
        self.skel_tu_the(self.skel_nghieng, buoc=buoc)
        if self.skel_cam_chia and self.phase == 'DI':
            self.khoa_nd.visible = True
            self.khoa_nd.pos[:] = self.skel_ban_tay(np.eye(3, dtype=np.float32))
        if (da and not self.skel_dich and self.skel_cui <= 0 and pz < DN_EXIT_Z + 4.4
                and abs(px) < 4.0):
            self.bat_dau_da()

    def bat_dau_da(self):
        self.phase = 'DACONG'
        self.da_t = 0.0
        self.objective = ""
        self.prompt = ""

    def da_tick(self, dt, inp):
        self.da_t += dt
        t = self.da_t
        cong = np.array([0.0, 2.2, DN_EXIT_Z], np.float32)
        tay = None
        chan = None
        buoc = 0.0
        nghieng = 0.0
        sx, sz = DN_SK_CONG
        if t < .8:                                   # quay mat vao cong
            dy = (math.pi - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += dy * min(1.0, dt * 5)
        if t >= .4 and self.mot_lan('loi_a'):
            self.say("Bộ Xương", "Lỗi à?", 1.6)
            self.talk = 1.0
        if 1.6 <= t < 2.3:                           # lui lai lay da
            self.skel_root[2] = sz + .55 * ng_smooth((t - 1.6) / .7)
            self.skel_step += dt * 4.0
            buoc = 1.0
        if 2.3 <= t < 3.2:                           # da
            u = (t - 2.3) / .9
            ve = ng_smooth(u / .4) * (1 - ng_smooth((u - .6) / .4))
            chan = rot_x(-1.45 * ve)
            nghieng = -.18 * ve
            self.skel_root[2] = sz + .55 - .55 * ng_smooth(u / .5)
            if u >= .42 and self.mot_lan('da_cong'):
                self.sfx.play('cong', 1.0)
                self.sfx.play('dap', .9)
                self.shake = max(self.shake, .05)
                self.them_bui(np.array([0, .6, DN_EXIT_Z + .7], np.float32), n=4, toc=.8, to=.45)
                self.cua_rung = .5
        if t >= 3.5 and self.mot_lan('loi_nay'):
            self.say("Bộ Xương", "Lỗi này.", 1.8)
            self.talk = 1.0
        # 4.6-6.4: lay chia tu nguoi choi (hoac chia da cam san tren tay)
        kn = self.khoa_nd
        if 4.6 <= t < 6.4 and not self.skel_cam_chia:
            if self.mot_lan('xin_chia'):
                self.inv['khoa_den'] = False
                if self.hL == 'khoa_den':
                    self.hL = None
                if self.hR == 'khoa_den':
                    self.hR = None
            want = math.atan2(float(self.pos[0]) - self.skel_root[0],
                              float(self.pos[2]) - self.skel_root[2])
            dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += dy * min(1.0, dt * 6)
            ng = self.eye_pos() + self.forward() * .5 + np.array([0, -.45, 0], np.float32)
            k = ng_smooth((t - 4.8) / .6) * (1 - ng_smooth((t - 5.6) / .6))
            Rd = self.skel_tay(ng)
            tay = Rd if k > .5 else None
            kn.visible = True
            if t < 5.4:
                kn.pos[:] = ng
            else:
                kn.pos[:] = self.skel_ban_tay(np.eye(3, dtype=np.float32))
            if t >= 5.4 and self.mot_lan('lay_chia'):
                self.skel_cam_chia = True
                self.sfx.play('gat', .7)
        elif 4.6 <= t < 6.4:
            self.inv['khoa_den'] = False
        # 6.4-8.0: quay vao cong, tra chia
        if t >= 6.4:
            dy = (math.pi - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
            self.skel_yaw += dy * min(1.0, dt * 6)
            k = ng_smooth((t - 6.6) / .7)
            lo = np.array(DN_CUA_KHOA, np.float32)
            if k > .02 and t < 8.0:
                tay = self.skel_tay(lo)
            if t < 7.3:
                kn.visible = True
                kn.pos[:] = self.skel_ban_tay(tay if tay is not None else np.eye(3, dtype=np.float32))
                kn.Rm = rot_y(math.pi / 2).astype(np.float32)
            elif self.mot_lan('tra_chia'):
                kn.pos[:] = lo
                self.sfx.play('gat', 1.0)
                self.sfx.play('holy', 1.0)
                self.flash = .5
            if t >= 7.6 and self.mot_lan('mo_cong'):
                kn.visible = False
                self.mo_cong = True
                self.mo_cua()
        self.skel_nghieng = nghieng
        self.skel_tu_the(nghieng, tay_r=tay, chan_r=chan, buoc=buoc)
        if getattr(self, 'cua_rung', 0) > 0:
            self.cua_rung = max(0.0, self.cua_rung - dt)
            self.W.N['cua_ra'].pos[2] = DN_EXIT_Z + math.sin(self.total * 60) * .03 * self.cua_rung
        self.ngoanh(np.array([self.skel_root[0] * .5, 1.5, (self.skel_root[2] + DN_EXIT_Z) / 2],
                             np.float32), dt, 2.0)
        if t >= 8.2:
            self.phase = 'OPEN'
            self.skel_dich = [('ben', -2.6, DN_EXIT_Z + 2.4)]
            self.objective = self.obj_text()

    # ---------------------------------------------------------- moc luu
    def ve_moc(self, snap):
        """Chet thi lam lai tu moc gan nhat trong den."""
        moc = snap.get('moc')
        self.bo_qua_tien_phong()
        self.phase = 'PLAY'
        self.cot_bat_do()
        self.cot_t = -1.0
        self.cot_vo(ngay=True)
        self.hp_hien = True
        self.hp = self.hp_ve = float(DN_HP)
        L = self.lord
        if moc == 'B' and snap.get('p_xac') is not None:
            i = int(snap['p_xac'])
            self.dat_xac(i)
            ph = self.phong[i]
            sx, zc = ph['sx'], ph['zc']
            self.W.xac.Rm = np.eye(3, dtype=np.float32)
            self.W.xac.pos[0] = self.xac_o[0] + sx * .62
            self.xac_noi = True
            self.cua_vo(ph, no=True, ngay=True)
            self.pos[:] = (sx * 18.2, 0.0, zc + 1.2)
            self.yaw = sx * math.pi / 2
            L.pos[:] = (sx * (DN_GIUA - 2.4), 0.0, zc)
            self.hR = 'shotgun'
            if self.inv['torch']:
                self.hL = 'den'
            self.hien_nhat_ki()
        else:
            self.pos[:] = (DN_NGA_O[0], 0.0, DN_NGA_O[1])
            self.yaw = math.atan2(-(DN_MU_HOME[0] - DN_NGA_O[0]), -(DN_MU_HOME[1] - DN_NGA_O[1]))
            L.pos[:] = (DN_MU_HOME[0], 0.0, DN_MU_HOME[1])
        L.state = 'dung'
        self.mu_cho = 1.4
        L.quay_ve((float(self.pos[0]), float(self.pos[2])), 1.0, 1.0)
        L.sync()
        if moc == 'C':                       # con quai da chet, con dom lua + chia
            if snap.get('p_xac') is not None:
                ph = self.phong[int(snap['p_xac'])]
                self.dat_xac(int(snap['p_xac']))
                self.W.xac.Rm = np.eye(3, dtype=np.float32)
                self.W.xac.pos[0] = self.xac_o[0] + ph['sx'] * .62
                self.xac_noi = True
                self.cua_vo(ph, no=True, ngay=True)
            self.hR = 'shotgun'
            L.hide()
            L.state = 'chet'
            self.lord_chet = True
            self.hp_hien = False
            self.phase = 'LUA'
            self.lua_o[:] = (2.6, DN_LUA_CAO, -41.3)
            self.lua_nd.visible = True
            self.lua_k = 1.0
            self.khoa_dat = not self.inv['khoa_den']
            self.khoa_nd.visible = self.khoa_dat
            self.khoa_nd.pos[:] = (-.2, .03, -41.6)
            self.khoa_nd.Rm = rot_y(1.1).astype(np.float32)
            self.pos[:] = (-2.6, 0.0, -41.3)
            self.yaw = -math.pi / 2
        self.diem_luu = dict(snap)
        self.objective = self.obj_text()

    def den_chung(self, dt):
        """Viec chay moi khung trong den, du dang canh nao."""
        self.cot_tick(dt)
        self.vat_ly(dt)
        self.xt_dam_tick(dt)
        self.hp_lac = max(0.0, self.hp_lac - dt)
        self.hp_ve += (self.hp - self.hp_ve) * min(1.0, dt * 2.2)
        if self.tia_t > 0:
            self.tia_t -= dt
            if self.tia_t <= 0:
                self.tia_nd.visible = False


    # ------------------------------------------------------------ cap nhat
    def look(self, rel):
        self.yaw -= rel[0] * DN_MOUSE_SENS
        self.pitch = max(-1.35, min(1.35, self.pitch - rel[1] * DN_MOUSE_SENS))

    def ngoanh(self, at, dt, toc=1.5):
        dx = float(at[0]) - float(self.pos[0])
        dz = float(at[2]) - float(self.pos[2])
        dy = float(at[1]) - float(self.pos[1] + self.eye_h)
        d = math.hypot(dx, dz)
        if d < .05:
            return
        wy = math.atan2(-dx, -dz)
        wp = math.atan2(dy, d)
        k = min(1.0, dt * toc)
        self.yaw += ((wy - self.yaw + math.pi) % (2 * math.pi) - math.pi) * k
        self.pitch += (wp - self.pitch) * k

    def hud(self):
        return []

    def snapshot(self):
        if self.diem_luu:
            return dict(self.diem_luu, deaths=int(self.deaths))
        d = dict(self.inv)
        d['torch_batt'] = float(self.torch_batt)
        return {'stage': 'temple', 'inv': d,
                'chu': sorted(self.chu),
                'xong': [s['id'] for s in self.W.seals if s['state'] != 'bui'],
                'do': [i['id'] for i in self.W.items if i['taken']],
                'woke': bool(self.lord_woke), 'deaths': int(self.deaths),
                'tien': self.phase == 'TIEN'}

    def restore(self, snap):
        snap = snap or {}
        inv = snap.get('inv') or {}
        for k in self.inv:
            if k in inv:
                self.inv[k] = inv[k]
        self.torch_batt = float(inv.get('torch_batt', self.torch_batt))
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['gun'] else None
        if self.inv['cross'] and self.hL is None:
            self.hL = 'thanh'
        self.deaths = int(snap.get('deaths', 0))
        if snap.get('moc'):                    # moc luu trong den
            self.ve_moc(snap)
            return
        self.lord_woke = bool(snap.get('woke', False))
        self.chu = list(snap.get('chu', []))
        for s in self.W.seals:
            if s['id'] in snap.get('xong', []):
                s['state'] = 'xong'
                s['bui'][:, :] = False
                s['node'].visible = False
                s['vo'].visible = True
                s['glow'].visible = False
                s['light'].color = np.array((236, 226, 170), np.float32) / 255.0
                self.W.set_lamp(s['light'], 1.10)
        for it in self.W.items:
            if it['id'] in snap.get('do', []):
                it['taken'] = True
                it['node'].visible = False
        if snap.get('chu') or snap.get('xong') or snap.get('woke'):
            # ban luu cu, da vao trong den roi: vao thang den
            self.bo_qua_tien_phong()
            self.vao_den()
        self.objective = self.obj_text()

    def bo_qua_tien_phong(self):
        self.phase = 'PLAY'
        self.zone = 'den'
        self.skel_gone = True
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw,
                                              self.sk_neck]:
            nd.visible = False
        self.holy_light.intensity = 0.0
        self.pos[:] = (DN_SPAWN[0], 0.0, DN_SPAWN[1])
        self.W.N['cua_vao'].pos[1] = 0.0
        self.quy_tinh = 3.0

    def update(self, dt, inp):
        dt = min(dt, 0.05)
        self.events = []
        inp = dict(inp)
        inp.setdefault('click', inp.get('shoot', False))
        inp.setdefault('hold', False)
        inp.setdefault('hold_click', False)
        self.total += dt
        if self.chet_han:                 # dang dien canh chet, roi het van
            self.chet_t -= dt
            self.red = max(.35, self.red)
            if self.chet_t <= 0:
                self.done = True
            return
        self.talk = max(0.0, self.talk - dt)
        self.t += dt
        W = self.W
        px, pz = float(self.pos[0]), float(self.pos[2])

        # --- duong do: cung bo xuong di toi cong trang cua tien phong
        if self.phase == 'CAU':
            self.fade = max(0.0, 1.0 - self.t / 1.6)
            self.objective = "Cùng bộ xương đi hết con đường đỏ"
            muc_z = min(float(self.skel_root[2]), float(self.pos[2]) - 1.3)
            dz = muc_z - float(self.skel_root[2])
            if dz < -.05:
                buoc = max(dz, -2.3 * dt)
                self.skel_root[2] += buoc
                self.skel_root[0] += (-1.0 - self.skel_root[0]) * min(1.0, dt * 2)
                self.skel_walk = True
                self.skel_step += dt * 3.8
                self.skel_yaw = math.pi
            else:
                self.skel_walk = False
            self.sync_skeleton(dt)
            if self.pos[2] < DN_TI_Z1 - .3:                     # buoc qua cong trang
                self.skel_theo = False
                self.skel_walk = False
                self.white = .9
                self.sfx.play('holy', .8)
                self.pos[:] = (DN_TI_SPAWN[0], 0.0, DN_TI_SPAWN[1])
                self.yaw, self.pitch = 0.0, -.04
                self.skel_root[:] = (DN_SKEL_STAND[0], 0.0, DN_SKEL_STAND[1])
                self.skel_yaw = math.pi              # dang nhin vao bang chu la tinh
                W.N['cong_den_tu'].E[:] = 0.0
                W.solid(-1.8, 1.8, DN_TI_Z1 - .2, DN_TI_Z1 + .4, 5.0, nav=False)
                self.phase, self.t = 'INTRO', 3.3
                self.objective = ""

        # --- mo dau o tien phong
        if self.phase == 'INTRO':
            if self.t > 3.4:
                self.phase = 'TIEN'
                self.doc_bang = 0.0          # bo xuong con dang nhin bang chu la tinh
        if self.phase == 'TIEN' and getattr(self, 'doc_bang', None) is not None:
            self.doc_bang += dt
            if self.doc_bang > 2.4:          # quay mat ve phia nguoi choi
                want = math.atan2(float(self.pos[0] - self.skel_root[0]),
                                  float(self.pos[2] - self.skel_root[2]))
                dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
                self.skel_yaw += dy * min(1.0, dt * 2.4)
                if abs(dy) < .06 and self.doc_bang > 3.4:
                    self.doc_bang = None
                    self.start_dialog([
                        ("Bộ Xương", "Bên đây là cánh cổng dẫn đến một nơi có cả ngàn con "
                                     "thây ma đang ở đó."),
                        ("Bộ Xương", "Đối với một thằng 71 phép thần thông như ta thì "
                                     "dễ như ăn kẹo ấy mà."),
                    ], then=self.skel_di)

        if self.phase not in ('INTRO', 'CAU'):
            self.fade = max(0.0, self.fade - dt * 1.2)
        self.white = max(0.0, self.white - dt * (0.55 if self.phase != 'END' else -0.5))
        if self.phase == 'END':
            self.white = min(1.0, self.white + dt * .5)
            if self.white >= 1.0 and (inp['interact'] or inp['click']):
                self.done = True
                self.next_chapter = True        # -> chuong 4: con pet cua Chua Quy
            return

        # --- cac canh game dieu khien trong den
        if self.phase == 'KIUC':
            self.ku.tick(dt, inp)
            if self.ku.xong:
                self.tinh_day()
            return
        if self.phase in ('KEO', 'NHATKI', 'GAP', 'GO', 'BAN', 'CHIA', 'CHAM', 'TINH',
                          'DACONG'):
            self.nhip_nhai()
            if self.phase == 'CHIA':
                self.chia_tick(dt)
                self.lua_tick(dt)
            elif self.phase == 'CHAM':
                self.cham_tick(dt)
                self.lua_tick(dt)
            elif self.phase == 'TINH':
                self.tinh_tick(dt, inp)
            elif self.phase == 'DACONG':
                self.da_tick(dt, inp)
            elif self.phase == 'KEO':
                if self.km_t < 1.5:
                    self.look(inp['look'])
                self.keo_tick(dt)
            elif self.phase == 'NHATKI':
                self.nhat_ki_tick(dt, inp)
            elif self.phase == 'GAP':
                self.gap_tick(dt)
            elif self.phase == 'GO':
                self.go_tick(dt, inp)
            else:
                self.ban_tick(dt)
                self.recoil = max(0.0, self.recoil - dt * 4.0)
                self.muzzle = max(0.0, self.muzzle - dt)
            self.den_chung(dt)
            self.cuoi_khung(dt)
            return

        # --- bo xuong di vao cong cua no
        if self.phase == 'TIEN':
            if self.skel_walk:
                d = math.hypot(self.skel_root[0] - DN_CONG_XUONG[0],
                               self.skel_root[2] - DN_CONG_XUONG[1])
                if d < .45 and not self.skel_gone:
                    self.skel_bien()
            if (self.dlg or self.skel_walk) and not self.skel_gone:
                self.ngoanh((self.skel_root[0], 1.55, self.skel_root[2]), dt, 1.8)
            self.sync_skeleton(dt)

        if self.beco_t >= 0:
            self.be_co_tick(dt)
        if self.phase == 'HOP':
            self.hop_tick(dt)
        if self.phase == 'TAN':
            self.tan_tick(dt)
        if self.mo_cong:                                   # cong khong lo tut xuong dat
            self.door_y = max(-8.6, self.door_y - dt * 1.8)
            W.N['cua_ra'].pos[1] = self.door_y
            self.exit_light.intensity = min(2.6, self.exit_light.intensity + dt * .9)
        # giay vang: gio len / ha xuong
        if not self.co('giay'):
            self.doc_mo = False
        self.doc_k += max(-dt / .28, min(dt / .28, (1.0 if self.doc_mo else 0.0) - self.doc_k))

        # --- canh cuon giay (cu, khong con dung)
        if self.phase == 'CUON':
            self.ct += dt
            while self.call_i < len(self.call_seq) and \
                    self.ct >= self.call_seq[self.call_i][0]:
                self.call_seq[self.call_i][1]()
                self.call_i += 1
            if self.bay:
                k = min(1.0, self.ct / 2.6)
                for b in self.bay:
                    b[1] *= (1 - dt * 1.6)
                    b[2] *= (1 - dt * 1.6)
            if self.lord_chet:
                self.tia = max(0.0, self.tia - dt * .55)
                self.cuon_light.intensity = max(1.2, self.cuon_light.intensity - dt * 2)
            elif self.cuon_ra:
                self.cuon_light.pos[:] = (self.cuon_pos if not self.cuon_cam
                                          else (px, 1.4, pz))
                self.cuon_light.intensity = 2.3 + .25 * math.sin(self.total * 5)
                W.N['cuon'].pos[1] = 1.25 + .07 * math.sin(self.total * 2.0)
                W.N['cuon'].yaw = self.total * .9
            if self.door_y > -5.0 and self.lord_chet and self.ct > 3.2:
                self.door_y = max(-5.6, self.door_y - dt * 1.6)
                W.N['cua_ra'].pos[1] = self.door_y
                self.exit_light.intensity = min(2.6, self.exit_light.intensity + dt * .9)

        # --- dang cui sat bang chu
        if self.lau is not None:
            self.update_lau(dt, inp)
            if inp['interact'] and self.lau_sang <= 0:
                self.ra_lau()

        locked = (self.dlg is not None or self.lau is not None
                  or self.phase in ('INTRO', 'END', 'TAN')
                  or (self.phase == 'CAU' and self.t < 1.0)
                  or (self.phase == 'HOP' and self.hop_t < 1.4)
                  or self.beco_t >= 0)
        if not locked:
            self.look(inp['look'])

        self.nhip_nhai()
        if self.dlg:
            if inp['interact'] or inp['click']:
                self.advance_dialog()

        # --- di chuyen
        mx, mz = inp['move']
        if locked:
            mx = mz = 0
        self.crouch = bool(inp['crouch']) and not locked
        run = bool(inp['sprint']) and not self.crouch and mz > 0
        spd = DN_SPD_CROUCH if self.crouch else (DN_SPD_RUN if run else DN_SPD_WALK)
        moving = bool(mx or mz)
        if moving:
            n = math.hypot(mx, mz)
            mx, mz = mx / n, mz / n
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
            vx = (fx * mz + rx * mx) * spd * dt
            vz = (fz * mz + rz * mx) * spd * dt
            if not W.blocked(self.pos[0] + vx, self.pos[2], self.pos[1]):
                self.pos[0] += vx
            if not W.blocked(self.pos[0], self.pos[2] + vz, self.pos[1]):
                self.pos[2] += vz
            self.bob = min(1.0, self.bob + dt * 5)
            self.step_t += dt * (1.9 if run else (.55 if self.crouch else 1.0))
        else:
            self.bob *= .90
        tgt = DN_EYE_CROUCH if self.crouch else DN_EYE_STAND
        self.eye_h += (tgt - self.eye_h) * min(1.0, dt * 12)

        if inp['jump'] and not locked:
            self.jump_buf = DN_JUMP_BUF
        self.jump_buf = max(0.0, self.jump_buf - dt)
        self.coyote = max(0.0, self.coyote - dt)
        if self.jump_buf > 0 and self.coyote > 0:
            self.vel_y = DN_JUMP_V
            self.on_ground = False
            self.coyote = 0.0
            self.jump_buf = 0.0
            self.sfx.play('jump', .5)
        self.vel_y -= DN_GRAV * dt
        self.pos[1] += self.vel_y * dt
        g = W.ground_at(float(self.pos[0]), float(self.pos[2]), float(self.pos[1]))
        if self.pos[1] <= g + .001 and self.vel_y <= 0:
            if not self.on_ground and self.vel_y < -4.0:
                self.sfx.play('step', 1.0)
            self.pos[1] = g
            self.vel_y = 0.0
            self.on_ground = True
            self.coyote = DN_COYOTE
        else:
            self.on_ground = False
        self.step_cd -= dt
        if moving and self.on_ground and self.step_cd <= 0 and not self.crouch:
            self.step_cd = .33 if run else .55
            self.sfx.play('step', .8 if run else .5)
        px, pz = float(self.pos[0]), float(self.pos[2])

        # --- do cam tren tay
        if not locked:
            if inp.get('swap'):
                self.swap_hands()
            if inp.get('slot'):
                self.doi_tay('R', slot=inp['slot'])
            elif inp.get('scroll'):
                self.doi_tay('R', d=1 if inp['scroll'] > 0 else -1)
            if inp.get('hand_l'):
                self.doi_tay('L', d=1)

        self.recoil = max(0.0, self.recoil - dt * 7.0)
        self.muzzle = max(0.0, self.muzzle - dt)
        if self.sg_nap_t > 0:                      # nap shotgun
            self.sg_nap_t = max(0.0, self.sg_nap_t - dt)
            while (self.sg_nap_i < len(DN_SG_NAP_TIENG)
                   and 1.0 - self.sg_nap_t / DN_SG_NAP >= DN_SG_NAP_TIENG[self.sg_nap_i][0]):
                self.sfx.play(DN_SG_NAP_TIENG[self.sg_nap_i][1], .85)
                self.sg_nap_i += 1
            if self.sg_nap_t <= 0:
                self.nap_sg_xong()
        elif inp.get('reload') and not locked and self.hR == 'shotgun':
            self.nap_sg()
            inp['reload'] = False
            inp['battery'] = False
        if self.nap > 0:
            self.nap = max(0.0, self.nap - dt)
            while (self.nap_i < len(DN_NAP_TIENG)
                   and 1.0 - self.nap / DN_NAP_LAU >= DN_NAP_TIENG[self.nap_i][0]):
                self.sfx.play(DN_NAP_TIENG[self.nap_i][1], .85)
                self.nap_i += 1
            if self.nap <= 0:
                self.nap_xong()
        elif inp.get('reload') and not locked and self.co('sung'):
            self.nap_dan()
        if self.note and self.total > self.note_t:
            self.note = ""
        if self.co('den'):
            if inp.get('torch') and not locked:
                if self.torch_batt > 0:
                    self.torch_on = not self.torch_on
                else:
                    self.toast("Đèn hết pin. Nhấn R để thay.")
            if inp.get('battery') and not locked and not self.nap_uu_tien(inp):
                if self.inv['batt'] > 0 and self.torch_batt < 30:
                    self.inv['batt'] -= 1
                    self.torch_batt = 210.0
                    self.toast("Đã thay pin mới.")
                elif self.inv['batt'] <= 0:
                    self.toast("Không còn viên pin nào.")
            if self.torch_on:
                self.torch_batt -= dt
                if self.torch_batt <= 0:
                    self.torch_batt = 0.0
                    self.torch_on = False
                    self.toast("Đèn pin tắt ngóm.")
        else:
            self.torch_on = False
        if inp.get('shoot') and not locked:
            if self.nk_gan and self.phase == 'PLAY':
                self.mo_nhat_ki()
            elif self.hR == 'giay' or (self.hL == 'giay' and self.hR != 'sung'):
                self.doc_mo = not self.doc_mo
            elif self.phase in ('PLAY', 'OPEN') and (
                    self.hR == 'shotgun' or (self.hL == 'shotgun' and self.hR != 'sung')):
                self.ban_sg()
            elif self.co('sung') and self.phase in ('PLAY', 'OPEN'):
                self.shoot()

        # --- thanh gia
        L = self.lord
        song = (L.state not in ('chet', 'kich') and L.body.visible
                and not self.lord_chet)
        d_lord = L.dist_to((px, pz))
        self.cross_on = False
        if self.co('thanh') and song and self.phase == 'PLAY' and self.lau is None:
            f = self.forward()
            dx, dz = L.pos[0] - px, L.pos[2] - pz
            dd = math.hypot(dx, dz) or 1.0
            huong = (f[0] * dx + f[2] * dz) / dd
            if d_lord < DN_CROSS_SEE and huong > .25 and self.cross_cd <= 0 \
                    and self.cross_t > 0:
                self.cross_on = True
                self.cross_t -= dt
                if d_lord < DN_CROSS_R:
                    L.scare((px, pz))
                if self.cross_t <= 0:
                    self.cross_t = 0.0
                    self.cross_cd = DN_CROSS_COOL
                    self.toast("Thánh giá nguội ngắt. Phải chờ.")
        if self.cross_cd > 0:
            self.cross_cd -= dt
            if self.cross_cd <= 0:
                self.cross_cd = 0.0
                self.cross_t = DN_CROSS_HOLD
                self.toast("Thánh giá ấm trở lại.")
        elif not self.cross_on:
            self.cross_t = min(DN_CROSS_HOLD, self.cross_t + dt * .45)

        self.interact(dt, bool(inp['interact']) and not self.dlg and not locked,
                      bool(inp.get('hold')) and not self.dlg and not locked)

        # --- con quai duoi theo, cac gian phong, cai xac
        self.seen = False
        if self.phase == 'PLAY':
            self.phong_tick(dt, px, pz)
            if not self.lord_chet and not self.chet_han:
                self.mu_tick(dt, px, pz)
            self.objective = self.obj_text()
        if self.phase == 'LUA':
            self.lua_tick(dt)
            self.loi_t = max(0.0, self.loi_t - dt)
        if self.phase == 'DI':
            self.skel_di_tick(dt, px, pz)
        if self.phase == 'OPEN' and self.da_xem:
            self.skel_di_tick(dt, px, pz, da=False)
        self.seen_t = max(0.0, self.seen_t - dt * 2)
        self.den_chung(dt)

        if self.phase == 'OPEN' and pz < DN_EXIT_Z + .7:
            self.phase = 'END'
            self.objective = ""
            self.sfx.play('holy', 1.0)

        self.cuoi_khung(dt)

    def cuoi_khung(self, dt):
        """Phan cuoi moi khung: anh sang chap chon, nhac cang, phu de."""
        W = self.W
        L = self.lord
        px, pz = float(self.pos[0]), float(self.pos[2])
        song = L.state != 'chet' and L.body.visible and not self.lord_chet
        d_lord = L.dist_to((px, pz))
        self.ru = max(0.0, self.ru - dt * .8)
        self.flash = max(0.0, self.flash - dt * 1.6)
        self.red = max(0.0, self.red - dt * .9)
        self.shake = max(0.0, self.shake - dt * .010)
        dang = self.phase in ('PLAY', 'GO')
        self.dread = max(0.0, min(1.0, (1.0 if song and dang else 0.0)
                                  * (1.0 - min(1.0, d_lord / 13.0))))
        cang = self.dread
        vol = float(self.opt.get('volume', 1.0))
        if abs(vol - self._am[0]) > .02 or abs(cang - self._am[1]) > .04:
            self._am = (vol, cang)
            self.sfx.dat_am(vol, cang)
        for (Lp, base, ph) in W.lamps:
            if Lp.intensity > 0:
                Lp.intensity = base * (1 + .07 * math.sin(self.total * 6 + ph)
                                       + .05 * math.sin(self.total * 12 + ph * 2))
        if self.sub and self.total > self.sub[2]:
            self.sub = None

    # ------------------------------------------------------------ ve
    def eye_pos(self):
        e = self.pos.copy()
        e[1] += self.eye_h
        if self.on_ground:
            e[1] += math.sin(self.step_t * 9.0) * .022 * self.bob
        return e

    def forward(self):
        cp = math.cos(self.pitch)
        return np.array([-math.sin(self.yaw) * cp, math.sin(self.pitch),
                         -math.cos(self.yaw) * cp], np.float32)

    def sync_hands(self, eye):
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        b = self.bob
        bx = math.sin(self.step_t * 9.0) * .013 * b
        by = -abs(math.cos(self.step_t * 9.0)) * .011 * b + .042
        if not self.on_ground:
            by -= .02
        base = eye + R @ np.array([bx, by, 0.0], np.float32)
        # dang nap dan thi ha sung xuong roi dua len lai
        f_nap = (1.0 - self.nap / DN_NAP_LAU) if self.nap > 0 else 1.0
        nk = math.sin(math.pi * f_nap) if self.nap > 0 else 0.0
        bang_hien, bang_dy = nap_bang(f_nap) if self.nap > 0 else (False, 0.0)
        gun_base = eye + R @ np.array([bx - nk * .030,
                                       by - self.recoil * .012 + nk * .100,
                                       self.recoil * .075 + nk * .055], np.float32)
        for nd, mesh_fn, key in ((self.vmTorch, vm_torch, 'den'),
                                 (self.vmLens, vm_torch_lens, 'den'),
                                 (self.vmGun, vm_gun, 'sung'),
                                 (self.vmFlash, vm_muzzle, 'sung'),
                                 (self.vmCross, dn_vm_cross, 'thanh'),
                                 (self.vmCrossG, dn_vm_cross_glow, 'thanh'),
                                 (self.vmCuon, dn_vm_cuon, 'cuon'),
                                 (self.vmBang, vm_bang_dan, 'sung'),
                                 (self.vmSg, dn_vm_shotgun, 'shotgun'),
                                 (self.vmSgChop, dn_vm_sg_chop, 'shotgun')):
            side = -1 if self.hL == key else 1
            if getattr(nd, '_side', None) != side:
                nd.__init__(mesh_fn(side))
                nd._side = side
        den, sung = self.co('den'), self.co('sung')
        thanh, cuon = self.co('thanh'), self.co('cuon')
        self.vmTorch.visible = den
        self.vmLens.visible = den and self.torch_on and self.torch_batt > 0
        sg = self.co('shotgun')
        self.vmGun.visible = sung
        self.vmFlash.visible = (sung and self.muzzle > 0 and self.nap <= 0
                                and self.chop_ai != 'sg')
        self.vmCross.visible = thanh
        self.vmCrossG.visible = thanh and self.cross_on
        self.vmCuon.visible = cuon
        self.vmBang.visible = sung and bang_hien
        self.vmSg.visible = sg
        self.vmSgChop.visible = (sg and self.muzzle > 0 and self.chop_ai == 'sg'
                                 and self.sg_nap_t <= 0)
        self.vmHand.visible = not sung and not sg and self.hR not in ('den', 'thanh', 'cuon')
        if self.lau is not None or self.phase in ('KEO', 'NHATKI', 'GAP', 'GO', 'CHAM',
                                                  'TINH', 'DACONG'):
            for nd in self.vms:
                nd.visible = False
        sd = -1.0 if self.hL == 'sung' else 1.0
        ks = (math.sin(math.pi * (1.0 - self.sg_nap_t / DN_SG_NAP))
              if self.sg_nap_t > 0 else 0.0)
        for nd in self.vms:
            g = nd in (self.vmGun, self.vmFlash, self.vmBang)
            if nd in (self.vmSg, self.vmSgChop):
                nd.pos = eye + R @ np.array([bx, by - self.recoil * .02 - ks * .09,
                                             self.recoil * .06], np.float32)
                nd.yaw = self.yaw
                nd.pitch = self.pitch + self.recoil * .10 - ks * .55
                continue
            if g:
                dy = bang_dy if nd is self.vmBang else 0.0
                nd.pos = gun_base + R @ np.array([-nk * .055 * sd, dy, 0.0],
                                                 np.float32)
            else:
                nd.pos = base
            nd.yaw = self.yaw + (nk * .030 if g else 0.0)
            nd.pitch = self.pitch + (0.0)

    def pick_nodes(self, eye, fwd):
        out = []
        ex, ey, ez = float(eye[0]), float(eye[1]), float(eye[2])
        fx, fy, fz = float(fwd[0]), float(fwd[1]), float(fwd[2])
        khu = self.zone
        for lst, xa in ((self.W.nodes, DN_CULL), (self.W.always, DN_CULL_XA)):
            for n in lst:
                if not n.visible or len(n.V) == 0 or getattr(n, 'zone', 'den') != khu:
                    continue
                cx = float(n.pos[0] + n.bc[0]) - ex
                cy = float(n.pos[1] + n.bc[1]) - ey
                cz = float(n.pos[2] + n.bc[2]) - ez
                d2 = cx * cx + cz * cz
                br = n.br
                if d2 > (xa + br) ** 2:
                    continue
                dist = math.sqrt(d2 + cy * cy)
                if (cx * fx + cy * fy + cz * fz) < dist * .58 - 1.25 * br - .5:
                    continue
                out.append(n)
        return out

    def lights(self, eye):
        px, pz = float(self.pos[0]), float(self.pos[2])
        near = sorted((t for t in self.W.lamps if t[0].intensity > 0),
                      key=lambda t: (t[0].pos[0] - px) ** 2 + (t[0].pos[2] - pz) ** 2)[:5]
        out = [t[0] for t in near]
        f = self.forward()
        if self.co('den') and self.torch_on and self.torch_batt > 0:
            w = max(.25, min(1.0, self.torch_batt / 25.0))
            self.torch_light.intensity = 1.72 * w * (
                1 + .05 * math.sin(self.total * 31) * (1.2 - w))
            self.torch_light.aim(eye + f * .15, f)
            out.append(self.torch_light)
        if self.muzzle > 0:
            self.flash_gun.pos = eye + f * .6
            self.flash_gun.intensity = 7.5 * (self.muzzle / .075)
            out.append(self.flash_gun)
        if self.lord.body.visible and not self.lord_chet and self.lord.state != 'ngu' \
                and self.zone == 'den':
            self.eye_light.pos[:] = self.lord.head.pos
            self.eye_light.intensity = 1.0 + .22 * math.sin(self.total * 4.2)
            out.append(self.eye_light)
        if self.bua_light.intensity > .01:
            out.append(self.bua_light)
        if self.lord.kinh_di and self.phase in ('GAP', 'GO', 'BAN') and self.zone == 'den':
            L = self.lord                       # anh sang nhot chieu len hinh thai kinh di
            dx, dz = px - L.pos[0], pz - L.pos[2]
            dd = math.hypot(dx, dz) or 1.0
            self.mu_light.pos[:] = (L.pos[0] + dx / dd * 1.6, 2.2, L.pos[2] + dz / dd * 1.6)
            self.mu_light.intensity = 1.5 + .15 * math.sin(self.total * 9)
            out.append(self.mu_light)
        if self.cross_on:
            self.cross_light.pos = eye + f * .8
            self.cross_light.intensity = 2.6 + .5 * math.sin(self.total * 24)
            out.append(self.cross_light)
        if self.cuon_light.intensity > .01:
            if self.cuon_cam:
                self.cuon_light.pos[:] = (px, 1.5, pz)
            out.append(self.cuon_light)
        if self.holy_light.intensity > .01 and not self.skel_gone:
            out.append(self.holy_light)
        if self.exit_light.intensity > .01:
            out.append(self.exit_light)
        if self.lua_light.intensity > .01:
            out.append(self.lua_light)
        if self.loi_t > 0:
            self.loi_light.intensity = 2.2 * self.loi_t * (.6 + .4 * math.sin(self.total * 30))
            out.append(self.loi_light)
        return out

    def frame(self):
        if self.phase == 'KIUC' and self.ku is not None:
            return self.ku.frame(self.R)
        eye = self.eye_pos()
        self.sync_hands(eye)
        self.tay_san(eye)
        fwd = self.forward()
        nodes = (self.pick_nodes(eye, fwd) + [n for n in self.vms if n.visible]
                 + [n for n in (self.tayL, self.tayR) if n.visible])
        yaw, pitch = self.yaw, self.pitch
        if self.shake:
            yaw += math.sin(self.total * 51) * self.shake
            pitch += math.sin(self.total * 43) * self.shake
        amb = DN_TI_AMB if self.phase in ('INTRO', 'TIEN') else DN_AMB
        if self.phase == 'CAU':
            amb = (11, 10, 12)                      # duong do: y nhu vuc chuong 1
        k = self.flash * 46 + (34 if self.cuon_cam else 0)
        if k:
            amb = (amb[0] + k, amb[1] + k, amb[2] + k * 1.2)
        fog = DN_FOG if self.opt.get('fog', True) else (0.012, DN_FOG[1])
        if self.phase == 'CAU':
            fog = (0.064, (4, 4, 5)) if self.opt.get('fog', True) else (0.014, (4, 4, 5))
        return self.R.render(nodes, eye, yaw, pitch, self.lights(eye),
                             ambient=amb, fog=fog, grain=1.8)

    # ------------------------------------------------------------ giao dien
    def ve_bang_lau(self, screen, ui, text_out):
        """Canh cui sat bang chu: luoi bui, gie lau, hai chu an ben duoi."""
        s = self.lau
        W, H = screen.get_size()
        sc = H / 720.0
        bw, bh = int(W * .56), int(H * .54)
        bx, by = W // 2 - bw // 2, int(H * .40) - bh // 2
        nen = pygame.Surface((W, H), pygame.SRCALPHA)
        nen.fill((0, 0, 0, 215))
        screen.blit(nen, (0, 0))
        pygame.draw.rect(screen, (58, 54, 48), (bx - int(16 * sc), by - int(16 * sc),
                                                bw + int(32 * sc), bh + int(32 * sc)))
        pygame.draw.rect(screen, (30, 27, 24), (bx, by, bw, bh))
        sach = 1.0 - float(s['bui'].mean())
        # hai chu co, mo dan khi bui con nhieu
        for n, c in enumerate(s['chu']):
            cx = bx + bw * (0.29 + 0.42 * n)
            cy = by + bh * 0.5
            r = min(bw, bh) * 0.17
            sang = self.lau_sang > 0
            col = (255, 232, 150) if sang else (
                int(70 + 150 * sach), int(60 + 110 * sach), int(40 + 60 * sach))
            for (x0, y0, x1, y1) in DN_CHU_NET[c]:
                pygame.draw.line(screen, col,
                                 (cx + x0 * r, cy - y0 * r),
                                 (cx + x1 * r, cy - y1 * r),
                                 max(2, int((7 if sang else 5) * sc)))
        # lop bui con lai
        cw, ch = bw / DN_LAU_NX, bh / DN_LAU_NY
        bui = pygame.Surface((bw, bh), pygame.SRCALPHA)
        g = s['bui']
        for i in range(DN_LAU_NX):
            for j in range(DN_LAU_NY):
                if g[i, j]:
                    pygame.draw.rect(bui, (116, 108, 92, 246),
                                     (int(i * cw), int(j * ch),
                                      int(cw + 1), int(ch + 1)))
        screen.blit(bui, (bx, by))
        pygame.draw.rect(screen, (92, 86, 76), (bx, by, bw, bh), max(2, int(3 * sc)))
        # gie lau
        gx = bx + self.lau_c[0] * bw
        gy = by + self.lau_c[1] * bh
        rr = int(DN_LAU_CHOI * cw)
        pygame.draw.circle(screen, (214, 206, 186), (int(gx), int(gy)), rr,
                           max(2, int(3 * sc)))
        pygame.draw.circle(screen, (150, 142, 124), (int(gx), int(gy)),
                           max(2, int(3 * sc)))
        text_out(screen, ui.f_sub, s['ten'], (226, 214, 180), W // 2,
                 by - int(54 * sc))
        if self.lau_sang > 0:
            text_out(screen, ui.f_obj, "ĐỌC ĐƯỢC RỒI", (255, 226, 140),
                     W // 2, by + bh + int(34 * sc))
        else:
            text_out(screen, ui.f_small, f"sạch {sach * 100:.0f}%",
                     (190, 184, 170), W // 2, by + bh + int(34 * sc))

    def ve_chu_bay(self, screen, ui):
        """Tam chu co bay ve giua man hinh roi gop thanh cuon giay."""
        W, H = screen.get_size()
        r = min(W, H) * 0.085
        for (c, ox, oy) in self.bay:
            cx, cy = W * (0.5 + ox), H * (0.44 + oy)
            for (x0, y0, x1, y1) in DN_CHU_NET[c]:
                pygame.draw.line(screen, (255, 238, 170),
                                 (cx + x0 * r, cy - y0 * r),
                                 (cx + x1 * r, cy - y1 * r), 4)

    # ------------------------------------------------------------ giao dien den moi
    def ve_mau(self, screen, ui, text_out):
        """Thanh mau goc tren ben phai."""
        W, H = screen.get_size()
        sc = H / 720.0
        bw, bh = int(W * .20), max(8, int(H * .022))
        lx = int(math.sin(self.total * 60) * 5 * sc * self.hp_lac / .45)
        x, y = W - bw - int(W * .03) + lx, int(H * .075)
        pygame.draw.rect(screen, (16, 6, 8), (x - 3, y - 3, bw + 6, bh + 6))
        pygame.draw.rect(screen, (40, 14, 16), (x, y, bw, bh))
        wv = int(bw * max(0.0, self.hp_ve) / DN_HP)
        pygame.draw.rect(screen, (226, 196, 120), (x, y, wv, bh))
        w = int(bw * max(0.0, self.hp) / DN_HP)
        pygame.draw.rect(screen, (186, 22, 30), (x, y, w, bh))
        pygame.draw.rect(screen, (230, 80, 80), (x, y, w, max(2, bh // 4)))
        pygame.draw.rect(screen, (120, 96, 96), (x - 3, y - 3, bw + 6, bh + 6), 1)
        im = ui.f_small.render(f"MÁU  {int(self.hp)}", True, (230, 206, 200))
        screen.blit(im, (x + bw - im.get_width(), y - im.get_height() - int(4 * sc)))

    def trang_nk(self, i, pw, ph, font):
        """Ve mot trang nhat ki (co cache)."""
        if not hasattr(self, '_nk_cache'):
            self._nk_cache = {}
        k = (i, pw, ph)
        if k in self._nk_cache:
            return self._nk_cache[k]
        S = pygame.Surface((pw, ph))
        S.fill((224, 210, 176))
        r = random.Random(100 + i)
        for _ in range(7):                                  # vet o, vet am
            c = (r.randint(190, 210), r.randint(170, 190), r.randint(130, 150))
            pygame.draw.circle(S, c, (r.randint(0, pw), r.randint(0, ph)),
                               r.randint(int(pw * .05), int(pw * .18)))
        lh = max(18, int(ph / 17))
        top = int(ph * .12)
        for j in range(15):
            yy = top + j * lh
            if yy > ph - int(ph * .08):
                break
            pygame.draw.line(S, (168, 176, 186), (int(pw * .06), yy), (int(pw * .95), yy), 1)
        pygame.draw.line(S, (196, 120, 116), (int(pw * .13), 0), (int(pw * .13), ph), 1)
        txt = DN_NK_TRANG[i]
        if txt:
            dong = wrap(txt, font, int(pw * .78))
            for j, ln in enumerate(dong):
                im = font.render(ln, True, (52, 36, 40))
                S.blit(im, (int(pw * .16), top + j * lh - im.get_height() + 3))
        so = font.render(f"— {i + 1} —", True, (120, 104, 92))
        S.blit(so, (pw // 2 - so.get_width() // 2, ph - int(ph * .065)))
        pygame.draw.rect(S, (150, 130, 100), (0, 0, pw, ph), 2)
        self._nk_cache[k] = S
        return S

    def ve_nhat_ki(self, screen, ui, text_out):
        W, H = screen.get_size()
        a = self.nk_mo
        if a <= 0.01:
            return
        nen = pygame.Surface((W, H), pygame.SRCALPHA)
        nen.fill((0, 0, 0, int(205 * a)))
        screen.blit(nen, (0, 0))
        ph = int(H * .80)
        pw = int(ph * .74)
        S = self.trang_nk(self.nk_hien, pw, ph, ui.f_sub)
        p = 1.0 - self.nk_lat
        kw = abs(math.cos(math.pi * p)) if self.nk_lat > 0 else 1.0
        w = max(2, int(pw * kw))
        im = pygame.transform.smoothscale(S, (w, ph))
        im.set_alpha(int(255 * a))
        bia = pygame.Rect(W // 2 - pw // 2 - 10, H // 2 - ph // 2 - 10, pw + 20, ph + 20)
        pygame.draw.rect(screen, (70, 26, 24), bia)
        screen.blit(im, (W // 2 - w // 2, H // 2 - ph // 2))
        if self.phase == 'NHATKI' and self.nk_lat <= 0:
            text_out(screen, ui.f_small, "chuột trái — lật trang", (150, 144, 136),
                     W // 2, int(H * .935))

    def ve_go(self, screen, ui, text_out):
        """O go chu, dung cho thoai hay hien."""
        W, H = screen.get_size()
        cx, cy, w, h = DN_GO_O
        rw, rh = int(W * w), int(H * h)
        lx = int(math.sin(self.total * 70) * 9 * (self.go_sai / .55)) if self.go_sai > 0 else 0
        R = pygame.Rect(int(W * cx) - rw // 2 + lx, int(H * cy) - rh // 2, rw, rh)
        bg = pygame.Surface((rw, rh), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        screen.blit(bg, R.topleft)
        nhip = .5 + .5 * math.sin(self.total * 3.2)
        if self.go_sai > 0:
            col = (220, 40, 40)
        elif self.go_focus:
            col = (226, 214, 200)
        else:
            k = .45 + .35 * nhip + (.4 if self.go_nhay > 0 else 0.0)
            col = (int(200 * min(1, k)), int(180 * min(1, k)), int(170 * min(1, k)))
        pygame.draw.rect(screen, col, R, 2)
        im = ui.f_sub.render(self.go_txt, True, (236, 226, 214))
        tx = R.x + int(14 * H / 720)
        screen.blit(im, (tx, R.centery - im.get_height() // 2))
        if self.go_focus and int(self.total * 2) % 2 == 0:
            xc = tx + im.get_width() + 2
            pygame.draw.line(screen, (236, 226, 214), (xc, R.y + rh // 4), (xc, R.bottom - rh // 4), 2)
        if self.go_focus:
            text_out(screen, ui.f_small, "Enter", (130, 124, 118),
                     R.right + int(36 * H / 720), R.centery - ui.f_small.get_height() // 2)

    def ve_mau_2d(self, screen):
        """Mau vang len man hinh luc dau no no tung."""
        if not self.mau_2d:
            return
        W, H = screen.get_size()
        S = pygame.Surface((W, H), pygame.SRCALPHA)
        con = []
        for (x, y, r, t0) in self.mau_2d:
            k = (self.total - t0) / 6.0
            if k >= 1.0:
                continue
            con.append((x, y, r, t0))
            a = int(220 * (1.0 - k))
            rr = int(r * H)
            cx, cy = int(x * W), int(y * H)
            pygame.draw.circle(S, (120, 6, 10, a), (cx, cy), rr)
            chay = int(min(1.0, k * 3) * rr * 3)
            pygame.draw.rect(S, (110, 4, 8, a), (cx - rr // 4, cy, max(2, rr // 2), chay))
            pygame.draw.circle(S, (110, 4, 8, a), (cx, cy + chay), max(2, rr // 3))
        self.mau_2d = con
        screen.blit(S, (0, 0))

    def draw_hud(self, screen, ui, text_out, wrap):
        W, H = screen.get_size()
        sc = H / 720.0
        if self.phase == 'KIUC' and self.ku is not None:
            self.ku.ve(screen, ui, text_out)
            return
        canh = self.phase in ('KEO', 'NHATKI', 'GAP', 'GO', 'BAN', 'CHIA', 'CHAM', 'TINH',
                              'DACONG')
        if self.dread > .02 and hasattr(ui, 'dread'):
            ui.dread.set_alpha(int(210 * self.dread))
            screen.blit(ui.dread, (0, 0))
        self.ve_mau_2d(screen)
        if self.lau is not None:
            self.ve_bang_lau(screen, ui, text_out)
        else:
            if self.doc_k < .5 and not canh:
                ui.ve_tam_ngam(screen, self.co('sung') or self.co('shotgun'))
        if self.bay:
            self.ve_chu_bay(screen, ui)
        if self.objective and self.lau is None:
            ui.ve_muc_tieu(screen, self.objective)
        if self.co('giay') and self.lau is None:          # to giay vang cam tren tay
            ui.ve_giay(screen, self.doc_k, 'R' if self.hR == 'giay' else 'L', 'giay_quy')
        if self.prompt and not self.dlg and self.lau is None and not canh:
            ui.ve_nhac(screen, self.prompt)
        entry = None
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            entry = (who, txt, True)
        elif self.sub and self.total >= self.sub[3]:
            entry = (self.sub[0], self.sub[1], False)
        if entry:
            ui.ve_thoai(screen, entry[0], entry[1], cho_bam=entry[2])
        if self.hp_hien and not self.lord_chet and self.phase != 'NHATKI':
            self.ve_mau(screen, ui, text_out)
        if self.phase in ('NHATKI', 'GAP'):
            self.ve_nhat_ki(screen, ui, text_out)
        if self.phase == 'GO':
            self.ve_go(screen, ui, text_out)
        if self.lau is None and not canh:
            bits = []
            if self.co('den'):
                pct = int(self.torch_batt / 210 * 100)
                bits.append(f"Đèn {'BẬT' if self.torch_on else 'tắt'} · "
                            f"pin {max(0, pct)}% · dự phòng {self.inv['batt']}")
            if self.co('sung'):
                if self.nap > 0:
                    n = int(round((1.0 - self.nap / DN_NAP_LAU) * 10))
                    bits.append("Nạp đạn  " + "█" * n + "·" * (10 - n))
                else:
                    bits.append(f"Súng  {self.inv['ammo']}/{DN_BANG} viên  "
                                f"(dự trữ {self.du_tru()})")
            if self.co('shotgun'):
                if self.sg_nap_t > 0:
                    n = int(round((1.0 - self.sg_nap_t / DN_SG_NAP) * 10))
                    bits.append("Nạp shotgun  " + "█" * n + "·" * (10 - n))
                else:
                    bits.append(f"Shotgun  {self.inv['sg_nap']}/{DN_SG_BANG}  "
                                f"(dự trữ {self.inv['sg_du']})")
            if self.co('thanh'):
                if self.cross_cd > 0:
                    bits.append(f"Thánh giá  nguội  ({self.cross_cd:.0f}s)")
                else:
                    n = int(round(self.cross_t / DN_CROSS_HOLD * 10))
                    bits.append("Thánh giá  " + "█" * n + "·" * (10 - n))
            if self.deaths:
                bits.append(f"Số lần chết: {self.deaths}")
            ui.ve_goc(screen, bits)
            ui.ve_thanh_do(screen, *self.thanh_do())
        if self.note:
            ui.ve_ghi_chu(screen, self.note)
        if self.red > .001 and hasattr(ui, 'red'):
            ui.red.set_alpha(int(225 * min(1.0, self.red)))
            screen.blit(ui.red, (0, 0))
        if self.fade > 0:
            s = pygame.Surface((W, H))
            s.fill((0, 0, 0))
            s.set_alpha(int(255 * min(1.0, self.fade)))
            screen.blit(s, (0, 0))
        if self.white > 0:
            s = pygame.Surface((W, H))
            s.fill((244, 246, 255))
            s.set_alpha(int(255 * min(1.0, self.white)))
            screen.blit(s, (0, 0))
        if self.phase == 'END' and self.white >= 1.0:
            if hasattr(ui, 'chu_mau'):
                ui.chu_mau(screen, text_out, "CHƯA BỎ CUỘC SAO?")
            else:
                text_out(screen, ui.f_big, "CHƯA BỎ CUỘC SAO?", (158, 10, 14),
                         W // 2, int(H * .40))
            text_out(screen, ui.f_small, f"Số lần chết: {self.deaths}",
                     (96, 90, 96), W // 2, int(H * .62))
            text_out(screen, ui.f_small, "Nhấn E để đi tiếp", (110, 104, 110),
                     W // 2, int(H * .70))


# =============================================================================
# 9. CHUONG 4    - con pet cua Chua Quy
# =============================================================================

# =============================================================================
# 1. THONG SO
# =============================================================================
C4_GRAV, C4_JUMP_V = 17.0, 6.6
C4_SPD_CROUCH, C4_SPD_WALK, C4_SPD_RUN = 1.30, 2.60, 4.40
C4_EYE_STAND, C4_EYE_CROUCH = 1.66, 1.02
C4_BODY_R, C4_FOOT_R = 0.24, 0.34
C4_COYOTE, C4_JUMP_BUF = 0.16, 0.18
C4_MOUSE_SENS = 0.0026
C4_STEP = 0.35
C4_CULL = 22.0
C4_CULL_XA = 46.0

# --- buoc qua cong la vao thang duong do (tien phong da bo)
C4_SPAWN = (0.0, 43.0)                # buoc qua cong la dung ngay dau con duong do
C4_SKEL_DUNG = (2.70, 44.10)           # bo xuong quy ben kia vong ma phap
C4_VONG_PHEP = (2.70, 43.0)           # vong ma phap ve duoi dat
C4_VONG_R = .85
C4_SG_CD = 0.80                     # shotgun: bom lai mat bao lau
C4_SAT_SG = 12.0                    # shotgun moi phat
C4_SAT_SG_MOM = 30.0

# --- con duong do giua hai pho tuong than
C4_DU_Z0, C4_DU_Z1 = 40.0, 74.5     # = bo xuat phat .. het bo ben kia cua vuc chuong 1
C4_DU_DZ = 53.0                     # vuc chuong 1 xoay nguoc lai roi doi toi day
C4_DU_W = 4.6
C4_DU_SPAWN = (0.0, 43.0)
C4_DU_HET = 73.5
C4_DU_AMB = (30, 16, 18)

# --- khoang khong phang lanh
C4_SAN_CX, C4_SAN_CZ = 0.0, 140.0
C4_SAN_R = 27.0
C4_SAN_SPAWN = (0.0, 120.5)
C4_SAN_AMB = (26, 23, 32)
C4_FOG = (0.055, (16, 12, 16))
C4_FOG_SAN = (0.028, (22, 18, 26))

# --- nguoi choi
C4_BANG = 12                    # sung phep: mot bang duoc 12 vien
C4_NAP_LAU = 1.15               # nap xong het bao nhieu giay (phep nen nhanh hon)
C4_MAU = 3                      # chiu duoc ba don
C4_BAT_TU = 1.35                # sau khi dinh don thi mien thuong bao lau
C4_BAN_CD = 0.20                # ban nhanh nhat bao nhieu giay mot phat
C4_BAN_CD_BAC = 0.06            # sung luc bac: bam nhanh bao nhieu ban nhanh bay nhieu

C4_NHAY_R = 4.6                 # ban kinh vong do mac dinh

# --- mau
C4_DA = (72, 50, 58)            # da con pet
C4_DA_D = (46, 31, 40)
C4_THIT = (128, 30, 36)
C4_SUNG = (206, 196, 172)       # sung
C4_SUNG_SANG = (255, 190, 70)
C4_MAT = (255, 70, 40)
C4_DO_DUONG = (104, 34, 36)     # da do cua con duong
C4_DO_DUONG2 = (84, 26, 30)
C4_DA_XAM = (74, 70, 82)
C4_KHOA = (244, 214, 120)


# =============================================================================
# 2. HINH KHOI
# =============================================================================
def c4_vong_do(r=C4_NHAY_R):
    """Cham do nhap nhay duoi dat: cho no sap nhay xuong."""
    m = Mesh()
    ng_annulus(m, r - .34, r, .03, (255, 40, 30), 26, em=2.4)
    ng_annulus(m, r * .52, r * .52 + .22, .03, (255, 70, 40), 22, em=1.8)
    for i in range(8):
        a = 2 * math.pi * i / 8
        m.box((math.cos(a) * r * .80, .035, math.sin(a) * r * .80),
              (.30, .04, .30), (255, 90, 50), em=2.0)
    return m


def c4_build_vong_phep():
    """Vong tron ma phap do ve duoi dat (do sang dieu khien qua Node.E)."""
    m = Mesh()
    r = C4_VONG_R
    ng_annulus(m, r - .07, r, .012, (200, 26, 24), 30, em=1.0)
    ng_annulus(m, r * .70, r * .70 + .05, .012, (200, 26, 24), 26, em=1.0)
    ng_annulus(m, r * .26, r * .26 + .04, .012, (200, 26, 24), 16, em=1.0)
    for i in range(5):                          # ngoi sao 5 canh
        a0 = -math.pi / 2 + 2 * math.pi * i / 5
        a1 = -math.pi / 2 + 2 * math.pi * (i + 2) / 5
        x0, z0 = math.cos(a0) * r * .70, math.sin(a0) * r * .70
        x1, z1 = math.cos(a1) * r * .70, math.sin(a1) * r * .70
        dx, dz = x1 - x0, z1 - z0
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * .022, dx / L * .022
        m.quad((x0 - nx, .014, z0 - nz), (x1 - nx, .014, z1 - nz),
               (x1 + nx, .014, z1 + nz), (x0 + nx, .014, z0 + nz), (210, 30, 26), em=1.0)
    rng = random.Random(18)
    for i in range(14):                         # ki tu giua hai vong ngoai
        a = 2 * math.pi * i / 14
        x, z = math.cos(a) * r * .85, math.sin(a) * r * .85
        bw, bh = rng.uniform(.04, .09), rng.uniform(.02, .05)
        m.quad((x - bw, .016, z - bh), (x + bw, .016, z - bh),
               (x + bw, .016, z + bh), (x - bw, .016, z + bh), (220, 40, 30), em=1.0)
    return m


def c4_mesh_sung_luc(bac=False):
    """Khau sung luc nam ngoai the gioi (bo xuong cam / dat duoi dat).
    Nong chi ve -z, bang dan chi xuong."""
    m = Mesh()
    th = (196, 200, 210) if bac else (62, 62, 68)
    tm = (150, 154, 166) if bac else (38, 38, 42)
    e = .55 if bac else .0
    m.box((0, 0, 0), (.045, .060, .22), th, em=e)
    m.box((0, -.075, .065), (.040, .10, .055), tm, em=e)
    m.box((0, .028, -.02), (.034, .018, .20), (220, 224, 232) if bac else (88, 88, 94), em=e)
    if bac:
        for i in range(3):
            m.box((.024, 0, -.07 + i * .05), (.004, .02, .025), (255, 120, 90), em=1.6)
    return m


def c4_mesh_shotgun(phep=False):
    m = Mesh()
    GO_, THEP = (112, 74, 46), (64, 64, 72)
    e = .45 if phep else 0.0
    m.box((0, -.02, .26), (.055, .09, .26), GO_, em=e)
    m.box((0, 0, .06), (.06, .07, .16), THEP, em=e)
    m.box((0, -.015, -.08), (.055, .05, .16), GO_, em=e)
    for s_ in (-1, 1):
        m.box((s_ * .015, .02, -.30), (.028, .028, .56), THEP, em=e)
    if phep:
        for i in range(4):
            m.box((.03, .0, -.05 - i * .1), (.004, .02, .03), (255, 120, 90), em=1.6)
    return m


def c4_vm_luc_bac(side=1):
    """Khau sung luc bac da phu phep, cam tren tay."""
    m = Mesh()
    x = VM_X * side
    _forearm(m, x, -.226, -.355)
    m.box((x, -.212, -.487), (.106, .116, .120), SKIN_P, em=EM_VM)
    for i in range(3):
        m.box((x + .040 * side, -.172, -.515 + i * .036),
              (.032, .028, .032), SKIN_PD, em=EM_VM)
    m.box((x, -.240, -.492), (.062, .140, .090), (120, 122, 132), em=EM_VM * .9)
    m.box((x, -.154, -.585), (.064, .072, .255), (186, 190, 202), em=EM_VM * .95)
    m.box((x, -.126, -.620), (.047, .030, .205), (222, 226, 236), em=EM_VM)
    m.box((x, -.154, -.722), (.040, .040, .060), (150, 152, 160), em=EM_VM * .8)
    for i in range(3):
        m.box((x + .034 * side, -.154, -.53 - i * .07), (.006, .022, .03),
              (255, 110, 80), em=1.5)
    return m


def c4_vm_sg_phep(side=1):
    m = dn_vm_shotgun(side)
    x = DN_VM_X * side
    for i in range(5):
        m.box((x + .040 * side, -.175, -.44 - i * .1), (.006, .02, .03),
              (255, 110, 80), em=1.5)
    return m


def c4_vm_dua(loai):
    """Hai tay cam khau sung dua ra truoc (dua cho bo xuong)."""
    m = Mesh()
    for sx in (-1, 1):
        x = .11 * sx
        ng_forearm(m, x, -.235, -.36)
        m.box((x * .78, -.226, -.50), (.10, .10, .11), NG_SKIN, em=NG_EM_VM)
    g = c4_mesh_shotgun() if loai == 'sg' else c4_mesh_sung_luc()
    # sung nam ngang tren hai long ban tay, nong chi sang trai
    Rg = rot_y(.55)
    for tri, c, e_, d in zip(g.tris, g.cols, g.ems, g.dac):
        tt = [tuple(float(v) for v in (Rg @ np.array(p, np.float32) +
                                       np.array((.02, -.17, -.50), np.float32))) for p in tri]
        m.tri(*tt, c, max(e_, NG_EM_VM * .8), d)
    return m


C4_SK_HONG_C = _tl((0.0, 1.93, .10))   # tam hong: cho than tren gap xuong khi cui
C4_NGOI_H = .62                      # ngoi khoanh chan: ha goc bo xuong xuong bay nhieu


def c4_mesh_chan_khoanh():
    """Hai chan bo xuong luc ngoi khoanh chan (toa do theo goc bo xuong, mat
    nhin +z, goc da ha C4_NGOI_H). Moi chan la dui + ong, ong chan bat cheo
    truoc bung, ong phai de len tren ong trai."""
    m = Mesh()
    B, B2 = NG_BONE_C, (206, 198, 174)
    up = C4_NGOI_H

    def xuong(a, b, r, col):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        d = b - a
        L = float(np.linalg.norm(d))
        z = d / L
        x = np.cross((0.0, 1.0, 0.0), z)
        x /= max(1e-5, float(np.linalg.norm(x)))
        y = np.cross(z, x)
        Rb = np.stack([x, y, z], 1)
        t = Mesh()
        t.box((0, 0, L / 2), (r, r, L), col)
        for tri, c in zip(t.tris, t.cols):
            pts = [tuple((Rb @ np.array(q, np.float32) + a).tolist()) for q in tri]
            m.tri(pts[0], pts[1], pts[2], c)

    for sx in (-1, 1):
        hong = (sx * .12, .766, .04)
        goi = (sx * .40, .12 + up, .34)
        co = (-sx * .16, .09 + up + (.05 if sx > 0 else 0.0), .30)
        xuong(hong, goi, .085, B)
        xuong(goi, co, .070, B2)
        m.box(goi, (.11, .10, .11), B)
        m.box((co[0] - sx * .07, co[1], co[2] - .02), (.15, .06, .09), B2)
    return m


def c4_build_khoa():
    """Chia khoa rot ra tu xac con pet."""
    m = Mesh()
    m.cyl((0, 0, 0), .11, .05, C4_KHOA, segs=8, em=1.5)
    m.box((0, -.17, 0), (.055, .34, .055), C4_KHOA, em=1.5)
    m.box((.07, -.27, 0), (.14, .05, .05), C4_KHOA, em=1.5)
    m.box((.07, -.16, 0), (.14, .05, .05), C4_KHOA, em=1.5)
    ng_annulus(m, .11, .17, .04, (255, 230, 150), 10, em=2.0)
    return m


def c4_build_manh():
    """Manh thit vun bay ra luc con pet phan huy."""
    m = Mesh()
    rng = random.Random(12)
    for _ in range(9):
        m.box((rng.uniform(-.5, .5), rng.uniform(0, .5), rng.uniform(-.5, .5)),
              (rng.uniform(.08, .2),) * 3, C4_THIT, em=.25)
    return m


def c4_vm_sung(side=1):
    """Khau sung da duoc phu phep: than sung khac ki tu sang."""
    m = Mesh()
    m.extend(vm_gun(side))
    x = DN_VM_X * side
    for i in range(4):
        m.box((x + .012 * side, -.145 + i * .012, -.40 - i * .085),
              (.024, .016, .040), (255, 182, 80), em=1.15)
    m.box((x + .030 * side, -.120, -.56), (.012, .038, .17), (240, 140, 64), em=.95)
    m.box((x - .030 * side, -.120, -.56), (.012, .038, .17), (240, 140, 64), em=.95)
    return m


# =============================================================================
# 3. THE GIOI: tien phong -> duong do -> khoang khong
# =============================================================================
def build_duong_do(w, z0, z1, rong=C4_DU_W, cong_cuoi=False, hat=5):
    """Con duong da do giua hai pho tuong than. DUNG CHUNG cho moi chuong co
    doan duong do, de chuong nao cung y het chuong nao.

    Lat THUA chu khong vun: truoc day moi met duong la 6 o x 2 tam giac cho
    mat duong, cong 2 cai go vien moi met nua - thanh ra 36 tam giac moi met,
    va may nghin tam giac nay la cho tut khung hinh. Khong phai vi con duong
    dai hay vi may pho tuong. Gio o rong 2 m, mot the go vien chay suot ca
    doan, con lai y nguyen - nhin khong khac may ma nhe hon han.
    """
    W = rong
    rng = np.random.default_rng(hat)
    DOAN = 14.0                       # moi nut la mot doan 14 m
    O_DAI, O_NGANG = 2.0, 3            # o lat: dai 2 m, ngang 3 cot
    bo, fl = dn_build_brazier(), dn_build_flame((255, 120, 60))
    z = z0
    while z < z1:
        het = min(z + DOAN, z1)
        m = Mesh()
        tz = z
        i0 = 0
        while tz < het:
            tz1 = min(tz + O_DAI, het)
            for i in range(O_NGANG):
                x0 = -W + 2 * W * i / O_NGANG
                x1 = -W + 2 * W * (i + 1) / O_NGANG
                c = np.array(C4_DO_DUONG if (i0 + i) % 2 else C4_DO_DUONG2,
                             np.float32) * rng.uniform(.88, 1.10)
                m.quad((x0, 0, tz), (x1, 0, tz), (x1, 0, tz1), (x0, 0, tz1), c)
            tz += O_DAI
            i0 += 1
        for sx in (-1, 1):            # go vien: MOT the chay suot ca doan
            m.box((sx * (W + .18), .13, (z + het) / 2),
                  (.36, .26, het - z), (62, 24, 28))
        # chau lua gop luon vao day cho do nut
        for bz in range(int(z) + 6, int(het), 11):
            for sx in (-1, 1):
                x = sx * (W - .7)
                m.extend(bo, (x, 0, bz))
                m.extend(fl, (x, 1.32, bz))
                w.solid(x - .5, x + .5, bz - .5, bz + .5, 1.3)
                w.lamp(Light((x, 2.0, bz), (255, 120, 60), 1.35, 7.5), 1.35, bz)
        w.add(m)
        z = het
    w.solid(-W - .45, W + .45, z0 - .5, z1 + .5, 0.0)
    for sx in (-1, 1):                # ria duong la vuc
        # seg to: wall() mac dinh cat thanh tung khuc 5 m, hai cai lan can
        # dai 58 m la thanh 24 nut rieng - dat hon ca mat duong
        w.wall(sx * (W + .36), sx * (W + .36) + sx * .5, z0 - 1, z1 + 1,
               h=1.6, col=(50, 20, 24), cap=False, seg=30.0)
    st = build_statue()               # tuong than hai ben, cach deu nhau
    n = max(2, int(round((z1 - z0) / 26.0)) + 1)
    for k in range(n):
        tz = z0 + 4.0 + (z1 - z0 - 8.0) * (k / max(1, n - 1))
        for sx in (-1, 1):
            w.add(st, (sx * 8.0, 0, tz), yaw=sx * math.pi / 2)
            w.lamp(Light((sx * 6.6, 2.7, tz), (246, 104, 46), 1.7, 11.0),
                   1.7, tz)
    if cong_cuoi:
        w.wall(-W - .5, W + .5, z1 + .4, z1 + .9, h=4.0, col=(74, 70, 82),
               seg=12.0)
        w.add(dn_build_gate(), (0, 0, z1 + .2))
        for sx in (-1, 1):
            w.lamp(Light((sx * 2.6, 3.0, z1 - 1.2), (255, 150, 70), 1.5, 10.0),
                   1.5, z1)


def dung_duong_chuong1(w, dz):
    """Con duong do Y HET chuong 1 (vuc + cau da + xuong mau + hai tuong than
    bat lua), giong chuong 3. Vuc chuong 1 di ve phia -z, o day di ve +z nen
    xoay nguoc lai 180 do roi doi di dz: bo xuat phat nam o z (dz-13 .. dz-5),
    bo ben kia o z (dz+17.2 .. dz+21.5)."""
    d = build_chasm(bridge=True, tuong_sau=False)

    def xoay(x, z):
        return -x, -z + dz

    for k, nd in d['nodes'].items():
        if k.startswith('pil') or k in ('cong', 'conggl'):
            continue
        nd.V = nd.V.copy()
        nd.V[:, :, 0] *= -1
        nd.V[:, :, 2] *= -1
        nd.bc = np.array((-nd.bc[0], nd.bc[1], -nd.bc[2]), np.float32)
        nd.pos[0], nd.pos[2] = xoay(float(nd.pos[0]), float(nd.pos[2]))
        nd.zone = w._zone
        w.nodes.append(nd)
    # anh sang y nhu chuong 1
    for i, (pos, col, cd, tam) in enumerate((
            ((0.0, 15.0, 11.0), (170, 168, 180), 2.4, 10.5),
            ((-4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
            ((4.24, 2.80, -6.4), (250, 112, 54), 2.5, 11.0),
            ((0.0, 2.3, -18.5), (236, 60, 42), 1.5, 8.0))):
        x, z = xoay(pos[0], pos[2])
        w.lamp(Light((x, pos[1], z), col, cd, tam), cd, 20 + i)

    def chan(x0, x1, z0, z1):               # vat chan vo hinh (toa do vuc goc)
        a, b = xoay(x0, z0)
        c, e = xoay(x1, z1)
        w.solid(a, c, b, e, 1.2)

    bw = 1.75
    ax0, ax1, az0, az1, _ = LEDGE_A
    bx0, bx1, bz0, bz1, _ = LEDGE_B
    cz0, cz1 = bz1 - .2, az0 + .2
    for sx in (-1, 1):
        chan(sx * (bw - .15), sx * (bw + .45), cz0, cz1)          # lan can cau
        chan(sx * ax1, sx * (ax1 + .4), az0, az1)                 # mep bo xuat phat
        chan(sx * bw, sx * ax1, az0 - .3, az0)
        chan(sx * bx1, sx * (bx1 + .4), bz0 - .6, bz1)            # mep bo ben kia
        chan(sx * bw, sx * bx1, bz1, bz1 + .3)
        chan(sx * 4.1, sx * (bx1 + .4), bz0 - .4, bz0)            # cuoi bo: chi chua loi di tiep
    chan(ax0, ax1, az1, az1 + .4)                                 # sau lung cho xuat phat


class C4World:
    def __init__(self):
        self.rng = random.Random(77)
        self.nodes = []
        self.always = []
        self.boxes = []
        self.lamps = []
        self.N = {}
        self._zone = 'tien'
        self.build()

    def add(self, mesh, pos=(0, 0, 0), yaw=0.0, always=False, name=None):
        nd = Node(mesh, pos, yaw)
        nd.zone = self._zone
        (self.always if always else self.nodes).append(nd)
        if name:
            self.N[name] = nd
        return nd

    def solid(self, x0, x1, z0, z1, top):
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        b = (x0, x1, z0, z1, top)
        self.boxes.append(b)
        return b

    def lamp(self, L, base, pha=0.0):
        self.lamps.append((L, base, pha))
        return L

    def set_lamp(self, L, base):
        for i, (Lp, _, ph) in enumerate(self.lamps):
            if Lp is L:
                self.lamps[i] = (Lp, base, ph)
        L.intensity = base

    def wall(self, x0, x1, z0, z1, h=7.0, col=C4_DA_XAM, seg=5.0, cap=True):
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        L = max(x1 - x0, z1 - z0)
        n = max(1, int(math.ceil(L / seg)))
        for i in range(n):
            if x1 - x0 >= z1 - z0:
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                c, d = z0, z1
            else:
                a, b = x0, x1
                c, d = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            m = Mesh()
            m.box(((a + b) / 2, h / 2, (c + d) / 2), (b - a, h, d - c), col)
            if cap:
                m.box(((a + b) / 2, h + .10, (c + d) / 2),
                      (b - a + .20, .20, d - c + .20), (52, 48, 58))
            self.add(m)
        self.solid(x0, x1, z0, z1, h)

    def dat_cong(self, x, z, h, w, yaw=0.0, name=None):
        self.add(dn_build_gate(h, w), (x, 0, z), yaw, name=name)
        for sx in (-1, 1):
            cx = x + sx * (w / 2 + .5)
            self.solid(cx - .55, cx + .55, z - .65, z + .65, h)

    def overlap(self, b, x, z, r):
        return x + r > b[0] and x - r < b[1] and z + r > b[2] and z - r < b[3]

    def blocked(self, x, z, y):
        for b in self.boxes:
            if self.overlap(b, x, z, C4_BODY_R) and y < b[4] - C4_STEP:
                return True
        return False

    def ground_at(self, x, z, y):
        g = 0.0
        for b in self.boxes:
            if b[4] > g and b[4] <= y + C4_STEP + .001 and self.overlap(b, x, z, C4_FOOT_R):
                g = b[4]
        return g

    # ------------------------------------------------------------------
    def build(self):
        self.build_duong()
        self.build_san()

    def build_duong(self):
        """Con duong da do bac qua khoang khong, hai ben la hai pho tuong than."""
        self._zone = 'duong'
        dung_duong_chuong1(self, C4_DU_DZ)
        # vong ma phap ve duoi dat ngay bo xuat phat, ben trai cho buoc ra
        cx, cz = C4_VONG_PHEP
        self.add(c4_build_vong_phep(), (cx, 0, cz), always=True, name='vong_phep')

    def build_san(self):
        """Khoang khong phang lanh. Khong co gi het, dung y la vay."""
        self._zone = 'san'
        rng = self.rng
        cx, cz, R = C4_SAN_CX, C4_SAN_CZ, C4_SAN_R
        for ox in range(-30, 30, 10):
            for oz in range(-30, 34, 10):
                m = Mesh()
                co = False
                for tx in range(ox, ox + 10, 2):
                    for tz in range(oz, oz + 10, 2):
                        mx, mz = tx + 1, tz + 1
                        if mx * mx + mz * mz > (R + 3.5) ** 2:
                            continue
                        co = True
                        c = np.array((46, 43, 54), np.float32) * rng.uniform(.84, 1.16)
                        m.quad((cx + tx, 0, cz + tz), (cx + tx + 2, 0, cz + tz),
                               (cx + tx + 2, 0, cz + tz + 2), (cx + tx, 0, cz + tz + 2), c)
                if co:
                    self.add(m)
        # loi vao: mot doan noi tu duong do xuong san
        m = Mesh()
        for tz in range(int(C4_DU_Z1), int(cz - 30), 2):
            for i in range(5):
                x0 = -4.0 + 8.0 * i / 5
                x1 = -4.0 + 8.0 * (i + 1) / 5
                c = np.array(C4_DO_DUONG2, np.float32) * rng.uniform(.8, 1.1)
                m.quad((x0, 0, tz), (x1, 0, tz), (x1, 0, tz + 2), (x0, 0, tz + 2), c)
        self.add(m)
        # Lan can hai ben doan noi. Thieu cai nay la buoc chech mot cai la di
        # thang ra khoang khong, roi di duoc ra ngoai ca vong tuong cua san.
        for sx in (-1, 1):
            self.wall(sx * 4.1, sx * 4.6, C4_DU_Z1 - 1, cz - R + 2,
                      h=1.6, col=(44, 22, 28), cap=False)
        # Tuong vo hinh quanh san. Chi chua DUNG mot cho ho: loi vao, rong
        # bang hanh lang. Ho rong hon la buoc chech mot cai la ra khoang khong.
        n = 48
        for i in range(n):
            a0 = 2 * math.pi * i / n
            a1 = 2 * math.pi * (i + 1) / n
            x0, z0 = cx + math.cos(a0) * R, cz + math.sin(a0) * R
            x1, z1 = cx + math.cos(a1) * R, cz + math.sin(a1) * R
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            if mz < cz - R + 2.5 and abs(mx - cx) < 4.4:
                continue                      # chua loi vao
            self.solid(min(x0, x1) - .35, max(x0, x1) + .35,
                       min(z0, z1) - .35, max(z0, z1) + .35, 3.0)
        # hai cai vai noi lan can hanh lang vao vong tuong
        for sx in (-1, 1):
            self.solid(cx + sx * 4.1, cx + sx * 9.5,
                       cz - R - 0.6, cz - R + 1.4, 3.0)
        # Khoang khong nay khong co den duoc, nhung van phai nhin ro con pet
        # thi moi ne duoc don cua no -> bon nguon sang lo lung tren cao,
        # khong co hinh khoi, nhu thu anh sang khong ro tu dau hat xuong.
        for sx in (-1, 1):
            for sz in (-1, 1):
                self.lamp(Light((cx + sx * 15.0, 15.0, cz + sz * 15.0),
                                (122, 116, 158), .92, 42.0), .92, sx * sz)
        # cong moi se moc len o cuoi san (luc dau nam duoi dat)
        self.N['cong_moi'] = self.add(dn_build_gate(5.0, 3.0),
                                      (cx, -6.0, cz + R - 2.0), name='cong_moi')
        mm = Mesh()
        mm.quad((cx - 1.5, .02, cz + R - 2.0), (cx + 1.5, .02, cz + R - 2.0),
                (cx + 1.5, 4.9, cz + R - 2.0), (cx - 1.5, 4.9, cz + R - 2.0),
                DN_HOLY, em=2.4)
        nd = self.add(mm, (0, -6.0, 0), always=True, name='sang_moi')
        nd.visible = False
        nd = self.add(c4_build_khoa(), (cx, -9, cz), always=True, name='khoa')
        nd.visible = False
        self._zone = 'tien'


# =============================================================================
# 4. VAT TE (quai ghep dau de) - thay cho con pet cu
# =============================================================================

# --- VAT TE: con quai ghep (dau de, tay chan nguoi, nguc bi khoet rong) ------
C4G_HP = 2000.0
C4G_P2, C4G_P3 = .66, .33          # con bao nhieu phan mau thi bien hinh
C4G_SPD = (3.0, 3.9, 4.8)          # bo nhanh dan qua tung giai doan
C4G_CD = (1.5, 1.1, .75)           # nghi giua hai don
C4G_DON = {'vo': 25, 'cao': 15, 'quat': 20, 'dam': 22}
C4G_VO_R = 2.6                     # vong vo
C4G_QUAT_R = 4.6                   # xuc tu quet quanh minh
C4G_DAM_DAI, C4G_DAM_RONG = 14.0, 1.25
C4G_SAT_LUC, C4G_SAT_SG = 4.0, 12.0
C4G_YEU = 3.0                      # ban trung luc no ho nguc / ket xuc tu
C4G_TAN = 3.6                      # hoa tro bao lau
C4G_BIEN1 = 5.2                    # giat dau ra mat bao lau (bat tu suot luc nay)
C4G_GIAT_DAU = 3.5                 # luc dau dut ra
C4G_BIEN2 = 6.6                    # giat tung tay chan ra
C4G_THU_TU = [('chan', 0), ('chan', 1), ('tay', 2), ('tay', 3), ('tay', 0), ('tay', 1)]
C4_MAU_NG = 100                    # mau nguoi choi (thanh mau)
C4_BAT_TU_G = 1.0
C4_GIUP_LAU = 2.8                  # ong Xuong hien len giup bao lau
C4_GIUP_CHAY = 1.5                 # duoc ong Xuong giup: chay nhanh hon bay nhieu lan
C4_GIUP_SUC = 20.0                 # suc manh ong Xuong cho keo dai bao lau
C4G_DA = (168, 134, 118)           # da xac nguoi tai nhot
C4G_DA_T = (132, 98, 90)
C4G_LONG = (92, 80, 66)            # long de bet mau
C4G_CHI = (34, 20, 18)             # chi khau


def c4g_doan(r0, r1, col, sides=5, vet=True):
    """Mot khuc dai 1 don vi doc truc +z (keo dai bang Rm)."""
    m = Mesh()
    ng_prism(m, (0, 0, 0), (0, 0, 1), r0, r1, col, sides=sides)
    if vet:                                    # vet khau / vet mau doc khuc
        m.box((0, r0 * .9, .5), (r0 * .9, r0 * .25, .05), C4G_CHI)
        m.box((r0 * .6, r0 * .5, .75), (r0 * .4, r0 * .3, .12), DN_BLOOD_W, em=.35)
    return m


def c4g_xuc_doan(r0, r1):
    m = Mesh()
    ng_prism(m, (0, 0, 0), (0, 0, 1), r0, r1, DN_FLESH, sides=6)
    m.box((0, -r0 * .8, .5), (r0 * .7, r0 * .4, .18), DN_GORE, em=.35)    # bat hut
    m.box((0, r0 * .85, .3), (r0 * .5, r0 * .3, .1), DN_BLOOD_W, em=.4)
    return m


def c4g_than():
    """Than xac nguoi khau vo nhau, goc o hong, dau ve +z. Bung co mot lo
    khoet rong (cho tim gan bi moi ra), mat duoi."""
    m = Mesh()
    ng_prism(m, (0, 0, -.12), (0, .06, .55), .36, .44, C4G_DA, sides=7)
    ng_prism(m, (0, .06, .55), (0, .14, 1.30), .44, .36, C4G_DA_T, sides=7)
    ng_prism(m, (0, .14, 1.30), (0, .20, 1.50), .36, .20, C4G_DA, sides=6)
    rng = random.Random(8)
    for i in range(7):                         # duong khau ngang lung
        z = .05 + i * .19
        m.box((0, .47 + .02 * math.sin(i), z), (.62, .03, .035), C4G_CHI)
        for k in range(5):
            m.box((-.24 + k * .12, .49, z), (.025, .05, .09), C4G_CHI)
    for s in (-1, 1):                          # suon chot ra ngoai da
        for i in range(4):
            z = .62 + i * .16
            ng_prism(m, (s * .40, .05, z), (s * .52, -.18, z + .06), .03, .022,
                     (214, 200, 170), sides=4)
    for _ in range(9):                         # mang thit roc, mau
        m.box((rng.uniform(-.38, .38), rng.uniform(-.1, .46), rng.uniform(0, 1.4)),
              (rng.uniform(.08, .2), .05, rng.uniform(.08, .22)),
              DN_GORE if rng.random() < .6 else DN_BLOOD_W, em=.3)
    # lo khoet o bung: vien thit roc + long sau do rui sang
    m.box((0, -.43, .92), (.52, .05, .62), (60, 6, 10), em=.2)
    m.box((0, -.41, .92), (.38, .05, .46), (22, 0, 4))
    m.box((0, -.395, .92), (.24, .04, .30), (190, 20, 26), em=1.1)
    for s in (-1, 1):
        m.box((s * .27, -.44, .92), (.05, .07, .6), DN_GORE, em=.4)
    for i in range(3):                         # ruot thong lung lang
        ng_prism(m, (-.1 + i * .1, -.44, .8 + i * .1), (-.12 + i * .12, -.78, .74 + i * .08),
                 .04, .025, (140, 40, 50), em=.3, sides=4)
    return m


def c4g_dau():
    """Dau de: goc o khop co, mom huong +z. Mat la khe ngang vang."""
    m = Mesh()
    L, B = C4G_LONG, (124, 22, 26)
    m.box((0, .12, .10), (.32, .34, .36), L)
    ng_prism(m, (0, .08, .26), (0, -.01, .66), .15, .09, L, sides=6)
    m.box((0, .02, .67), (.12, .08, .04), (30, 22, 20))                 # mui
    m.box((0, .06, .44), (.20, .07, .30), B, em=.35)                    # mau be bet mom
    for s in (-1, 1):
        m.box((s * .165, .19, .22), (.03, .055, .09), (255, 196, 40), em=2.2)
        m.box((s * .17, .19, .22), (.032, .016, .05), (10, 8, 6))      # con nguoi ngang
        m.box((s * .25, .13, .04), (.22, .05, .10), L)                  # tai cup
        P = [(s * .10, .28, .10), (s * .22, .46, -.04), (s * .34, .44, -.28),
             (s * .38, .24, -.36), (s * .32, .10, -.26)]
        R = (.075, .06, .045, .03, .015)
        for i in range(4):                                             # sung xoan
            ng_prism(m, P[i], P[i + 1], R[i], R[i + 1], (64, 54, 44), sides=5)
    m.box((0, -.15, .46), (.07, .16, .06), (70, 30, 26))               # rau bet mau
    return m


def c4g_ham():
    m = Mesh()
    ng_prism(m, (0, 0, 0), (0, -.05, .40), .09, .06, C4G_LONG, sides=5)
    m.box((0, .03, .22), (.12, .03, .32), (150, 24, 30), em=.5)        # luoi + mau
    for i in range(4):
        m.box((-.05 + i * .033, .055, .34), (.018, .04, .018), (222, 210, 170))
    return m


def c4g_cut():
    """Cuong co bi giat dut: vong thit do tuoi, rui sang."""
    m = Mesh()
    ng_prism(m, (0, 0, 0), (0, 0, .10), .22, .20, DN_GORE, em=.6, sides=7)
    m.box((0, 0, .11), (.24, .24, .03), (200, 24, 30), em=1.3)
    m.box((0, .04, .12), (.06, .06, .06), (230, 220, 200))             # dot song
    return m


def c4g_ban_tay():
    m = Mesh()
    m.box((0, 0, 0), (.13, .05, .15), C4G_DA)
    for i in range(4):
        m.box((-.045 + i * .03, -.01, .10), (.022, .03, .08), C4G_DA_T)
    m.box((0, .02, 0), (.10, .02, .10), DN_BLOOD_W, em=.3)
    return m


def c4g_vach():
    """Vet do tren dat bao xuc tu sap dam: dai 1 don vi theo +z."""
    m = Mesh()
    m.quad((-.5, .02, 0), (.5, .02, 0), (.5, .02, 1), (-.5, .02, 1), (190, 20, 20), em=1.4)
    m.quad((-.2, .025, 0), (.2, .025, 0), (.2, .025, 1), (-.2, .025, 1), (255, 70, 50), em=2.0)
    return m


def c4g_tro():
    """Dong tro con lai sau khi no chay het."""
    m = Mesh()
    rng = random.Random(4)
    for _ in range(26):
        r = rng.uniform(0, 1.3)
        a = rng.uniform(0, 6.3)
        h = (1.3 - r) * .22 + .02
        m.box((math.cos(a) * r, h / 2, math.sin(a) * r), (rng.uniform(.15, .35), h,
              rng.uniform(.15, .35)), (38 + rng.randint(-8, 8),) * 3)
    for _ in range(8):                          # than hong con am i
        m.box((rng.uniform(-.8, .8), .06, rng.uniform(-.8, .8)), (.08, .04, .08),
              (255, 90, 30), em=1.6)
    return m


def c4g_khoi():
    """Cum khoi den do, quay mat ve nguoi choi."""
    m = Mesh()
    for (x, y, z, r, c) in ((0, 0, 0, .34, (34, 26, 30)), (.18, .12, .02, .26, (48, 36, 40)),
                            (-.16, .07, .04, .27, (40, 30, 34)), (.03, -.14, .03, .21, (58, 22, 26))):
        m.disc_vert((x, y, z), r, c, 12, em=.12, plane='xy')
    return m


def c4g_manh_xuong(rng):
    """Manh xuong vo vun."""
    m = Mesh()
    L = rng.uniform(.08, .26)
    m.box((0, 0, 0), (rng.uniform(.03, .06), rng.uniform(.03, .05), L), (226, 214, 188))
    m.box((0, 0, L * .4), (.05, .05, .05), (190, 40, 40), em=.3)
    return m


def c4g_cuc_thit(rng):
    m = Mesh()
    a = rng.uniform(.06, .14)
    m.box((0, 0, 0), (a, a * .8, a * 1.2), DN_GORE if rng.random() < .5 else DN_BLOOD_W, em=.35)
    return m


def c4g_vet_mau():
    """Vung mau be bet tren dat."""
    m = Mesh()
    rng = random.Random(9)
    for _ in range(22):
        a = rng.uniform(0, 6.3)
        r = rng.uniform(0, 2.4) ** 1.2
        w = rng.uniform(.18, .55) * (1.4 - r / 3)
        y = .012 + rng.random() * .004
        x, z = math.cos(a) * r, math.sin(a) * r
        m.quad((x - w, y, z - w), (x + w, y, z - w), (x + w, y, z + w), (x - w, y, z + w),
               (120 + rng.randint(-20, 20), 8, 12), em=.25)
    return m


def c4g_bui_tro():
    m = Mesh()
    rng = random.Random(5)
    for _ in range(18):
        m.box((rng.uniform(-.9, .9), rng.uniform(0, 1.6), rng.uniform(-.9, .9)),
              (rng.uniform(.04, .09),) * 3,
              (70, 66, 64) if rng.random() < .7 else (255, 110, 40),
              em=0.0 if rng.random() < .7 else 1.5)
    return m


def _c4g_rm(f):
    """Ma tran dat khuc dai 1 (truc +z) thanh vec to f."""
    f = np.asarray(f, np.float32)
    L = max(1e-4, float(np.linalg.norm(f)))
    z = f / L
    up = np.array([0, 1, 0], np.float32) if abs(float(z[1])) < .95 else np.array([1, 0, 0], np.float32)
    x = np.cross(up, z)
    x /= max(1e-6, float(np.linalg.norm(x)))
    y = np.cross(z, x)
    return np.stack([x, y, z * L], axis=1).astype(np.float32)


def _c4g_ik(S, H, a, b, pole):
    """Hai khuc xuong a, b tu S toi H, khuyu chia ve phia pole."""
    S, H = np.asarray(S, np.float32), np.asarray(H, np.float32)
    d = H - S
    L = float(np.linalg.norm(d))
    L2 = min(max(L, 1e-3), a + b - 1e-3)
    u = d / max(L, 1e-4)
    t = (a * a - b * b + L2 * L2) / (2 * L2)
    h = math.sqrt(max(0.0, a * a - t * t))
    p = np.asarray(pole, np.float32)
    p = p - u * float(p @ u)
    p /= max(1e-5, float(np.linalg.norm(p)))
    return S + u * t + p * h, S + u * L2


class C4Chuoi:
    """Mot xuc tu: chuoi khuc noi diem nay toi diem kia."""

    def __init__(self, n, r0, r1, zone):
        self.nodes = []
        for i in range(n):
            a = r0 + (r1 - r0) * i / n
            b = r0 + (r1 - r0) * (i + 1) / n
            nd = Node(c4g_xuc_doan(a, b))
            nd.zone = zone
            nd.visible = False
            self.nodes.append(nd)

    def an(self):
        for nd in self.nodes:
            nd.visible = False

    def dat(self, pts, hien=True):
        for i, nd in enumerate(self.nodes):
            a, b = pts[i], pts[i + 1]
            f = b - a
            nd.visible = hien
            nd.pos[:] = a
            nd.Rm = _c4g_rm(f)
            nd.bc = (f * .5).astype(np.float32)
            nd.br = float(np.linalg.norm(f)) * .5 + .3


def _c4g_cong(S, T, n, t, cuon=.5, song=.35, pha=0.0, len_=None):
    """Diem cua mot xuc tu tu S toi T, vong len va uon luon."""
    S, T = np.asarray(S, np.float32), np.asarray(T, np.float32)
    D = T - S
    L = max(1e-3, float(np.linalg.norm(D)))
    d = D / L
    up = np.array([0, 1, 0], np.float32)
    u = np.cross(d, up)
    nu = float(np.linalg.norm(u))
    u = u / nu if nu > 1e-3 else np.array([1, 0, 0], np.float32)
    v = np.cross(u, d)
    out = []
    for i in range(n + 1):
        s = i / n
        env = math.sin(math.pi * s)
        w = math.sin(s * 7.0 - t * 6.0 + pha) * song * env
        w2 = math.cos(s * 5.0 - t * 4.3 + pha) * song * .7 * env
        out.append(S + D * s + u * w + v * w2 + up * (env * cuon))
    return out


class C4Ghep:
    """Vat te: xac nguoi khau voi dau de. Ba giai doan, manh dan len.
    Quay MAT ve +z cua no (yaw = atan2(dx, dz)), giong bo xuong."""

    VAI = [(-.42, -.05, 1.15), (.42, -.05, 1.15), (-.44, -.05, .32), (.44, -.05, .32)]
    HONG = [(-.22, -.12, -.05), (.22, -.12, -.05)]

    def __init__(self, at, zone='san'):
        self.zone = zone
        self.than = Node(c4g_than())
        self.dau = Node(c4g_dau())
        self.ham = Node(c4g_ham())
        self.cut = Node(c4g_cut())
        self.bong = Node(dn_lord_shadow())
        self.tay = []                          # 4 tay nguoi lam chan
        for _ in range(4):
            self.tay.append([Node(c4g_doan(.085, .07, C4G_DA)),
                             Node(c4g_doan(.07, .05, C4G_DA_T)), Node(c4g_ban_tay())])
        self.chan = []                         # 2 chan nguoi keo le dang sau
        for _ in range(2):
            self.chan.append([Node(c4g_doan(.10, .08, C4G_DA)),
                              Node(c4g_doan(.08, .055, C4G_DA_T))])
        self.xuc = [C4Chuoi(7, .17, .04, zone) for _ in range(4)]     # xuc tu o co
        self.xchan = [C4Chuoi(5, .19, .07, zone) for _ in range(6)]   # xuc tu lam chan
        self.gan = C4Chuoi(4, .075, .05, zone)          # dai thit bi keo cang luc giat
        self.nodes = [self.than, self.dau, self.ham, self.cut, self.bong] + self.gan.nodes
        for t in self.tay:
            self.nodes += t
        for c in self.chan:
            self.nodes += c
        for x in self.xuc + self.xchan:
            self.nodes += x.nodes
        for nd in self.nodes:
            nd.zone = zone
        self.pos = np.array([at[0], 0.0, at[1]], np.float32)
        self.yaw = 0.0
        self.hp = C4G_HP
        self.gd = 1                            # giai doan 1..3
        self.state = 'an'
        self.t = 0.0
        self.cd = 1.4
        self.walk = 0.0
        self.y = 0.0                           # nhay len / chui duoi dat
        self.ngua = 0.0                        # chom nguoi len (lo bung)
        self.lun = 0.0
        self.mom = 0.0
        self.tay_cao = 0.0                     # tay truoc vung len de cao
        self.dich = None                       # cho vo xuong / cho dam toi
        self.huong_dam = []
        self.xa_dam = 0.0
        self.quat_k = 0.0
        self.vang = []                         # manh xac bi giat ra, nam duoi dat
        self.tan = 0.0                         # 0..1 hoa tro
        self.cho_t = 0.0
        self.bay = []                          # manh dang bay ra sau khi giat
        self._j = np.zeros(3, np.float32)      # run bat
        self._t0 = 0.0
        self.rung = 0.0
        self.cao_ep = None                     # ep do cao than (luc mat chan)
        self.keo = 0.0                         # dang keo dau ra 0..1
        self.tay_dau = 0.0                     # hai tay truoc nam lay dau
        self.keo_chi = None                    # (loai, i, k) dang giat tay/chan nao
        self.moc = 1.0                         # xuc tu chan moc ra 0..1
        self.moc_xuc = 1.0                     # xuc tu o co moc ra 0..1
        self.so_giat = 0                       # dem so lan giat dut (de nhay do)
        self.om = None                         # (diem, k_vuon, k_siet) ôm lay bo xuong
        self._keo_pt = None
        self._co = None
        self.hide()

    # -------------------------------------------------------------- tien ich
    @property
    def dang_yeu(self):
        return self.state in ('ngua', 'ket')

    def dist(self, p):
        return math.hypot(p[0] - self.pos[0], p[1] - self.pos[2])

    def huong(self, dx, dz):
        return math.atan2(dx, dz)

    def truoc_mat(self):
        return (math.sin(self.yaw), math.cos(self.yaw))

    def quay_ve(self, p, dt, toc=3.0):
        want = self.huong(p[0] - self.pos[0], p[1] - self.pos[2])
        d = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
        self.yaw += d * min(1.0, dt * toc)

    def cao_than(self):
        return (.85, .95, 1.55)[self.gd - 1]

    def B(self):
        return rot_y(self.yaw) @ rot_x(-self.ngua)

    def goc(self):
        h = self.cao_ep if self.cao_ep is not None else self.cao_than()
        return np.array([self.pos[0], h + self.y - self.lun * .35,
                         self.pos[2]], np.float32) + self._j

    def diem(self, o):
        return self.goc() + self.B() @ np.asarray(o, np.float32)

    def tam(self):
        """Cho de ngam ban: giua bung."""
        return self.diem((0, 0, .75))

    def mieng(self):
        return self.diem((0, .30, 1.95)) if self.gd == 1 else self.diem((0, .2, 1.55))

    def banh(self, sat):
        if self.state in ('chet', 'bien', 'an', 'cho'):
            return False
        self.hp -= sat * (C4G_YEU if self.dang_yeu else 1.0)
        if self.hp <= 0:
            self.hp = 0.0
            self.doi('chet')
            return True
        k = self.hp / C4G_HP
        if (self.gd == 1 and k <= C4G_P2) or (self.gd == 2 and k <= C4G_P3):
            self.hp = C4G_HP * (C4G_P2 if self.gd == 1 else C4G_P3)
            self.doi('bien')
            self.y = self.lun = self.tay_cao = self.quat_k = self.xa_dam = 0.0
            self.huong_dam = []
            if self.gd == 1:
                self.moc_xuc = 0.0
            else:
                self.moc = 0.0
        return False

    def doi(self, st):
        self.state = st
        self.t = 0.0

    def hide(self):
        for nd in self.nodes:
            nd.visible = False
        for nd, _ in self.vang:
            nd.visible = False

    # -------------------------------------------------------------- nao
    def update(self, dt, px, pz, ev):
        """Tra ve ten don trung nguoi choi (hoac None)."""
        self._t0 = self.t
        self.t += dt
        self._j = (np.random.uniform(-1, 1, 3) * self.rung).astype(np.float32)
        self.bay_tick(dt)
        p = (px, pz)
        d = self.dist(p)
        s = self.state
        trung = None
        g = self.gd - 1
        nhanh = (1.0, 1.25, 1.55)[g]
        if s in ('an', 'chet', 'cho'):
            if s == 'chet':
                self.ngua = max(0.0, self.ngua - dt * 2)
                self.lun = min(1.0, self.lun + dt * 2)
            self.sync()
            return None
        if s == 'bien':                        # tu giat dau / giat tay chan minh ra
            self.quay_ve(p, dt, 1.2)
            xong = self.bien_dau(ev) if self.gd == 1 else self.bien_chan(ev)
            if xong:
                self.gd += 1
                self.ngua = self.rung = self.keo = self.tay_dau = 0.0
                self.cao_ep = self.keo_chi = None
                self.moc = self.moc_xuc = 1.0
                self.cd = .8
                self.doi('ngam')
            self.sync()
            return None
        if s == 'vo_bao':
            self.quay_ve(p, dt, 4.0)
            self.lun = min(1.0, self.lun + dt * 2.5)
            self.mom = min(1.0, self.mom + dt * 2)
            if self.t >= (.85, .7, .55)[g]:
                ev.append(('ru', .9))
                self.lun = 0.0
                self.doi('vo')
        elif s == 'vo':
            k = min(1.0, self.t / .62)
            self.pos[0] += (self.dich[0] - self.pos[0]) * min(1.0, dt / max(.04, .62 - self.t + 1e-3))
            self.pos[2] += (self.dich[1] - self.pos[2]) * min(1.0, dt / max(.04, .62 - self.t + 1e-3))
            self.y = math.sin(k * math.pi) * 2.6
            if k >= 1.0:
                self.y = 0.0
                if math.hypot(px - self.dich[0], pz - self.dich[1]) < C4G_VO_R:
                    trung = 'vo'
                ev.append(('dam', 1.0))
                self.doi('ngua')
        elif s == 'ngua':                      # chom len gao, lo cai lo o bung
            self.ngua = min(1.0, self.ngua + dt * 4) if self.t < (1.5, 1.2, .95)[g] - .3 \
                else max(0.0, self.ngua - dt * 4)
            self.mom = .6 + .4 * abs(math.sin(self.t * 9))
            if self.t >= (1.5, 1.2, .95)[g]:
                self.ngua = 0.0
                self.cd = C4G_CD[g]
                self.doi('ngam')
        elif s == 'cao_bao':
            self.quay_ve(p, dt, 5.0)
            self.tay_cao = min(1.0, self.tay_cao + dt * 3)
            if self.t >= (.55, .45, .38)[g]:
                if d < 3.4:
                    trung = 'cao'
                ev.append(('cao', 1.0))
                self.doi('cao')
        elif s == 'cao':
            self.tay_cao = max(0.0, self.tay_cao - dt * 4)
            if self.t >= .4:
                self.cd = C4G_CD[g] * .7
                self.doi('ngam')
        elif s == 'quat_bao':
            self.quay_ve(p, dt, 2.0)
            self.quat_k = min(1.0, self.t / (1.0, .85, .7)[g])
            if self.quat_k >= 1.0:
                if d < C4G_QUAT_R:
                    trung = 'quat'
                ev.append(('cao', 1.0))
                ev.append(('ru', .6))
                self.doi('quat')
        elif s == 'quat':
            if self.t >= .45:
                self.quat_k = 0.0
                self.cd = C4G_CD[g]
                self.doi('ngam')
        elif s == 'dam_bao':
            if self.t < .25:
                self.quay_ve(p, dt, 6.0)
                self.dat_dam(p)
            if self.t >= (.95, .8, .7)[g]:
                ev.append(('trung', .7))
                self.doi('dam')
        elif s == 'dam':
            self.xa_dam = min(1.0, self.t / .18)
            if self.t >= .18:
                for (ox, oz, hx, hz) in self.huong_dam:
                    vx, vz = px - ox, pz - oz
                    t_ = vx * hx + vz * hz
                    if 0 < t_ < C4G_DAM_DAI and abs(vx * hz - vz * hx) < C4G_DAM_RONG * .5 + .35:
                        trung = 'dam'
                ev.append(('dam', .8))
                self.doi('ket')
        elif s == 'ket':                       # xuc tu cam xuong dat, ket lai
            if self.t >= (1.4, 1.15, .95)[g]:
                self.doi('rut')
        elif s == 'rut':
            self.xa_dam = max(0.0, 1.0 - self.t / .35)
            if self.t >= .35:
                self.xa_dam = 0.0
                self.huong_dam = []
                self.cd = C4G_CD[g]
                self.doi('ngam')
        else:                                  # bo toi, het cd thi ra don
            self.quay_ve(p, dt, 3.5)
            self.mom = max(0.0, self.mom - dt)
            self.cd -= dt
            if d > 2.2:
                fx, fz = self.truoc_mat()
                v = C4G_SPD[g]
                self.pos[0] += fx * v * dt
                self.pos[2] += fz * v * dt
                self.walk += dt * 5.5 * nhanh
            if self.cd <= 0:
                self.chon_don(d, p)
        r = math.hypot(self.pos[0] - C4_SAN_CX, self.pos[2] - C4_SAN_CZ)
        if r > C4_SAN_R - 2.0:                  # khong ra khoi san
            self.pos[0] = C4_SAN_CX + (self.pos[0] - C4_SAN_CX) * (C4_SAN_R - 2.0) / r
            self.pos[2] = C4_SAN_CZ + (self.pos[2] - C4_SAN_CZ) * (C4_SAN_R - 2.0) / r
        self.sync()
        return trung

    def dat_dam(self, p):
        """Khoa huong dam: giai doan 3 dam ba xuc tu toe quat."""
        ox, oz = float(self.pos[0]), float(self.pos[2])
        a0 = math.atan2(p[0] - ox, p[1] - oz)
        goc = [0.0] if self.gd == 2 else [-.38, 0.0, .38]
        self.huong_dam = [(ox, oz, math.sin(a0 + g), math.cos(a0 + g)) for g in goc]

    def chon_don(self, d, p):
        r = random.random()
        self.dich = (float(p[0]), float(p[1]))
        if self.gd == 1:
            if d < 3.0 and r < .6:
                self.tay_cao = 0.0
                self.doi('cao_bao')
            else:
                self.doi('vo_bao')
        else:
            if d < 4.0 and r < .55:
                self.doi('quat_bao')
            elif d > 5.0 and r < .65:
                self.doi('dam_bao')
            elif r < .5:
                self.doi('vo_bao')
            else:
                self.doi('dam_bao')

    # -------------------------------------------------------------- xac roi ra
    def qua(self, x):
        return self._t0 < x <= self.t

    def bien_dau(self, ev):
        """Giai doan 1 -> 2: chom len, hai tay truoc nam lay cai dau de cua
        chinh no, keo cang, giat dut nem xuong dat. Chum xuc tu tuon ra tu co."""
        t = self.t
        dt = t - self._t0
        q = self.qua
        if q(.02):
            ev.append(('growl', 1.0))
        muc = .85 if t < 4.4 else 0.0
        self.ngua += (muc - self.ngua) * min(1.0, dt * 3.0)
        if t < .8:
            self.rung = .03 * abs(math.sin(t * 31))
        elif t < C4G_GIAT_DAU:
            self.tay_dau = min(1.0, (t - .8) / .6)
            self.keo = max(0.0, min(1.0, (t - 1.4) / (C4G_GIAT_DAU - 1.4)))
            self.rung = .02 + .05 * self.keo
            self.mom = .7 + .3 * abs(math.sin(t * 13))
            for x, k in ((1.45, ('cao', .6)), (2.0, ('nhai', .7)), (2.6, ('nhai', .9)),
                         (3.1, ('crack', 1.0))):
                if q(x):
                    ev.append(k)
        if q(C4G_GIAT_DAU):                     # dut
            ev += [('trung', 1.0), ('toe', 1.0), ('ru', 1.0)]
            self.bay_ra([self.dau, self.ham], cao=2.2)
            self.keo = self.tay_dau = 0.0
            self.so_giat += 1
        if t > C4G_GIAT_DAU:
            self.moc_xuc = min(1.0, (t - C4G_GIAT_DAU) / 1.0)
            self.rung = .035 * max(0.0, 1.0 - (t - C4G_GIAT_DAU))
        if q(C4G_GIAT_DAU + 1.0):
            ev.append(('roar', 1.0))
        return t >= C4G_BIEN1

    def bien_chan(self, ev):
        """Giai doan 2 -> 3: xuc tu o co quan lay tung tay, tung chan nguoi,
        keo cang roi giat dut nem di. Mat het chan thi than sup xuong, roi
        sau xuc tu moi moc ra nhac bong no len cao."""
        t = self.t
        dt = t - self._t0
        q = self.qua
        if q(.02):
            ev.append(('growl', 1.0))
        self.ngua += ((.3 if t < 4.6 else 0.0) - self.ngua) * min(1.0, dt * 3.0)
        self.keo_chi = None
        self.rung = .02 * abs(math.sin(t * 27)) if t < .8 else 0.0
        mat = 0
        for j, (loai, i) in enumerate(C4G_THU_TU):
            st = .8 + j * .62
            if st <= t < st + .5:
                self.keo_chi = (loai, i, (t - st) / .5)
                self.rung = .045
            if q(st + .04):
                ev.append(('cao', .7))
            if q(st + .5):
                ev += [('trung', 1.0), ('toe', .9), ('crack', .8)]
                self.bay_ra(self.tay[i] if loai == 'tay' else self.chan[i], cao=1.6)
                self.so_giat += 1
            if t >= st + .5:
                mat += 1
        tmoc = .8 + len(C4G_THU_TU) * .62 + .1
        self.moc = max(0.0, min(1.0, (t - tmoc) / 1.1))
        cao_mat = .95 - .5 * mat / len(C4G_THU_TU)
        m = self.moc * self.moc * (3 - 2 * self.moc)
        muc = cao_mat + (1.55 - cao_mat) * m
        self.cao_ep = muc if self.cao_ep is None else self.cao_ep + (muc - self.cao_ep) * min(1.0, dt * 6)
        if q(tmoc):
            ev += [('ru', 1.0), ('rumble', .8)]
        if q(tmoc + 1.1):
            ev.append(('roar', 1.0))
        return t >= C4G_BIEN2

    def bay_ra(self, ds, cao=1.6):
        """Cac manh vua giat dut bay vang ra, xoay tit, roi nam duoi dat."""
        rng = random.Random(len(self.vang) * 7 + 3)
        for nd in ds:
            p0 = nd.pos.copy()
            dx, dz = float(p0[0] - self.pos[0]), float(p0[2] - self.pos[2])
            a = math.atan2(dz, dx) + rng.uniform(-.5, .5)
            r = rng.uniform(2.4, 4.2)
            p1 = np.array([self.pos[0] + math.cos(a) * r, .1, self.pos[2] + math.sin(a) * r],
                          np.float32)
            Rm0 = getattr(nd, 'Rm', None)
            Rm0 = np.eye(3, dtype=np.float32) if Rm0 is None else Rm0.copy()
            L = float(np.linalg.norm(Rm0[:, 2]))
            if L > 1.3 or nd in (self.dau, self.ham):
                if nd in (self.dau, self.ham):
                    Rm1 = (rot_y(a) @ rot_z(1.4)).astype(np.float32)
                else:
                    Rm1 = _c4g_rm(np.array([math.cos(a + 1.3), 0, math.sin(a + 1.3)], np.float32) * L)
            else:
                Rm1 = _c4g_rm(np.array([math.cos(a + 1.3), 0, math.sin(a + 1.3)], np.float32) * L)
            self.bay.append([nd, p0, p1, Rm0, Rm1, 0.0, rng.uniform(5, 9), rng.uniform(3, 6), cao])
            self.vang.append((nd, p1))
            nd.visible = True

    def bay_tick(self, dt):
        for b in self.bay:
            nd, p0, p1, Rm0, Rm1, k, w1, w2, cao = b
            if k >= 1.0:
                continue
            k = min(1.0, k + dt / .75)
            b[5] = k
            nd.pos[:] = p0 + (p1 - p0) * k
            nd.pos[1] += math.sin(k * math.pi) * cao
            if k < 1.0:
                nd.Rm = (rot_y(w1 * k) @ rot_x(w2 * k) @ Rm0).astype(np.float32)
            else:
                nd.Rm = Rm1
            nd.br = max(getattr(nd, 'br', .6), 1.5)
            nd.bc = np.zeros(3, np.float32)

    def con_dinh(self, nd):
        return any(nd is v for v, _ in self.vang)

    # -------------------------------------------------------------- dat hinh
    def sync(self):
        if self.state == 'an':
            self.hide()
            return
        B = self.B()
        G = self.goc()
        k_tan = 1.0 - self.tan
        if k_tan <= .02:
            for nd in self.nodes:
                if not self.con_dinh(nd):
                    nd.visible = False
            return

        def W(o):
            return G + B @ (np.asarray(o, np.float32) * k_tan)

        T = rot_y(self.yaw)
        fwd = T @ np.array([0, 0, 1], np.float32)
        side = T @ np.array([1, 0, 0], np.float32)
        self.than.visible = True
        self.than.pos[:] = G
        self.than.Rm = (B * k_tan).astype(np.float32)
        self.bong.visible = self.y > -1.0
        self.bong.pos[:] = (self.pos[0], .015, self.pos[2])
        self.gan.an()
        up = np.array([0, 1, 0], np.float32)
        # --- dau de (giai doan 1)
        if self.gd == 1 and not self.con_dinh(self.dau):
            co0 = W((0, .20, 1.45))
            k = self.keo
            co = W((0, .20 + .05 * k, 1.50 + .55 * k))
            gat = .25 * math.sin(self.walk * .5) - (.5 if self.state == 'ngua' else 0)
            if k > 0:                               # dau bi keo giat giat, cang ra
                gat += .25 * math.sin(self.t * 37) * k - .3 * k
            Rh = B @ rot_x(gat) @ rot_z(.35 * math.sin(self.t * 23) * k)
            self._co = co
            if k > .02:
                self.gan.dat(_c4g_cong(co0, co, len(self.gan.nodes), self.t, cuon=.0,
                                       song=.04 + .05 * k, pha=0.0))
            self.dau.visible = True
            self.dau.pos[:] = co
            self.dau.Rm = (Rh * k_tan).astype(np.float32)
            self.ham.visible = True
            self.ham.pos[:] = co + Rh @ np.array([0, -.02, .18], np.float32) * k_tan
            self.ham.Rm = (Rh @ rot_x(.9 * self.mom) * k_tan).astype(np.float32)
            self.cut.visible = False
        else:
            if not self.con_dinh(self.dau):
                self.dau.visible = self.ham.visible = False
            self.cut.visible = True
            self.cut.pos[:] = W((0, .20, 1.48))
            self.cut.Rm = (B * k_tan).astype(np.float32)
        # --- bon tay nguoi bo nhu nhen (giai doan 1, 2)
        if self.gd <= 2:
            if self.gd == 2 and self.state == 'bien' and self.t > .9:
                pass
            for i, (n1, n2, nb) in enumerate(self.tay):
                if self.con_dinh(n1):
                    continue
                S = W(self.VAI[i])
                sx = -1 if i % 2 == 0 else 1
                ph = self.walk + (0 if i in (0, 3) else math.pi)
                truoc = i < 2
                kc = self.keo_chi
                if self.om is not None:              # ôm siet bo xuong
                    pt, kv, ks = self.om
                    pt = np.asarray(pt, np.float32)
                    cao_om = 1.30 if truoc else .85
                    mo = S + side * sx * 1.0 + up * .35 + fwd * .3
                    om = np.array([pt[0], cao_om, pt[2]], np.float32) + fwd * .20 \
                        + side * sx * (.17 - .09 * ks)
                    H = mo + (om - mo) * kv
                elif kc is not None and kc[0] == 'tay' and kc[1] == i:
                    o = S - G
                    o[1] = 0
                    o /= max(1e-3, float(np.linalg.norm(o)))
                    S0 = S
                    S = S + o * .38 * kc[2] + up * .1 * kc[2]
                    H = S + o * 1.05 + up * (.2 + .5 * kc[2])
                    self.gan.dat(_c4g_cong(S0, S, len(self.gan.nodes), self.t, cuon=0, song=.05))
                elif truoc and self.tay_dau > 0 and self._co is not None:
                    Hn = S + fwd * .6 + side * sx * .45 + up * .5
                    Hd = self._co + side * sx * .22 + up * .04
                    H = Hn + (Hd - Hn) * self.tay_dau
                elif truoc and (self.state in ('cao_bao', 'cao') or self.ngua > .3):
                    k = self.tay_cao if self.state in ('cao_bao', 'cao') else self.ngua
                    H = S + fwd * (.7 + .5 * k) + side * sx * .35 + np.array([0, .3 + .6 * k, 0])
                    if self.state == 'cao':
                        H = S + fwd * 1.1 - side * sx * .3 + np.array([0, -.2, 0])
                else:
                    H = np.array([S[0], 0.04, S[2]], np.float32) + side * sx * .75 \
                        + fwd * (.35 * math.sin(ph) + (.35 if truoc else -.1))
                    H[1] = .04 + .18 * max(0.0, math.cos(ph))
                    if self.y > .2:
                        H = S + side * sx * .5 - np.array([0, .6, 0])
                E, H2 = _c4g_ik(S, H, .58 * k_tan, .56 * k_tan, side * sx + np.array([0, 1.4, 0]))
                if kc is not None and kc[0] == 'tay' and kc[1] == i:
                    self._keo_pt = E
                for nd, a, b in ((n1, S, E), (n2, E, H2)):
                    nd.visible = True
                    nd.pos[:] = a
                    nd.Rm = _c4g_rm(b - a)
                    nd.bc = ((b - a) * .5).astype(np.float32)
                    nd.br = .6
                nb.visible = True
                nb.pos[:] = H2
                nb.Rm = (T @ rot_y(sx * .4) * k_tan).astype(np.float32)
            # hai chan nguoi le lech dang sau
            for i, (n1, n2) in enumerate(self.chan):
                if self.con_dinh(n1):
                    continue
                S = W(self.HONG[i])
                sx = -1 if i == 0 else 1
                H = np.array([S[0], .06, S[2]], np.float32) - fwd * 1.05 + side * sx * (.25 + .08 * math.sin(self.walk + i))
                kc = self.keo_chi
                if kc is not None and kc[0] == 'chan' and kc[1] == i:
                    S0 = S
                    S = S - fwd * .38 * kc[2] + side * sx * .15 * kc[2]
                    H = S - fwd * 1.0 + side * sx * .5 + up * (.3 + .5 * kc[2])
                    self.gan.dat(_c4g_cong(S0, S, len(self.gan.nodes), self.t, cuon=0, song=.05))
                E, H2 = _c4g_ik(S, H, .62 * k_tan, .60 * k_tan, -fwd * .3 + np.array([0, -1, 0]))
                if kc is not None and kc[0] == 'chan' and kc[1] == i:
                    self._keo_pt = E
                for nd, a, b in ((n1, S, E), (n2, E, H2)):
                    nd.visible = True
                    nd.pos[:] = a
                    nd.Rm = _c4g_rm(b - a)
                    nd.bc = ((b - a) * .5).astype(np.float32)
                    nd.br = .6
        for x in self.xchan:
            x.an()
        if (self.gd >= 3 or self.state == 'bien' and self.gd == 2) and self.moc > .01:
            mc = self.moc
            for i, x in enumerate(self.xchan):
                a = 2 * math.pi * (i + .5) / 6
                S = W((math.cos(a) * .35, -.25, .6 + math.sin(a) * .5))
                ph = self.walk * 1.3 + i * 1.05
                H = np.array([S[0] + math.cos(a + self.yaw) * 1.4 * k_tan, .02,
                              S[2] + math.sin(a + self.yaw) * 1.4 * k_tan], np.float32) \
                    + fwd * .4 * math.sin(ph)
                H = S + (H - S) * mc
                x.dat(_c4g_cong(S, H, len(x.nodes), self.walk * .4 + self.t * .8 * (1 - mc),
                                cuon=.45 * k_tan * mc, song=.12 + .2 * (1 - mc), pha=i))
        # --- xuc tu o cuong co (giai doan 2, 3)
        if self.gd >= 2 or (self.state == 'bien' and self.moc_xuc > .01):
            goc_co = W((0, .20, 1.55))
            n = len(self.xuc)
            mx = self.moc_xuc
            for i, x in enumerate(self.xuc):
                if self.keo_chi is not None and self._keo_pt is not None:   # quan lay chi dang giat
                    T_ = self._keo_pt + np.array([(i - 1.5) * .06, (i % 2) * .08, 0], np.float32)
                    x.dat(_c4g_cong(goc_co, T_, len(x.nodes), self.t, cuon=.35, song=.08, pha=i))
                elif self.state in ('dam', 'ket', 'rut') and self.huong_dam:
                    hd = self.huong_dam[i % len(self.huong_dam)]
                    L = C4G_DAM_DAI * self.xa_dam + .5
                    T_ = np.array([goc_co[0] + hd[2] * L + (i - 1.5) * .15, .1,
                                   goc_co[2] + hd[3] * L + (i - 1.5) * .15], np.float32)
                    x.dat(_c4g_cong(goc_co, T_, len(x.nodes), self.t, cuon=.6, song=.10, pha=i))
                elif self.state in ('quat_bao', 'quat'):
                    a = self.yaw + (i - (n - 1) / 2) * .9
                    if self.state == 'quat':
                        a += (self.t / .45) * 6.28 * (1 if i % 2 else -1)
                    else:
                        a -= self.quat_k * 1.2 * (1 if i % 2 else -1)
                    R_ = C4G_QUAT_R * (.55 + .45 * self.quat_k) if self.state == 'quat_bao' else C4G_QUAT_R
                    T_ = np.array([self.pos[0] + math.sin(a) * R_, .5 + (1 - self.quat_k) * .8,
                                   self.pos[2] + math.cos(a) * R_], np.float32)
                    x.dat(_c4g_cong(goc_co, T_, len(x.nodes), self.total_t(), cuon=.9, song=.25, pha=i))
                else:                              # uon luon tren dau, chia ve phia truoc
                    a = self.yaw + (i - (n - 1) / 2) * .55
                    dai = 2.2 * k_tan
                    T_ = goc_co + np.array([math.sin(a) * dai * .8, 1.2 * k_tan + .3 * math.sin(self.walk + i),
                                            math.cos(a) * dai * .8], np.float32)
                    T_ = goc_co + (T_ - goc_co) * max(.06, mx)
                    x.dat(_c4g_cong(goc_co, T_, len(x.nodes), self.total_t(), cuon=.5, song=.45, pha=i * 1.7))
        else:
            for x in self.xuc:
                x.an()

    def total_t(self):
        return self.walk * .5 + self.t


# =============================================================================
# 5. AM THANH
# =============================================================================
class C4Sfx(DnSfx):
    """Dung lai bo tieng cua chuong 3, them tieng cua con pet va nhac rieng."""

    def nhac(self, mk):
        sr = self.sr
        rng = np.random.default_rng(21)

        def lp(x, k):
            return np.convolve(x, np.ones(k) / k, mode='same')

        t = np.arange(int(sr * 2.6)) / sr                    # tieng ru
        r = (np.sin(2 * np.pi * 38 * t * (1 + .3 * np.exp(-t * 2)))
             + .8 * np.sin(2 * np.pi * 57 * t) + lp(rng.normal(0, 1, len(t)), 28) * 3.4)
        self.s['ru'] = mk(r * np.exp(-t * .8) * .55, 1.0)
        t = np.arange(int(sr * .9)) / sr                     # tieng dam dat
        self.s['dam'] = mk((lp(rng.normal(0, 1, len(t)), 70) * 7
                            + np.sin(2 * np.pi * 44 * t) * 1.4) * np.exp(-t * 5) * .6, 1.0)
        t = np.arange(int(sr * .45)) / sr                    # tieng cao
        self.s['cao'] = mk(lp(rng.normal(0, 1, len(t)), 4) * np.exp(-t * 11) * 3.0, .7)
        t = np.arange(int(sr * 1.3)) / sr                    # nhai xuong
        c = np.zeros(len(t), np.float32)
        for k in range(5):
            i0 = int(sr * (.05 + k * .24))
            n = int(sr * .14)
            if i0 + n > len(t):
                break
            tt = np.arange(n) / sr
            c[i0:i0 + n] += (lp(rng.normal(0, 1, n), 3) * np.exp(-tt * 26) * 3.6)
        self.s['nhai'] = mk(c * .8, 1.0)
        t = np.arange(int(sr * .22)) / sr                    # sung phu phep
        self.s['ban'] = mk((np.sin(2 * np.pi * 620 * np.exp(-t * 7) * t) * 1.2
                            + lp(rng.normal(0, 1, len(t)), 3) * 2.2)
                           * np.exp(-t * 15) * .6, .55)
        t = np.arange(int(sr * .5)) / sr
        self.s['trung'] = mk((lp(rng.normal(0, 1, len(t)), 8) * np.exp(-t * 9) * 2.2
                              + np.sin(2 * np.pi * 150 * t) * np.exp(-t * 11)) * .5, .6)
        t = np.arange(int(sr * C4_NAP_LAU)) / sr          # nap dan: chu phep chay vao
        k = t / t[-1]
        self.s['nap_phep'] = mk(
            (np.sin(2 * np.pi * (300 + 680 * k ** 2) * t) * .55
             + np.sin(2 * np.pi * (450 + 1020 * k ** 2) * t) * .28
             + lp(rng.normal(0, 1, len(t)), 40) * 1.8 * (1 - k))
            * np.sin(np.pi * k) ** .6 * .5, .65)

        # --- nhac nen: nang hon chuong 3, co trong dap khi danh nhau
        BAR = 8.0
        HOP = [(110.00, 130.81, 164.81),     # La thu
               (98.00, 116.54, 146.83),      # Sol thu
               (87.31, 110.00, 130.81),      # Fa
               (82.41, 98.00, 123.47)]       # Mi
        n = int(sr * BAR * len(HOP))
        t = np.arange(n, dtype=np.float32) / sr
        nen = np.zeros(n, np.float32)
        for f, a in ((27.50, .16), (55.00, .11), (82.41, .05)):
            nen += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a
        nb = int(sr * BAR)
        for i, hop in enumerate(HOP):
            i0 = i * nb
            tb = np.arange(nb, dtype=np.float32) / sr
            env = np.sin(np.pi * np.clip(tb / BAR, 0, 1)) ** 1.3
            lop = np.zeros(nb, np.float32)
            for f in hop:
                for det, g in ((1.0, 1.0), (1.003, .40), (0.997, .40), (2.0, .18)):
                    lop += np.sin(2 * np.pi * f * det * tb + rng.uniform(0, 6)) * g
            nen[i0:i0 + nb] += (lop / 5.4) * env * 1.0
        cang = np.zeros(n, np.float32)       # lop cang: trong dap + day ren
        nhip = 0.0
        while nhip < BAR * len(HOP) - .6:
            i0 = int(sr * nhip)
            nn = int(sr * .45)
            tt = np.arange(min(nn, n - i0)) / sr
            v = (np.sin(2 * np.pi * 58 * np.exp(-tt * 9) * tt) * 2.2
                 + lp(rng.normal(0, 1, len(tt)), 30) * 1.6) * np.exp(-tt * 7)
            cang[i0:i0 + len(tt)] += v * (.9 if int(nhip / .75) % 4 == 0 else .55)
            nhip += 0.75
        for f in (110.0, 116.54):
            cang += np.sin(2 * np.pi * f * t) * (1 + .5 * np.sin(2 * np.pi * 7.3 * t)) * .22

        def vong(x, vol):
            x = x / (np.abs(x).max() + 1e-6)
            k = int(sr * 2.0)
            fde = np.linspace(0, 1, k, dtype=np.float32)
            x[:k] = x[:k] * fde + x[-k:] * (1 - fde)
            return mk(x[:-k], vol)

        self.s['nhac'] = vong(nen, .34)
        self.s['cang'] = vong(cang, .30)
        self.ch_nhac = self.s['nhac'].play(-1)
        self.ch_cang = self.s['cang'].play(-1)
        self.dat_am(1.0, 0.0)


# =============================================================================
# 6. TRO CHOI
# =============================================================================
C4_MESH_CUA = {'legL': 'leg', 'legR': 'leg', 'armL': 'arm', 'armR': 'arm',
               'pelvis': 'pelvis', 'spine': 'spine', 'ribs': 'ribs'}


class Chapter4:
    """Chuong 4. Cung giao dien voi Game, Chapter, Chapter2 va Chapter3."""

    area = 'pet'
    TEN_DO = {'den': 'Đèn pin', 'sung': 'Súng lục bạc', 'sg': 'Shotgun', 'khoa': 'Chìa khoá'}

    def __init__(self, rw=448, rh=252, fov=76, inv=None):
        self.R = Renderer(rw, rh, fov)
        self.W = C4World()
        self.events = []
        self.eyelid = 0.0
        self.opt = {'fog': True, 'volume': 1.0}
        self._am = (-1.0, -1.0)
        self.next_chapter = False
        self.done = False
        self.inv = dict(torch=False, batt=0, sung_phep=False, sg=False, khoa=False)
        if inv:
            for k in ('torch', 'batt'):
                if k in inv:
                    self.inv[k] = inv[k]
        self.torch_batt = float((inv or {}).get('torch_batt', 150.0))
        self.torch_on = False
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = None
        # --- nguoi choi
        self.pos = np.array([C4_SPAWN[0], 0.0, C4_SPAWN[1]], np.float32)
        self.yaw, self.pitch = math.pi, -0.03
        self.vel_y = 0.0
        self.on_ground = True
        self.coyote = C4_COYOTE
        self.jump_buf = 0.0
        self.crouch = False
        self.eye_h = C4_EYE_STAND
        self.bob = 0.0
        self.step_t = 0.0
        self.step_cd = 0.0
        self.total = 0.0
        self.t = 0.0
        self.zone = 'duong'
        self.phase = 'PHEP'
        self.fade = 1.0
        self.white = 0.0
        self.red = 0.0
        self.flash = 0.0
        self.shake = 0.0
        self.dread = 0.0
        self.deaths = 0
        self.chet_han = False
        self.chet_t = 0.0
        self.note = ""
        self.note_t = 0.0
        self.prompt = ""
        self.sub = None
        self.dlg = None
        self.talk = 0.0
        self.talk_key = None
        self.objective = ""
        self.recoil = 0.0
        self.muzzle = 0.0
        self.ban_cd = 0.0
        self.dan = C4_BANG         # con bao nhieu vien trong bang
        self.nap = 0.0             # con bao nhieu giay nua moi nap xong
        self.nap_ting = False
        self.mau = C4_MAU_NG
        self.bat_tu = 0.0
        self.giup_t = 0.0             # ong Xuong hien len giup
        self.da_giup = False
        self.nhanh = 1.0              # duoc giup thi chay nhanh hon
        self.suc_t = 0.0              # suc manh ong Xuong con bao lau
        self.vien_k = 0.0             # vien sang bung len luc vua duoc giup
        self.mau_man = 0.0            # mau be bet tren man hinh
        self._sg = 0
        self.vun = []                 # xuong vo + thit dang bay
        self.khoi_t = None
        self.ct = 0.0
        self.seq_i = 0
        self.seq = []
        self.tan_t = 0.0
        self.khoa_ra = False
        self.cong_y = -6.0
        self.sfx = C4Sfx()
        # --- bo xuong
        self.skel = {}
        for bid, kind in C4_MESH_CUA.items():
            nd = Node(ng_build_bone(kind))
            nd.zone = 'duong'
            self.skel[bid] = nd
            self.W.always.append(nd)
        self.sk_skull = Node(ng_build_skull())
        self.sk_jaw = Node(ng_build_jaw())
        self.sk_neck = Node(ng_build_neck())
        self.sk_khoanh = Node(c4_mesh_chan_khoanh())
        self.sk_khoanh.visible = False
        for nd in (self.sk_skull, self.sk_jaw, self.sk_neck, self.sk_khoanh):
            nd.zone = 'duong'
            self.W.always.append(nd)
        # hai khau sung nam ngoai the gioi (bo xuong cam / dat vao vong)
        self.sung_vat = {'luc': Node(c4_mesh_sung_luc()), 'sg': Node(c4_mesh_shotgun())}
        for nd in self.sung_vat.values():
            nd.zone = 'duong'
            nd.visible = False
            self.W.always.append(nd)
        self.sk_ng = 0.0
        self.sk_eo = 0.0
        self.eye_ep = None
        self.dua_k = 0.0
        self._dt_phep = 0.0
        self.skel_root = np.array([C4_SKEL_DUNG[0], 0.0, C4_SKEL_DUNG[1]], np.float32)
        self.skel_yaw = math.pi
        self.skel_step = 0.0
        self.skel_walk = False
        self.skel_gone = False
        # --- con pet
        self.pet = C4Ghep((C4_SAN_CX, C4_SAN_CZ + 12.0))
        for nd in self.pet.nodes:
            self.W.always.append(nd)
        self.pet.hide()
        self.vong_quat = Node(c4_vong_do(C4G_QUAT_R))
        self.vach = [Node(c4g_vach()) for _ in range(3)]
        rng_ = random.Random(31)
        self.manh_xuong = [Node(c4g_manh_xuong(rng_)) for _ in range(16)]
        self.cuc_thit = [Node(c4g_cuc_thit(rng_)) for _ in range(14)]
        self.khoi4 = [Node(c4g_khoi()) for _ in range(12)]
        self.vet_mau = Node(c4g_vet_mau())
        for nd in self.manh_xuong + self.cuc_thit + self.khoi4 + [self.vet_mau]:
            nd.zone = 'san'
            nd.visible = False
            self.W.always.append(nd)
        self.tro = Node(c4g_tro())
        self.bui = Node(c4g_bui_tro())
        self.tim_nd = Node(build_tim())
        self.gan_nd = Node(ku_build_gan())
        for nd in [self.vong_quat, self.tro, self.bui, self.tim_nd, self.gan_nd] + self.vach:
            nd.zone = 'san'
            nd.visible = False
            self.W.always.append(nd)
        self.vong = Node(c4_vong_do(C4G_VO_R))
        self.vong.zone = 'san'
        self.vong.visible = False
        self.W.always.append(self.vong)
        self.manh = Node(c4_build_manh())
        self.manh.zone = 'san'
        self.manh.visible = False
        self.W.always.append(self.manh)
        # --- den
        self.torch_light = Light((0, 0, 0), (255, 246, 216), 0.0, 9.5,
                                 direction=(0, 0, -1), inner_deg=17, outer_deg=35)
        self.flash_gun = Light((0, 0, 0), (255, 216, 140), 0.0, 10.0)
        self.holy_light = Light((0, 2, 0), DN_HOLY, 1.1, 8.0)
        self.pet_light = Light((0, 2, 0), (255, 70, 46), 0.0, 9.0)
        self.vong_light = Light((0, 1, 0), (255, 50, 36), 0.0, 8.0)
        self.khoa_light = Light((0, 1, 0), (255, 226, 150), 0.0, 7.0)
        self.phep_light = Light((0, 1, 0), (255, 50, 36), 0.0, 9.0)
        # --- tay
        self.vmHand = Node(dn_vm_hand(1))
        self.vmGun = Node(c4_vm_sung(1))
        self.vmFlash = Node(vm_muzzle(1))
        self.vmBang = Node(vm_bang_dan(1))
        self.vmDua = Node(c4_vm_dua('luc'))
        self.vmDua.visible = False
        self.vms = [self.vmHand, self.vmGun, self.vmFlash, self.vmBang, self.vmDua]
        self.bat_dau_phep()
        self.phep_tick(0.0, {'interact': False, 'click': False})

    # ------------------------------------------------------------ loi thoai
    def say(self, who, text, dur, delay=0.0):
        self.sub = (who, text, self.total + delay + dur, self.total + delay)

    def start_dialog(self, lines, then=None):
        if not lines:                 # chua co cau nao (cho Khoi viet sau): chay tiep luon
            if then:
                then()
            return
        self.dlg = dict(lines=lines, i=0, then=then)
        self.sfx.play('chime', .5)

    def nhip_nhai(self):
        """Sang cau moi thi bat dau mot luot nhai moi, dai bang cau do.
        Noi xong la ngam mieng, du chu van con tren man hinh doi bam E."""
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            key = ('dlg', id(self.dlg), self.dlg['i'])
        elif self.sub and self.total >= self.sub[3]:
            who, txt = self.sub[0], self.sub[1]
            key = ('sub', who, txt)
        else:
            who, txt, key = None, "", None
        if key != self.talk_key:
            self.talk_key = key
            self.talk = ng_lau_nhai(txt) if who else 0.0

    def advance_dialog(self):
        d = self.dlg
        d['i'] += 1
        if d['i'] >= len(d['lines']):
            self.dlg = None
            self.talk = 0.0
            if d['then']:
                d['then']()

    def toast(self, text, dur=2.6):
        self.note, self.note_t = text, self.total + dur

    # ------------------------------------------------------------ do dac
    def co(self, k):
        return self.hL == k or self.hR == k

    O_DO = (('den', lambda g: g.inv['torch']),
            ('sung', lambda g: g.inv['sung_phep']),
            ('sg', lambda g: g.inv['sg']),
            ('khoa', lambda g: g.inv['khoa']))

    def thanh_do(self):
        """Dung ra danh sach o do cho thanh hai tay o cuoi man hinh.
        Thu tu o cung la thu tu phim 1-4."""
        slots = [dict(id='tay', label='Trống', have=True)]
        for k, co in self.O_DO:
            slots.append(dict(id=k, label=self.TEN_DO.get(k, k), have=bool(co(self))))
            if k == 'xuong':
                slots[-1]['so'] = len(self.carried)        # dang mang bao nhieu khuc
        idx = {st['id']: i for i, st in enumerate(slots)}
        return slots, {'L': idx.get(self.hL or 'tay', 0),
                       'R': idx.get(self.hR or 'tay', 0)}

    def pack_view(self):
        tay = [(self.TEN_DO.get(self.hL), self.hL or 'tay'),
               (self.TEN_DO.get(self.hR), self.hR or 'tay')]
        do = []
        for k, c in (('den', 'torch'), ('sung', 'sung_phep'), ('sg', 'sg')):
            if self.inv[c] and self.hL != k and self.hR != k:
                do.append((self.TEN_DO[k], k))
        if self.inv['batt']:
            do.append((f"Pin dự phòng  x{self.inv['batt']}", None))
        if self.inv['khoa']:
            do.append(("Chìa khoá", None))
        return dict(tay=tay, do=do, ten="BA LÔ")

    def pack_unequip(self, hand):
        if hand == 'L':
            self.hL = None
        else:
            self.hR = None

    def pack_equip(self, item_id):
        if item_id not in ('den', 'sung', 'sg'):
            return
        if self.hR == item_id or self.hL == item_id:
            return
        if self.hR is None:
            self.hR = item_id
        elif self.hL is None:
            self.hL = item_id
        else:
            self.hR = item_id

    def ds_do(self):
        out = [None]
        if self.inv['torch']:
            out.append('den')
        if self.inv['sung_phep']:
            out.append('sung')
        if self.inv['sg']:
            out.append('sg')
        return out

    def doi_tay(self, hand, d=0, slot=0):
        ds = self.ds_do()
        cur = self.hL if hand == 'L' else self.hR
        if slot:
            if slot - 1 >= len(ds):
                return
            k = ds[slot - 1]
        else:
            i = ds.index(cur) if cur in ds else 0
            k = ds[(i + d) % len(ds)]
        other = self.hR if hand == 'L' else self.hL
        if k is not None and k == other:
            if hand == 'L':
                self.hR = None
            else:
                self.hL = None
        if hand == 'L':
            self.hL = k
        else:
            self.hR = k

    def swap_hands(self):
        self.hL, self.hR = self.hR, self.hL

    # ------------------------------------------------------------ bo xuong
    def skel_at(self, off):
        return self.skel_root + (rot_y(self.skel_yaw) @ np.asarray(off, np.float32))

    def sync_skeleton(self, dt, di=None):
        if self.skel_gone:
            return
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw, self.sk_neck]:
            nd.Rm = None                       # bo tu the cua canh vong ma phap
        self.skel_root[1] = 0.0
        if self.sk_khoanh.visible:
            self.sk_khoanh.visible = False
            for bid in ('legL', 'legR'):
                self.skel[bid].visible = True
        if di is not None:
            dx, dz = di[0] - self.skel_root[0], di[1] - self.skel_root[2]
            d = math.hypot(dx, dz)
            if d > .4:
                self.skel_root[0] += dx / d * 2.3 * dt
                self.skel_root[2] += dz / d * 2.3 * dt
                self.skel_step += dt * 4.0
                want = math.atan2(dx, dz)
                dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
                self.skel_yaw += dy * min(1.0, dt * 3.0)
                self.skel_walk = True
            else:
                self.skel_walk = False
        sw = math.sin(self.skel_step) * (.42 if self.skel_walk else 0.0)
        for bid, nd in self.skel.items():
            off, yw, pt = NG_SKEL[bid]
            nd.pos[:] = self.skel_at(off)
            if self.skel_walk:
                nd.pos[1] += abs(math.sin(self.skel_step)) * .045
            nd.yaw = yw + self.skel_yaw
            extra = sw if bid in ('legL', 'armR') else (
                -sw if bid in ('legR', 'armL') else 0.0)
            nd.pitch = pt + extra
        p = self.skel_at(NG_SKULL_ON)
        self.sk_skull.pos[:] = p
        self.sk_jaw.pos[:] = (p[0], p[1] - .064, p[2])
        self.sk_skull.yaw = self.sk_jaw.yaw = self.skel_yaw
        k = min(1.0, self.talk / 0.30) if self.talk > 0 else 0.0
        self.sk_jaw.pitch = .26 * k * abs(math.sin(self.total * 12.0))
        self.sk_neck.pos[:] = self.skel_at(NG_NECK_AT)
        self.sk_neck.yaw = self.skel_yaw
        self.holy_light.pos[:] = (self.skel_root[0], 1.30, self.skel_root[2])

    def skel_bien(self):
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw,
                                              self.sk_neck]:
            nd.visible = False
        self.skel_gone = True
        self.holy_light.intensity = 0.0

    def doi_khu(self, khu):
        self.zone = khu
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw,
                                              self.sk_neck]:
            nd.zone = khu

    # ------------------------------------------------------------ mach choi
    # ------------------------------------------------------------ vong ma phap
    # Buoc qua cong la dung ngay dau con duong do. Quay sang trai thay bo xuong
    # quy nhin vong ma phap do. No doi het sung, dat vao vong, doc phep, vong
    # no tung ca hai ra. Dung day, no nhat hai khau sung len dua lai.
    def _sk_M(self, chan=False):
        """Xoay cua mot manh xuong: chan chi nghieng, than tren con gap o hong."""
        Rn = rot_y(self.skel_yaw) @ rot_x(self.sk_ng)
        return Rn if chan else Rn @ rot_x(self.sk_eo)

    def _sk_T(self, o, chan=False):
        """Diem o (toa do bo xuong dung thang) ra the gioi theo tu the hien tai."""
        hc = np.array(C4_SK_HONG_C, np.float32)
        Rn = rot_y(self.skel_yaw) @ rot_x(self.sk_ng)
        return (self.skel_root + Rn @ hc
                + self._sk_M(chan) @ (np.asarray(o, np.float32) - hc))

    def skel_pose(self, nghieng=0.0, tay_r=None, tay_l=None, chan=0.0, buoc=0.0,
                  khoanh=False, eo=0.0):
        """Dat bo xuong bang Rm: nghieng ca nguoi (+ = cui ve truoc), eo = gap
        than tren o hong (cui nhat do), tay phai/trai xoay quanh vai, chan > 0
        thi hai chan dua ra truoc."""
        self.sk_ng = nghieng
        self.sk_eo = eo
        root = self.skel_root
        sw = math.sin(self.skel_step) * .42 * buoc
        for bid, nd in self.skel.items():
            off, yw, pt = NG_SKEL[bid]
            Rd = rot_y(yw) @ rot_x(pt)
            o = np.array(off, np.float32)
            Rj, pv = None, None
            if bid == 'armR' and tay_r is not None:
                Rj, pv = tay_r, DN_SK_VAI_R
            elif bid == 'armL' and tay_l is not None:
                Rj, pv = tay_l, DN_SK_VAI_L
            elif bid in ('legL', 'legR') and chan:
                Rj = rot_x(chan)
                pv = DN_SK_HONG_L if bid == 'legL' else DN_SK_HONG_R
            elif buoc and bid in ('legL', 'legR', 'armL', 'armR'):
                s_ = 1 if bid in ('legL', 'armR') else -1
                Rj = rot_x(s_ * sw)
                pv = {'legL': DN_SK_HONG_L, 'legR': DN_SK_HONG_R,
                      'armL': DN_SK_VAI_L, 'armR': DN_SK_VAI_R}[bid]
            la_chan = bid in ('legL', 'legR')
            M = self._sk_M(la_chan)
            if Rj is None:
                nd.Rm = (M @ Rd).astype(np.float32)
                nd.pos[:] = self._sk_T(o, la_chan)
            else:
                pv = np.array(pv, np.float32)
                nd.Rm = (M @ Rj @ Rd).astype(np.float32)
                nd.pos[:] = self._sk_T(pv + Rj @ (o - pv), la_chan)
            if buoc:
                nd.pos[1] += abs(math.sin(self.skel_step)) * .03
        Rr = self._sk_M()
        p = self._sk_T(NG_SKULL_ON)
        self.sk_skull.pos[:] = p
        self.sk_skull.Rm = Rr.astype(np.float32)
        k = min(1.0, self.talk / 0.30) if self.talk > 0 else 0.0
        self.sk_jaw.pos[:] = p + Rr @ np.array([0, -.064, 0], np.float32)
        self.sk_jaw.Rm = (Rr @ rot_x(.26 * k * abs(math.sin(self.total * 12.0)))).astype(np.float32)
        self.sk_neck.pos[:] = self._sk_T(NG_NECK_AT)
        self.sk_neck.Rm = Rr.astype(np.float32)
        self.holy_light.pos[:] = (root[0], root[1] + 1.30, root[2])
        # ngoi khoanh chan: giau hai chan thang, hien hai chan gap bat cheo
        self.sk_khoanh.visible = bool(khoanh)
        for bid in ('legL', 'legR'):
            self.skel[bid].visible = not khoanh
        if khoanh:
            self.sk_khoanh.pos[:] = root
            self.sk_khoanh.Rm = rot_y(self.skel_yaw).astype(np.float32)

    def skel_tay(self, dich, ben='R'):
        """Xoay tay (R/L) cua bo xuong chi ve diem dich (the gioi)."""
        Rr = self._sk_M()
        pv = DN_SK_VAI_R if ben == 'R' else DN_SK_VAI_L
        vai = self._sk_T(pv)
        d = Rr.T @ (np.asarray(dich, np.float32) - vai)
        d = d / max(1e-4, float(np.linalg.norm(d)))
        return (huong_toi(d) @ rot_x(math.pi / 2)).astype(np.float32)

    def skel_ban_tay(self, Rj, ben='R'):
        pv = np.array(DN_SK_VAI_R if ben == 'R' else DN_SK_VAI_L, np.float32)
        return self._sk_T(pv + Rj @ np.array([0, -.62, 0], np.float32))

    def skel_tay_tron(self, dich, k, ben='R'):
        """Tay buong xuong (k=0) -> chi toi dich (k=1)."""
        if k <= 0:
            return None
        pv = DN_SK_VAI_R if ben == 'R' else DN_SK_VAI_L
        vai = self._sk_T(pv)
        nghi = vai + np.array([0, -.6, 0], np.float32)
        return self.skel_tay(nghi + (np.asarray(dich, np.float32) - nghi) * min(1.0, k), ben)

    def skel_mat(self, x, z, dt=None, toc=5.0):
        want = math.atan2(x - float(self.skel_root[0]), z - float(self.skel_root[2]))
        if dt is None:
            self.skel_yaw = want
            return 0.0
        dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
        self.skel_yaw += dy * min(1.0, dt * toc)
        return abs(dy)

    def skel_di_toi(self, x, z, dt, toc=1.6):
        """Di toi (x,z); tra ve True khi da toi."""
        dx, dz = x - float(self.skel_root[0]), z - float(self.skel_root[2])
        d = math.hypot(dx, dz)
        if d < .08:
            return True
        b = min(d, toc * dt)
        self.skel_root[0] += dx / d * b
        self.skel_root[2] += dz / d * b
        self.skel_mat(x, z, dt, 6.0)
        self.skel_step += dt * 4.4
        return False

    def truoc_mat(self, xa=1.15):
        """Cho bo xuong dung truoc mat nguoi choi, phia vong ma phap."""
        cx, cz = C4_VONG_PHEP
        px, pz = float(self.pos[0]), float(self.pos[2])
        dx, dz = cx - px, cz - pz
        d = math.hypot(dx, dz) or 1.0
        return px + dx / d * xa, pz + dz / d * xa

    def diem_dua(self):
        """Cho khau sung dang nam tren hai tay minh (the gioi)."""
        e = self.eye_pos()
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        return e + R @ np.array([0, -.16, -.62 - .12 * self.dua_k], np.float32)

    def bat_dau_phep(self):
        self.phase = 'PHEP'
        self.zone = 'duong'
        self.doi_khu('duong')
        self.pb, self.pt = 'den', 0.0
        self.pos[:] = (C4_SPAWN[0], 0.0, C4_SPAWN[1])
        self.yaw, self.pitch = math.pi, -0.02
        self.white = 1.0
        self.skel_root[:] = (C4_SKEL_DUNG[0], 0.0, C4_SKEL_DUNG[1])
        self.skel_mat(C4_VONG_PHEP[0], C4_VONG_PHEP[1])
        self.sk_ng = 0.0
        self.sk_eo = 0.0
        self.dua_k = 0.0
        self.eye_ep = None
        self.objective = ""
        self.phep_e = 1.0
        for nd in self.sung_vat.values():
            nd.visible = False

    def quy(self, k):
        """k=0 dung, k=1 ngoi khoanh chan han: ha nguoi xuong dat, luc dang
        ngoi xuong thi hai chan dua ra truoc, ngoi han thi chan bat cheo."""
        self.skel_root[1] = -C4_NGOI_H * k
        self.sk_ng = .14 * k
        khoanh = k >= .75
        return dict(nghieng=.14 * k, chan=0.0 if khoanh else 1.35 * min(1.0, k / .75),
                    khoanh=khoanh)

    def cam_giu(self, ben, xa=.55, cao=1.06, ra=.17):
        """Cho ban tay om sung truoc nguc (tay phai cua bo xuong nam ben +x)."""
        sx = ra if ben == 'R' else -ra
        return (self.skel_root + np.array([0, cao, 0], np.float32)
                + rot_y(self.skel_yaw) @ np.array([sx, 0, xa], np.float32))

    def sung_trong_tay(self, ten, ben, Rj, ngang=False):
        """Khau sung trong ban tay bo xuong: nong chi ra truoc mat no
        (ngang=True: nam ngang tren tay, luc dua cho nguoi choi)."""
        nd = self.sung_vat[ten]
        nd.visible = True
        nd.pos[:] = self.skel_ban_tay(Rj, ben)
        if ngang:                       # nam ngang truoc nguc, nong chi vao giua
            g = math.pi / 2 if ben == 'R' else -math.pi / 2
            nd.Rm = rot_y(self.skel_yaw + g).astype(np.float32)
        else:
            nd.Rm = (rot_y(self.skel_yaw + math.pi) @ rot_x(.25)).astype(np.float32)

    def phep_tick(self, dt, inp):
        self._dt_phep = dt
        self.pt += dt
        t = self.pt
        pb = self.pb
        vong = self.W.N['vong_phep']
        cx, cz = C4_VONG_PHEP
        dau_sk = (float(self.skel_root[0]), float(self.skel_root[1]) + 1.15,
                  float(self.skel_root[2]))
        bam = bool(inp['interact'] or inp['click'])
        self.prompt = ""
        tay_r = tay_l = None
        tu = dict(nghieng=0.0, chan=0.0, khoanh=False)
        buoc = 0.0
        vong.E[:] = self.phep_e * (1.0 + .15 * math.sin(self.total * 3.0))
        if pb == 'den':                         # vua buoc qua cong
            tu = self.quy(1.0)
            tay_r = self.skel_tay_tron((cx + .2, .25, cz), .55, 'R')
            tay_l = self.skel_tay_tron((cx - .2, .25, cz), .55, 'L')
            if t > 1.0:
                self.ngoanh((cx + .5, .8, cz), dt, 1.3)
            if t > 3.0 and self.dlg is None and not getattr(self, '_noi1', False):
                self._noi1 = True
                S = "Bộ Xương"
                self.start_dialog([(S, "Ta nhớ ra cái này là cái gì rồi."),
                                   (S, "Đưa hết súng của ngươi đây cho ta.")],
                                  then=lambda: self.sang_buoc('dung'))
            if self.dlg and self.dlg['i'] == 1:     # ngang dau len nhin minh
                self.skel_mat(float(self.pos[0]), float(self.pos[2]), dt, 2.5)
        elif pb == 'dung':                      # dung day, di toi truoc mat minh
            tu = self.quy(1.0 - ku_e(t / .9))
            if t > .9:
                x, z = self.truoc_mat(2.0)
                toi = self.skel_di_toi(x, z, dt)
                buoc = 0.0 if toi else 1.0
                if toi:
                    self.skel_mat(float(self.pos[0]), float(self.pos[2]), dt)
                    if t > 2.0:
                        self.sang_buoc('cho1')
            self.ngoanh(dau_sk, dt, 2.0)
        elif pb == 'cho1':
            self.skel_mat(float(self.pos[0]), float(self.pos[2]), dt)
            self.ngoanh(dau_sk, dt, 2.0)
            self.prompt = "[E]  Đưa súng"
            if bam and t > .3:              # bam mot lan: dua luon ca hai khau
                self.sang_buoc('dua1')
                self.dua_loai = 'luc'
                self.vmDua.__init__(c4_vm_dua('luc'))
                self.vmDua.visible = True
        elif pb in ('dua1', 'dua2'):
            ben = 'R' if pb == 'dua1' else 'L'
            self.ngoanh(dau_sk, dt, 2.0)
            xa = 2.0 - .85 * ku_e((t - .15) / .45) * (1 - ku_e((t - 1.0) / .45))
            x, z = self.truoc_mat(xa)
            self.skel_root[0], self.skel_root[2] = x, z
            self.skel_mat(float(self.pos[0]), float(self.pos[2]))
            self.dua_k = ku_e(t / .5) * (1 - ku_e((t - .95) / .4))
            diem = self.diem_dua()
            if pb == 'dua2':                    # tay phai van om khau luc truoc nguc
                tay_r = self.skel_tay(self.cam_giu('R'), 'R')
                self.sung_trong_tay('luc', 'R', tay_r, ngang=True)
            k_tay = ku_e((t - .3) / .5) if t < .95 else 1.0
            giu = self.cam_giu(ben)
            dich = diem if t < .95 else diem + (giu - diem) * ku_e((t - .95) / .5)
            Rj = self.skel_tay_tron(dich, k_tay, ben)
            if ben == 'R':
                tay_r = Rj
            else:
                tay_l = Rj
            if t >= .9:
                self.vmDua.visible = False
                if Rj is not None:
                    self.sung_trong_tay(self.dua_loai, ben, Rj, ngang=True)
            if self.t_qua(.9):
                self.sfx.play('gat', .8)
            if pb == 'dua1' and t > 1.45:   # roi rut luon khau shotgun ra dua
                self.sang_buoc('dua2')
                self.dua_loai = 'sg'
                self.vmDua.__init__(c4_vm_dua('sg'))
                self.vmDua.visible = True
            elif t > 1.6:
                self.sang_buoc('dat')
        elif pb == 'dat':                       # quay lai vong, quy xuong, dat sung
            x0, z0 = C4_SKEL_DUNG
            k_quy = ku_e((t - 2.2) / .8)
            if t < 2.2:
                toi = self.skel_di_toi(x0, z0, dt)
                buoc = 0.0 if toi else 1.0
            else:
                self.skel_mat(cx, cz, dt)
            tu = self.quy(k_quy)
            k_ha = ku_e((t - 3.0) / .9)
            cho = {'luc': np.array([cx + .28, .05, cz + .22], np.float32),
                   'sg': np.array([cx - .22, .05, cz + .22], np.float32)}
            # om sung truoc nguc (ngoi xuong thi ha theo nguoi) roi dat xuong
            giu_r, giu_l = self.cam_giu('R'), self.cam_giu('L')
            tay_r = self.skel_tay(giu_r + (cho['luc'] - giu_r) * k_ha, 'R')
            tay_l = self.skel_tay(giu_l + (cho['sg'] - giu_l) * k_ha, 'L')
            if t < 3.9:
                self.sung_trong_tay('luc', 'R', tay_r, ngang=True)
                self.sung_trong_tay('sg', 'L', tay_l, ngang=True)
            else:
                for ten in ('luc', 'sg'):
                    nd = self.sung_vat[ten]
                    nd.pos[:] = cho[ten]
                    nd.Rm = (rot_y(.4 if ten == 'luc' else -.3) @ rot_z(math.pi / 2)).astype(np.float32)
            if self.t_qua(3.9):
                self.sfx.play('gat', .6)
            self.ngoanh((cx, .6, cz), dt, 1.5)
            if t > 4.6:
                self.sang_buoc('doc')
                self.say("Bộ Xương", "{CHU}", 4.6)
                self.sfx.play('rumble', .6)
        elif pb == 'doc':                       # doc than chu, vong sang dan len
            tu = self.quy(1.0)
            tay_r = self.skel_tay((cx + .25, .9, cz + .1), 'R')
            tay_l = self.skel_tay((cx - .25, .9, cz + .1), 'L')
            k = ku_e(t / 4.4)
            self.phep_e = 1.0 + 4.0 * k
            self.phep_light.pos[:] = (cx, .6, cz)
            self.phep_light.intensity = 3.2 * k * (1 + .25 * math.sin(self.total * 23))
            self.shake = max(self.shake, .012 * k)
            self.ngoanh((cx, .5, cz), dt, 1.5)
            if self.t_qua(2.4):
                self.sfx.play('rumble', .9)
            if t > 4.7:
                self.sang_buoc('no')
                self.no_tu = (self.pos.copy(), self.skel_root.copy())
                self.sfx.play('no', 1.0)
                self.sfx.play('rumble', 1.0)
                self.flash = 1.0
                self.white = .85
                self.shake = .06
                self.phep_e = 0.0
                for ten, fn in (('luc', lambda: c4_mesh_sung_luc(True)),
                                ('sg', lambda: c4_mesh_shotgun(True))):
                    nd = self.sung_vat[ten]
                    p, Rm = nd.pos.copy(), nd.Rm
                    nd.__init__(fn())
                    nd.pos[:] = p
                    nd.Rm = Rm
                    nd.zone = 'duong'
        elif pb == 'no':                        # ca hai bi vang ra xa
            p0, s0 = self.no_tu
            k = ku_e(t / .45)
            d = np.array([float(p0[0]) - cx, 0, float(p0[2]) - cz], np.float32)
            d /= max(1e-3, float(np.linalg.norm(d)))
            dich = p0 + d * 2.1
            if not self.W.blocked(float(dich[0]), float(dich[2]), 0.0):
                self.pos[0], self.pos[2] = (p0 + (dich - p0) * k)[[0, 2]]
            dung = ku_e((t - 3.0) / 1.2)
            self.eye_ep = C4_EYE_STAND + (.32 - C4_EYE_STAND) * ku_e(t / .5) * (1 - dung)
            if t < 3.0:
                self.pitch += (.85 - self.pitch) * min(1.0, dt * 4)
                self.fade = .45 + .25 * math.sin(t * 2.4)
            else:
                self.ngoanh((cx, .4, cz), dt, 1.6)
            sd = np.array([float(s0[0]) - cx, 0, float(s0[2]) - cz], np.float32)
            sd /= max(1e-3, float(np.linalg.norm(sd)))
            ks = ku_e(t / .5)
            day = ku_e((t - 3.5) / 1.0)
            self.skel_root[0] = s0[0] + sd[0] * .75 * ks
            self.skel_root[2] = s0[2] + sd[2] * .75 * ks
            self.skel_root[1] = .02 * (1 - day)
            tu = dict(nghieng=-1.45 * ks * (1 - day), chan=0.0)
            if t > 4.8:
                self.eye_ep = None
                self.sang_buoc('nhat')
        elif pb == 'nhat':                      # bo xuong nhat hai khau sung, dua lai
            g_l = self.sung_vat['luc'].pos.copy()
            if not getattr(self, '_nhat', False):
                toi = self.skel_di_toi(cx, cz + .55, dt)
                buoc = 0.0 if toi else 1.0
                if toi:
                    self.skel_mat(cx, cz, dt)
                    self._nhat_t = getattr(self, '_nhat_t', 0.0) + dt
                    c = ku_e(self._nhat_t / .6) * (1 - ku_e((self._nhat_t - 1.0) / .6))
                    # cui gap o hong, khuyu goi mot chut (chan lun vao bong)
                    tu = dict(nghieng=0.0, chan=0.0, eo=1.15 * c)
                    self.sk_ng, self.sk_eo = 0.0, tu['eo']
                    self.skel_root[1] = -.18 * c
                    if not getattr(self, '_cam', False):
                        self._dat_cho = (g_l.copy(), self.sung_vat['sg'].pos.copy())
                        tay_r = self.skel_tay_tron(g_l, c * 1.4, 'R')
                        tay_l = self.skel_tay_tron(self.sung_vat['sg'].pos, c * 1.4, 'L')
                    else:                       # da cam: dung dan len, sung theo tay len nguc
                        k = 1.0 - c
                        a_r, a_l = self._dat_cho
                        tay_r = self.skel_tay(a_r + (self.cam_giu('R') - a_r) * k, 'R')
                        tay_l = self.skel_tay(a_l + (self.cam_giu('L') - a_l) * k, 'L')
                    if self._nhat_t > .7:
                        self._cam = True
                    if self._nhat_t > 1.7:
                        self._nhat = True
                        self.pt = 0.0
                if getattr(self, '_cam', False):
                    if tay_r is None:
                        tay_r = self.skel_tay(self.cam_giu('R'), 'R')
                    if tay_l is None:
                        tay_l = self.skel_tay(self.cam_giu('L'), 'L')
                    self.sung_trong_tay('luc', 'R', tay_r, ngang=True)
                    self.sung_trong_tay('sg', 'L', tay_l, ngang=True)
            else:
                self.skel_root[1] = 0.0
                x, z = self.truoc_mat(2.1)
                toi = self.skel_di_toi(x, z, dt)
                buoc = 0.0 if toi else 1.0
                if toi:
                    self.skel_mat(float(self.pos[0]), float(self.pos[2]), dt)
                Ry = rot_y(self.skel_yaw)
                nguc = self.skel_root + np.array([0, .95, 0], np.float32)
                # hai tay chia ra truoc, khong bat cheo: tay phai ben +x
                if toi:
                    self._chia_t = getattr(self, '_chia_t', 0.0) + dt
                k = ku_e(getattr(self, '_chia_t', 0.0) / .8)
                xa = .40 + .22 * k
                tay_r = self.skel_tay(nguc + Ry @ np.array([.17, .16, xa], np.float32), 'R')
                tay_l = self.skel_tay(nguc + Ry @ np.array([-.17, .02, xa], np.float32), 'L')
                self.sung_trong_tay('luc', 'R', tay_r, ngang=True)
                self.sung_trong_tay('sg', 'L', tay_l, ngang=True)
                self.ngoanh(dau_sk, dt, 2.0)
                if toi and self.dlg is None and not getattr(self, '_noi2', False):
                    self._noi2 = True
                    S = "Bộ Xương"
                    self.start_dialog([
                        (S, "Đó, phù phép xong rồi."),
                        (S, "Ta cũng chả biết nó làm được gì nữa. Chắc là vô hạn đạn, "
                            "hoặc là tăng dam, hoặc cũng có thể cả hai đó."),
                    ], then=self.nhan_sung)
        if self.phase == 'PHEP':
            self.skel_pose(nghieng=tu['nghieng'], tay_r=tay_r, tay_l=tay_l,
                           chan=tu['chan'], buoc=buoc, khoanh=tu.get('khoanh', False),
                           eo=tu.get('eo', 0.0))

    def t_qua(self, moc):
        return self.pt - self._dt_phep < moc <= self.pt

    def sang_buoc(self, b):
        self.pb, self.pt = b, 0.0

    def nhan_sung(self):
        self.inv['sung_phep'] = True
        self.inv['sg'] = True
        self.hR = 'sung'
        for nd in self.sung_vat.values():
            nd.visible = False
        self.sfx.play('chime', .9)
        self.toast("Súng lục bạc + shotgun đã phù phép. Không bao giờ hết đạn.", 4.5)
        self.phep_light.intensity = 0.0
        self.eye_ep = None
        self.vao_duong(dich_chuyen=False)

    def vao_duong(self, dich_chuyen=True):
        self.phase = 'DUONG'
        self.doi_khu('duong')
        if dich_chuyen:                   # nap lai van choi: dat thang len dau duong
            self.white = 1.0
            self.pos[:] = (C4_DU_SPAWN[0], 0.0, C4_DU_SPAWN[1])
            self.yaw, self.pitch = math.pi, -0.02
            self.skel_root[:] = (1.4, 0.0, C4_DU_SPAWN[1] + 1.6)
            self.skel_yaw = math.pi
        for nd in self.sung_vat.values():
            nd.visible = False
        self.vmDua.visible = False
        self.W.N['vong_phep'].E[:] = .25
        self.objective = "Đi hết con đường đỏ"
        self.sfx.play('rumble', .7)
        self.say("Bộ Xương", "Đường này ta đi một lần rồi. Lần đó ta không "
                             "quay về được.", 4.6, 1.0)

    def vao_san(self):
        """Vua qua cong: quay sang hoi ong Xuong. Ong chua noi het thi con
        quai tu duoi dat chom len vo lay ong, nhai nat."""
        self.phase = 'NUOT'
        self.doi_khu('san')
        self.white = 1.0
        self.ct = 0.0
        self.seq_i = 0
        self.vo_t = None
        self.pos[:] = (C4_SAN_SPAWN[0], 0.0, C4_SAN_SPAWN[1])
        self.yaw, self.pitch = math.pi, 0.0
        self.skel_root[:] = (1.1, 0.0, C4_SAN_SPAWN[1] + 2.4)
        self.skel_yaw = math.pi
        self.objective = ""
        self.pet.state = 'an'
        self.pet.hide()
        S, N = "Bộ Xương", ""
        self.seq = [
            (1.6, lambda: self.start_dialog([
                (N, "Ông Xương này, sao ông lại chỉ còn mỗi bộ xương vậy?"),
                (N, "Còn người đàn ông trong kí ức lúc nãy… là sao?"),
                (S, "Chuyện đó à…"),
                (S, "Ta từng là—"),
            ], then=self.bat_dau_vo)),
        ]

    def bat_dau_vo(self):
        self.vo_t = 0.0

    def nuot_tick(self, dt, px, pz):
        """Canh vua qua cong (phase NUOT). Khong bao truoc gi ca: tu nhien
        khoi den phut ra sau lung ong Xuong, con quai trong khoi chom ra, ôm
        siet ong cang luc cang chat roi bop vo tung."""
        self.ct += dt
        while self.seq_i < len(self.seq) and self.ct >= self.seq[self.seq_i][0]:
            self.seq[self.seq_i][1]()
            self.seq_i += 1
        P = self.pet
        self.vun_tick(dt)
        self.khoi4_tick(dt)
        if self.vo_t is None:                   # dang hoi chuyen
            self.sync_skeleton(dt)
            self.skel_mat_toi(px, pz, dt)
            if self.ct > .6:
                sk = self.skel_root
                self.ngoanh((sk[0], 1.45, sk[2]), dt, 2.2)
            return
        t0 = self.vo_t
        self.vo_t += dt
        t = self.vo_t

        def q(x):
            return t0 < x <= t
        if getattr(self, '_sk0', None) is None:
            sk0 = self._sk0 = self.skel_root.copy()
            d = np.array([sk0[0] - px, 0, sk0[2] - pz], np.float32)
            d /= max(1e-3, float(np.linalg.norm(d)))
            self._vo_dir = d
            self.khoi_t = 0.0
            self._khoi_o = sk0 + d * .75
            P.state = 'cs'
            P.t = 0.0
            P.gd = 1
            P.pos[:] = sk0 + d * .62
            P.yaw = math.atan2(-d[0], -d[2])
            P.ngua, P.y, P.mom = 1.15, 0.0, .3
            P.om = (sk0.copy(), 0.0, 0.0)
            self.sfx.play('growl', .9)
            self.sfx.play('tat', .6)
        sk0, d = self._sk0, self._vo_dir
        no = 2.6
        if t < no:
            kv = max(0.0, min(1.0, (t - .45) / .5))
            kv = kv * kv * (3 - 2 * kv)
            ks = max(0.0, min(1.0, (t - 1.0) / (no - 1.0)))
            P.om = (sk0.copy(), kv, ks)
            P.rung = .012 + .05 * ks
            P.mom = .35 + .65 * ks
            self.skel_root[:] = sk0
            self.sync_skeleton(dt)
            if ks > 0:                            # bi siet: run bat, xuong ken ket
                j = np.random.uniform(-1, 1, 3).astype(np.float32) * .035 * ks
                j[1] = 0
                self.skel_root[:] = sk0 + j
                self.sync_skeleton(0.0)
            self.shake = max(self.shake, .006 + .03 * ks)
            for x, k in ((.5, ('cao', .8)), (.95, ('dap', 1.0)), (1.35, ('crack', .7)),
                         (1.8, ('crack', .85)), (2.15, ('crack', 1.0)), (2.4, ('crack', 1.0))):
                if q(x):
                    self.sfx.play(*k)
            self.ngoanh((sk0[0], 1.85, sk0[2]), dt, 2.6)
        if q(no):                                 # bop vo tung
            self.no_xuong()
        if t >= no:
            kv = 1.0 - max(0.0, min(1.0, (t - no - .3) / .9))
            P.om = (sk0.copy(), kv, 1.0) if kv > .01 else None
            P.rung = max(0.0, P.rung - dt * .1)
            P.mom = 1.0 if t < no + 1.6 else max(.2, P.mom - dt)
            if q(no + .45):
                self.sfx.play('roar', 1.0)
            if t > no + 1.0:
                P.ngua = max(0.0, P.ngua - dt * 1.1)
                P.quay_ve((px, pz), dt, 2.0)
            self.ngoanh(P.mieng() if t < no + 1.3 else P.tam(), dt, 2.4)
        P._j = (np.random.uniform(-1, 1, 3) * P.rung).astype(np.float32)
        P.t += dt
        P.sync()
        if t > no + 2.4:
            self._sk0 = None
            P.om = None
            P.rung = 0.0
            P._j[:] = 0
            self.bat_dau_danh()

    def no_xuong(self):
        """Ong Xuong vo tung: xuong bay toe, mau phut khap noi."""
        c = self.skel_root + np.array([0, 1.1, 0], np.float32)
        rng = random.Random(11)
        d = self._vo_dir
        self.vun = []

        def them(nd, toc):
            a = rng.uniform(0, 6.28)
            v = np.array([math.cos(a) * toc - d[0] * 1.5, rng.uniform(2.5, 6.0),
                          math.sin(a) * toc - d[2] * 1.5], np.float32)
            self.vun.append([nd, v, rng.uniform(-9, 9), rng.uniform(-9, 9), False])
        for nd in list(self.skel.values()) + [self.sk_skull, self.sk_jaw, self.sk_neck]:
            R0 = nd.Rm if getattr(nd, 'Rm', None) is not None else (
                rot_y(nd.yaw) @ rot_x(nd.pitch))
            nd.Rm = np.asarray(R0, np.float32).copy()
            nd.br += .4
            them(nd, rng.uniform(2.5, 5.5))
        for nd in self.manh_xuong + self.cuc_thit:
            nd.visible = True
            nd.pos[:] = c + np.array([rng.uniform(-.25, .25), rng.uniform(-.5, .4),
                                      rng.uniform(-.25, .25)], np.float32)
            nd.Rm = (rot_y(rng.uniform(0, 6)) @ rot_x(rng.uniform(0, 6))).astype(np.float32)
            them(nd, rng.uniform(3.0, 8.0))
        self.skel_gone = True
        self.holy_light.intensity = 0.0
        self.vet_mau.visible = True
        self.vet_mau.pos[:] = (self.skel_root[0], 0.0, self.skel_root[2])
        for k, v in (('no', 1.0), ('toe', 1.0), ('trung', 1.0), ('crack', 1.0), ('nhai', .8)):
            self.sfx.play(k, v)
        self.red = .9
        self.flash = .35
        self.shake = .07
        self.mau_man = 1.0

    def vun_tick(self, dt):
        for v in self.vun:
            nd, vel, w1, w2, nam = v
            if nam:
                continue
            vel[1] -= 14.0 * dt
            nd.pos += vel * dt
            nd.Rm = (rot_y(w1 * dt) @ rot_x(w2 * dt) @ nd.Rm).astype(np.float32)
            if nd.pos[1] < .05:
                nd.pos[1] = .05
                vel[:] = (vel[0] * .35, -vel[1] * .25, vel[2] * .35)
                v[2] *= .4
                v[3] *= .4
                if abs(vel[1]) < .8 and math.hypot(vel[0], vel[2]) < .6:
                    v[4] = True

    def khoi4_tick(self, dt):
        """Cum khoi den phut ra sau lung ong Xuong roi tan dan."""
        if self.khoi_t is None:
            return
        self.khoi_t += dt
        t = self.khoi_t
        o = self._khoi_o
        lon = min(1.0, t / .3)
        tan = max(0.0, (t - 1.6) / 2.6)
        for i, nd in enumerate(self.khoi4):
            sc = lon * (1.0 - min(1.0, tan)) * (1.1 + .45 * (i % 3))
            nd.visible = sc > .02
            if not nd.visible:
                continue
            a = i * 2.39996 + t * .5
            r = .55 + .35 * (i % 4) / 3 + tan * .8
            nd.pos[:] = (o[0] + math.cos(a) * r, .35 + (i % 6) * .38 + tan * 1.4,
                         o[2] + math.sin(a) * r * .6)
            nd.Rm = (rot_y(self.yaw) * sc).astype(np.float32)
        if tan >= 1.0:
            self.khoi_t = None

    def skel_mat_toi(self, x, z, dt):
        want = math.atan2(x - float(self.skel_root[0]), z - float(self.skel_root[2]))
        dy = (want - self.skel_yaw + math.pi) % (2 * math.pi) - math.pi
        self.skel_yaw += dy * min(1.0, dt * 3.0)

    def bat_dau_danh(self):
        self.phase = 'DANH'
        self.pet.doi('ngam')
        self.pet.ngua = 0.0
        self.pet.y = 0.0
        self.pet.om = None
        self.pet.cd = 1.4
        self.objective = "Giết Vật Tế"

    def dinh_don(self, kieu):
        if self.bat_tu > 0 or self.phase != 'DANH':
            return
        sat = C4G_DON.get(kieu, 15) * (1.25 if self.pet.gd >= 3 else 1.0)
        self.mau = max(0, self.mau - int(round(sat)))
        self.bat_tu = C4_BAT_TU_G
        self.red = 1.0
        self.shake = max(self.shake, .020)
        self.sfx.play('die', .7)
        dx = float(self.pos[0] - self.pet.pos[0])
        dz = float(self.pos[2] - self.pet.pos[2])
        d = math.hypot(dx, dz) or 1.0
        self.pos[0] += dx / d * 1.6
        self.pos[2] += dz / d * 1.6
        if self.mau <= 0:
            self.chet()
        elif self.mau <= C4_MAU_NG // 2 and not self.da_giup:
            self.ong_xuong_giup()

    def ong_xuong_giup(self):
        """Con nua mau: man hinh sang len, mat ong Xuong hien giua man hinh.
        Hoi day mau va chay nhanh hon tu day toi het tran."""
        self.da_giup = True
        self.giup_t = C4_GIUP_LAU
        self.mau = C4_MAU_NG
        self.nhanh = C4_GIUP_CHAY
        self.suc_t = C4_GIUP_SUC
        self.vien_k = 1.0
        self.red = 0.0
        self.sfx.play('holy', 1.0)
        self.sfx.play('chime', .8)
        self.say("Bộ Xương", "Ta sẽ giúp ngươi.", C4_GIUP_LAU)
        if self.pet.state not in ('chet', 'bien'):
            self.pet.doi('cho')

    def ve_tinh_linh(self, screen, W, H, sc, ui, text_out):
        """Duoc ong Xuong giup: rua man hinh sang trang nhu tinh linh bao
        quanh, mat ong Xuong nho o tren cung kem dong ho dem nguoc."""
        v = getattr(self, '_vig', None)
        if v is None or v.get_size() != (W, H):
            v = pygame.Surface((W, H), pygame.SRCALPHA)
            v.fill((255, 248, 226, 0))
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            nx = (xx - W / 2) / (W / 2)
            ny = (yy - H / 2) / (H / 2)
            dd = (nx ** 6 + ny ** 6) ** (1 / 6)
            al = np.clip((dd - .66) / .34, 0, 1) ** 1.6 * 255
            pa = pygame.surfarray.pixels_alpha(v)
            pa[:] = al.T.astype(np.uint8)
            del pa
            self._vig = v
        k = .52 + .10 * math.sin(self.total * 2.5) + .5 * self.vien_k
        if 0 < self.suc_t < 3.0 and math.sin(self.total * 14) < 0:
            k *= .45                               # sap het: nhap nhay bao
        v.set_alpha(int(255 * min(1.0, k)))
        screen.blit(v, (0, 0))
        g = getattr(self, '_tl_surf', None)
        if g is None or g.get_size() != (W, H):
            g = self._tl_surf = pygame.Surface((W, H), pygame.SRCALPHA)
        g.fill((0, 0, 0, 0))
        per = 2 * (W + H)
        for i in range(30):                         # dom tinh linh troi quanh rim
            u = (i / 30 + self.total * (.02 + .01 * (i % 4))) % 1.0
            s_ = u * per
            if s_ < W:
                x, y, nx, ny = s_, 0, 0, 1
            elif s_ < W + H:
                x, y, nx, ny = W, s_ - W, -1, 0
            elif s_ < 2 * W + H:
                x, y, nx, ny = W - (s_ - W - H), H, 0, -1
            else:
                x, y, nx, ny = 0, H - (s_ - 2 * W - H), 1, 0
            vao = (16 + 46 * (.5 + .5 * math.sin(self.total * 1.7 + i * 2.1))) * sc
            x += nx * vao + math.sin(self.total * 3 + i) * 9
            y += ny * vao + math.cos(self.total * 2.6 + i) * 9
            r = (2.5 + 1.8 * (i % 3)) * sc
            a = int(230 * min(1.0, k))
            pygame.draw.circle(g, (255, 236, 180, a // 5), (int(x), int(y)), int(r * 3.2))
            pygame.draw.circle(g, (255, 252, 236, a), (int(x), int(y)), max(1, int(r)))
        screen.blit(g, (0, 0))
        # mat ong Xuong nho, ro, o tren cung + so giay con lai
        pop = 1.0 + .5 * max(0.0, (self.giup_t - (C4_GIUP_LAU - .5)) / .5)
        u = int(H * .085 * pop)
        cx, top = W // 2, int(10 * sc)
        hl = pygame.Surface((u * 3, u * 3), pygame.SRCALPHA)
        for i in range(5):
            pygame.draw.circle(hl, (255, 236, 170, 30), (u * 3 // 2, u * 3 // 2), int(u * (1.4 - i * .16)))
        screen.blit(hl, (cx - u * 3 // 2, top + u // 2 - u * 3 // 2))
        sk = pygame.Surface((u, int(u * 1.12)), pygame.SRCALPHA)
        pygame.draw.rect(sk, (240, 228, 198), (0, 0, u, int(u * .78)))
        pygame.draw.rect(sk, (228, 214, 184), (int(u * .16), int(u * .74), int(u * .68), int(u * .30)))
        for ex in (.16, .58):
            pygame.draw.rect(sk, (12, 10, 12), (int(u * ex), int(u * .26), int(u * .26), int(u * .24)))
            pygame.draw.rect(sk, (255, 214, 120), (int(u * (ex + .08)), int(u * .31), max(2, int(u * .10)), max(2, int(u * .10))))
        pygame.draw.polygon(sk, (12, 10, 12), [(u // 2, int(u * .55)), (int(u * .43), int(u * .67)), (int(u * .57), int(u * .67))])
        for i in range(6):
            pygame.draw.rect(sk, (30, 24, 24), (int(u * (.20 + i * .105)), int(u * .80), max(1, int(u * .02)), int(u * .18)))
        pygame.draw.rect(sk, (60, 48, 40), (0, 0, u, int(u * .78)), max(1, int(u * .03)))
        screen.blit(sk, (cx - u // 2, top))
        if self.suc_t > 0:
            bw = int(u * 2.6)
            by = top + int(u * 1.12) + int(6 * sc)
            pygame.draw.rect(screen, (40, 32, 24), (cx - bw // 2, by, bw, int(6 * sc)))
            pygame.draw.rect(screen, (255, 220, 130), (cx - bw // 2, by,
                             int(bw * self.suc_t / C4_GIUP_SUC), int(6 * sc)))
            so = f"{math.ceil(self.suc_t)}"
            col = (255, 236, 170) if self.suc_t > 3 else (255, 120, 90)
            text_out(screen, ui.f_obj, so, col, cx + u // 2 + int(30 * sc), top + int(u * .30))

    def chet(self):
        """Chet la het van. Khong hoi sinh tai cho nua - main.py se cho lam
        lai ca game tu dau."""
        if self.chet_han:
            return
        self.deaths += 1
        self.chet_han = True
        self.chet_t = 2.2
        self.red = 1.0
        self.sfx.play('trung', 1.0)

    def nap_uu_tien(self, inp):
        """Sung da phu phep thi khong bao gio phai nap: R chi con thay pin."""
        return False

    def sung_dang_cam(self):
        for k in (self.hR, self.hL):
            if k in ('sung', 'sg'):
                return k
        return None

    def nap_dan(self):
        """Dan thi vo han nhung bang dan thi khong: van phai nap.
        Nap mat C4_NAP_LAU giay, trong luc do khong ban duoc phat nao."""
        if self.nap > 0 or not self.co('sung'):
            return False
        if self.dan >= C4_BANG:
            self.toast("Băng đạn đã đầy.")
            return False
        self.nap = C4_NAP_LAU
        self.nap_ting = False
        self.sfx.play('nap_phep', .7)
        return True

    def ban(self):
        """Hai khau da phu phep: dan vo han, khong bao gio phai nap.
        Sung luc bac: bam nhanh bao nhieu ban nhanh bay nhieu.
        Shotgun: mot phat manh, nong to, nhung phai bom lai."""
        k = self.sung_dang_cam()
        if self.ban_cd > 0 or k is None:
            return
        sg = k == 'sg'
        self.ban_cd = C4_SG_CD if sg else C4_BAN_CD_BAC
        self.recoil = 1.6 if sg else 1.0
        self.muzzle = .09 if sg else .07
        self.sfx.play('shotgun' if sg else 'ban', .9 if sg else .8)
        if sg:
            self.shake = max(self.shake, .010)
        P = self.pet
        if P.state in ('chet', 'an', 'bien', 'cho') or self.phase != 'DANH':
            return
        f = self.forward()
        e = self.eye_pos()
        c_ = P.tam()
        d = np.array([c_[0] - e[0], c_[1] - e[1], c_[2] - e[2]], np.float32)
        dist = float(np.linalg.norm(d))
        if dist < .3:
            return
        d /= dist
        cham = float(f[0] * d[0] + f[1] * d[1] + f[2] * d[2])
        lech = dist * math.sqrt(max(0.0, 1.0 - cham * cham))
        rong = (1.6 if sg else 1.05) + (.35 if P.gd >= 3 else 0.0)
        if cham > 0 and lech < rong and (not sg or dist < 18):
            yeu = P.dang_yeu
            if P.banh(C4G_SAT_SG if sg else C4G_SAT_LUC):
                self.pet_chet()
            self.sfx.play('trung', .9 if yeu else .45)
            if yeu:
                self.flash = max(self.flash, .12)

    def pet_chet(self):
        self.phase = 'TAN'
        self.tan_t = 0.0
        self.objective = ""
        self.vong.visible = False
        self.vong_quat.visible = False
        for nd in self.vach:
            nd.visible = False
        self.vong_light.intensity = 0.0
        self.giup_t = 0.0
        self.sfx.play('ru', 1.0)
        self.sfx.play('rumble', 1.0)
        self.shake = .028

    def ra_khoa(self):
        """Chay het chi con dong tro, qua tim con dap yeu, la gan va chia khoa."""
        self.khoa_ra = True
        px_, pz_ = float(self.pet.pos[0]), float(self.pet.pos[2])
        self.tim_nd.visible = True
        self.tim_nd.pos[:] = (px_ + .45, .30, pz_ + .15)
        self.gan_nd.visible = True
        self.gan_nd.pos[:] = (px_ - .45, .24, pz_ + .05)
        self.gan_nd.Rm = (rot_y(.6) * 2.4).astype(np.float32)
        n = self.W.N['khoa']
        n.visible = True
        n.pos[:] = (self.pet.pos[0], .55, self.pet.pos[2])
        self.khoa_light.pos[:] = (self.pet.pos[0], .9, self.pet.pos[2])
        self.khoa_light.intensity = 2.0
        self.sfx.play('chime', 1.0)
        self.objective = "Nhặt chìa khoá"

    def nhat_khoa(self):
        self.inv['khoa'] = True
        self.W.N['khoa'].visible = False
        self.khoa_light.intensity = 0.0
        self.sfx.play('chime', .9)
        self.toast("Chìa khoá.", 3.0)
        self.say("", "Thì ra đây là tim với gan của con vật bị moi ra, rồi đặt "
                     "lên bàn thờ trong kí ức của cô gái kia.", 6.5, .6)
        self.objective = "Bước qua cánh cổng mới"
        self.W.N['sang_moi'].visible = True
        self.sfx.play('holy', .8)

    # ------------------------------------------------------------ cap nhat
    def look(self, rel):
        self.yaw -= rel[0] * C4_MOUSE_SENS
        self.pitch = max(-1.35, min(1.35, self.pitch - rel[1] * C4_MOUSE_SENS))

    def ngoanh(self, at, dt, toc=1.5):
        dx = float(at[0]) - float(self.pos[0])
        dz = float(at[2]) - float(self.pos[2])
        dy = float(at[1]) - float(self.pos[1] + self.eye_h)
        d = math.hypot(dx, dz)
        if d < .05:
            return
        wy = math.atan2(-dx, -dz)
        wp = math.atan2(dy, d)
        k = min(1.0, dt * toc)
        self.yaw += ((wy - self.yaw + math.pi) % (2 * math.pi) - math.pi) * k
        self.pitch += (wp - self.pitch) * k

    def hud(self):
        return []

    def snapshot(self):
        d = dict(self.inv)
        d['torch_batt'] = float(self.torch_batt)
        return {'stage': 'pet', 'inv': d, 'deaths': int(self.deaths)}

    def restore(self, snap):
        snap = snap or {}
        inv = snap.get('inv') or {}
        for k in self.inv:
            if k in inv:
                self.inv[k] = inv[k]
        self.torch_batt = float(inv.get('torch_batt', self.torch_batt))
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['sung_phep'] else None
        self.deaths = int(snap.get('deaths', 0))
        if self.inv['sung_phep'] and self.phase == 'PHEP':   # da xem canh phu phep roi
            self.inv['sg'] = True
            self.vao_duong()

    def interact(self, pressed):
        if self.phase == 'PHEP':          # canh vong ma phap tu lo dong nhac
            return
        self.prompt = ""
        if self.dlg:
            return
        px, pz = float(self.pos[0]), float(self.pos[2])
        if False:
            pass
        elif self.phase == 'TAN' and self.khoa_ra and not self.inv['khoa']:
            k = self.W.N['khoa']
            if math.hypot(px - k.pos[0], pz - k.pos[2]) < 2.0:
                self.prompt = "[E]  Nhặt chìa khoá"
                if pressed:
                    self.nhat_khoa()
        elif self.phase == 'TAN' and self.inv['khoa']:
            gz = C4_SAN_CZ + C4_SAN_R - 2.0
            if math.hypot(px - C4_SAN_CX, pz - gz) < 2.6:
                self.prompt = "[E]  Mở cổng bằng chìa khoá"
                if pressed:
                    self.phase = 'END'
                    self.objective = ""
                    self.sfx.play('holy', 1.0)

    def update(self, dt, inp):
        dt = min(dt, 0.05)
        self.events = []
        inp = dict(inp)
        inp.setdefault('click', inp.get('shoot', False))
        inp.setdefault('hold', False)
        inp.setdefault('hold_click', False)
        self.total += dt
        self.t += dt
        if self.chet_han:                 # dang dien canh chet, roi het van
            self.chet_t -= dt
            self.red = max(.35, self.red)
            if self.chet_t <= 0:
                self.done = True
            return
        self.talk = max(0.0, self.talk - dt)
        W = self.W
        px, pz = float(self.pos[0]), float(self.pos[2])

        if self.phase == 'END':
            self.white = min(1.0, self.white + dt * .5)
            if self.white >= 1.0 and (inp['interact'] or inp['click']):
                self.done = True
                self.next_chapter = True
            return
        self.fade = max(0.0, self.fade - dt * 1.2)
        self.white = max(0.0, self.white - dt * .55)

        locked = (self.dlg is not None or self.phase in ('NUOT', 'PHEP'))
        if not locked:
            self.look(inp['look'])
        self.nhip_nhai()
        vua_bam = False
        if self.dlg:
            if inp['interact'] or inp['click']:
                self.advance_dialog()
                vua_bam = True

        # --- bo xuong
        if self.phase == 'PHEP':
            ip = dict(inp)
            if vua_bam:
                ip['interact'] = ip['click'] = False
            self.phep_tick(dt, ip)
        elif self.phase == 'DUONG':
            di = (0.9, min(C4_DU_HET, pz + 4.0)) if pz > self.skel_root[2] - 6 \
                else None
            self.sync_skeleton(dt, di)
            if pz > C4_DU_HET - 1.5:
                self.vao_san()
        elif self.phase == 'NUOT':
            self.nuot_tick(dt, px, pz)

        # --- di chuyen
        mx, mz = inp['move']
        if locked:
            mx = mz = 0
        self.crouch = bool(inp['crouch']) and not locked
        run = bool(inp['sprint']) and not self.crouch and mz > 0
        spd = C4_SPD_CROUCH if self.crouch else (C4_SPD_RUN if run else C4_SPD_WALK)
        spd *= self.nhanh
        moving = bool(mx or mz)
        if moving:
            n = math.hypot(mx, mz)
            mx, mz = mx / n, mz / n
            fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
            rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
            vx = (fx * mz + rx * mx) * spd * dt
            vz = (fz * mz + rz * mx) * spd * dt
            if not W.blocked(self.pos[0] + vx, self.pos[2], self.pos[1]):
                self.pos[0] += vx
            if not W.blocked(self.pos[0], self.pos[2] + vz, self.pos[1]):
                self.pos[2] += vz
            self.bob = min(1.0, self.bob + dt * 5)
            self.step_t += dt * (1.9 if run else (.55 if self.crouch else 1.0))
        else:
            self.bob *= .90
        tgt = C4_EYE_CROUCH if self.crouch else C4_EYE_STAND
        if self.eye_ep is not None:           # canh vang ra: nam duoi dat
            tgt = self.eye_ep
        self.eye_h += (tgt - self.eye_h) * min(1.0, dt * 12)
        if inp['jump'] and not locked:
            self.jump_buf = C4_JUMP_BUF
        self.jump_buf = max(0.0, self.jump_buf - dt)
        self.coyote = max(0.0, self.coyote - dt)
        if self.jump_buf > 0 and self.coyote > 0:
            self.vel_y = C4_JUMP_V
            self.on_ground = False
            self.coyote = self.jump_buf = 0.0
            self.sfx.play('jump', .5)
        self.vel_y -= C4_GRAV * dt
        self.pos[1] += self.vel_y * dt
        g = W.ground_at(float(self.pos[0]), float(self.pos[2]), float(self.pos[1]))
        if self.pos[1] <= g + .001 and self.vel_y <= 0:
            self.pos[1] = g
            self.vel_y = 0.0
            self.on_ground = True
            self.coyote = C4_COYOTE
        else:
            self.on_ground = False
        self.step_cd -= dt
        if moving and self.on_ground and self.step_cd <= 0 and not self.crouch:
            self.step_cd = .33 if run else .55
            self.sfx.play('step', .8 if run else .5)
        px, pz = float(self.pos[0]), float(self.pos[2])

        # --- do cam, den pin, sung
        if not locked:
            if inp.get('swap'):
                self.swap_hands()
            if inp.get('slot'):
                self.doi_tay('R', slot=inp['slot'])
            elif inp.get('scroll'):
                self.doi_tay('R', d=1 if inp['scroll'] > 0 else -1)
            if inp.get('hand_l'):
                self.doi_tay('L', d=1)
        self.recoil = max(0.0, self.recoil - dt * 7.0)
        self.muzzle = max(0.0, self.muzzle - dt)
        self.ban_cd = max(0.0, self.ban_cd - dt)
        self.bat_tu = max(0.0, self.bat_tu - dt)
        if self.nap > 0:
            self.nap = max(0.0, self.nap - dt)
            if not self.nap_ting and self.nap < C4_NAP_LAU * .45:
                self.nap_ting = True
                self.sfx.play('nap_len', .55)
            if self.nap <= 0:
                self.dan = C4_BANG
                self.sfx.play('chime', .35)
                self.toast(f"Băng đạn đầy lại. {C4_BANG} viên.")
        elif inp.get('reload') and not locked and self.sung_dang_cam() \
                and self.torch_batt >= 30:
            self.toast("Súng đã phù phép, không cần nạp đạn.")
        if self.note and self.total > self.note_t:
            self.note = ""
        if self.co('den'):
            if inp.get('torch') and not locked:
                if self.torch_batt > 0:
                    self.torch_on = not self.torch_on
                else:
                    self.toast("Đèn hết pin.")
            if inp.get('battery') and not locked and self.inv['batt'] > 0 \
                    and self.torch_batt < 30 and not self.nap_uu_tien(inp):
                self.inv['batt'] -= 1
                self.torch_batt = 210.0
                self.toast("Đã thay pin mới.")
            if self.torch_on:
                self.torch_batt = max(0.0, self.torch_batt - dt)
                if self.torch_batt <= 0:
                    self.torch_on = False
        else:
            self.torch_on = False
        if (inp.get('shoot') or inp.get('hold_click')) and not locked:
            self.ban()
        self.interact(bool(inp['interact']) and not self.dlg and not locked)

        # --- danh nhau
        P = self.pet
        if self.giup_t > 0:
            self.giup_t = max(0.0, self.giup_t - dt)
            if self.giup_t <= 0 and P.state == 'cho':
                P.cd = 1.0
                P.doi('ngam')
        self.vien_k = max(0.0, self.vien_k - dt * .5)
        self.mau_man = max(0.0, self.mau_man - dt * .32)
        if self.suc_t > 0 and self.phase == 'DANH':
            self.suc_t = max(0.0, self.suc_t - dt)
            if self.suc_t <= 0:
                self.nhanh = 1.0
                self.toast("Sức mạnh của ông Xương đã tan.", 2.6)
                self.sfx.play('tat', .7)
        if self.phase in ('DANH', 'TAN'):
            self.vun_tick(dt)
        if P.so_giat != self._sg:                 # no vua tu giat dut mot khuc
            self._sg = P.so_giat
            self.red = max(self.red, .55)
            self.shake = max(self.shake, .035)
            self.mau_man = max(self.mau_man, .45)
        if self.phase == 'DANH':
            trung = P.update(dt, px, pz, self.events)
            if trung:
                self.dinh_don(trung)
            tm = P.tam()                                # khong di xuyen qua no
            if math.hypot(px - tm[0], pz - tm[2]) < 1.7 and P.y < .5:
                dx, dz = px - tm[0], pz - tm[2]
                dd = math.hypot(dx, dz) or 1.0
                nx, nz = tm[0] + dx / dd * 1.7, tm[2] + dz / dd * 1.7
                if not self.W.blocked(nx, nz, self.pos[1]):
                    self.pos[0], self.pos[2] = nx, nz
            nhay = .55 + .45 * math.sin(self.total * 18)
            self.vong.visible = P.state in ('vo_bao', 'vo') and P.dich is not None
            if self.vong.visible:
                self.vong.pos[:] = (P.dich[0], 0.0, P.dich[1])
                self.vong.E[:] = 1.6 + 2.2 * nhay
                self.vong_light.pos[:] = (P.dich[0], .8, P.dich[1])
                self.vong_light.intensity = 1.4 + 1.4 * nhay
            else:
                self.vong_light.intensity = 0.0
            self.vong_quat.visible = P.state == 'quat_bao'
            if self.vong_quat.visible:
                self.vong_quat.pos[:] = (P.pos[0], 0.0, P.pos[2])
                self.vong_quat.E[:] = 1.4 + 2.4 * nhay * P.quat_k
            for i, nd in enumerate(self.vach):
                hien = P.state in ('dam_bao', 'dam') and i < len(P.huong_dam)
                nd.visible = hien
                if hien:
                    ox, oz, hx, hz = P.huong_dam[i]
                    nd.pos[:] = (ox, 0.0, oz)
                    nd.Rm = (rot_y(math.atan2(hx, hz))
                             @ np.diag([C4G_DAM_RONG, 1.0, C4G_DAM_DAI])).astype(np.float32)
                    nd.bc = np.array([hx, 0, hz], np.float32) * C4G_DAM_DAI * .5
                    nd.br = C4G_DAM_DAI * .5 + 1
                    nd.E[:] = 1.2 + 2.0 * nhay
            self.dread = max(0.0, min(1.0, 1.0 - P.dist((px, pz)) / 14.0))
        elif self.phase == 'TAN':
            self.tan_t += dt
            P.update(dt, px, pz, self.events)
            k = max(0.0, min(1.0, (self.tan_t - .8) / C4G_TAN))
            if self.tan_t > .8 and not getattr(self, '_chay', False):
                self._chay = True
                self.sfx.play('rumble', .8)
                self.sfx.play('no', .45)
            P.tan = k
            P.sync()
            for nd, _ in P.vang:                   # manh xac rai rac cung chay theo
                nd.visible = k < .7
            self.bui.visible = .0 < k < 1.0 or (self.tan_t < C4G_TAN + 2.0 and k > 0)
            self.bui.pos[:] = (P.pos[0], .2 + self.tan_t * .35, P.pos[2])
            self.bui.yaw = self.tan_t * .9
            self.tro.visible = k > 0
            self.tro.pos[:] = (P.pos[0], 0.0, P.pos[2])
            self.tro.Rm = (np.diag([1.0, max(.05, k), 1.0])).astype(np.float32)
            self.pet_light.pos[:] = (P.pos[0], .8, P.pos[2])
            self.pet_light.intensity = 2.2 * (1 - k) * (.8 + .2 * math.sin(self.total * 20)) + .4
            if k >= 1.0 and not self.khoa_ra:
                P.hide()
                self.ra_khoa()
            if self.tim_nd.visible:                # tim con dap thoi thop
                b = 2.4 * (1 + .10 * max(0.0, math.sin(self.total * 5.5)) ** 8)
                self.tim_nd.Rm = (rot_y(-.4) * b).astype(np.float32)
            if self.khoa_ra:
                n = W.N['khoa']
                n.pos[1] = .55 + .07 * math.sin(self.total * 2.2)
                n.yaw = self.total * 1.1
                if self.cong_y < 0.0:      # cong moi moc len tu duoi dat
                    self.cong_y = min(0.0, self.cong_y + dt * 2.2)
                    W.N['cong_moi'].pos[1] = self.cong_y
                    W.N['sang_moi'].pos[1] = self.cong_y
                    if self.cong_y > -5.9:
                        self.shake = max(self.shake, .006)

        # --- hieu ung + nhac
        if P.state not in ('chet', 'an') and self.zone == 'san':
            self.pet_light.pos[:] = P.tam() + np.array([0, -.6, 0], np.float32)
            self.pet_light.intensity = (2.4 if P.dang_yeu else .9) \
                + .25 * math.sin(self.total * 5)
        elif self.phase != 'TAN':
            self.pet_light.intensity = 0.0
        self.flash = max(0.0, self.flash - dt * 1.6)
        self.red = max(0.0, self.red - dt * .9)
        self.shake = max(0.0, self.shake - dt * .012)
        for (Lp, base, ph) in W.lamps:
            if Lp.intensity > 0:
                Lp.intensity = base * (1 + .07 * math.sin(self.total * 6 + ph))
        cang = self.dread if self.phase == 'DANH' else (
            .5 if self.phase in ('NUOT', 'TAN') else 0.0)
        vol = float(self.opt.get('volume', 1.0))
        if abs(vol - self._am[0]) > .02 or abs(cang - self._am[1]) > .04:
            self._am = (vol, cang)
            self.sfx.dat_am(vol, cang)
        for (k, v) in self.events:
            self.sfx.play(k, v)
        if self.sub and self.total > self.sub[2]:
            self.sub = None

    # ------------------------------------------------------------ ve
    def eye_pos(self):
        e = self.pos.copy()
        e[1] += self.eye_h
        if self.on_ground:
            e[1] += math.sin(self.step_t * 9.0) * .022 * self.bob
        return e

    def forward(self):
        cp = math.cos(self.pitch)
        return np.array([-math.sin(self.yaw) * cp, math.sin(self.pitch),
                         -math.cos(self.yaw) * cp], np.float32)

    def sync_hands(self, eye):
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        b = self.bob
        bx = math.sin(self.step_t * 9.0) * .013 * b
        by = -abs(math.cos(self.step_t * 9.0)) * .011 * b + .042
        if not self.on_ground:
            by -= .02
        base = eye + R @ np.array([bx, by, 0.0], np.float32)
        gun = eye + R @ np.array([bx, by - self.recoil * .012,
                                  self.recoil * .075], np.float32)
        key = self.sung_dang_cam()
        side = -1 if (key and self.hL == key) else 1
        if key and getattr(self, '_vm_key', None) != (key, side):
            self._vm_key = (key, side)
            if key == 'sg':
                self.vmGun.__init__(c4_vm_sg_phep(side))
                self.vmFlash.__init__(dn_vm_sg_chop(side))
            else:
                self.vmGun.__init__(c4_vm_luc_bac(side))
                self.vmFlash.__init__(vm_muzzle(side))
        canh = self.phase == 'PHEP'
        self.vmGun.visible = bool(key) and not canh
        self.vmFlash.visible = bool(key) and self.muzzle > 0 and not canh
        self.vmBang.visible = False
        self.vmHand.visible = not key and not canh
        for nd in self.vms:
            if nd in (self.vmGun, self.vmFlash):
                nd.pos = gun
            elif nd is self.vmDua:
                nd.pos = base + R @ np.array([0, 0, -.12 * self.dua_k], np.float32)
            else:
                nd.pos = base
            nd.yaw = self.yaw
            nd.pitch = self.pitch

    def pick_nodes(self, eye, fwd):
        out = []
        ex, ey, ez = float(eye[0]), float(eye[1]), float(eye[2])
        fx, fy, fz = float(fwd[0]), float(fwd[1]), float(fwd[2])
        khu = self.zone
        for lst, xa in ((self.W.nodes, C4_CULL), (self.W.always, C4_CULL_XA)):
            for n in lst:
                if not n.visible or len(n.V) == 0 or getattr(n, 'zone', 'san') != khu:
                    continue
                cx = float(n.pos[0] + n.bc[0]) - ex
                cy = float(n.pos[1] + n.bc[1]) - ey
                cz = float(n.pos[2] + n.bc[2]) - ez
                d2 = cx * cx + cz * cz
                br = n.br
                if d2 > (xa + br) ** 2:
                    continue
                dist = math.sqrt(d2 + cy * cy)
                if (cx * fx + cy * fy + cz * fz) < dist * .58 - 1.25 * br - .5:
                    continue
                out.append(n)
        return out

    def lights(self, eye):
        px, pz = float(self.pos[0]), float(self.pos[2])
        near = sorted(self.W.lamps,
                      key=lambda t: (t[0].pos[0] - px) ** 2 + (t[0].pos[2] - pz) ** 2)[:4]
        out = [t[0] for t in near if t[0].intensity > 0]
        f = self.forward()
        if self.co('den') and self.torch_on and self.torch_batt > 0:
            w = max(.25, min(1.0, self.torch_batt / 25.0))
            self.torch_light.intensity = 1.72 * w
            self.torch_light.aim(eye + f * .15, f)
            out.append(self.torch_light)
        if self.muzzle > 0:
            self.flash_gun.pos = eye + f * .6
            self.flash_gun.intensity = 8.0 * (self.muzzle / .07)
            out.append(self.flash_gun)
        if self.holy_light.intensity > .01 and not self.skel_gone:
            out.append(self.holy_light)
        for L in (self.pet_light, self.vong_light, self.khoa_light, self.phep_light):
            if L.intensity > .01:
                out.append(L)
        return out

    def frame(self):
        eye = self.eye_pos()
        self.sync_hands(eye)
        fwd = self.forward()
        nodes = self.pick_nodes(eye, fwd) + [n for n in self.vms if n.visible]
        yaw, pitch = self.yaw, self.pitch
        if self.shake:
            yaw += math.sin(self.total * 51) * self.shake
            pitch += math.sin(self.total * 43) * self.shake
        amb = {'duong': C4_DU_AMB}.get(self.zone, C4_SAN_AMB)
        k = self.flash * 46
        if k:
            amb = (amb[0] + k, amb[1] + k, amb[2] + k * 1.2)
        fog = C4_FOG_SAN if self.zone == 'san' else C4_FOG
        if not self.opt.get('fog', True):
            fog = (0.012, fog[1])
        return self.R.render(nodes, eye, yaw, pitch, self.lights(eye),
                             ambient=amb, fog=fog, grain=1.8)

    # ------------------------------------------------------------ giao dien
    def draw_hud(self, screen, ui, text_out, wrap):
        W, H = screen.get_size()
        sc = H / 720.0
        if self.dread > .02 and hasattr(ui, 'dread'):
            ui.dread.set_alpha(int(200 * self.dread))
            screen.blit(ui.dread, (0, 0))
        ui.ve_tam_ngam(screen, self.sung_dang_cam() is not None)
        if self.objective:
            ui.ve_muc_tieu(screen, self.objective)
        if self.mau_man > 0.01:                  # mau toe len man hinh
            g = pygame.Surface((W, H), pygame.SRCALPHA)
            rng = random.Random(77)
            a = int(215 * min(1.0, self.mau_man * 1.3))
            for i in range(18):
                x, y = rng.uniform(0, W), rng.uniform(0, H * .85)
                r = rng.uniform(10, 48) * sc
                pygame.draw.circle(g, (110, 0, 6, a), (int(x), int(y)), int(r))
                for k in range(3):
                    pygame.draw.circle(g, (130, 4, 10, a), (int(x + rng.uniform(-2, 2) * r),
                                       int(y + rng.uniform(-2, 2) * r)), int(r * rng.uniform(.15, .35)))
                dai = r * rng.uniform(1.0, 3.5) * (1.6 - self.mau_man)
                pygame.draw.rect(g, (100, 0, 6, a), (int(x - r * .18), int(y), max(2, int(r * .36)), int(dai)))
            screen.blit(g, (0, 0))
        if (self.suc_t > 0 or self.giup_t > 0) and self.phase == 'DANH':
            self.ve_tinh_linh(screen, W, H, sc, ui, text_out)
        # --- mau nguoi choi
        if self.phase in ('DANH', 'TAN'):
            bw, bh = int(230 * sc), int(14 * sc)
            bx, by = int(24 * sc), int(56 * sc)
            pygame.draw.rect(screen, (40, 16, 20), (bx, by, bw, bh))
            k = max(0.0, self.mau / C4_MAU_NG)
            col = (226, 54, 46) if self.suc_t <= 0 else (236, 206, 120)
            pygame.draw.rect(screen, col, (bx, by, int(bw * k), bh))
            pygame.draw.rect(screen, (20, 16, 18), (bx, by, bw, bh), 2)
            text_out(screen, ui.f_small, f"MÁU  {self.mau}", (220, 200, 190),
                     bx + int(40 * sc), by - int(14 * sc))
        # --- thanh mau Vat Te
        P = self.pet
        if self.phase == 'DANH' and P.hp > 0:
            bw, bh = int(W * .46), int(16 * sc)
            dy = int(H * .11) if (self.suc_t > 0 or self.giup_t > 0) else 0
            bx, by = W // 2 - bw // 2, int(H * .055) + dy
            s = pygame.Surface((bw, bh), pygame.SRCALPHA)
            s.fill((0, 0, 0, 150))
            screen.blit(s, (bx, by))
            k = max(0.0, P.hp / C4G_HP)
            pygame.draw.rect(screen, (170, 26, 30) if P.state != 'bien' else (120, 112, 110),
                             (bx, by, int(bw * k), bh))
            for m_ in (C4G_P2, C4G_P3):
                pygame.draw.line(screen, (30, 10, 12), (bx + int(bw * m_), by), (bx + int(bw * m_), by + bh), 2)
            pygame.draw.rect(screen, (206, 196, 180), (bx, by, bw, bh), 2)
            text_out(screen, ui.f_small, "VẬT TẾ", (210, 190, 180),
                     W // 2, by - int(22 * sc))
            goi = None
            if P.state == 'bien':
                goi = ("NÓ ĐANG TỰ XÉ XÁC MÌNH — ĐẠN KHÔNG XI NHÊ", (200, 190, 186))
            elif P.state in ('vo_bao', 'vo'):
                goi = ("NÓ SẮP VỒ — RA KHỎI VÒNG ĐỎ", (255, 80, 56))
            elif P.state == 'quat_bao':
                goi = ("XÚC TU SẮP QUÉT — LÙI RA XA", (255, 120, 60))
            elif P.state == 'dam_bao':
                goi = ("NÉ KHỎI VỆT ĐỎ", (255, 80, 56))
            elif P.state == 'cao_bao':
                goi = ("NÓ SẮP CÀO", (255, 196, 70))
            elif P.state == 'ngua':
                goi = ("BẮN VÀO CÁI LỖ Ở BỤNG NÓ", (255, 230, 120))
            elif P.state == 'ket':
                goi = ("XÚC TU BỊ KẸT — BẮN NGAY", (255, 230, 120))
            if goi:
                text_out(screen, ui.f_obj, goi[0], goi[1],
                         W // 2 + random.randint(-1, 1), int(H * .15) + dy)
        if self.prompt and not self.dlg:
            ui.ve_nhac(screen, self.prompt)
        entry = None
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            entry = (who, txt, True)
        elif self.sub and self.total >= self.sub[3]:
            entry = (self.sub[0], self.sub[1], False)
        if entry:
            txt = entry[1]
            if '{CHU}' in txt:                     # than chu: ki tu loang ngoang chay lien tuc
                r = random.Random(int(self.total * 13.0))
                txt = " ".join("".join(r.choice(GLYPH_CONG) for _ in range(r.randint(3, 6)))
                               for _ in range(4))
            ui.ve_thoai(screen, entry[0], txt, cho_bam=entry[2])
        bits = []
        k_sung = self.sung_dang_cam()
        if k_sung:
            bits.append(f"{self.TEN_DO[k_sung]}  ·  đạn ∞")
        if self.co('den'):
            bits.append(f"Đèn {'BẬT' if self.torch_on else 'tắt'} · "
                        f"pin {max(0, int(self.torch_batt / 210 * 100))}%"
                        f" · dự phòng {self.inv['batt']}")
        if self.deaths:
            bits.append(f"Số lần chết: {self.deaths}")
        ui.ve_goc(screen, bits)
        ui.ve_thanh_do(screen, *self.thanh_do())
        if self.note:
            ui.ve_ghi_chu(screen, self.note)
        if self.red > .001 and hasattr(ui, 'red'):
            ui.red.set_alpha(int(225 * min(1.0, self.red)))
            screen.blit(ui.red, (0, 0))
        if self.fade > 0:
            s = pygame.Surface((W, H))
            s.fill((0, 0, 0))
            s.set_alpha(int(255 * min(1.0, self.fade)))
            screen.blit(s, (0, 0))
        if self.white > 0:
            s = pygame.Surface((W, H))
            s.fill((244, 246, 255))
            s.set_alpha(int(255 * min(1.0, self.white)))
            screen.blit(s, (0, 0))
        if self.phase == 'END' and self.white >= 1.0:
            if hasattr(ui, 'chu_mau'):
                ui.chu_mau(screen, text_out, "CHƯA BỎ CUỘC SAO?")
            else:
                text_out(screen, ui.f_big, "CHƯA BỎ CUỘC SAO?", (158, 10, 14),
                         W // 2, int(H * .40))
            text_out(screen, ui.f_small, f"Số lần chết: {self.deaths}",
                     (96, 90, 96), W // 2, int(H * .62))
            text_out(screen, ui.f_small, "Nhấn E để đi tiếp", (110, 104, 110),
                     W // 2, int(H * .70))


# =============================================================================
# 10. CHUONG 5    - ban tay tu phia sau
# =============================================================================

# ---------------------------------------------------------------- nguoi choi
C5_GRAV, C5_JUMP_V = 17.0, 6.6
C5_SPD_CROUCH, C5_SPD_WALK, C5_SPD_RUN = 1.30, 2.60, 4.40
C5_EYE_STAND, C5_EYE_CROUCH = 1.66, 1.02
C5_COYOTE, C5_JUMP_BUF = 0.16, 0.18
C5_MOUSE_SENS = 0.0026
C5_CULL = 22.0
C5_CULL_XA = 60.0

# ---------------------------------------------------------------- con duong
# Duong do chuong 5 dung y het chuong 1 (vuc + cau da), cung cho voi chuong 4:
# bo xuat phat z 40..48, cau 48..70, bo ben kia 70..74.5
C5_DU_DZ = 53.0
C5_DU_Z0, C5_DU_Z1 = 40.0, 74.5
C5_DU_W = 4.6
C5_SPAWN = (0.0, 43.0)
C5_NHAC_Z = 60.5                 # qua giua cau mot ti (giua la 59) thi bi nhac
C5_LORD_Z = 47.0                 # Chua Quy dung o phia sau, tren bo xuat phat
C5_LORD_X = 0.0

C5_DU_AMB = (30, 16, 18)
C5_FOG = (0.055, (16, 12, 16))
C5_DO_DUONG = (104, 34, 36)
C5_DO_DUONG2 = (84, 26, 30)
C5_DA_XAM = (74, 70, 82)

# ---------------------------------------------------------------- Chua Quy
C5_TL = 2.06                     # mo hinh cao 4,62 don vi -> Chua Quy cao 9,5 m
C5_QUY_DA = (38, 26, 34)
C5_QUY_DA_D = (25, 17, 24)
C5_QUY_GAN = (96, 24, 30)
C5_QUY_SUNG = (214, 204, 182)
C5_QUY_MAT = (255, 72, 36)

# ---------------------------------------------------------------- hoi tuong
C5_H1 = (0.0, 300.0)             # phong ngu: me ve bua
C5_H2 = (0.0, 340.0)             # ngoai duong: bo bi xe tong
C5_H3 = (0.0, 380.0)             # trong nha: me deo vang
C5_HOI_AMB = (34, 30, 36)
C5_BUA_T18 = 6.45                # giay thu may thi so 18 noi len khoi vong bua
C5_BUA_KHOI = 8.30               # giay thu may thi khoi do bat dau boc len
C5_BUA_HET = 11.90               # giay thu may thi het canh phong ngu
C5_XE_X0 = 22.2                  # xe xuat phat o dau
C5_XE_T0 = 0.90                  # bao gio thi no bat dau chay
C5_XE_V = 9.0                    # chay bao nhieu met mot giay
C5_TONG_T = 3.30                 # dung giay nay thi no toi dung cho bo
C5_FOG_HOI = (0.020, (12, 10, 14))

C5_BANG = 12
C5_NAP_LAU = 1.15


# phong ngu that - khu rieng, cach xa het cac khu khac
C5_THAT = (0.0, 440.0)
C5_THAT_AMB = (40, 42, 52)
C5_FOG_THAT = (0.014, (22, 24, 32))

# --- gap Chua Quy tren duong -------------------------------------------------
# Han KHONG nhac nguoi choi len nua. Han hien len o phia sau, nguoi choi quay
# dau lai, hai ben noi chuyen tu dau den cuoi.
C5_SAU_Z = C5_LORD_Z             # han dung o day, nguoi choi di qua roi
C5_QUAY_LAU = 1.9                # quay dau lai mat bao lau

# --- SAN DAU ---------------------------------------------------------------
# Phang tap, den nhit, trong khong. Co tinh de trong: danh nhau ma con cay co
# nha cua thi may yeu tut fps ngay, ma trong boi canh nay trong khong lai dung
# - khong biet dang dung o dau, chi thay doi mat con Quy Tuong.
C5_SAN_X, C5_SAN_Z = 0.0, 900.0
C5_SAN_R = 110.0                 # ra khoi vong nay thi bi keo lai
# San lay dung tong do cua con duong do cho do toi, chu khong den thui nua.
C5_SAN_DA = (122, 52, 38)        # da do am, cung tong voi con duong do
C5_SAN_SAM = (92, 34, 30)
C5_SAN_AMB = (140, 84, 66)       # sang han: de den thui thi khong thay gi
C5_FOG_SAN = (0.016, (96, 44, 36))

# --- nguoi choi trong tran danh
C5_HP = 100
C5_BAT_TU = 0.70 # vua trung thi mien thuong bay lau
C5_SPD_DANH = 6.40               # han tang toc cho nguoi choi cho kich tinh
# --- goc nhin thu ba, chi dung trong tran danh
# May quay xoay quanh nguoi choi nhu trong Roblox: lan chuot de keo xa keo gan,
# va vi tri thi duoi theo chu khong bat vit cung vao lung.
C5_TPS_XA = 3.90                 # khoang cach mac dinh
C5_TPS_GAN, C5_TPS_XA_NHAT = 2.10, 11.0   # lan chuot keo duoc trong khoang nay
C5_TPS_BUOC = 0.85               # moi nac lan chuot doi bao nhieu met
C5_TPS_CAO = 1.42                # nhac len bao nhieu so voi tam mat
C5_TPS_NGANG = 0.45              # lech sang vai phai mot chut cho do che tam
C5_TPS_MEM = 11.0                # may quay duoi theo nhanh cham the nao
C5_TPS_MEM_XOAY = 16.0           # keo xa keo gan thi muot hon mot chut
C5_PHASE_TPS = ('DOI', 'DANH', 'NGA', 'THANG', 'QUY2', 'NGHI', 'NGANG',
                'HOIG', 'BIEN', 'DIBO', 'MOCONG', 'PHONGAN')

C5_NGA_LAU = 1.55                # bi hat nga thi nam duoi dat bao lau
C5_NGA_BAY = 7.0                 # bay ra xa bao nhieu met

# --- ba mon do nhat duoc, han bien doi lai
C5_SOT_VIEN = 6                  # sung sot: moi phat bay ra may manh
C5_SOT_DON = 2                   # moi manh tru bao nhieu mau
C5_SOT_XA = 12.0                 # qua xa thi manh khong con an
C5_SOT_GOC = 0.09                # chum manh toe rong bao nhieu radian
C5_SOT_TRUNG = 1.25              # moi manh lech bay nhieu met van tinh la trung
#   Hai so nay phai rong hon hoi so voi luc con nhin tu goc nhin thu nhat:
#   tia ban gio tinh tu MAY QUAY, lui sau lung 4,15 m, nen cung mot do lech
#   tay thi diem roi lech xa han.
C5_SOT_BANG = 6
C5_SOT_NAP = 1.90
C5_KIEM_DON = 6                  # mot nhat kiem tru bao nhieu
C5_KIEM_XA = 2.70
C5_KIEM_GOC = 0.95
C5_KIEM_LAU = 0.40

# --- QUY TUONG (con binh linh han trieu ra) --------------------------------
C5_T_MAU = 100
C5_T_CAO = 2.16                  # cao hon nguoi choi mot ti
C5_T_V = 3.45                    # luc di thuong
C5_T_GAN = 2.3                   # dung cach nguoi choi bao nhieu thi thoi
C5_T_LAO_V = 12.5                # luc lao toi
C5_T_LAO_BAO = 0.90              # giuong kiem bao truoc bao lau
C5_T_LAO_LAU = 0.60
C5_T_LAO_DON = 12 
C5_T_LAO_R = 2.6
C5_T_CHO_LAO = (3.6, 5.2) # bao lau lao mot lan

C5_T_CONG_SO = 4                 # may cai cong ma phap sau lung
C5_T_CONG_BAO = 1.05             # cong mo ra bao lau roi moi ban
C5_T_CONG_DON = 6 
C5_T_KIEM_V = 16.0               # thanh kiem bay nhanh bao nhieu
C5_T_KIEM_R = 0.62
C5_T_CHO_CONG = (4.8, 6.8) 

C5_T_NO_DON = 16 # chieu no: trung la bi hat nga
C5_T_NO_R = 7.6
C5_T_NO_BAO = 1.20               # vong do hien ra bao lau truoc khi no
C5_T_CHO_NO = (7.5, 11.0)

C5_T_TUONG_SAU = 6               # an bay nhieu phat lien thi dung tuong
C5_T_TUONG_LAU = 5.0             # nup sau tuong hoi mau bao lau
C5_T_TUONG_HOI = 4.0 # moi giay hoi bao nhieu mau
C5_T_TUONG_W = 5.2               # buc tuong rong bao nhieu
C5_T_TUONG_CHO = 10.0            # cach nhau it nhat bao lau moi dung lai

C5_T_DIEN = 25                   # duoi bay nhieu mau thi mat no do len
C5_T_DIEN_V = 1.45               # dien roi thi moi thu nhanh len bao nhieu lan
C5_DT_MAU = 10                   # de tu moi con 10 mau
C5_DT_SO = 3                     # moi lan trieu may con
C5_DT_V = 4.10
C5_DT_DON = 6
C5_DT_R = 1.05
C5_DT_CHO = 10.0 

C5_T_DO = (122, 26, 30)          # giap do sam
C5_T_DO_D = (74, 16, 20)
C5_T_SANG = (236, 198, 120)      # vien kim loai
C5_MAT_TRANG = (250, 250, 244)
C5_MAT_DO = (255, 64, 44)

# --- mau me
C5_MAU_SO = 30                   # bao nhieu hat mau cung luc
C5_MAU_LAU = 1.10
C5_XAC_LAU = 2.20

# --- ban quy bang sung phu phep
C5_DAN_XA = 60.0                 # vien dan toi duoc bao xa
C5_DAN_TRUNG = 1.35              # lech khoi tam bay nhieu met van tinh la trung
#   (no la mot con mac giap, ngang vai 0,86 m - de 0,90 cho dung voi hinh)
C5_DAN_DON = 2                   # mot vien dan tru bao nhieu



# nhung canh nguoi choi tu di duoc (con lai la canh dien, khoa chan)
C5_PHASE_DI = ('ROAD', 'DANH', 'DIBO')

# nhung canh con duoc dung den pin (ke ca luc nam duoi dat cho vat cuu)
C5_PHASE_DEN = ('ROAD', 'DOI', 'DANH', 'NGA', 'THANG', 'QUY2',
                'NGANG', 'HOIG', 'BIEN', 'DIBO')

# anh sang nen va suong mu cua tung khu
C5_AMB_KHU = {'duong': C5_DU_AMB, 'that': C5_THAT_AMB, 'dau': C5_SAN_AMB}
C5_FOG_KHU = {'duong': C5_FOG, 'that': C5_FOG_THAT, 'dau': C5_FOG_SAN}

C5_LOI_THU = [
    ("Chúa Quỷ", "Ngươi đã vượt qua hết tất cả thử thách của ta."),
    ("Chúa Quỷ", "Ngươi làm rất tốt. Ngươi làm ta thấy rất vui."),
    ("Chúa Quỷ", "Và đây là thử thách cuối cùng, để ngươi được tự do. "
                 "Ta sẽ trả lại tự do cho ngươi."),
    ("Chúa Quỷ", "Nếu ngươi thua, ngươi sẽ bị phong ấn — như thằng xương kia."),
    ("Chúa Quỷ", "Cho tới khi có kẻ giỏi hơn ngươi, hoặc giỏi bằng ngươi, "
                 "tới cứu. Lúc đó ngươi mới được đi lại một chút."),
    ("Chúa Quỷ", "Còn không thì ngươi nằm đó mãi. Một nghìn năm, hay mười "
                 "nghìn năm — ta cũng kệ ngươi."),
    ("Chúa Quỷ", "Vũ khí của ngươi quá nhẹ. Để ta sửa lại cho công bằng."),
]

C5_LOI_BAN = [
    ("Chúa Quỷ", "Ngươi thắng nó. Ta không ngờ."),
    ("Chúa Quỷ", "Ngươi có muốn biết ai đã bán ngươi đến đây không?"),
    ("", "Có."),
    ("Chúa Quỷ", "Chuyện là..."),
]

C5_LOI_CHIA = [
    ("Chúa Quỷ", "Cầm lấy. Tra vào cánh cổng kia."),
    ("Chúa Quỷ", "Ta giữ lời. Ngươi được tự do."),
    ("Chúa Quỷ", "Nhưng ta nhớ mặt ngươi rồi đấy."),
]

C5_LOI_GAP = [
    ("Chúa Quỷ", "Kẻ phàm đã đánh động ta."),
    ("Chúa Quỷ", "Ngươi có muốn biết ai đã bán ngươi cho ta không?"),
    ("", "Đương nhiên là có rồi."),
    ("Chúa Quỷ", "Chuyện là..."),
]

C5_LOI_GIAI = [
    ("", "Vậy thì ta cũng sẽ bị giam giữ mãi mãi như những kẻ ta đã tiêu diệt sao?"),
    ("Chúa Quỷ", "Không."),
    ("Chúa Quỷ", "Ngươi đã làm ta hài lòng hơn tất cả. Ngươi vượt qua được "
                 "tất cả những thứ mà kẻ phàm chỉ nhìn thôi đã tự sát."),
    ("Chúa Quỷ", "Vì thế ta sẽ giải thoát cho ngươi."),
    ("Chúa Quỷ", "Nhưng ta là chúa của loài quỷ, chứ không phải Chúa. "
                 "Nơi này không phải do ta tạo ra."),
    ("Chúa Quỷ", "Khi ngươi bước qua cổng kia, ở đó có mười cánh cổng. "
                 "Hãy chọn cánh số bảy."),
    ("Chúa Quỷ", "Chín cánh còn lại dẫn tới hoả ngục, nơi không ai bước ra được."),
    ("Chúa Quỷ", "Còn cánh số bảy — ngươi chỉ cần cố sống sót qua lũ quỷ đó. "
                 "Ngươi sẽ tới được cuối con đường."),
    ("Chúa Quỷ", "Ở đó có một cánh cổng về thế giới thực. Cánh cổng ấy chỉ "
                 "dành cho con người."),
]

C5_LOI_TANG = [
    ("Chúa Quỷ", "Cầm lấy vật này, và uống chỗ thuốc đó."),
    ("Chúa Quỷ", "Nó sẽ cho ngươi sức mạnh của quỷ. Tạm thời."),
]

C5_LOI_QUY = [
    ("Chúa Quỷ", "Mày còn định lộng hành trong thế giới của tao bao lâu nữa, "
                 "với cái cây súng mày đang cầm đấy?"),
    ("Chúa Quỷ", "Tao mà bắt mày muộn thêm ba giây nữa thôi, chắc mày xuống "
                 "tận địa ngục tàn sát sạch tín đồ của tao mất."),
    ("Chúa Quỷ", "Đáng lẽ mày phải chết ngay từ đầu rồi chứ. Không thì ít nhất "
                 "cũng phải bị một trong ba con quỷ kia ăn thịt rồi chứ."),
    ("Chúa Quỷ", "Tao cứ tưởng mày cũng chỉ là một vật trao đổi bình thường như "
                 "bao đứa khác. Tao đã đánh giá mày quá thấp rồi."),
]


# =============================================================================
#  HINH KHOI
# =============================================================================
# QUY UOC HUONG: moi mesh o day duoc dung NGO VE +Z, dung voi engine
# (yaw = atan2(dx, dz) la quay +Z cua mesh ve phia muc tieu). Da hai lan mac
# bay nay o chuong 3 va chuong 4 nen lan nay ghi han ra day.


def c5_build_quy_than():
    """Than Chua Quy: cao chung 9,5 m, dung tren duong, ngo ve +Z."""
    m = Mesh()
    k = C5_TL
    D, DD, G = C5_QUY_DA, C5_QUY_DA_D, C5_QUY_GAN

    def bx(p, sz, c, em=0.0):
        m.box((p[0] * k, p[1] * k, p[2] * k),
              (sz[0] * k, sz[1] * k, sz[2] * k), c, em=em)

    def nut(p, sz, lech=0.0):
        """Mot vet nut chay do tren da."""
        bx((p[0], p[1], p[2] + lech), sz, C5_QUY_GAN, em=.85)

    # ---- chan: to o dui, thon o co chan, ban chan co vuot
    for sx in (-1, 1):
        bx((sx * .25, 1.46, -.02), (.37, .62, .40), D)          # dui
        bx((sx * .25, 1.14, .02), (.33, .14, .38), DD)          # dau goi
        bx((sx * .24, .74, -.06), (.27, .62, .30), D)           # cang chan
        bx((sx * .24, .30, .04), (.30, .30, .34), DD)           # co chan
        bx((sx * .24, .11, .14), (.32, .22, .50), DD)           # ban chan
        for i in (-1, 0, 1):                                     # vuot chan
            bx((sx * .24 + i * .10, .07, .42), (.08, .09, .16),
               (226, 218, 198), em=.05)
        bx((sx * .24, .13, -.16), (.18, .18, .20), DD)          # got

    # ---- hong va bung
    bx((0, 1.80, 0), (.78, .36, .42), DD)
    bx((0, 2.22, 0), (.84, .54, .44), D)
    for i in range(3):                                           # vet nut doc bung
        nut((0, 2.10 + i * .20, 0), (.07, .13, .46))

    # ---- long nguc no ra, vai bam ra hai ben
    bx((0, 2.74, 0), (1.00, .54, .50), D)
    bx((0, 3.04, 0), (1.12, .34, .52), D)
    bx((0, 2.88, .24), (.60, .50, .08), DD)                      # xuong uc
    nut((0, 2.88, .30), (.10, .44, .05))
    for sz in (-1, 1):                                           # suon
        for i in range(4):
            bx((0, 2.56 + i * .20, sz * .245), (1.02, .06, .05), DD)
    bx((0, 3.26, 0), (1.34, .26, .54), DD)                       # bo vai
    for sx in (-1, 1):
        bx((sx * .58, 3.34, 0), (.42, .30, .46), D)              # u vai
        bx((sx * .70, 3.18, 0), (.34, .34, .40), DD)
    bx((0, 3.46, -.04), (.34, .22, .30), DD)                     # co

    # ---- dau: tran bam ra, ham bot nho, co rang
    bx((0, 3.78, .02), (.46, .30, .46), DD)                      # ham
    for i in (-1, 0, 1):                                          # rang duoi
        bx((i * .12, 3.65, .20), (.07, .10, .08), (232, 226, 206), em=.05)
    bx((0, 3.98, .00), (.52, .34, .50), D)                       # hop so
    bx((0, 4.16, -.04), (.48, .18, .44), DD)                     # dinh dau
    bx((0, 3.96, .26), (.44, .14, .06), DD)                      # go tran
    bx((0, 4.06, .20), (.50, .12, .14), D)                       # may nhô ra
    for sx in (-1, 1):
        bx((sx * .26, 3.96, .10), (.06, .36, .34), DD)           # ma hop
        bx((sx * .15, 3.90, .262), (.19, .13, .03), (70, 12, 12))   # hoc mat
        bx((sx * .15, 3.90, .280), (.15, .075, .04), C5_QUY_MAT, em=1.0)
    bx((0, 3.73, .252), (.34, .05, .05), (120, 20, 18), em=.5)   # ke mieng

    # ---- hai cai sung: to o goc, cong ra sau roi vong len
    for sx in (-1, 1):
        for i in range(7):
            t = i / 6.0
            w = .22 - t * .15
            bx((sx * (.22 + t * .30),
                4.12 + t * .30 + (t ** 2) * .46,
                .04 - t * .52 + (t ** 2) * .22),
               (w, w + .02, w + .04), C5_QUY_SUNG, em=.05)
        bx((sx * .20, 4.06, .10), (.26, .14, .26), DD)           # chan sung

    # ---- hai canh tay tha xuong hai ben
    # (truoc kia tay trai la cai tay roi de tum nguoi choi nen than khong co;
    #  gio han khong tum ai nua, phai dap du hai tay vao than cho dang nguoi)
    for sx in (-1, 1):
        bx((sx * .82, 3.14, 0), (.36, .40, .40), D)
        bx((sx * .88, 2.56, .06), (.30, .82, .32), D)
        nut((sx * .88, 2.56, .16), (.06, .54, .05))
        bx((sx * .92, 2.06, .14), (.28, .34, .30), DD)           # khuyu
        bx((sx * .96, 1.56, .22), (.25, .70, .27), D)            # cang tay
        bx((sx * .98, 1.14, .28), (.28, .24, .32), DD)           # ban tay
        for i in (-1, 0, 1):                                      # ngon buong
            bx((sx * .98 + i * .10, .94, .30), (.08, .26, .10), DD)

    # ---- duoi quet ra sau
    for i in range(6):
        t = i / 5.0
        bx((0, 1.70 - t * .92, -.34 - t * .86),
           (.26 - t * .15, .26 - t * .15, .34), DD)
    bx((0, .82, -4.6 * .20 - .34), (.10, .10, .34), (226, 218, 198), em=.05)
    return m


# ------------------------------------------------------------ hoi tuong: do
def c5_build_giuong():
    """Cai giuong hoi nho - giuong cua minh hoi be."""
    m = Mesh()
    go, go_d = (96, 68, 48), (74, 52, 36)
    m.box((0, .20, 0), (1.12, .16, 2.00), go_d)              # be giuong
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * .48, .11, sz * .90), (.11, .22, .11), go_d)
    m.box((0, .34, 0), (1.06, .14, 1.94), (218, 212, 198))    # dem
    m.box((0, .42, -.74), (.62, .13, .34), (236, 232, 222))   # goi
    m.box((0, .40, .28), (1.02, .07, 1.20), (120, 136, 164))  # chan
    m.box((0, .64, -1.00), (1.12, .72, .10), go)              # dau giuong
    return m


def c5_build_phong():
    """Phong ngu: san, ba vach, cai cua, cai tu."""
    m = Mesh()
    san, tuong, tran = (72, 58, 44), (96, 90, 80), (48, 46, 44)
    m.box((0, -.05, 0), (7.0, .10, 7.0), san)
    m.box((0, 2.72, 0), (7.0, .10, 7.0), tran)
    m.box((0, 1.35, 3.45), (7.0, 2.70, .12), tuong)          # vach sau
    for sx in (-1, 1):
        m.box((sx * 3.45, 1.35, 0), (.12, 2.70, 7.0), tuong)
    m.box((-1.10, 1.02, -3.42), (.96, 2.04, .10), (88, 64, 46))   # cua
    m.box((-0.68, 1.02, -3.36), (.07, .07, .07), (208, 190, 120), em=.1)
    m.box((2.30, .86, 2.90), (1.30, 1.72, .56), (92, 70, 52))     # tu
    for i in (-1, 1):
        m.box((2.30 + i * .32, .90, 2.60), (.10, .04, .04), (190, 176, 140))
    m.box((-2.70, .40, 2.30), (.60, .80, .50), (84, 78, 92))      # cai hop
    return m


def c5_build_net_bua(i, n=9):
    """Mot net cua vong bua me ve duoi san. Ve dan tung net mot."""
    m = Mesh()
    r, c = 1.02, (186, 24, 26)
    if i == 0:                                  # vong ngoai
        seg = 26
        for s in range(seg):
            a0 = 2 * math.pi * s / seg
            a1 = 2 * math.pi * (s + 1) / seg
            x0, z0 = math.cos(a0) * r, math.sin(a0) * r
            x1, z1 = math.cos(a1) * r, math.sin(a1) * r
            m.box(((x0 + x1) / 2, .012, (z0 + z1) / 2),
                  (abs(x1 - x0) + .07, .024, abs(z1 - z0) + .07), c, em=.95)
        return m
    if i == 1:                                  # vong trong
        seg = 20
        for s in range(seg):
            a0, a1 = 2 * math.pi * s / seg, 2 * math.pi * (s + 1) / seg
            x0, z0 = math.cos(a0) * r * .62, math.sin(a0) * r * .62
            x1, z1 = math.cos(a1) * r * .62, math.sin(a1) * r * .62
            m.box(((x0 + x1) / 2, .012, (z0 + z1) / 2),
                  (abs(x1 - x0) + .06, .024, abs(z1 - z0) + .06), c, em=.95)
        return m
    a = 2 * math.pi * (i - 2) / (n - 2) + .3    # cac nan hoa va dau mac
    for t in (0.0, .22, .44, .66):
        rr = r * (.18 + t)
        m.box((math.cos(a) * rr, .012, math.sin(a) * rr),
              (.075, .024, .075), c, em=.95)
    m.box((math.cos(a) * r * .84, .012, math.sin(a) * r * .84),
          (.17, .024, .17), (238, 70, 48), em=1.0)
    return m


def c5_build_me_quy(ao=(190, 110, 120), quan=(54, 54, 64), da=(206, 162, 126)):
    """Nguoi me QUY duoi san, nguoi chui ve phia truoc, mot tay chong san.
    Mesh ngo ve -Z nhu moi nguoi khac trong game. Goc toa do o san.

    Phai dung hang rieng chu khong muon duoc dang ngoi ghe: dang ngoi ghe co
    hai tay vuon ra dat len ban o do cao 0,76 m, de xuong san thi hai ban tay
    lo lung giua khong khi, nhin khong ra la dang ve gi ca."""
    m = Mesh()
    for sx in (-1, 1):
        m.box((sx * .12, .07, .24), (.16, .14, .62), quan)      # cang chan duoi san
        m.box((sx * .12, .055, .58), (.17, .11, .26), (42, 40, 46))
        m.box((sx * .12, .30, -.10), (.16, .40, .21), quan)     # dui dung len
        m.box((sx * .12, .12, -.13), (.17, .22, .22), quan)     # dau goi
    m.box((0, .52, .02), (.40, .22, .28), quan)                 # hong
    # than chui ve phia truoc: xep ba khoi lech dan cho ra dang cui
    m.box((0, .66, -.08), (.42, .22, .27), ao)
    m.box((0, .81, -.20), (.42, .22, .26), ao)
    m.box((0, .95, -.31), (.40, .22, .25), ao)
    # tay trai chong xuong san
    for i, (yy, zz, h) in enumerate(((.84, -.42, .26), (.58, -.52, .30),
                                     (.30, -.58, .32))):
        m.box((-.27, yy, zz), (.12, h, .13), ao)
    m.box((-.28, .07, -.60), (.12, .10, .17), da)               # ban tay chong
    return m


def c5_build_tay_ve(dai=1.02, ao=(190, 110, 120), da=(206, 162, 126)):
    """Canh tay dang ve. Goc toa do o KHOP VAI, canh tay chia ve +Z, de
    quay bang yaw/pitch cho dau ngon tay bam dung net dang ve."""
    m = Mesh()
    m.box((0, 0, dai * .27), (.115, .115, dai * .54), ao)       # canh tay
    m.box((0, 0, dai * .76), (.098, .098, dai * .44), ao)       # cang tay
    m.box((0, 0, dai + .055), (.095, .085, .13), da)            # ban tay
    m.box((0, 0, dai + .128), (.042, .042, .06), (255, 96, 70), em=1.0)
    return m


def c5_nghieng_dau(mesh, goc):
    """Ban sao cua mot mesh, nghieng quanh truc Z. Node chi co yaw va pitch
    nen muon nga dau sang vai thi phai xoay san trong hinh khoi."""
    c, s2 = math.cos(goc), math.sin(goc)
    m = Mesh()
    m.tris = [[(p[0] * c - p[1] * s2, p[0] * s2 + p[1] * c, p[2]) for p in tri]
              for tri in mesh.tris]
    m.cols = list(mesh.cols)
    m.ems = list(mesh.ems)
    m.dac = list(mesh.dac)
    return m


def c5_build_so_18(k=.125):
    """So 18 chay do o giua vong bua. Day moi la cho quan trong: ban giao keo
    keo dai muoi tam nam, den sinh nhat thu muoi tam thi den han.

    Dung DUNG trong khong khi chu khong nam bep duoi san: nam duoi san thi
    goc may thap nao cung bi bop det, khong doc ra so. Va ve bang net lien
    chu khong phai chuoi cham nho, vi chuoi cham nhin ra mot dam lom dom."""
    m = Mesh()
    c, d = (255, 118, 84), .9        # d = be day net
    # moi net: (tam x, tam z, rong, cao) tinh theo don vi mo hinh
    nets = [
        (-1.55, 0.0, d, 6.0),                       # so 1: mot net doc
        (-1.95, 2.4, 1.0, d),                       # moc cheo cua so 1
        (-1.55, -3.0, 1.9, d),                      # chan de so 1 dung vung
        (1.05, 3.0, 3.1, d), (1.05, 0.0, 3.1, d),   # so 8: ba net ngang
        (1.05, -3.0, 3.1, d),
        (-0.40, 1.5, d, 3.0), (2.50, 1.5, d, 3.0),  # hai net doc tren
        (-0.40, -1.5, d, 3.0), (2.50, -1.5, d, 3.0),
    ]
    for x, y, w, h in nets:
        m.box((x * k, y * k, 0.0), (w * k, h * k, .035), c, em=1.0)
    return m


def c5_build_khoi(r=.30):
    """Mot cuon khoi do. Phong to roi nhat dan thanh ra tan."""
    m = Mesh()
    rng = np.random.default_rng(7)
    for i in range(5):
        p = rng.uniform(-r * .7, r * .7, 3)
        m.box((float(p[0]), float(p[1]), float(p[2])),
              (r, r * .9, r), (150, 26, 28), em=.55)
    return m


def c5_build_xe():
    """Cai xe tong bo. Ngo ve +Z, den pha o dau +Z."""
    m = Mesh()
    son, son_d, kinh = (168, 36, 34), (122, 24, 24), (56, 70, 86)
    m.box((0, .62, 0), (1.76, .62, 4.10), son)                 # thung
    m.box((0, 1.06, -.30), (1.60, .54, 2.10), son_d)           # cabin
    m.box((0, 1.08, .74), (1.48, .44, .10), kinh)              # kinh truoc
    m.box((0, 1.08, -1.36), (1.44, .40, .10), kinh)
    for sx in (-1, 1):
        m.box((sx * .82, 1.06, -.30), (.08, .42, 1.90), kinh)
        for sz in (-1.30, 1.30):                               # banh
            m.box((sx * .86, .34, sz), (.22, .66, .66), (34, 32, 36))
        m.box((sx * .52, .72, 2.02), (.46, .26, .10), (255, 244, 206), em=1.0)
        m.box((sx * .52, .66, -2.02), (.42, .20, .10), (210, 40, 32), em=.75)
    m.box((0, .36, 2.06), (1.70, .22, .12), son_d)             # can truoc
    return m


def c5_build_duong_nha():
    """Doan duong truoc nha: mat duong, le duong, hai cai den duong."""
    m = Mesh()
    nhua, le, vach = (38, 36, 40), (78, 75, 72), (150, 146, 136)
    m.box((0, -.04, 0), (26.0, .08, 7.6), nhua)
    for sx in (-1, 1):
        m.box((0, .07, sx * 4.30), (26.0, .22, 1.10), le)
    for x in range(-11, 12, 3):
        m.box((x, .015, 0), (1.30, .03, .16), vach)
    return m


def c5_build_vung_mau():
    m = Mesh()
    rng = np.random.default_rng(13)
    for i in range(9):
        p = rng.uniform(-.55, .55, 2) * (1.0 if i else 0.0)
        r = rng.uniform(.22, .46)
        m.box((float(p[0]), .012, float(p[1])), (r, .024, r * .8), (96, 12, 14))
    return m


def c5_build_den_duong():
    m = Mesh()
    m.box((0, 2.10, 0), (.17, 4.20, .17), (74, 72, 78))
    m.box((0, 4.14, .52), (.14, .12, 1.10), (74, 72, 78))
    m.box((0, 4.00, 1.00), (.42, .18, .52), (232, 226, 190), em=.95)
    return m


def c5_build_nha_ngoai():
    """Mat tien can nha, nhin tu ngoai duong."""
    m = Mesh()
    tuong, mai, cua = (104, 96, 84), (66, 38, 32), (58, 42, 30)
    m.box((0, 1.70, 0), (8.40, 3.40, 6.00), tuong)
    m.box((0, 3.62, 0), (9.00, .46, 6.60), mai)
    m.box((0, 1.04, -3.04), (1.10, 2.08, .14), cua)
    for sx in (-1, 1):
        m.box((sx * 2.40, 1.86, -3.04), (1.20, 1.10, .12), (112, 128, 150), em=.22)
    return m


def c5_build_ghe_sofa():
    m = Mesh()
    nau, nau_d = (120, 84, 62), (92, 62, 46)
    m.box((0, .22, 0), (2.60, .44, .96), nau_d)
    m.box((0, .52, 0), (2.44, .20, .86), nau)
    m.box((0, .76, .42), (2.60, .70, .20), nau)
    for sx in (-1, 1):
        m.box((sx * 1.22, .58, 0), (.22, .62, .92), nau_d)
    return m


def c5_build_vang():
    """Chong tien va mo vang de tren ban."""
    m = Mesh()
    for i in range(4):
        m.box((0, .035 + i * .035, 0), (.34, .034, .17),
              (118, 150, 112) if i % 2 else (134, 164, 124))
    for i, (dx, dz) in enumerate(((-.28, .10), (-.20, -.08), (-.33, -.05))):
        m.box((dx, .030, dz), (.11, .06, .11), (236, 196, 72), em=.30)
    m.box((.30, .022, .02), (.20, .05, .20), (236, 196, 72), em=.30)
    return m


def c5_build_phong_that():
    """Phong ngu ngoai doi that - dung lai cai giuong cua doan mo dau."""
    m = Mesh()
    san, tuong, tran = (96, 82, 66), (132, 128, 124), (62, 62, 66)
    x0, x1, z0, z1, h = -9.4, -4.0, -3.2, 2.0, 2.60
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, d = x1 - x0, z1 - z0
    m.box((cx, -.05, cz), (w, .10, d), san)
    m.box((cx, h, cz), (w, .10, d), tran)
    for sz in (z0, z1):
        m.box((cx, h / 2, sz), (w, h, .12), tuong)
    for sx in (x0, x1):
        m.box((sx, h / 2, cz), (.12, h, d), tuong)
    m.box((x1 - .02, 1.02, cz + 1.4), (.10, 2.04, 1.00), (74, 54, 38))   # cua
    m.box((x0 + .08, 1.45, cz - .9), (.10, 1.20, 1.50), (54, 62, 80),    # cua so
          em=.30)
    return m


def c5_build_nam_tien():
    """Nam tien cam tren tay. Khong deo vang bac gi ca."""
    m = Mesh()
    for i in range(5):
        m.box((0, i * .026, 0), (.27, .024, .145),
              (126, 156, 118) if i % 2 else (144, 172, 130))
    m.box((0, .064, 0), (.10, .012, .15), (168, 186, 150))   # day buoc
    return m


def c5_build_phong_ghe():
    """Phong khach nha moi: san go, hai vach, cai ban."""
    m = Mesh()
    san, tuong = (96, 76, 56), (118, 112, 100)
    m.box((0, -.05, 0), (9.0, .10, 8.0), san)
    m.box((0, 2.86, 0), (9.0, .10, 8.0), (86, 84, 82))
    m.box((0, 1.40, 3.95), (9.0, 2.80, .14), tuong)
    m.box((-4.45, 1.40, 0), (.14, 2.80, 8.0), tuong)
    m.box((0, .38, -1.40), (1.90, .12, .96), (104, 72, 52))      # ban
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * .82, .18, -1.40 + sz * .38), (.09, .38, .09), (88, 60, 44))
    m.box((3.10, .52, 2.00), (.90, 1.04, .46), (62, 58, 68))     # cai va li
    m.box((3.10, 1.08, 2.00), (.30, .08, .12), (40, 38, 44))
    return m


def c5_build_nguoi_nam():
    """Minh hoi be, dang ngu, trum chan. De len giuong."""
    m = Mesh()
    chan, da, toc = (120, 136, 164), (206, 162, 126), (34, 30, 32)
    m.box((0, .08, .16), (.52, .17, 1.26), chan)             # go chan trum nguoi
    m.box((0, .13, -.30), (.42, .14, .40), chan)
    m.box((0, .12, -.70), (.26, .22, .26), da)               # cai dau tren goi
    m.box((0, .19, -.76), (.25, .09, .22), toc)
    return m



# --------------------------------------------------------------- so tren cong
# Bay net nhu dong ho so: chac chan doc ra duoc o moi goc may, re hon nhieu
# so vi ve chu bang net lien.


# --------------------------------------------------------------- hanh lang quy
# ------------------------------------------------------------ ba mon han cho
def c5_build_kiem_xuong():
    """Cay kiem xuong de tren mat duong: luoi det, can boc da."""
    m = Mesh()
    m.box((0.0, .62, 0.0), (.11, 1.00, .035), (226, 218, 196))   # luoi
    m.box((0.0, .12, 0.0), (.055, .22, .055), (58, 42, 40))      # can
    m.box((0.0, .25, 0.0), (.26, .05, .07), (206, 198, 176))     # chan kiem
    return m


def c5_vm_kiem(side=1):
    """Kiem xuong trong tay, nhin tu goc nhin thu nhat.

    Dung cheo len cho khoi che mat man hinh: luoi di tu duoi phai len
    truoc mat."""
    m = Mesh()
    x = DN_VM_X * side
    m.box((x, -.21, .30), (.055, .085, .17), (58, 42, 40))       # can trong tay
    m.box((x, -.16, .44), (.21, .035, .055), (206, 198, 176))    # chan kiem
    for i in range(5):           # luoi ghep tung khuc, hoi vat len
        k = i / 4.0
        m.box((x - k * .085, -.13 + k * .30, .50 + k * .34),
              (.085 - k * .022, .030, .20), (228 - int(k * 14), 220, 198))
    return m


def c5_build_mau_toe(r=.055):
    """Mot hat mau. Nho thoi nhung mau tuoi, co phat sang mot chut cho noi
    len trong toi."""
    m = Mesh()
    m.box((0.0, 0.0, 0.0), (r, r, r), (178, 16, 18), em=.25)
    return m


def c5_build_xac_quy():
    """Xac con quy vua bi chem: nam bep xuong, mat tat."""
    m = Mesh()
    m.box((0.0, .11, 0.0), (.48, .20, 1.05), C5_T_DO_D)
    m.box((0.0, .13, .60), (.28, .24, .26), (62, 14, 18))
    m.box((0.0, .02, -.40), (.90, .04, .70), (104, 10, 12))      # vung mau
    return m



# ----------------------------------------------------------------- SAN DAU
def c5_build_san():
    """San dau: mot tam phang trai da do, cung tong mau voi con duong do.

    Van de trong khong - trong canh nay dung o dau cung duoc, ma may yeu thi
    cay co nha cua la tut fps ngay giua luc dang danh nhau. Chi doi mau cho do
    toi: de den thui thi khong nhin ra minh dang dung o dau.

    Chia o bang may vach vang mo chu khong lat tung o mot: lat o thi rieng cai
    san da 2900 tam giac, ma no luon nam trong tam nhin."""
    m = Mesh()
    R = C5_SAN_R
    m.box((0.0, -.08, 0.0), (R * 2.2, .16, R * 2.2), C5_SAN_DA)
    # KHONG ke vach chia o. Da thu: moi cai vach la mot thanh mong nam sat
    # dat, nhin gan nhu ngang tam mat nen no trai dai suot man hinh - sau cai
    # vach thoi da an mat 40% khung hinh (97 -> 58 fps). Mau am la du roi.
    rng = np.random.default_rng(99)
    for _ in range(9):           # vai mang da sam cho do phang li
        x, z = rng.uniform(-46, 46, 2)
        w, d = rng.uniform(7.0, 16.0, 2)
        m.box((float(x), .004, float(z)), (float(w), .008, float(d)),
              C5_SAN_SAM)
    return m


def c5_build_tuong_quy(dien=False):
    """Quy Tuong: con binh linh han trieu ra. Cao hon nguoi choi mot ti.

    dien=True thi mat do ruc - dung khi no con duoi 25 mau."""
    m = Mesh()
    D, DD, S = C5_T_DO, C5_T_DO_D, C5_T_SANG
    mat = C5_MAT_DO if dien else C5_MAT_TRANG
    em = 1.0
    for sx in (-1, 1):                                   # hai chan
        m.box((sx * .20, .40, 0.0), (.25, .80, .27), DD)
        m.box((sx * .20, .06, .04), (.28, .12, .36), (46, 30, 32))
    m.box((0.0, 1.14, 0.0), (.70, .90, .40), D)          # than giap
    m.box((0.0, 1.14, .20), (.30, .72, .05), S, em=.55)  # vet giap giua nguc
    m.box((0.0, 1.62, 0.0), (.86, .14, .46), DD)         # vai
    for sx in (-1, 1):                                   # giap vai nho ra
        m.box((sx * .50, 1.58, 0.0), (.26, .30, .40), S, em=.42)
        m.box((sx * .44, 1.18, .02), (.20, .62, .24), DD)   # canh tay
    m.box((0.0, 1.82, .02), (.34, .32, .36), DD)         # dau
    m.box((0.0, 1.80, .19), (.30, .14, .05), (16, 10, 12))   # khe mat
    for sx in (-1, 1):
        m.box((sx * .085, 1.80, .215), (.09, .075, .03), mat, em=em)
    m.box((0.0, 2.02, .02), (.16, .22, .10), S, em=.75)  # chom mu
    return m


def c5_build_kiem_tuong():
    """Thanh kiem to con Quy Tuong cam."""
    m = Mesh()
    m.box((0.0, .90, 0.0), (.14, 1.45, .05), (206, 200, 186), em=.30)
    m.box((0.0, .14, 0.0), (.07, .28, .07), (52, 34, 34))
    m.box((0.0, .30, 0.0), (.40, .07, .09), C5_T_SANG, em=.5)
    return m


def c5_build_de_tu():
    """De tu: nho hon, mong hon, chet nhanh hon."""
    m = Mesh()
    m.box((0.0, .72, 0.0), (.40, 1.10, .26), C5_T_DO_D)
    m.box((0.0, 1.38, .02), (.27, .28, .26), (72, 16, 20), em=.22)
    for sx in (-1, 1):
        m.box((sx * .075, 1.38, .15), (.085, .10, .03), C5_MAT_TRANG, em=1.0)
        m.box((sx * .27, .80, 0.0), (.14, .66, .16), C5_T_DO_D)
    return m


def c5_build_cong_phep():
    """Cong ma phap sau lung no: mot cai vong dung, trong long toi om."""
    m = Mesh()
    R, t = .95, .13
    n = 10
    for i in range(n):
        a = i * math.pi * 2 / n
        m.box((math.cos(a) * R, math.sin(a) * R, 0.0), (t, t, t),
              (198, 60, 180), em=.95)
    m.box((0.0, 0.0, -.04), (R * 1.5, R * 1.5, .05), (26, 6, 30), em=.25)
    return m


def c5_build_kiem_bay():
    """Thanh kiem cong ban ra, bay ve phia nguoi choi."""
    m = Mesh()
    m.box((0.0, 0.0, .34), (.075, .075, .80), (226, 214, 236), em=.70)
    m.box((0.0, 0.0, -.10), (.26, .05, .07), (168, 70, 170), em=.60)
    return m


def c5_build_tuong_chan():
    """Buc tuong no dung len de nup hoi mau."""
    m = Mesh()
    W, H = C5_T_TUONG_W, 3.3
    m.box((0.0, H / 2, 0.0), (W, H, .40), (44, 20, 30))
    for i in range(5):           # may vet sang chay doc buc tuong
        m.box((-W / 2 + (i + .5) * W / 5, H / 2, .22), (.10, H * .82, .04),
              (190, 54, 70), em=.75)
    return m


def c5_build_vong_no():
    """Vong do bao truoc cho sap no, ve sat mat dat."""
    m = Mesh()
    R = C5_T_NO_R
    n = 26
    for i in range(n):
        a = i * math.pi * 2 / n
        m.box((math.cos(a) * R, .03, math.sin(a) * R), (.42, .05, .42),
              (255, 58, 40), em=1.0)
    return m


def c5_build_no_sang():
    """Qua cau sang luc chieu no bung ra."""
    m = Mesh()
    for i, r in enumerate((1.5, 2.6, 3.8)):
        m.box((0.0, 1.2, 0.0), (r, r * .8, r), (255, 150 - i * 40, 70),
              em=1.0 - i * .25)
    return m


# ------------------------------------------------- hai mon do duoc bien doi
def c5_build_kiem_phep():
    """Cuon giay o chuong 3 bien thanh cay kiem: luoi sang chu co."""
    m = Mesh()
    m.box((0.0, .78, 0.0), (.10, 1.30, .035), (242, 232, 198), em=.55)
    m.box((0.0, .78, 0.0), (.035, 1.16, .05), (255, 214, 120), em=1.0)
    m.box((0.0, .13, 0.0), (.055, .26, .055), (62, 48, 40))
    m.box((0.0, .27, 0.0), (.30, .06, .08), (214, 176, 96), em=.5)
    return m


def c5_vm_kiem(side=1):
    """Cay kiem trong tay, nhin tu goc nhin thu nhat."""
    m = Mesh()
    x = DN_VM_X * side
    m.box((x, -.21, .30), (.055, .085, .17), (62, 48, 40))
    m.box((x, -.16, .44), (.23, .035, .055), (214, 176, 96), em=.5)
    for i in range(5):
        k = i / 4.0
        m.box((x - k * .085, -.13 + k * .30, .50 + k * .34),
              (.080 - k * .020, .028, .20), (246, 236, 206), em=.45)
        m.box((x - k * .085, -.13 + k * .30, .50 + k * .34),
              (.030, .034, .20), (255, 214, 120), em=1.0)
    return m


def c5_build_sot():
    """Thanh gia bien thanh khau sung sot: nong doi, bang go."""
    m = Mesh()
    m.box((0.0, .52, 0.0), (.09, .09, .96), (58, 56, 62))
    m.box((0.0, .52, .0), (.19, .07, .96), (52, 50, 56))
    m.box((0.0, .40, -.42), (.11, .22, .40), (92, 62, 42))
    m.box((0.0, .52, .50), (.21, .09, .06), (150, 146, 140))
    return m


def c5_vm_sot(side=1):
    """Khau sot trong tay, nhin tu goc nhin thu nhat."""
    m = Mesh()
    x = DN_VM_X * side
    m.box((x, -.185, .60), (.085, .085, .76), (58, 56, 62))
    m.box((x, -.235, .60), (.085, .075, .72), (52, 50, 56))
    m.box((x, -.215, .16), (.095, .17, .30), (92, 62, 42))
    m.box((x, -.185, .99), (.17, .075, .05), (150, 146, 140))
    return m



# --------------------------------------------------- than nguoi choi (TPS)
# Tran danh Quy Tuong nhin tu sau lung, nen lan dau tien phai dung hinh cho
# chinh nguoi choi. Bon chuong truoc chi co hai ban tay nen chua can.
C5_AO = (62, 72, 104)            # ao khoac xanh tham
C5_AO_D = (44, 52, 78)
C5_QUAN = (46, 44, 52)
C5_DA = (206, 168, 138)
C5_TOC = (38, 30, 28)


def c5_build_nguoi():
    """Than nguoi choi: tu hong tro len. Hai chan de rieng cho de dua."""
    m = Mesh()
    m.box((0.0, 1.12, 0.0), (.46, .62, .26), C5_AO)          # than
    m.box((0.0, 1.12, .14), (.30, .54, .03), C5_AO_D)        # nep ao giua
    m.box((0.0, 1.46, 0.0), (.50, .10, .30), C5_AO_D)        # vai
    m.box((0.0, 1.60, .01), (.20, .22, .22), C5_DA)          # co + dau
    m.box((0.0, 1.70, .01), (.23, .20, .24), C5_TOC)         # toc
    m.box((0.0, 1.60, .12), (.17, .13, .02), C5_DA)          # mat
    m.box((-.31, 1.26, .04), (.16, .44, .18), C5_AO)         # tay trai buong
    m.box((-.31, 1.00, .06), (.13, .13, .15), C5_DA)
    return m


def c5_build_tay_cam():
    """Canh tay phai dua ra truoc de cam vu khi. Goc o khop vai."""
    m = Mesh()
    m.box((0.0, 0.0, .20), (.155, .155, .40), C5_AO)
    m.box((0.0, -.02, .44), (.13, .13, .15), C5_DA)
    return m


def c5_build_chan():
    """Mot cai chan. Goc dat o khop hong de xoay cho dung cho."""
    m = Mesh()
    m.box((0.0, -.34, 0.0), (.19, .68, .21), C5_QUAN)
    m.box((0.0, -.70, .03), (.20, .10, .27), (32, 28, 30))
    return m


def c5_build_sung_cam():
    """Khau sung phu phep nhin tu ben ngoai, nam trong tay nhan vat."""
    m = Mesh()
    m.box((0.0, 0.0, .17), (.07, .085, .34), (54, 52, 58))
    m.box((0.0, -.09, .02), (.065, .17, .10), (40, 38, 44))
    m.box((0.0, .055, .20), (.04, .04, .22), (168, 120, 70), em=.45)
    return m


def c5_build_sot_cam():
    """Khau sung sot nam trong tay nhan vat."""
    m = Mesh()
    m.box((0.0, 0.0, .33), (.075, .075, .66), (58, 56, 62))
    m.box((0.0, -.045, .33), (.075, .065, .62), (52, 50, 56))
    m.box((0.0, -.035, -.08), (.075, .14, .22), (92, 62, 42))
    return m


def c5_build_kiem_cam():
    """Cay kiem nam trong tay nhan vat, chia ra truoc."""
    m = Mesh()
    m.box((0.0, 0.0, .02), (.05, .05, .22), (62, 48, 40))
    m.box((0.0, 0.0, .15), (.26, .055, .07), (214, 176, 96), em=.5)
    m.box((0.0, 0.0, .78), (.09, .035, 1.10), (242, 232, 198), em=.50)
    m.box((0.0, 0.0, .78), (.035, .05, 1.00), (255, 214, 120), em=1.0)
    return m


# =============================================================================
#  THE GIOI
# =============================================================================
class C5World(C4World):
    """Dung lai bo khung the gioi cua chuong 4 (add/solid/wall/blocked...)."""

    def build(self):
        self.build_duong()
        self.build_hoi1()
        self.build_hoi2()
        self.build_hoi3()
        self.build_that()
        self.build_san()

    def build_san(self):
        """San dau: mot tam phang den, khong them gi."""
        self._zone = 'dau'
        self.add(c5_build_san(), (C5_SAN_X, 0, C5_SAN_Z))

    # ------------------------------------------------- phong muoi canh cong
    # ----------------------------------------------------- hanh lang lu quy
    # ---------------------------------------------------------------- duong
    def build_duong(self):
        """Duong do y het chuong 1 (vuc + cau da), dung chung ham voi chuong 4."""
        self._zone = 'duong'
        dung_duong_chuong1(self, C5_DU_DZ)

    # ------------------------------------------------------------ hoi tuong
    def build_hoi1(self):
        """Phong ngu. Me quy ben canh giuong ve vong bua duoi san."""
        self._zone = 'h1'
        cx, cz = C5_H1
        self.add(c5_build_phong(), (cx, 0, cz))
        self.add(c5_build_giuong(), (cx - 1.55, 0, cz + .40), yaw=math.pi / 2)
        self.add(c5_build_nguoi_nam(), (cx - 1.55, .42, cz + .40),
                 yaw=math.pi / 2)
        self.lamp(Light((cx + .4, 2.50, cz - .2), (248, 226, 176), .42, 6.0),
                  .42, cz)

    def build_hoi2(self):
        """Ngoai duong truoc nha. Bo buoc ra, cai xe lao tu ben phai."""
        self._zone = 'h2'
        cx, cz = C5_H2
        self.add(c5_build_duong_nha(), (cx, 0, cz))
        self.add(c5_build_nha_ngoai(), (cx - 1.0, 0, cz + 7.6))
        for dx in (-7.0, 6.0):
            self.add(c5_build_den_duong(), (cx + dx, 0, cz + 4.2),
                     yaw=math.pi)
            self.lamp(Light((cx + dx, 4.0, cz + 3.3), (255, 236, 190), .85, 9.0),
                      .85, cz)

    def build_that(self):
        """Phong ngu ngoai doi that - chinh cai phong o doan mo dau game."""
        self._zone = 'that'
        cx, cz = C5_THAT
        self.add(c5_build_phong_that(), (cx, 0, cz))
        self.add(build_bedroom(), (cx, 0, cz))
        self.lamp(Light((cx - 9.1, 1.6, cz - 1.0), (150, 170, 220), .85, 7.0),
                  .85, cz)
        self.lamp(Light((cx - 6.6, 1.5, cz - 2.6), (248, 224, 168), .55, 4.5),
                  .55, cz)

    def build_hoi3(self):
        """Phong khach nha moi. Me ngoi ghe voi mot nguoi dan ong khac."""
        self._zone = 'h3'
        cx, cz = C5_H3
        self.add(c5_build_phong_ghe(), (cx, 0, cz))
        self.add(c5_build_ghe_sofa(), (cx, 0, cz + .95))
        self.add(c5_build_vang(), (cx + .30, .45, cz - 1.40))
        self.lamp(Light((cx - .2, 2.45, cz - 1.9), (255, 230, 186), .80, 7.0),
                  .80, cz)


# =============================================================================
#  AM THANH
# =============================================================================
class C5Sfx(C4Sfx):
    """Dung lai bo tieng chuong 3 + 4, them tieng cua canh nay."""

    def nhac(self, mk):
        C4Sfx.nhac(self, mk)
        sr = self.sr
        rng = np.random.default_rng(31)

        def lp(x, k):
            return np.convolve(x, np.ones(k) / k, mode='same')

        t = np.arange(int(sr * .34)) / sr            # vung kiem: tieng xe gio
        self.s['vung'] = mk(
            lp(rng.normal(0, 1, len(t)), 5) * np.exp(-t * 11.0)
            * (1 - np.exp(-t * 90)), .50)

        t = np.arange(int(sr * .55)) / sr            # luoi kiem xeo qua thit
        self.s['xeo'] = mk(
            (lp(rng.normal(0, 1, len(t)), 3) * 1.6
             + np.sin(2 * np.pi * 96 * t) * .5) * np.exp(-t * 7.0), .66)

        t = np.arange(int(sr * 2.6)) / sr            # vat ki la no
        k = t / t[-1]
        self.s['vat_no'] = mk(
            (np.sin(2 * np.pi * (28 + 18 * (1 - k)) * t) * 1.5
             + lp(rng.normal(0, 1, len(t)), 9) * 2.2 * np.exp(-t * 2.2)
             + np.sin(2 * np.pi * 220 * t) * .4 * np.exp(-t * 9))
            * np.exp(-t * 1.0), 1.0)

        t = np.arange(int(sr * 1.1)) / sr            # vat sang len truoc khi no
        k = t / t[-1]
        self.s['vat_len'] = mk(
            (np.sin(2 * np.pi * (180 + 900 * k ** 2) * t) * .7
             + np.sin(2 * np.pi * (270 + 1350 * k ** 2) * t) * .35)
            * (.2 + .8 * k), .52)

        t = np.arange(int(sr * 1.5)) / sr            # bi nhac bong len
        k = t / t[-1]
        self.s['nhac_bong'] = mk(
            (np.sin(2 * np.pi * (34 + 150 * k ** 2) * t) * 1.1
             + lp(rng.normal(0, 1, len(t)), 22) * 2.4 * (1 - k * .5))
            * np.exp(-t * 1.2), .95)

        t = np.arange(int(sr * 2.2)) / sr            # tieng han noi: am u duoi
        self.s['quy_noi'] = mk(
            (np.sin(2 * np.pi * 41 * t) * 1.0
             + np.sin(2 * np.pi * 58.5 * t) * .55
             + lp(rng.normal(0, 1, len(t)), 60) * 1.3)
            * (.55 + .45 * np.sin(2 * np.pi * 5.5 * t)) * np.exp(-t * .5), .72)

        t = np.arange(int(sr * 2.0)) / sr            # xe lao tới
        k = t / t[-1]
        self.s['xe'] = mk(
            (np.sin(2 * np.pi * (72 + 120 * k) * t) * .9
             + np.sin(2 * np.pi * (146 + 240 * k) * t) * .45
             + lp(rng.normal(0, 1, len(t)), 14) * 1.4) * (.25 + .75 * k), .80)

        t = np.arange(int(sr * .9)) / sr             # tong
        self.s['tong'] = mk(
            (lp(rng.normal(0, 1, len(t)), 3) * 3.4 * np.exp(-t * 9)
             + np.sin(2 * np.pi * 96 * t) * np.exp(-t * 6) * 1.1
             + np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 26) * .40), 1.0)

        t = np.arange(int(sr * 3.0)) / sr            # vong bua ri ri
        self.s['bua'] = mk(
            (np.sin(2 * np.pi * 148 * t) * .5
             + np.sin(2 * np.pi * 223 * t) * .3
             + lp(rng.normal(0, 1, len(t)), 30) * 1.0)
            * (.4 + .6 * np.sin(2 * np.pi * 2.3 * t) ** 2), .50)


# =============================================================================
#  CHUONG 5
# =============================================================================
class Chapter5:
    """Chuong 5. Cung giao dien voi Game, Chapter, Chapter2, Chapter3, Chapter4."""

    area = 'quy'
    TEN_DO = {'den': 'Đèn pin', 'sung': 'Súng lục bạc', 'sg': 'Shotgun',
              'thanh': 'Thánh giá',
              'khoa': 'Chìa khoá', 'kiem': 'Kiếm', 'sot': 'Súng sốt'}
    # Thu tu nay la thu tu phim 1..7. Ba mon danh nhau phai nam o so thap
    # cho de voi tay, dung de nguoi choi phai lan chuot giua tran.
    O_DO = (('den', lambda g: g.inv['torch']),
            ('sung', lambda g: g.inv['sung_phep']),
            ('sg', lambda g: g.inv.get('sg')),
            ('sot', lambda g: g.inv.get('sot')),
            ('kiem', lambda g: g.inv.get('kiem')),
            ('thanh', lambda g: g.inv['thanh']),
            ('khoa', lambda g: g.inv['khoa']))

    def __init__(self, rw=448, rh=252, fov=76, inv=None):
        self.R = Renderer(rw, rh, fov)
        self.W = C5World()
        self.W.build()
        self.events = []
        self.eyelid = 0.0
        self.opt = {'fog': True, 'volume': 1.0}
        self._am = (-1.0, -1.0)
        self.next_chapter = False
        self.done = False
        # do mang sang tu chuong 4: den pin, sung phu phep, thanh gia, chia khoa
        self.inv = dict(torch=True, batt=1, sung_phep=True, khoa=True,
                        thanh=True, kiem=False, sot=False, chia=False, sg=True)
        if inv:
            for k in ('torch', 'batt', 'sung_phep', 'sg', 'khoa', 'thanh'):
                if k in inv:
                    self.inv[k] = inv[k]
        self.torch_batt = float((inv or {}).get('torch_batt', 120.0))
        self.torch_on = False
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['sung_phep'] else None
        # --- nguoi choi
        self.pos = np.array([C5_SPAWN[0], 0.0, C5_SPAWN[1]], np.float32)
        self.yaw, self.pitch = math.pi, -0.02
        self.vel_y = 0.0
        self.on_ground = True
        self.coyote = C5_COYOTE
        self.jump_buf = 0.0
        self.crouch = False
        self.eye_h = C5_EYE_STAND
        self.bob = 0.0
        self.step_t = 0.0
        self.step_cd = 0.0
        self.total = 0.0
        self.t = 0.0
        self.zone = 'duong'
        self.phase = 'ROAD'
        self.fade = 1.0
        self.white = 0.0
        self.red = 0.0
        self.toi = 0.0            # man hinh toi sam lai luc cui dau nghi
        self.flash = 0.0
        self.shake = 0.0
        self.dread = 0.0
        self.deaths = 0
        self.note = ""
        self.note_t = 0.0
        self.prompt = ""
        self.sub = None
        self.dlg = None
        self.talk = 0.0
        self.talk_key = None
        self.objective = "Đi tiếp"
        self.recoil = 0.0
        self.muzzle = 0.0
        self.ban_cd = 0.0
        self.dan = C5_BANG
        self.nap = 0.0
        self.nap_ting = False
        self.ct = 0.0             # dong ho cua canh dang dien
        self.seq_i = 0
        self.seq = []
        self.giu = False          # dang bi nam trong tay Chua Quy
        self.nam_dx = 0.0
        self.sung_yaw = 0.0
        self.sung_pitch = 0.0
        self.ban_t = -9.0         # luc nao thi loe chop lua dau nong
        self.no_t = -9.0          # luc nao thi tay con quy no tung
        self.chay_t = 0.0         # da chay duoc bao lau
        self.cui = 0.0            # cui dau xuong bao nhieu
        self.cui_tu = 0.17        # cui tu goc nhin nao
        self.chet_han = False     # chet that -> main.py cho lam lai ca game
        self.chet_t = 0.0
        self.hp = C5_HP           # mau o doan chay qua hanh lang quy
        self.bat_tu = 0.0
        self.tang_toc = False     # han tang toc cho de danh cho kich tinh
        self.tr = None            # con Quy Tuong (chi co trong canh DANH)
        self.nga_v = np.zeros(3, np.float32)
        self.khoi_tam = None      # cuon khoi do luc han cho do boc len o dau
        self.cho_dung = None      # cho nguoi choi dung suot doan noi chuyen
        self.sfx = C5Sfx()
        # --- Chua Quy
        # Han chi dung do nhin nguoi choi: khong con cai tay roi de tum ai,
        # hai canh tay nam san trong hinh khoi cua than.
        self.quy = Node(c5_build_quy_than())
        self.quy_nodes = [self.quy]
        for nd in self.quy_nodes:
            nd.zone = 'duong'
            nd.visible = False
            self.W.always.append(nd)
        self.quy_light = Light((C5_LORD_X, 7.4, C5_LORD_Z + 1.6),
                              C5_QUY_MAT, 0.0, 24.0)
        # --- nguoi trong hoi tuong
        self.ng = {}
        for ten, i in (('me', 1), ('bo', 0), ('nguoi_la', 2)):
            self.ng[ten] = build_person(i)
        self.h_me = Node(c5_build_me_quy())
        self.h_me_dau = Node(self.ng['me']['h'])
        self.h_me_tay = Node(c5_build_tay_ve())
        self.h_bo = Node(self.ng['bo']['b'])
        self.h_bo_dau = Node(self.ng['bo']['h'])
        self.h_bo_chanL = Node(self.ng['bo']['legL'])
        self.h_bo_chanR = Node(self.ng['bo']['legR'])
        self.h_xe = Node(c5_build_xe())
        self.h_mau = Node(c5_build_vung_mau())
        self.h_me2 = Node(self.ng['me']['bs'])
        self.h_me2_dau = Node(self.ng['me']['h'])
        self.h_la = Node(self.ng['nguoi_la']['bs'])
        self.h_la_dau = Node(self.ng['nguoi_la']['h'])
        self.h_me2_tien = Node(c5_build_nam_tien())
        self.h_me2_dau = Node(c5_nghieng_dau(self.ng['me']['h'], -.56))
        self.bua = [Node(c5_build_net_bua(i)) for i in range(9)]
        self.bua.append(Node(c5_build_so_18()))   # net cuoi: so 18
        self.khoi = [Node(c5_build_khoi(.13 + .022 * i)) for i in range(7)]
        for nd, khu in ([(n, 'h1') for n in (self.h_me, self.h_me_dau,
                                             self.h_me_tay)]
                        + [(n, 'h1') for n in self.bua]
                        + [(n, 'h1') for n in self.khoi]
                        + [(n, 'h2') for n in (self.h_bo, self.h_bo_dau,
                                               self.h_bo_chanL,
                                               self.h_bo_chanR, self.h_xe,
                                               self.h_mau)]
                        + [(n, 'h3') for n in (self.h_me2, self.h_me2_dau,
                                               self.h_la, self.h_la_dau,
                                               self.h_me2_tien)]):
            nd.zone = khu
            nd.visible = False
            self.W.always.append(nd)
        # --- Quy Tuong va doan tuy tung cua no
        self.tuong = Node(c5_build_tuong_quy(False))
        self.tuong_dien = Node(c5_build_tuong_quy(True))
        self.tuong_kiem = Node(c5_build_kiem_tuong())
        self.tuong_tuong = Node(c5_build_tuong_chan())
        self.vong_no = Node(c5_build_vong_no())
        self.no_sang = Node(c5_build_no_sang())
        for nd in (self.tuong, self.tuong_dien, self.tuong_kiem,
                   self.tuong_tuong, self.vong_no, self.no_sang):
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
        self.cong_mesh = c5_build_cong_phep()
        self.cong = []
        for _ in range(C5_T_CONG_SO):
            nd = Node(self.cong_mesh)
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
            self.cong.append(dict(nd=nd, t=0.0, p=np.zeros(3, np.float32)))
        self.kiem_mesh = c5_build_kiem_bay()
        self.kiem_bay = []
        for _ in range(C5_T_CONG_SO * 2):
            nd = Node(self.kiem_mesh)
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
            self.kiem_bay.append(dict(nd=nd, song=False,
                                      p=np.zeros(3, np.float32),
                                      v=np.zeros(3, np.float32)))
        self.dt_mesh = c5_build_de_tu()
        self.de_tu = []
        for _ in range(6):
            nd = Node(self.dt_mesh)
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
            self.de_tu.append(dict(nd=nd, song=False, hp=0,
                                   p=np.zeros(3, np.float32), cd=0.0))
        # --- than nguoi choi, chi hien o goc nhin thu ba
        self.nc_than = Node(c5_build_nguoi())
        self.nc_tay = Node(c5_build_tay_cam())
        self.nc_chan = [Node(c5_build_chan()), Node(c5_build_chan())]
        self.nc_vk = {'sung': Node(c5_build_sung_cam()),
                      'sot': Node(c5_build_sot_cam()),
                      'kiem': Node(c5_build_kiem_cam())}
        self.nc_nodes = ([self.nc_than, self.nc_tay] + self.nc_chan
                         + list(self.nc_vk.values()))
        for nd in self.nc_nodes:
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
        self.buoc = 0.0           # nhip chan khi di
        self.truoc_x = 0.0
        self.truoc_z = 0.0
        self.cam_xa = C5_TPS_XA   # lan chuot keo xa keo gan
        self.cam_p = None         # cho may quay dang thuc su o
        self.cong_ve = Node(dn_build_gate())
        self.cong_ve.zone = 'dau'
        self.cong_ve.visible = False
        self.W.always.append(self.cong_ve)
        self.cong_light = Light((C5_SAN_X, 3.0, C5_SAN_Z + 25.0),
                                (255, 238, 212), 0.0, 20.0)
        self.tuong_light = Light((0.0, 2.0, 0.0), (255, 96, 74), 0.0, 22.0)
        # San toi om ma nhin tu sau lung thi nhan vat thanh mot vet den. Cho
        # cay sung phep hat ra mot quang sang yeu de con nhin ra hinh nguoi.
        self.nc_light = Light((0.0, 1.2, 0.0), (206, 176, 150), 0.0, 5.0)
        self.no_light = Light((0.0, 1.4, 0.0), (255, 170, 110), 0.0, 30.0)
        # --- mau toe ra khi chem: mot bo hat dung quay vong
        self.mau_mesh = c5_build_mau_toe()
        self.hat_mau = []
        for _ in range(C5_MAU_SO):
            nd = Node(self.mau_mesh)
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
            self.hat_mau.append(dict(nd=nd, p=np.zeros(3, np.float32),
                                     v=np.zeros(3, np.float32), t=0.0))
        self.mau_i = 0
        # --- xac quy nam lai mot luc
        self.xac_mesh = c5_build_xac_quy()
        self.xac = []
        for _ in range(8):
            nd = Node(self.xac_mesh)
            nd.zone = 'dau'
            nd.visible = False
            self.W.always.append(nd)
            self.xac.append(dict(nd=nd, t=0.0))
        self.xac_i = 0
        # --- vat ki la: bay len roi no, cuu nguoi choi mot lan
        self.nong_light = Light((0.0, 1.4, 0.0), (255, 228, 176), 0.0, 17.0)
        self.dan_sot = C5_SOT_BANG
        self.nap_xong_la = 'sung'
        self.kiem_t = 0.0        # dang giua nhat chem thi con bao lau
        self.kiem_da = False     # nhat nay da an ai chua
        self.so_chem = 0         # chem duoc bao nhieu con
        self.bua_light = Light((C5_H1[0], .6, C5_H1[1]), (236, 40, 34), 0.0, 6.0)
        self.xe_light = Light((C5_H2[0], 1.0, C5_H2[1]), (255, 244, 206), 0.0, 14.0)
        # --- den, tay
        self.torch_light = Light((0, 0, 0), (255, 246, 216), 0.0, 9.5,
                                 direction=(0, 0, -1), inner_deg=17, outer_deg=35)
        self.flash_gun = Light((0, 0, 0), (255, 216, 140), 0.0, 10.0)
        self.vmHand = Node(dn_vm_hand(1))
        self.vmGun = Node(c4_vm_luc_bac(1))
        self.vmSg = Node(c4_vm_sg_phep(1))
        self.vmSgFlash = Node(dn_vm_sg_chop(1))
        self.vmFlash = Node(vm_muzzle(1))
        self.vmBang = Node(vm_bang_dan(1))
        self.vmKiem = Node(c5_vm_kiem(1))
        self.vmSot = Node(c5_vm_sot(1))
        self.vms = [self.vmHand, self.vmGun, self.vmFlash, self.vmBang,
                    self.vmKiem, self.vmSot, self.vmSg, self.vmSgFlash]

    # ------------------------------------------------------------ Chua Quy
    def hien_quy(self, on=True):
        for nd in self.quy_nodes:
            nd.visible = on

    # ------------------------------------------------------------ bo xuong
    # ------------------------------------------------------------ loi thoai
    def say(self, who, text, dur, delay=0.0):
        self.sub = (who, text, self.total + delay + dur, self.total + delay)

    def start_dialog(self, lines, then=None):
        if not lines:                 # chua co cau nao (cho Khoi viet sau): chay tiep luon
            if then:
                then()
            return
        self.dlg = {'lines': list(lines), 'i': 0, 'then': then}
        self.sub = None

    def nhip_nhai(self):
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            key = ('dlg', id(self.dlg), self.dlg['i'])
        elif self.sub and self.total >= self.sub[3]:
            who, txt = self.sub[0], self.sub[1]
            key = ('sub', who, txt)
        else:
            who, txt, key = None, "", None
        if key != self.talk_key:
            self.talk_key = key
            self.talk = ng_lau_nhai(txt) if who else 0.0

    def advance_dialog(self):
        if not self.dlg:
            return
        self.dlg['i'] += 1
        if self.dlg['i'] >= len(self.dlg['lines']):
            then = self.dlg['then']
            self.dlg = None
            self.talk = 0.0
            self.talk_key = None
            if then:
                then()

    def toast(self, text, dur=2.6):
        self.note = text
        self.note_t = self.total + dur

    # ------------------------------------------------------------ do cam
    def co(self, k):
        return self.hL == k or self.hR == k

    def thanh_do(self):
        slots = [dict(id='tay', label='Trống', have=True)]
        for k, co in self.O_DO:
            slots.append(dict(id=k, label=self.TEN_DO.get(k, k),
                              have=bool(co(self))))
        idx = {st['id']: i for i, st in enumerate(slots)}
        return slots, {'L': idx.get(self.hL or 'tay', 0),
                       'R': idx.get(self.hR or 'tay', 0)}

    def ds_do(self):
        return [k for k, co in self.O_DO if co(self)]

    def pack_view(self):
        do = []
        if self.inv['sung_phep']:
            do.append(("Súng lục bạc  ·  đạn ∞", 'sung'))
        if self.inv.get('sg'):
            do.append(("Shotgun  ·  đạn ∞", 'sg'))
        if self.inv['torch']:
            do.append((f"Đèn pin  ·  pin {max(0, int(self.torch_batt / 210 * 100))}%",
                       'den'))
        if self.inv['batt']:
            do.append((f"Viên pin  x{self.inv['batt']}", None))
        if self.inv['thanh']:
            do.append(("Thánh giá", 'thanh'))
        if self.inv['khoa']:
            do.append(("Chìa khoá Vật Tế rớt ra", 'khoa'))
        if self.inv.get('kiem'):
            do.append(("Kiếm  ·  cuộn giấy hoá ra", 'kiem'))
        if self.inv.get('sot'):
            do.append(("Súng sốt  ·  thánh giá hoá ra", 'sot'))
        if self.inv.get('chia'):
            do.append(("Chìa khoá về thế giới thực", None))
        return do

    def pack_unequip(self, hand):
        if hand == 'L':
            self.hL = None
        else:
            self.hR = None

    def pack_equip(self, item_id):
        if item_id not in self.ds_do():
            return
        if self.hR == item_id or self.hL == item_id:
            return
        if self.hR is None:
            self.hR = item_id
        elif self.hL is None:
            self.hL = item_id
        else:
            self.hR = item_id

    def doi_tay(self, hand, d=0, slot=0):
        """Doi mon do tren tay. Bam vao o chua co do thi khong doi gi ca."""
        slots, _ = self.thanh_do()
        co = [st['id'] for st in slots if st['have']]
        khac = self.hL if hand == 'R' else self.hR
        if slot:
            k = slot - 1
            if 0 <= k < len(slots) and (slots[k]['have'] or k == 0):
                m = None if slots[k]['id'] == 'tay' else slots[k]['id']
                if m != khac:
                    setattr(self, 'hR' if hand == 'R' else 'hL', m)
            return
        cur = self.hR if hand == 'R' else self.hL
        i = co.index(cur) if cur in co else 0
        for _ in range(len(co)):
            i = (i + (1 if d >= 0 else -1)) % len(co)
            m = None if co[i] == 'tay' else co[i]
            if m != khac:
                setattr(self, 'hR' if hand == 'R' else 'hL', m)
                return

    def swap_hands(self):
        self.hL, self.hR = self.hR, self.hL

    # ------------------------------------------------------------ sung
    def du_tru(self):
        return 10 ** 9

    def nap_uu_tien(self, inp):
        return False          # sung da phu phep, khong bao gio phai nap

    def nap_dan(self):
        if self.nap > 0 or not self.co('sung'):
            return False
        self.nap_xong_la = 'sung'
        if self.dan >= C5_BANG:
            self.toast("Băng đạn đã đầy.")
            return False
        self.nap = C5_NAP_LAU
        self.nap_ting = False
        self.sfx.play('nap_phep', .7)
        return True

    def ban(self):
        """Sung luc bac da phu phep: khong het dan, bam nhanh ban nhanh.
        Sat thuong van nhu cu."""
        if self.ban_cd > 0 or not self.co('sung'):
            return
        self.ban_cd = C4_BAN_CD_BAC
        self.recoil = 1.0
        self.muzzle = .07
        self.sfx.play('ban', .8)
        self.dan_trung()

    def ban_sg(self):
        """Shotgun da phu phep: khong het dan, tam manh toe ra nhu sung sot."""
        if self.ban_cd > 0 or not self.co('sg'):
            return
        self.ban_cd = C4_SG_CD
        self.recoil = 1.6
        self.muzzle = .085
        self.shake = max(self.shake, .024)
        self.sfx.play('shotgun', 1.0)
        self.ban_tia(C5_SOT_DON, C5_SOT_XA, C5_SOT_TRUNG,
                     goc_toe=C5_SOT_GOC, so=C5_SOT_VIEN)

    def dat_may(self, p, nhin):
        """Dat camera o p, ngo ve nhin. Dung cho cac canh hoi tuong."""
        self.pos = np.array([p[0], p[1] - C5_EYE_STAND, p[2]], np.float32)
        dx, dy, dz = nhin[0] - p[0], nhin[1] - p[1], nhin[2] - p[2]
        self.yaw = math.atan2(-dx, -dz)
        self.pitch = math.atan2(dy, math.hypot(dx, dz))
        self.bob = 0.0
        self.vel_y = 0.0

    def look(self, rel):
        dx, dy = rel
        self.yaw -= dx * C5_MOUSE_SENS
        self.pitch = max(-1.45, min(1.45, self.pitch - dy * C5_MOUSE_SENS))

    # ------------------------------------------------------------ cac canh
    def dau_quy(self):
        """Dau Chua Quy: cho nguoi choi ngang mat len nhin.

        Doc thang vi tri node vi han doi cho: lan dau o tren duong do, lan
        sau o giua san dau."""
        p = self.quy.pos
        return (float(p[0]), float(p[1]) + 7.90, float(p[2]))

    def dat_quy_dung(self):
        """Han chi dung yen do, khong tum ai."""
        if self.zone == 'duong':
            self.quy.pos = np.array([C5_LORD_X, 0.0, C5_LORD_Z], np.float32)
            self.quy.yaw = 0.0       # mesh ngo ve +Z -> nhin ve phia nguoi choi

    def bat_dau_hien(self):
        """Dang di thi han hien len o phia sau. Nguoi choi quay dau lai."""
        self.phase = 'HIEN'
        self.ct = 0.0
        self.seq_i = 0
        self.giu = True
        self.objective = ""
        self.prompt = ""
        self.cho_dung = self.pos.copy()   # ghim cho dung: ba canh hoi tuong
        self.sfx.play('rumble', .9)       # keo nguoi choi sang tan khu khac

        self.dat_seq([
            (0.05, lambda: self.hien_quy(True)),
            (0.05, lambda: setattr(self, 'quy_sang', True)),
            (0.90, lambda: self.sfx.play('growl', .95)),
            (C5_QUAY_LAU + 0.9, self.bat_dau_gap),
        ])

    def bat_dau_gap(self):
        """Hai ben noi chuyen. Han hoi truoc."""
        self.phase = 'GAP'
        self.ct = 0.0
        self.sfx.play('quy_noi', .85)
        self.start_dialog(C5_LOI_THU, then=self.vao_san)

    def bat_dau_nghi(self):
        """Cui dau xuong, man hinh toi sam lai nhu dang nghi."""
        self.phase = 'NGHI'
        self.ct = 0.0
        self.cui = 0.0
        self.cui_tu = self.pitch
        self.sfx.play('rumble', .5)

    def vao_hoi(self, n):
        """Chuyen sang mot canh hoi tuong. Tat tay, dat may quay."""
        self.phase = 'HOI%d' % n
        self.ct = 0.0
        self.seq_i = 0
        self.zone = 'h%d' % n
        self.toi = 1.0
        self.giu = True
        self.dlg = None
        self.sub = None
        if n == 1:
            cx, cz = C5_H1
            for nd in (self.h_me, self.h_me_dau, self.h_me_tay):
                nd.visible = True
            # quy o ria vong bua, quay mat vao giua vong
            self.h_me.pos = np.array([cx + .20, 0.0, cz + 1.62], np.float32)
            self.h_me.yaw = 0.0                        # mesh ngo -Z -> nhin ve bua
            self.h_me_dau.pos = np.array([cx + .20, 1.02, cz + 1.26], np.float32)
            self.h_me_dau.yaw = 0.0
            self.h_me_dau.pitch = .62                  # cui gam dau nhin xuong san
            self.h_me_tay.visible = True
            self.bua_light.intensity = 0.0
            self.dat_may((cx + 2.45, 1.62, cz - 1.35), (cx + .20, .45, cz + .55))
            self.dat_seq([
                (0.40, lambda: self.sfx.play('bua', .7)),
                (1.20, lambda: self.say("Mẹ", "Con này con cho ngài. Nhưng để "
                                        "tôi nuôi nó thêm một thời gian đã.",
                                        4.2)),
                (6.00, lambda: self.say("Mẹ", "Mười tám năm. Đến sinh nhật thứ "
                                        "mười tám của nó thì ngài tới lấy.",
                                        4.4)),
                (C5_BUA_T18, self.hien_so_18),
            ])
        elif n == 2:
            cx, cz = C5_H2
            for nd in (self.h_bo, self.h_bo_dau, self.h_bo_chanL,
                       self.h_bo_chanR, self.h_xe):
                nd.visible = True
            self.h_mau.visible = False
            self.h_xe.pos = np.array([cx + C5_XE_X0, 0.0, cz - 1.70], np.float32)
            self.h_xe.yaw = -math.pi / 2                # chay ve huong -X
            self.xe_light.intensity = 0.0
            self.bo_bay = None
            self.dat_may((cx - 9.6, 2.45, cz - 8.2), (cx + .40, 1.10, cz + 1.0))
            self.dat_seq([(C5_XE_T0, lambda: self.sfx.play('xe', .95)),
                          (C5_TONG_T, self.tong_xe)])
        else:
            cx, cz = C5_H3
            for nd in (self.h_me2, self.h_me2_dau, self.h_la, self.h_la_dau):
                nd.visible = True
            # ngoi sat canh nhau: co sat vai thi nga dau vao vai moi ra hinh
            self.h_me2.pos = np.array([cx - .30, .18, cz + .88], np.float32)
            self.h_me2.yaw = 0.0
            self.h_me2_dau.pos = np.array([cx - .12, 1.26, cz + .86], np.float32)
            self.h_me2_dau.yaw = .18       # nga dau sang vai nguoi ben canh
            self.h_la.pos = np.array([cx + .34, .18, cz + .88], np.float32)
            self.h_la.yaw = 0.0
            self.h_la_dau.pos = np.array([cx + .34, 1.37, cz + .87], np.float32)
            self.h_la_dau.yaw = 0.0
            self.h_me2_tien.visible = True       # nam tien cam tren tay
            self.h_me2_tien.pos = np.array([cx - .52, .96, cz + .40], np.float32)
            self.dat_may((cx - .05, 1.52, cz - 2.55), (cx + .02, 1.06, cz + .90))
            self.dat_seq([])

    def hien_so_18(self):
        """So 18 noi len khoi vong bua. Day la han cua ban giao keo."""
        self.bua[-1].visible = True
        self.so18_t = self.ct
        self.flash = .55
        self.sfx.play('chime', .55)
        self.sfx.play('bua', .8)

    def tong_xe(self):
        """Cai xe tong vao nguoi bo."""
        self.sfx.play('tong', 1.0)
        self.shake = .030
        self.red = .55
        p = self.h_bo.pos.copy()
        self.bo_bay = (float(p[0]), float(p[1]), float(p[2]), self.ct)

    def het_hoi(self):
        """Xong ba canh hoi tuong: cau nhan ra su that."""
        self.phase = 'KET'
        self.ct = 0.0
        self.zone = 'duong'
        self.toi = 0.92
        self.start_dialog([
        ], then=self.bat_dau_ngang)

    # ------------------------- doan sau: han cho do roi bien mat -----------
    def bat_dau_thang(self):
        """Quy Tuong guc. Chua Quy quay lai."""
        self.phase = 'THANG'
        self.ct = 0.0
        self.giu = True
        self.objective = ""
        self.prompt = ""
        self.white = max(self.white, .35)
        self.dat_seq([(2.00, self.quy_quay_lai)])

    def quy_quay_lai(self):
        """Han hien lai giua san, hoi cau hoi dan vao hoi tuong."""
        self.phase = 'QUY2'
        self.ct = 0.0
        self.quy.pos = np.array([C5_SAN_X, 0.0, C5_SAN_Z + 13.0], np.float32)
        self.quy.yaw = 0.0
        self.hien_quy(True)
        self.quy_sang = True
        self.cho_dung = self.pos.copy()
        self.sfx.play('rumble', .8)
        self.sfx.play('quy_noi', .85)
        self.start_dialog(C5_LOI_BAN, then=self.bat_dau_nghi)

    def bat_dau_ngang(self):
        """Xong hoi tuong: ngang mat len nhin lai han de hoi."""
        self.phase = 'NGANG'
        self.ct = 0.0
        self.zone = 'duong'
        self.giu = True
        self.dat_seq([(1.60, lambda: self.sfx.play('growl', .55))])

    def bat_dau_hoig(self):
        """Xong hoi tuong: han dua chia khoa ve the gioi thuc."""
        self.phase = 'HOIG'
        self.ct = 0.0
        self.sfx.play('quy_noi', .70)
        self.sfx.play('chime', .75)
        self.inv['chia'] = True
        self.start_dialog(C5_LOI_CHIA, then=self.bat_dau_bien)

    def bat_dau_bien(self):
        """Han bien mat. Duong do toi lai, chi con cai cong o cuoi."""
        self.phase = 'BIEN'
        self.ct = 0.0
        self.sfx.play('rumble', .8)
        self.shake = max(self.shake, .030)
        self.dat_seq([
            (1.25, lambda: self.hien_quy(False)),
            (1.25, lambda: setattr(self, 'quy_sang', False)),
            (2.60, self.bat_dau_dibo),
        ])

    def bat_dau_dibo(self):
        """Han tat. Cai cong ve the gioi thuc moc len giua san."""
        self.phase = 'DIBO'
        self.ct = 0.0
        self.giu = False
        self.cho_dung = None
        self.objective = "Tra chìa khoá vào cánh cổng"
        self.cong_ve.pos = np.array([C5_SAN_X, 0.0, C5_SAN_Z + 25.0],
                                    np.float32)
        self.cong_ve.visible = True
        # Quay nguoi ve dung phia cai cong. Tran danh ket thuc o dau thi khong
        # biet truoc, nen khong the cu the yaw = pi roi hy vong la dung huong.
        d = self.cong_ve.pos - self.pos
        self.yaw = math.atan2(-float(d[0]), -float(d[2]))
        self.pitch = max(-.3, min(.3, self.pitch))
        self.sfx.play('chime', .6)

    def gan_cong_ve(self):
        return (self.phase == 'DIBO' and self.inv.get('chia')
                and math.hypot(float(self.pos[0]) - C5_SAN_X,
                               float(self.pos[2]) - (C5_SAN_Z + 25.0)) < 3.6)

    def tra_chia(self):
        """Tra chia khoa vao cong: het chuong."""
        self.phase = 'MOCONG'
        self.ct = 0.0
        self.giu = True
        self.prompt = ""
        self.objective = ""
        self.sfx.play('chime', 1.0)
        self.sfx.play('rumble', .5)
        self.start_dialog([
        ], then=self.het_chuong)

    def het_chuong(self):
        self.phase = 'END'
        self.ct = 0.0
        self.white = .9

    # ----------------------------------------------- muoi canh cong
    # ----------------------------------------------- hanh lang lu quy
    def toe_mau(self, p, huong=None, so=7, manh=1.0):
        """Ban may hat mau ra tu mot diem."""
        rng = np.random.default_rng(int(self.total * 997) & 0xffff)
        for _ in range(so):
            h = self.hat_mau[self.mau_i]
            self.mau_i = (self.mau_i + 1) % len(self.hat_mau)
            h['p'] = np.array(p, np.float32).copy()
            v = rng.normal(0.0, 1.9, 3).astype(np.float32) * manh
            if huong is not None:
                v += np.array(huong, np.float32) * 2.6 * manh
            v[1] = abs(float(v[1])) * .7 + 1.4
            h['v'] = v
            h['t'] = C5_MAU_LAU
            h['nd'].visible = True

    def dat_xac(self, q):
        """Dat mot cai xac o cho con quy vua chet."""
        x = self.xac[self.xac_i]
        self.xac_i = (self.xac_i + 1) % len(self.xac)
        x['nd'].pos = np.array([float(q['p'][0]), 0.0, float(q['p'][2])],
                               np.float32)
        x['nd'].yaw = float(q['nd'].yaw)
        x['nd'].visible = True
        x['t'] = C5_XAC_LAU

    def quy_chet(self, q, manh=1.0):
        """Mot con quy dut hoi: mau toe, xac nam lai, roi tat."""
        q['hp'] = 0
        q['nd'].visible = False
        q['song'] = False
        self.so_chem += 1
        self.toe_mau((float(q['p'][0]), float(q['p'][1]) + 1.0,
                      float(q['p'][2])), so=8, manh=manh)
        self.dat_xac(q)
        self.sfx.play('xeo', .7)

    # ===================== danh nhau voi Quy Tuong =====================
    def muc_tieu(self):
        """Tat ca cai dang con song va an don duoc: Quy Tuong + lu de tu."""
        ds = []
        if self.tr and self.tr['hp'] > 0:
            ds.append(self.tr)
        ds.extend(d for d in self.de_tu if d['song'])
        return ds

    def tuong_chan_duong(self, a, b):
        """Buc tuong co nam chan giua hai diem a va b khong (nhin tu tren xuong).

        Nup sau tuong hoi mau thi phai thuc su nup duoc: dan khong xuyen qua,
        nguoi choi buoc phai vong ra sau."""
        if not self.tuong_tuong.visible:
            return False
        c = self.tuong_tuong.pos
        yw = float(self.tuong_tuong.yaw)
        hw = C5_T_TUONG_W / 2
        t1 = (float(c[0]) + math.cos(yw) * hw, float(c[2]) - math.sin(yw) * hw)
        t2 = (float(c[0]) - math.cos(yw) * hw, float(c[2]) + math.sin(yw) * hw)

        def cheo(o, p, q):
            return ((q[1] - o[1]) * (p[0] - o[0])
                    > (p[1] - o[1]) * (q[0] - o[0]))
        a2, b2 = (float(a[0]), float(a[2])), (float(b[0]), float(b[2]))
        return (cheo(a2, t1, t2) != cheo(b2, t1, t2)
                and cheo(a2, b2, t1) != cheo(a2, b2, t2))

    def diem_ngam(self, m):
        """Ngam vao giua nguoi no."""
        return np.array([float(m['p'][0]),
                         float(m['p'][1]) + (1.30 if m.get('trum') else .80),
                         float(m['p'][2])], np.float32)

    def an_don(self, m, don, huong=None, manh=1.0):
        """Mot muc tieu an don."""
        m['hp'] -= don
        p = self.diem_ngam(m)
        if m['hp'] <= 0:
            if m.get('trum'):
                self.tuong_guc()
            else:
                m['song'] = False
                m['nd'].visible = False
                self.toe_mau(p, so=8, manh=1.4)
                self.dat_xac(m)
                self.sfx.play('xeo', .7)
            return
        self.toe_mau(p, huong=huong, so=4, manh=manh)
        self.sfx.play('trung', .42)
        if m.get('trum'):
            self.tr['lien'] += 1
            self.tr['lien_t'] = 1.8      # ngung ban mot luc thi dem nguoi di
            self.tr['nhay'] = .12

    def ban_tia(self, don, xa, lech, goc_toe=0.0, so=1):
        """Ban mot hoac nhieu tia tu nguoi choi ra. Tra ve so tia trung."""
        e, f = self.tia_ngam()
        ngang = np.array([float(f[2]), 0.0, -float(f[0])], np.float32)
        n = float(np.linalg.norm(ngang)) or 1.0
        ngang /= n
        doc = np.cross(f, ngang)
        rng = np.random.default_rng(int(self.total * 9973) & 0xffff)
        ds = self.muc_tieu()
        mat = self.eye_pos()
        mat = np.array([float(mat[0]), float(mat[1]), float(mat[2])],
                       np.float32)
        trung = 0
        for i in range(so):
            tia = f
            if goc_toe > 0:
                a, r = float(rng.uniform(0, 6.283)), float(rng.uniform(0, goc_toe))
                tia = f + (ngang * math.cos(a) + doc * math.sin(a)) * math.tan(r)
                tia = tia / (float(np.linalg.norm(tia)) or 1.0)
            tot, gan = None, 1e9
            for m in ds:
                c = self.diem_ngam(m)
                d = c - np.array([float(e[0]), float(e[1]), float(e[2])],
                                 np.float32)
                kc = float(np.linalg.norm(d))
                # tam ban do tu NGUOI CHOI, khong phai tu may quay
                if float(np.linalg.norm(c - mat)) > xa:
                    continue
                if kc < .01 or kc >= gan:
                    continue
                sau = float((d * tia).sum())
                if sau <= 0:
                    continue
                if math.sqrt(max(0.0, kc * kc - sau * sau)) > lech:
                    continue
                if m.get('trum') and self.tuong_chan_duong(e, c):
                    continue          # buc tuong nam chan giua: dan khong toi
                tot, gan = m, kc
            if tot is not None:
                self.an_don(tot, don, huong=tia)
                trung += 1
                ds = self.muc_tieu()
        return trung

    def dan_trung(self):
        """Mot vien sung phu phep."""
        self.ban_tia(C5_DAN_DON, C5_DAN_XA, C5_DAN_TRUNG)

    def ban_sot(self):
        """Mot phat sung sot: tam manh toe ra, gan moi dau."""
        if self.ban_cd > 0 or self.nap > 0:
            return
        if self.dan_sot <= 0:
            self.nap_sot()
            return
        self.dan_sot -= 1
        self.ban_cd = 0.62
        self.recoil = 1.0
        self.muzzle = .085
        self.shake = max(self.shake, .022)
        self.sfx.play('ban', 1.0)
        self.ban_tia(C5_SOT_DON, C5_SOT_XA, C5_SOT_TRUNG,
                     goc_toe=C5_SOT_GOC, so=C5_SOT_VIEN)
        if self.dan_sot == 0:
            self.nap_sot()

    def nap_sot(self):
        if self.nap > 0 or self.dan_sot >= C5_SOT_BANG:
            return
        self.nap = C5_SOT_NAP
        self.nap_ting = False
        self.nap_xong_la = 'sot'
        self.sfx.play('nap_ra', .5)

    def chem(self):
        """Vung mot nhat kiem."""
        if self.kiem_t > 0 or not self.co('kiem'):
            return
        self.kiem_t = C5_KIEM_LAU
        self.kiem_da = False
        self.sfx.play('vung', .55)

    def kiem_an(self):
        """Giua nhat chem: cai gi trong tam thi chiu don."""
        self.kiem_da = True
        # Chem thi do tu nguoi choi: tam kiem co 2,7 m, lay tu may quay thi
        # vung mot nhat la cham duoc cai cach do 7 m.
        e, f = self.eye_pos(), self.forward()
        e = np.array([float(e[0]), float(e[1]), float(e[2])], np.float32)
        trung = 0
        for m in self.muc_tieu():
            c = self.diem_ngam(m)
            d = c - np.array([float(e[0]), float(e[1]), float(e[2])], np.float32)
            kc = float(np.linalg.norm(d))
            if kc > C5_KIEM_XA or kc < .01:
                continue
            if math.acos(max(-1.0, min(1.0, float((d / kc * f).sum())))) > C5_KIEM_GOC:
                continue
            if m.get('trum') and self.tuong_chan_duong(e, c):
                continue
            self.an_don(m, C5_KIEM_DON, huong=(d / kc), manh=.9)
            trung += 1
        if trung:
            self.shake = max(self.shake, .016)
            self.sfx.play('xeo', .45)

    # --------------------------------------------------- nguoi choi an don
    def nguoi_an_don(self, don, tu=None, hat=False):
        """Nguoi choi an mot don. hat=True thi bi hat nga ra."""
        if self.bat_tu > 0 or self.phase != 'DANH':
            return
        self.hp -= don
        self.bat_tu = C5_BAT_TU
        self.red = max(self.red, .80)
        self.shake = max(self.shake, .030)
        self.sfx.play('trung', .95)
        if self.hp <= 0:
            self.hp = 0
            self.thua()
        elif hat:
            self.bat_dau_nga(tu)

    def bat_dau_nga(self, tu=None):
        """Bi vu no hat bay ra roi nga xuong dat."""
        self.phase = 'NGA'
        self.ct = 0.0
        self.giu = True
        self.bat_tu = C5_NGA_LAU + .4
        v = np.array([0.0, 0.0, 1.0], np.float32)
        if tu is not None:
            d = self.pos - np.array([float(tu[0]), 0.0, float(tu[2])],
                                    np.float32)
            d[1] = 0.0
            n = float(np.linalg.norm(d))
            if n > .01:
                v = d / n
        self.nga_v = v * C5_NGA_BAY
        self.sfx.play('trung', 1.0)
        self.shake = max(self.shake, .055)

    def dien_nga(self, dt):
        """Bay ra, nga xuong, roi tu dung day. Thay vi chet dung tai cho."""
        self.ct += dt
        k = min(1.0, self.ct / C5_NGA_LAU)
        if self.ct < .45:                        # con dang truot tren dat
            self.pos[0] += float(self.nga_v[0]) * dt * (1.0 - self.ct / .45)
            self.pos[2] += float(self.nga_v[2]) * dt * (1.0 - self.ct / .45)
            self.giu_trong_san()
        xuong = min(1.0, self.ct / .30)
        len_ = max(0.0, (self.ct - C5_NGA_LAU * .62) / (C5_NGA_LAU * .38))
        cao = (1.0 - xuong) + len_
        self.eye_h = .28 + (C5_EYE_STAND - .28) * max(0.0, min(1.0, cao))
        self.red = max(0.0, self.red - dt * .55)
        self.dien_tran(dt)
        if k >= 1.0:
            self.phase = 'DANH'
            self.giu = False
            self.eye_h = C5_EYE_STAND

    def thua(self):
        """Thua con Quy Tuong: bi phong an nhu thang xuong truoc kia."""
        self.phase = 'PHONGAN'
        self.ct = 0.0
        self.giu = True
        self.objective = ""
        self.prompt = ""
        self.dlg = None
        self.red = 1.0
        self.sfx.play('die', 1.0)
        self.toast("Phong ấn. Không biết bao lâu nữa mới có người tới.", 3.4)
        self.chet_han = True
        self.chet_t = 3.4

    def giu_trong_san(self):
        """Keo nguoi choi lai neu di qua xa khoi giua san."""
        dx = float(self.pos[0]) - C5_SAN_X
        dz = float(self.pos[2]) - C5_SAN_Z
        r = math.hypot(dx, dz)
        if r > C5_SAN_R:
            self.pos[0] = C5_SAN_X + dx / r * C5_SAN_R
            self.pos[2] = C5_SAN_Z + dz / r * C5_SAN_R

    # ===================== nao con Quy Tuong =====================
    def vao_san(self):
        """Han bien mat, san dau hien ra, hai mon do bien hinh."""
        self.phase = 'DOI'
        self.ct = 0.0
        self.zone = 'dau'
        self.giu = True
        self.white = .9
        self.toi = 0.0
        self.hp = C5_HP
        self.bat_tu = 1.2
        self.pos[:] = (C5_SAN_X, 0.0, C5_SAN_Z - 14.0)
        self.yaw = math.pi
        self.pitch = 0.0
        self.vel_y = 0.0
        self.hien_quy(False)
        self.dat_seq([
            (0.90, self.bien_do),
            (2.60, self.trieu_tuong),
        ])

    def bien_do(self):
        """Cuon giay thanh kiem, thanh gia thanh khau sung sot."""
        self.inv['kiem'] = bool(self.inv.get('cuon', True))
        self.inv['sot'] = bool(self.inv.get('thanh', True))
        self.inv['thanh'] = False
        self.dan_sot = C5_SOT_BANG
        self.tang_toc = True
        self.hR = 'sung' if self.inv['sung_phep'] else 'sot'
        self.hL = 'den' if self.inv['torch'] else None
        self.torch_on = bool(self.inv['torch'])
        if self.torch_batt < 150.0:
            self.torch_batt = 240.0
        self.sfx.play('chime', .75)
        self.toast("Cuộn giấy duỗi ra thành một lưỡi kiếm. "
                   "Thánh giá nặng trĩu xuống thành một khẩu súng.", 4.2)

    def trieu_tuong(self):
        """Han trieu con Quy Tuong ra roi tu bien mat."""
        self.phase = 'DANH'
        self.ct = 0.0
        self.giu = False
        self.objective = "Đánh thắng Quỷ Tướng"
        rng = np.random.default_rng(1813)
        self.tr = dict(trum=True, song=True, hp=C5_T_MAU,
                       p=np.array([C5_SAN_X, 0.0, C5_SAN_Z + 10.0], np.float32),
                       yaw=0.0, state='di', t=0.0, lien=0, nhay=0.0,
                       dien=False, rng=rng,
                       cd_lao=2.2, cd_cong=4.0, cd_no=7.5, cd_dt=0.0,
                       cd_tuong=C5_T_TUONG_CHO)
        self.tuong.visible = True
        self.tuong_kiem.visible = True
        self.sfx.play('rumble', .9)
        self.sfx.play('growl', 1.0)
        self.toast("Nó cao hơn mình nửa cái đầu, và nó có kiếm.", 3.0)

    def tuong_guc(self):
        """Quy Tuong het mau."""
        self.tr['hp'] = 0
        self.tr['song'] = False
        self.tr['state'] = 'chet'
        self.tuong.visible = False
        self.tuong_dien.visible = False
        self.tuong_kiem.visible = False
        self.tuong_tuong.visible = False
        self.vong_no.visible = False
        for c in self.cong:
            c['nd'].visible = False
            c['t'] = 0.0
        for k in self.kiem_bay:
            k['song'] = False
            k['nd'].visible = False
        self.toe_mau(self.diem_ngam(self.tr), so=12, manh=2.0)
        self.sfx.play('xeo', 1.0)
        self.shake = max(self.shake, .05)
        self.bat_dau_thang()

    # ----------------------------------------------------------- tung chieu
    def tuong_dat(self):
        """Dat hinh con Quy Tuong theo vi tri va trang thai hien tai."""
        tr = self.tr
        if not tr or not tr['song']:
            return
        p = np.array([float(tr['p'][0]), 0.0, float(tr['p'][2])], np.float32)
        nd = self.tuong_dien if tr['dien'] else self.tuong
        khac = self.tuong if tr['dien'] else self.tuong_dien
        nd.visible = True
        khac.visible = False
        nd.pos = p
        nd.yaw = tr['yaw']
        # kiem cam o tay phai, giuong len khi sap lao
        gio = 0.0
        if tr['state'] == 'baolao':
            gio = min(1.0, tr['t'] / C5_T_LAO_BAO)
        elif tr['state'] == 'lao':
            gio = 1.0
        cs, sn = math.cos(tr['yaw']), math.sin(tr['yaw'])
        ox, oz = .52, .30 + gio * .45
        self.tuong_kiem.visible = True
        self.tuong_kiem.pos = p + np.array(
            [ox * cs + oz * sn, 0.72 + gio * .55, -ox * sn + oz * cs],
            np.float32)
        self.tuong_kiem.yaw = tr['yaw']
        self.tuong_kiem.pitch = -gio * 1.15
        self.tuong_light.pos = p + np.array([0.0, 1.8, 0.0], np.float32)
        self.tuong_light.intensity = (2.9 if tr['dien'] else 1.5) + tr['nhay'] * 6

    def tuong_quay(self, dt, nhanh=4.0):
        """Quay mat ve phia nguoi choi."""
        tr = self.tr
        d = self.pos - tr['p']
        muon = math.atan2(float(d[0]), float(d[2]))
        lech = (muon - tr['yaw'] + math.pi) % (2 * math.pi) - math.pi
        tr['yaw'] += lech * min(1.0, dt * nhanh)

    def bat_dau_lao(self):
        tr = self.tr
        tr['state'] = 'baolao'
        tr['t'] = 0.0
        d = self.pos - tr['p']
        n = float(math.hypot(float(d[0]), float(d[2]))) or 1.0
        tr['huong'] = np.array([float(d[0]) / n, 0.0, float(d[2]) / n],
                               np.float32)
        tr['da_cham'] = False
        self.sfx.play('growl', .7)

    def mo_cong(self):
        """Mo may cai cong ma phap sau lung no."""
        tr = self.tr
        tr['state'] = 'cong'
        tr['t'] = 0.0
        cs, sn = math.cos(tr['yaw']), math.sin(tr['yaw'])
        for i, c in enumerate(self.cong):
            ox = (i - (len(self.cong) - 1) / 2) * 2.3
            oz = -1.9
            c['p'] = tr['p'] + np.array(
                [ox * cs + oz * sn, 2.3 + (i % 2) * .7, -ox * sn + oz * cs],
                np.float32)
            c['nd'].pos = c['p']
            c['nd'].yaw = tr['yaw']
            c['nd'].visible = True
            c['t'] = C5_T_CONG_BAO
        self.sfx.play('vat_len', .55)

    def ban_kiem(self):
        """May cai cong nha kiem ve phia nguoi choi."""
        muc = self.eye_pos()
        for c in self.cong:
            if not c['nd'].visible:
                continue
            for k in self.kiem_bay:
                if k['song']:
                    continue
                d = np.array([float(muc[0]) - float(c['p'][0]),
                              float(muc[1]) - float(c['p'][1]),
                              float(muc[2]) - float(c['p'][2])], np.float32)
                n = float(np.linalg.norm(d)) or 1.0
                k['p'] = c['p'].copy()
                k['v'] = d / n * C5_T_KIEM_V
                k['song'] = True
                k['nd'].visible = True
                break
            c['nd'].visible = False
        self.sfx.play('vung', .7)

    def bat_dau_no(self):
        tr = self.tr
        tr['state'] = 'baono'
        tr['t'] = 0.0
        self.vong_no.visible = True
        self.vong_no.pos = np.array([float(tr['p'][0]), 0.0,
                                     float(tr['p'][2])], np.float32)
        self.sfx.play('vat_len', .8)

    def no_bung(self):
        """Vu no: ai trong vong tron thi bi hat nga."""
        tr = self.tr
        tr['state'] = 'di'
        tr['t'] = 0.0
        self.vong_no.visible = False
        self.no_sang.visible = True
        self.no_sang.pos = np.array([float(tr['p'][0]), 0.0,
                                     float(tr['p'][2])], np.float32)
        tr['no_sang_t'] = .35
        self.white = max(self.white, .55)
        self.shake = max(self.shake, .06)
        self.sfx.play('vat_no', .95)
        d = math.hypot(float(self.pos[0]) - float(tr['p'][0]),
                       float(self.pos[2]) - float(tr['p'][2]))
        if d < C5_T_NO_R:
            # Vu no thi luon hat nga, ke ca khi dang con mien thuong vi vua an
            # mot don vat vanh truoc do. Mat mau thi van theo luat mien thuong.
            con_mien = self.bat_tu > 0
            self.nguoi_an_don(C5_T_NO_DON, tu=tr['p'], hat=True)
            if con_mien and self.phase == 'DANH' and self.hp > 0:
                self.bat_dau_nga(tr['p'])

    def dung_tuong(self):
        """Bi ban rat qua: dung tuong len roi nup sau do hoi mau."""
        tr = self.tr
        tr['state'] = 'tuong'
        tr['t'] = 0.0
        tr['lien'] = 0
        d = self.pos - tr['p']
        kc = float(math.hypot(float(d[0]), float(d[2]))) or 1.0
        yw = math.atan2(float(d[0]), float(d[2]))
        cs, sn = math.cos(yw), math.sin(yw)
        # Dat o giua no va nguoi choi. Phai tinh theo khoang cach that: dung
        # sat nhau ma cu dat cach no 2 m thi buc tuong moc ra SAU LUNG nguoi
        # choi, hoa ra chan nham nguoi.
        xa = max(.9, min(2.2, kc * .5))
        self.tuong_tuong.visible = True
        self.tuong_tuong.pos = tr['p'] + np.array([sn * xa, 0.0, cs * xa],
                                                  np.float32)
        self.tuong_tuong.yaw = yw
        self.sfx.play('rumble', .7)
        self.toast("Nó dựng tường lên để hồi máu. Vòng ra sau lưng nó.", 3.2)

    def trieu_de_tu(self):
        """Luc dien len thi goi them de tu."""
        tr = self.tr
        rng = tr['rng']
        ra = 0
        for d in self.de_tu:
            if d['song'] or ra >= C5_DT_SO:
                continue
            a = float(rng.uniform(0, 6.283))
            r = float(rng.uniform(5.0, 9.0))
            d['p'] = tr['p'] + np.array([math.cos(a) * r, 0.0,
                                         math.sin(a) * r], np.float32)
            d['hp'] = C5_DT_MAU
            d['song'] = True
            d['cd'] = 0.0
            d['nd'].visible = True
            d['nd'].pos = d['p']
            ra += 1
        if ra:
            self.sfx.play('growl', .6)

    def noi_dien(self):
        """Duoi 25 mau: mat do ruc, danh han len, va goi de tu."""
        tr = self.tr
        tr['dien'] = True
        tr['cd_dt'] = 0.0
        self.sfx.play('growl', 1.0)
        self.shake = max(self.shake, .04)
        self.toast("Mắt nó đỏ rực lên.", 2.6)

    # ------------------------------------------------------- chay tran danh
    def dien_tran(self, dt):
        """Mot nhip cua tran danh: con Quy Tuong, lu de tu, kiem bay, mau."""
        self.dien_mau(dt)
        for k in self.kiem_bay:                 # kiem dang bay
            if not k['song']:
                continue
            k['p'] += k['v'] * dt
            k['nd'].pos = k['p']
            k['nd'].yaw = math.atan2(float(k['v'][0]), float(k['v'][2]))
            k['nd'].pitch = -math.asin(max(-1.0, min(1.0, float(k['v'][1])
                                                     / C5_T_KIEM_V)))
            e = self.eye_pos()
            if (math.dist((float(k['p'][0]), float(k['p'][1]), float(k['p'][2])),
                          (float(e[0]), float(e[1]), float(e[2])))
                    < C5_T_KIEM_R + .45):
                k['song'] = False
                k['nd'].visible = False
                self.nguoi_an_don(C5_T_CONG_DON)
            elif (float(k['p'][1]) < 0 or math.hypot(
                    float(k['p'][0]) - C5_SAN_X,
                    float(k['p'][2]) - C5_SAN_Z) > C5_SAN_R + 20):
                k['song'] = False
                k['nd'].visible = False
        for d in self.de_tu:                    # lu de tu
            if not d['song']:
                continue
            v = self.pos - d['p']
            v[1] = 0.0
            n = float(np.linalg.norm(v)) or 1.0
            if n > C5_DT_R:
                d['p'] += v / n * C5_DT_V * dt
            d['nd'].pos = d['p']
            d['nd'].yaw = math.atan2(float(v[0]), float(v[2]))
            d['cd'] = max(0.0, d['cd'] - dt)
            if n < C5_DT_R + .35 and d['cd'] <= 0:
                d['cd'] = 1.1
                self.nguoi_an_don(C5_DT_DON)
        tr = self.tr
        if not tr or not tr['song']:
            return
        tr['nhay'] = max(0.0, tr['nhay'] - dt * 2)
        if tr.get('lien_t', 0) > 0:      # dung tuong la phan ung voi loat ban
            tr['lien_t'] -= dt           # lien tuc, chu khong phai cong don
            if tr['lien_t'] <= 0:        # ca tran
                tr['lien'] = 0
        if tr.get('no_sang_t', 0) > 0:
            tr['no_sang_t'] -= dt
            self.no_light.pos = self.no_sang.pos + np.array([0, 1.2, 0],
                                                            np.float32)
            self.no_light.intensity = 14.0 * max(0.0, tr['no_sang_t'] / .35)
            if tr['no_sang_t'] <= 0:
                self.no_sang.visible = False
        if not tr['dien'] and tr['hp'] <= C5_T_DIEN:
            self.noi_dien()
        nhanh = C5_T_DIEN_V if tr['dien'] else 1.0
        tr['t'] += dt
        st = tr['state']

        if st == 'tuong':
            tr['hp'] = min(C5_T_MAU, tr['hp'] + C5_T_TUONG_HOI * dt)
            if tr['t'] >= C5_T_TUONG_LAU:
                tr['state'] = 'di'
                tr['t'] = 0.0
                tr['cd_tuong'] = C5_T_TUONG_CHO
                self.tuong_tuong.visible = False
            self.tuong_dat()
            return

        tr['cd_tuong'] = max(0.0, tr['cd_tuong'] - dt)
        if (tr['lien'] >= C5_T_TUONG_SAU and tr['cd_tuong'] <= 0
                and st in ('di', 'cong')):
            self.dung_tuong()
            self.tuong_dat()
            return

        if st == 'di':
            self.tuong_quay(dt)
            d = self.pos - tr['p']
            d[1] = 0.0
            n = float(np.linalg.norm(d)) or 1.0
            if n > C5_T_GAN:
                tr['p'] += d / n * C5_T_V * nhanh * dt
            for k in ('cd_lao', 'cd_cong', 'cd_no'):
                tr[k] = max(0.0, tr[k] - dt * nhanh)
            if tr['dien']:
                tr['cd_dt'] = max(0.0, tr['cd_dt'] - dt)
                if tr['cd_dt'] <= 0:
                    tr['cd_dt'] = C5_DT_CHO
                    self.trieu_de_tu()
            if tr['cd_no'] <= 0 and n < C5_T_NO_R * 1.5:
                tr['cd_no'] = float(tr['rng'].uniform(*C5_T_CHO_NO))
                self.bat_dau_no()
            elif tr['cd_lao'] <= 0:
                tr['cd_lao'] = float(tr['rng'].uniform(*C5_T_CHO_LAO))
                self.bat_dau_lao()
            elif tr['cd_cong'] <= 0:
                tr['cd_cong'] = float(tr['rng'].uniform(*C5_T_CHO_CONG))
                self.mo_cong()
        elif st == 'baolao':
            self.tuong_quay(dt, nhanh=2.2)
            if tr['t'] >= C5_T_LAO_BAO / nhanh:
                tr['state'] = 'lao'
                tr['t'] = 0.0
                d = self.pos - tr['p']
                n = float(math.hypot(float(d[0]), float(d[2]))) or 1.0
                tr['huong'] = np.array([float(d[0]) / n, 0.0,
                                        float(d[2]) / n], np.float32)
                self.sfx.play('vung', .8)
        elif st == 'lao':
            tr['p'] += tr['huong'] * C5_T_LAO_V * nhanh * dt
            if not tr['da_cham']:
                d = math.hypot(float(self.pos[0]) - float(tr['p'][0]),
                               float(self.pos[2]) - float(tr['p'][2]))
                if d < C5_T_LAO_R:
                    tr['da_cham'] = True
                    self.nguoi_an_don(C5_T_LAO_DON)
            if tr['t'] >= C5_T_LAO_LAU:
                tr['state'] = 'di'
                tr['t'] = 0.0
        elif st == 'cong':
            self.tuong_quay(dt, nhanh=1.6)
            for c in self.cong:
                if c['t'] > 0:
                    c['t'] -= dt
                    c['nd'].yaw += dt * 2.2
            if tr['t'] >= C5_T_CONG_BAO:
                self.ban_kiem()
                tr['state'] = 'di'
                tr['t'] = 0.0
        elif st == 'baono':
            self.vong_no.yaw += dt * 1.4
            if tr['t'] >= C5_T_NO_BAO / nhanh:
                self.no_bung()

        # giu no trong san
        dx, dz = float(tr['p'][0]) - C5_SAN_X, float(tr['p'][2]) - C5_SAN_Z
        r = math.hypot(dx, dz)
        if r > C5_SAN_R:
            tr['p'][0] = C5_SAN_X + dx / r * C5_SAN_R
            tr['p'][2] = C5_SAN_Z + dz / r * C5_SAN_R
        self.tuong_dat()

    def dien_danh(self, dt):
        """Canh danh nhau."""
        self.chay_seq(dt)
        if self.phase != 'DANH':
            return
        self.bat_tu = max(0.0, self.bat_tu - dt)
        if self.kiem_t > 0:
            self.kiem_t = max(0.0, self.kiem_t - dt)
            if not self.kiem_da and 1.0 - self.kiem_t / C5_KIEM_LAU > .30:
                self.kiem_an()
        self.giu_trong_san()
        self.dien_tran(dt)

    def dien_doi(self, dt):
        """Dung yen cho hai mon do bien hinh."""
        self.chay_seq(dt)
        if self.phase != 'DOI':
            return
        self.white = max(0.0, self.white - dt * .9)

    def dien_phongan(self, dt):
        """Thua. Bi phong an tai cho, man hinh toi dan."""
        self.ct += dt
        self.red = max(.5, self.red)
        self.toi = min(.95, self.toi + dt * .42)
        self.eye_h = max(.30, self.eye_h - dt * 1.3)
        self.dien_mau(dt)

    def dien_mau(self, dt):
        """Hat mau bay roi roi tat. Xac quy nam mot luc roi tan."""
        for h in self.hat_mau:
            if h['t'] <= 0:
                continue
            h['t'] -= dt
            if h['t'] <= 0:
                h['nd'].visible = False
                continue
            h['v'][1] -= 16.0 * dt
            h['p'] += h['v'] * dt
            if float(h['p'][1]) < .03:
                h['p'][1] = .03
                h['v'][:] = (0.0, 0.0, 0.0)
            h['nd'].pos = h['p']
        for x in self.xac:
            if x['t'] <= 0:
                continue
            x['t'] -= dt
            if x['t'] <= 0:
                x['nd'].visible = False

    # ------------------------- vat ki la cuu mang -------------------------
    def het_chuong(self):
        self.phase = 'END'
        self.ct = 0.0
        self.white = .9

    def dat_seq(self, seq):
        """Dat lich dien. Sap theo thoi gian luon: chay_seq duyet lan luot nen
        neu de lon xon thi moc som nam sau se phai doi moc muon nam truoc."""
        self.seq = sorted(seq, key=lambda m: m[0])
        self.seq_i = 0

    def chay_seq(self, dt):
        """Chay cac moc da den gio.

        BAY: moc nao goi dat_seq() de dat lich MOI thi khong duoc tang con tro
        nua. Tang thi lich moi (seq_i = 0) bi day thanh seq_i = 1 ngay, va moc
        dau tien cua no khong bao gio chay - ca doan dien dung im tai cho."""
        self.ct += dt
        while self.seq_i < len(self.seq) and self.ct >= self.seq[self.seq_i][0]:
            cu, i = self.seq, self.seq_i
            cu[i][1]()
            if self.seq is not cu or self.seq_i != i:
                return                    # moc vua dat lich khac: de yen
            self.seq_i = i + 1

    def dien_hien(self, dt):
        """Han hien len sau lung. Nguoi choi tu quay dau lai nhin han."""
        self.chay_seq(dt)
        if self.phase != 'HIEN':
            return            # chay_seq vua chuyen canh: dung lai ngay, khong
                              # thi may dong duoi se dat lai goc nhin ve dau
                              # canh va nguoi choi bi be quay lung lai han
        k = min(1.0, self.ct / C5_QUAY_LAU)
        self.nhin_toi(self.dau_quy(), dt, nhanh=1.1 + 2.6 * k)
        self.shake = max(self.shake, .022 * max(0.0, 1.0 - self.ct / 2.0))
        self.dat_quy_dung()

    def dien_dung(self, dt):
        """Dung yen tren duong truoc mat han.

        Phai ghim lai ca x va z: ba canh hoi tuong doi hinh bang cach keo
        nguoi choi sang khu khac cach day may tram met, khong ghim thi luc
        ve nguoi choi dang dung o giua phong khach cua me."""
        if self.cho_dung is not None:
            self.pos[0] = self.cho_dung[0]
            self.pos[2] = self.cho_dung[2]
        self.pos[1] = self.W.ground_at(float(self.pos[0]), float(self.pos[2]),
                                       float(self.pos[1]))
        self.dat_quy_dung()

    def dien_nghi(self, dt):
        """Cui dau, man hinh toi dan."""
        self.dien_dung(dt)
        self.chay_seq(dt)
        if self.phase != 'NGHI':
            return
        self.cui = min(1.0, self.cui + dt * .62)
        self.pitch = self.cui_tu + (-1.08 - self.cui_tu) * self.cui
        self.toi = min(1.0, self.toi + dt * .42)
        if self.ct > 4.2:
            self.vao_hoi(1)

    def nhin_toi(self, muc, dt, nhanh=4.2):
        """Xoay dan goc nhin ve phia mot diem."""
        e = self.eye_pos()
        dx, dy, dz = float(muc[0]) - e[0], float(muc[1]) - e[1], float(muc[2]) - e[2]
        yw = math.atan2(-dx, -dz)
        pt = math.atan2(dy, math.hypot(dx, dz))
        a = min(1.0, dt * nhanh)
        self.yaw += ((yw - self.yaw + math.pi) % (2 * math.pi) - math.pi) * a
        self.pitch += (pt - self.pitch) * a

    def dien_ngang(self, dt):
        """Ngang mat len nhin lai han sau khi xem xong hoi tuong."""
        self.chay_seq(dt)
        if self.phase != 'NGANG':
            return
        self.toi = max(0.0, self.toi - dt * .85)
        self.nhin_toi(self.dau_quy(), dt, nhanh=2.0)
        self.dat_quy_dung()
        if self.ct > 2.6:
            self.bat_dau_hoig()

    def dien_bien(self, dt):
        """Han tan di. Mat duong rung mot luc roi im."""
        self.chay_seq(dt)
        if self.phase != 'BIEN':
            return
        self.dat_quy_dung()
        self.shake = max(self.shake, .024 * max(0.0, 1.0 - self.ct / 1.3))
        if self.ct > 1.3:
            # quay lai ve phia cai cong o cuoi duong, chu khong phai quay ve
            # cho han vua dung: quay nham thi buoc di la di giat lui
            self.nhin_toi((C5_LORD_X, 2.2, C5_DU_Z1), dt, nhanh=1.5)

    def dien_hoi1(self, dt):
        """Me ve vong bua. Ve dan tung net, roi khoi do boc len."""
        self.chay_seq(dt)
        self.toi = max(.12, self.toi - dt * 1.1)
        cx, cz = C5_H1
        n = len(self.bua) - 1                     # net cuoi la so 18, tinh rieng
        for i, nd in enumerate(self.bua[:-1]):
            nd.pos = np.array([cx + .20, 0.0, cz + .55], np.float32)
            nd.visible = self.ct > 0.7 + i * .46
        if self.bua[-1].visible:
            # noi len khoi vong bua roi lo lung, quay mat ve phia may quay
            tt = max(0.0, self.ct - getattr(self, 'so18_t', self.ct))
            k = 1.0 - (1.0 - min(1.0, tt / .85)) ** 3
            self.bua[-1].pos = np.array(
                [cx + .20, .10 + .96 * k,
                 cz + .55 + math.sin(self.ct * 1.6) * .02], np.float32)
            e = self.eye_pos()
            self.bua[-1].yaw = math.atan2(float(e[0]) - (cx + .20),
                                          float(e[2]) - (cz + .55))
        xong = max(0.0, min(1.0, (self.ct - 0.7) / (n * .46)))
        self.bua_light.intensity = 1.5 * xong
        if self.bua[-1].visible:                  # so 18 sang hon han phan con lai
            self.bua_light.intensity = max(self.bua_light.intensity,
                                           2.1 + .5 * math.sin(self.ct * 7.0))
        # Me BO VONG QUANH theo net dang ve, luc nao cung o ria vong va quay
        # mat vao giua. Nho vay canh tay chi can chui xuong truoc mat mot goc
        # gan nhu co dinh - khong bao gio phai vuon nguoc len nhu cai sao.
        gx, gz = cx + .20, cz + .55                 # tam vong bua
        # Giu me o NUA VONG BEN KIA so voi may quay va chi cho dao qua lai
        # trong mot cung hep. Tha cho bo het mot vong thi co luc ba ay chen
        # vao giua may quay va vong bua, che mat sach ca canh.
        e = self.eye_pos()
        a_xa = math.atan2(float(e[2]) - gz, float(e[0]) - gx) + math.pi
        a = a_xa + math.sin(2 * math.pi * xong) * .95
        if xong >= 1.0:          # ve xong thi nhich han sang ben cho khoi
            a = a_xa + 1.15      # dung chan mat so 18 dang noi len
        r_ve = 1.02 * (.62 if xong < .34 else 1.0)  # dang ve vong trong hay ngoai
        r_me = r_ve + .46
        ca, sa = math.cos(a), math.sin(a)
        self.h_me.pos = np.array([gx + ca * r_me, 0.0, gz + sa * r_me],
                                 np.float32)
        yaw = math.atan2(ca, sa)                    # mesh ngo -Z -> nhin vao tam
        self.h_me.yaw = yaw
        fx, fz = -math.sin(yaw), -math.cos(yaw)     # huong mat
        rx, rz = math.cos(yaw), -math.sin(yaw)      # huong ben phai
        self.h_me_dau.pos = np.array([self.h_me.pos[0] + fx * .33, 1.04,
                                      self.h_me.pos[2] + fz * .33], np.float32)
        self.h_me_dau.yaw = yaw
        self.h_me_dau.pitch = .62
        vai = np.array([self.h_me.pos[0] + fx * .30 + rx * .24, .95,
                        self.h_me.pos[2] + fz * .30 + rz * .24], np.float32)
        self.h_me_tay.pos = vai
        tx, tz = gx + ca * r_ve, gz + sa * r_ve     # tay bam dung cung goc
        dx, dy, dz = tx - vai[0], .05 - vai[1], tz - vai[2]
        self.h_me_tay.yaw = math.atan2(dx, dz)
        self.h_me_tay.pitch = -math.atan2(dy, math.hypot(dx, dz))
        # khoi do boc len roi tan (doi so 18 noi len xong da)
        t0 = C5_BUA_KHOI
        for i, nd in enumerate(self.khoi):
            tt = self.ct - t0 - i * .13
            if 0.0 < tt < 2.3:
                nd.visible = True
                nd.pos = np.array([cx + .20 + math.sin(i * 1.9 + tt) * (.22 + tt * .20),
                                   .14 + tt * 1.25,
                                   cz + .55 + math.cos(i * 2.3 + tt) * (.22 + tt * .20)],
                                  np.float32)
                nd.yaw = tt * 1.3 + i
            else:
                nd.visible = False
        if self.ct > t0 + 2.1:
            self.bua_light.intensity *= max(0.0, 1.0 - (self.ct - t0 - 2.1) / 1.0)
        if self.ct > C5_BUA_HET:
            for nd in (self.h_me, self.h_me_dau, self.h_me_tay):
                nd.visible = False
            for nd in self.bua + self.khoi:
                nd.visible = False
            self.bua_light.intensity = 0.0
            self.vao_hoi(2)

    def dien_hoi2(self, dt):
        """Bo buoc ra duong, cai xe lao tu ben phai sang."""
        self.chay_seq(dt)
        self.toi = max(.12, self.toi - dt * 1.1)
        cx, cz = C5_H2
        # cai xe: chay deu toi cho bo, tong xong thi ri thêm mot doan roi dung
        if self.ct > C5_XE_T0:
            tt = self.ct - C5_XE_T0
            x = cx + C5_XE_X0 - tt * C5_XE_V
            sau = self.ct - C5_TONG_T
            if sau > 0:                       # phanh gap sau khi tong roi dung han
                k = min(1.0, sau / 1.5)
                x = (cx + .60) - 3.4 * (1.0 - (1.0 - k) ** 2)
            self.h_xe.pos[0] = x
            self.xe_light.intensity = 2.1
            self.xe_light.pos = self.h_xe.pos + np.array([-2.4, 1.0, 0.0],
                                                         np.float32)
        if self.bo_bay is None:
            # bo di tu san nha ra long duong
            k = max(0.0, min(1.0, self.ct / C5_TONG_T))
            z = cz + 4.1 + (cz - 1.70 - (cz + 4.1)) * k
            self.h_bo.pos = np.array([cx + .60, 0.0, z], np.float32)
            self.h_bo.yaw = 0.0
            self.h_bo_dau.pos = np.array([cx + .60, 1.47, z], np.float32)
            self.h_bo_dau.yaw = 0.0
            b = math.sin(self.ct * 6.5) * .55
            for nd, s in ((self.h_bo_chanL, 1), (self.h_bo_chanR, -1)):
                nd.pos = np.array([cx + .60 + s * .12, .80, z], np.float32)
                nd.pitch = b * s
        else:
            bx, by, bz, t0 = self.bo_bay
            tt = min(0.78, self.ct - t0)          # bay 0,78 giay roi nam yen
            self.h_bo.pos = np.array([bx - tt * 3.4, max(.05, by + tt * 3.1
                                                         - 4.9 * tt * tt),
                                      bz - tt * 2.2], np.float32)
            self.h_bo.pitch = min(1.52, tt * 2.4)
            self.h_bo_dau.pos = self.h_bo.pos + np.array([-.30, .22, -.18],
                                                         np.float32)
            self.h_bo_dau.pitch = min(1.52, tt * 2.4)
            for nd, sg in ((self.h_bo_chanL, 1), (self.h_bo_chanR, -1)):
                nd.pos = self.h_bo.pos + np.array([sg * .12, .22, .22], np.float32)
                nd.pitch = -min(1.25, tt * 1.9) * sg
            self.h_mau.visible = True
            self.h_mau.pos = np.array([bx - 2.5, .02, bz - 1.6], np.float32)
            self.red = max(0.0, self.red - dt * .35)
        if self.ct > 6.4:
            for nd in (self.h_bo, self.h_bo_dau, self.h_bo_chanL,
                       self.h_bo_chanR, self.h_xe, self.h_mau):
                nd.visible = False
            self.xe_light.intensity = 0.0
            self.vao_hoi(3)

    def dien_hoi3(self, dt):
        """Me deo vang, cam tien, ngoi canh mot nguoi dan ong khac."""
        self.chay_seq(dt)
        self.toi = max(.12, self.toi - dt * 1.1)
        n = math.sin(self.total * 2.2) * .05
        self.h_la_dau.yaw = -.10 + n          # nguoi kia hoi nghieng ve phia ba
        self.h_me2_dau.yaw = .16 + n * .4
        self.h_me2_dau.pitch = .06
        if self.ct > 5.0:
            for nd in (self.h_me2, self.h_me2_dau, self.h_la, self.h_la_dau,
                       self.h_me2_tien):
                nd.visible = False
            self.het_hoi()

    # ------------------------------------------------------------ vong doi
    def hud(self):
        return []

    def snapshot(self):
        return {'stage': 'quy', 'inv': dict(self.inv),
                'torch_batt': float(self.torch_batt)}

    def restore(self, snap):
        if not snap:
            return
        for k, v in (snap.get('inv') or {}).items():
            if k in self.inv:
                self.inv[k] = v
        self.torch_batt = float(snap.get('torch_batt', self.torch_batt))
        self.hL = 'den' if self.inv['torch'] else None
        self.hR = 'sung' if self.inv['sung_phep'] else None
        self.nhay_vao(snap.get('vao'))

    def nhay_vao(self, moc):
        """Nhay thang vao giua chuong de thu. Chi dung luc lam game.

        'gap'  = dung ngay cho han sap hien ra (bot doan di duong)
        'danh' = vao thang tran danh Quy Tuong
        """
        if not moc:
            return
        if moc == 'gap':
            self.pos[:] = (0.0, 0.0, C5_NHAC_Z - 1.2)
            self.yaw = math.pi
            self.t = 2.0
            return
        if moc == 'danh':
            self.hien_quy(False)
            self.vao_san()

    def interact(self, pressed):
        if self.dlg and pressed:
            self.advance_dialog()

    def update(self, dt, inp):
        dt = min(dt, 0.05)
        self.events = []
        inp = dict(inp)
        inp.setdefault('click', inp.get('shoot', False))
        inp.setdefault('hold', False)
        inp.setdefault('hold_click', False)
        self.total += dt
        self.t += dt
        self.talk = max(0.0, self.talk - dt)
        W = self.W

        if self.phase == 'END':
            self.toi = min(1.0, self.toi + dt * .5)
            if self.toi >= 1.0 and (inp['interact'] or inp['click']):
                self.done = True
                self.next_chapter = True
            return
        self.fade = max(0.0, self.fade - dt * 1.2)
        self.white = max(0.0, self.white - dt * .55)
        self.red = max(0.0, self.red - dt * .5)
        self.shake = max(0.0, self.shake - dt * .02)

        locked = (self.dlg is not None or self.giu
                  or (self.phase == 'ROAD' and self.t < 1.0))
        if not locked:
            # Trong tran danh (goc nhin thu ba) thi GIU CHUOT PHAI moi xoay
            # tam nhin, y nhu Roblox. Chuot trai van la ban/chem.
            if self.tps() and not inp.get('rmb', True):
                self.look((0, 0))
            else:
                self.look(inp['look'])
        self.nhip_nhai()
        if self.dlg and (inp['interact'] or inp['click']):
            self.advance_dialog()

        # --- chet that: dien them vai giay roi roi man, main.py cho lam lai
        if self.chet_han:
            self.chet_t -= dt
            if self.phase == 'LUA':
                self.dien_lua(dt)
            elif self.phase == 'TOI':
                self.dien_toi(dt)
            if self.chet_t <= 0:
                self.done = True
            return

        # --- tung canh
        if self.phase == 'HIEN':
            self.dien_hien(dt)
        elif self.phase == 'GAP':
            self.ct += dt
            self.dien_dung(dt)
            if self.dlg is None:
                self.bat_dau_nghi()
        elif self.phase == 'NGHI':
            self.dien_nghi(dt)
        elif self.phase == 'HOI1':
            self.dien_hoi1(dt)
        elif self.phase == 'HOI2':
            self.dien_hoi2(dt)
        elif self.phase == 'HOI3':
            self.dien_hoi3(dt)
        elif self.phase == 'KET':
            self.ct += dt
            self.dien_dung(dt)
            self.toi = min(.94, self.toi + dt * .3)
        elif self.phase == 'NGANG':
            self.dien_ngang(dt)
        elif self.phase == 'HOIG':
            self.ct += dt
            self.dien_dung(dt)
            if self.dlg is None:
                self.bat_dau_bien()
        elif self.phase == 'BIEN':
            self.dien_bien(dt)
        elif self.phase == 'DOI':
            self.dien_doi(dt)
        elif self.phase == 'DANH':
            self.dien_danh(dt)
        elif self.phase == 'NGA':
            self.dien_nga(dt)
        elif self.phase == 'PHONGAN':
            self.dien_phongan(dt)
        elif self.phase == 'THANG':
            self.chay_seq(dt)
            self.dien_mau(dt)
        elif self.phase == 'QUY2':
            self.ct += dt
            self.dien_dung(dt)
            if self.dlg is None:
                self.bat_dau_nghi()
        elif self.phase == 'MOCONG':
            self.ct += dt
            self.white = max(self.white, min(.6, self.ct * .25))
            if self.dlg is None:
                self.het_chuong()

        # Keo may quay ngay sau khi da biet huong nhin moi, va TRUOC luc ban:
        # ban va ve hinh phai dung mot cho may quay, khong thi vien dan di tu
        # cho may quay cua khung hinh truoc.
        self.duoi_may(dt)

        # --- di chuyen (nhung canh duoc tu di)
        if self.tps():
            v = math.hypot(float(self.pos[0]) - float(self.truoc_x),
                           float(self.pos[2]) - float(self.truoc_z))
            self.buoc += v * 3.1
            self.truoc_x, self.truoc_z = float(self.pos[0]), float(self.pos[2])
        if self.phase in C5_PHASE_DI:
            mx, mz = inp['move']
            if locked:
                mx = mz = 0
            self.crouch = bool(inp['crouch']) and not locked
            run = bool(inp['sprint']) and not self.crouch and mz > 0
            nhanh = C5_SPD_DANH if self.tang_toc else C5_SPD_RUN
            spd = (C5_SPD_CROUCH if self.crouch
                   else (nhanh if run else C5_SPD_WALK))
            moving = bool(mx or mz)
            if moving:
                n = math.hypot(mx, mz)
                mx, mz = mx / n, mz / n
                fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
                rx, rz = math.cos(self.yaw), -math.sin(self.yaw)
                vx = (fx * mz + rx * mx) * spd * dt
                vz = (fz * mz + rz * mx) * spd * dt
                if not W.blocked(self.pos[0] + vx, self.pos[2], self.pos[1]):
                    self.pos[0] += vx
                if not W.blocked(self.pos[0], self.pos[2] + vz, self.pos[1]):
                    self.pos[2] += vz
                self.bob = min(1.0, self.bob + dt * 5)
                self.step_t += dt * (1.9 if run else (.55 if self.crouch else 1.0))
            else:
                self.bob *= .90
            tgt = C5_EYE_CROUCH if self.crouch else C5_EYE_STAND
            self.eye_h += (tgt - self.eye_h) * min(1.0, dt * 12)
            if inp['jump'] and not locked:
                self.jump_buf = C5_JUMP_BUF
            self.jump_buf = max(0.0, self.jump_buf - dt)
            self.coyote = max(0.0, self.coyote - dt)
            if self.jump_buf > 0 and self.coyote > 0:
                self.vel_y = C5_JUMP_V
                self.on_ground = False
                self.coyote = self.jump_buf = 0.0
                self.sfx.play('jump', .5)
            self.vel_y -= C5_GRAV * dt
            self.pos[1] += self.vel_y * dt
            g = W.ground_at(float(self.pos[0]), float(self.pos[2]),
                            float(self.pos[1]))
            if self.pos[1] <= g + .001 and self.vel_y <= 0:
                self.pos[1] = g
                self.vel_y = 0.0
                self.on_ground = True
                self.coyote = C5_COYOTE
            else:
                self.on_ground = False
            self.step_cd -= dt
            if moving and self.on_ground and self.step_cd <= 0 and not self.crouch:
                self.step_cd = .33 if run else .55
                self.sfx.play('step', .8 if run else .5)
            if self.phase == 'ROAD' and float(self.pos[2]) > C5_NHAC_Z:
                self.bat_dau_hien()
        else:
            self.on_ground = True
            self.bob = 0.0

        # --- do cam, den pin, sung
        # Phai la C5_PHASE_DI, tuc co ca canh DANH. De sot lai 'HANH' (man da
        # bo tu doi truoc) thi suot tran danh khong doi tay duoc mon nao: chi
        # con moi cay sung phep, ma danh kieu do thi thua.
        if not locked and self.phase in C5_PHASE_DI:
            if inp.get('swap'):
                self.swap_hands()
            if inp.get('slot'):
                self.doi_tay('R', slot=inp['slot'])
            elif inp.get('scroll'):
                # Lan chuot LUON la doi do, o moi chuong, moi canh. Da co luc
                # bat no thanh keo may quay trong tran danh cho giong Roblox,
                # nhung bon chuong nay lan chuot deu la doi do - doi y nghia
                # giua tran thi nguoi choi lan mai khong thay gi, tuong hong.
                # Keo may quay nam o phim  -  va  =  (hoac [ va ]).
                self.doi_tay('R', d=1 if inp['scroll'] > 0 else -1)
            if inp.get('zoom') and self.tps():
                self.keo_may(inp['zoom'])
            if inp.get('hand_l'):
                self.doi_tay('L', d=1)
        self.recoil = max(0.0, self.recoil - dt * 7.0)
        self.muzzle = max(0.0, self.muzzle - dt)
        self.ban_cd = max(0.0, self.ban_cd - dt)
        if self.nap > 0:
            self.nap = max(0.0, self.nap - dt)
            if not self.nap_ting and self.nap < C5_NAP_LAU * .45:
                self.nap_ting = True
                self.sfx.play('nap_len', .55)
            if self.nap <= 0:
                if self.nap_xong_la == 'sot':
                    self.dan_sot = C5_SOT_BANG
                else:
                    self.dan = C5_BANG
                self.sfx.play('chime', .35)
        elif inp.get('reload') and not locked and self.hR == 'sot':
            self.nap_sot()
        elif inp.get('reload') and not locked and self.hR in ('sung', 'sg'):
            self.toast("Súng đã phù phép, không cần nạp đạn.")
        if self.note and self.total > self.note_t:
            self.note = ""
        if self.co('den') and self.phase in C5_PHASE_DEN:
            if inp.get('torch') and not locked:
                if self.torch_batt > 0:
                    self.torch_on = not self.torch_on
            if self.torch_on:
                self.torch_batt = max(0.0, self.torch_batt - dt)
                if self.torch_batt <= 0:
                    self.torch_on = False
            if (inp.get('battery') and not locked and self.inv['batt'] > 0
                    and self.torch_batt < 30 and not self.nap_uu_tien(inp)):
                self.inv['batt'] -= 1
                self.torch_batt = 210.0
                self.toast("Thay pin mới.")
        else:
            self.torch_on = False
        bam = inp.get('shoot') or (inp.get('click') and self.phase == 'DANH')
        if bam and not locked and self.phase in C5_PHASE_DI:
            if self.hR == 'kiem':
                self.chem()       # cam kiem thi chuot trai la mot nhat chem
            elif self.hR == 'sot':
                self.ban_sot()    # cam sot thi mot phat tam manh
            elif self.hR == 'sg':
                self.ban_sg()     # shotgun phu phep, khong het dan
            elif self.co('sung'):
                self.ban()        # cam sung phep thi mot vien
        if self.phase == 'ROAD':
            con = max(0.0, C5_NHAC_Z - float(self.pos[2]))
            self.objective = "Đi tiếp" if con > 6 else ""
        elif self.phase == 'DIBO':
            if self.gan_cong_ve():
                self.prompt = "[E]  Tra chìa khoá vào ổ"
                if inp['interact'] and not locked:
                    self.tra_chia()
            else:
                self.prompt = ""


    # ------------------------------------------------------------ ve
    def eye_pos(self):
        e = self.pos.copy()
        e[1] += self.eye_h
        if self.on_ground and self.phase == 'ROAD':
            e[1] += math.sin(self.step_t * 9.0) * .022 * self.bob
        return e

    def forward(self):
        cp = math.cos(self.pitch)
        return np.array([-math.sin(self.yaw) * cp, math.sin(self.pitch),
                         -math.cos(self.yaw) * cp], np.float32)

    def tay_hien(self):
        """Hoi tuong thi khong co tay: dang xem lai ky uc, khong phai minh."""
        # Hoi tuong thi khong ve tay: dang xem lai ky uc chu khong phai minh
        if self.tps():
            return False      # nhin tu sau lung: thay ca nguoi, khong ve tay
        return self.phase in ('ROAD', 'HIEN', 'GAP', 'NGHI', 'NGANG', 'HOIG',
                              'TANG', 'BIEN', 'DIBO', 'MUOI', 'HANH',
                              'THOAT', 'LUA', 'TOI')

    def sync_hands(self, eye):
        R = rot_y(self.yaw) @ rot_x(self.pitch)
        b = self.bob
        bx = math.sin(self.step_t * 9.0) * .013 * b
        by = -abs(math.cos(self.step_t * 9.0)) * .011 * b + .042
        if not self.on_ground:
            by -= .02
        base = eye + R @ np.array([bx, by, 0.0], np.float32)
        f_nap = (1.0 - self.nap / C5_NAP_LAU) if self.nap > 0 else 1.0
        nk = math.sin(math.pi * f_nap) if self.nap > 0 else 0.0
        bang_hien, bang_dy = nap_bang(f_nap) if self.nap > 0 else (False, 0.0)
        gun = eye + R @ np.array([bx - nk * .030,
                                  by - self.recoil * .012 + nk * .100,
                                  self.recoil * .075 + nk * .055], np.float32)
        cho = self.tay_hien()
        sung = cho and self.co('sung') and self.hR not in ('sot', 'kiem', 'sg')
        sg = cho and self.hR == 'sg'
        self.vmSg.visible = sg
        self.vmSgFlash.visible = sg and self.muzzle > 0
        self.vmKiem.visible = cho and self.hR == 'kiem'
        self.vmSot.visible = cho and self.hR == 'sot'
        self.vmGun.visible = sung
        self.vmFlash.visible = sung and self.muzzle > 0 and self.nap <= 0
        self.vmBang.visible = sung and bang_hien
        self.vmHand.visible = (cho and not sung and not self.vmKiem.visible
                               and not self.vmSot.visible and not sg)
        sd = -1.0 if self.hL == 'sung' else 1.0
        for nd in self.vms:
            g = nd in (self.vmGun, self.vmFlash, self.vmBang, self.vmSg,
                       self.vmSgFlash)
            if g:
                dy = bang_dy if nd is self.vmBang else 0.0
                nd.pos = gun + R @ np.array([-nk * .055 * sd, dy, 0.0], np.float32)
            else:
                nd.pos = base
            nd.yaw = self.yaw + (nk * .030 if g else 0.0)
            nd.pitch = self.pitch

    def pick_nodes(self, eye, fwd):
        out = []
        ex, ey, ez = float(eye[0]), float(eye[1]), float(eye[2])
        fx, fy, fz = float(fwd[0]), float(fwd[1]), float(fwd[2])
        khu = self.zone
        for lst, xa in ((self.W.nodes, C5_CULL), (self.W.always, C5_CULL_XA)):
            for n in lst:
                if (not n.visible or len(n.V) == 0
                        or getattr(n, 'zone', 'duong') != khu):
                    continue
                # Phai XOAY tam bao theo yaw cua nut. Cong thang n.bc vao
                # (n.bc la toa do trong mesh, chua xoay) thi may ngon tay con
                # quy - tam bao lech han .76 m ve +Z, nut quay 180 do - bi
                # tuong la nam sau lung nguoi choi va loai mat: dang bi bop ma
                # khong thay cai tay nao.
                bx, bz = float(n.bc[0]), float(n.bc[2])
                if n.yaw:
                    cs, sn = math.cos(n.yaw), math.sin(n.yaw)
                    bx, bz = bx * cs + bz * sn, -bx * sn + bz * cs
                cx = float(n.pos[0]) + bx - ex
                cy = float(n.pos[1] + n.bc[1]) - ey
                cz = float(n.pos[2]) + bz - ez
                d2 = cx * cx + cz * cz
                br = n.br
                if d2 > (xa + br) ** 2:
                    continue
                dist = math.sqrt(d2 + cy * cy)
                if (cx * fx + cy * fy + cz * fz) < dist * .58 - 1.25 * br - .5:
                    continue
                out.append(n)
        return out

    def lights(self, eye):
        px, pz = float(self.pos[0]), float(self.pos[2])
        near = sorted(self.W.lamps,
                      key=lambda t: ((t[0].pos[0] - px) ** 2
                                     + (t[0].pos[2] - pz) ** 2))[:4]
        out = [t[0] for t in near if t[0].intensity > 0]
        f = self.forward()
        if (self.co('den') and self.torch_on and self.torch_batt > 0
                and self.tay_hien()):
            w = max(.25, min(1.0, self.torch_batt / 25.0))
            self.torch_light.intensity = 1.72 * w
            self.torch_light.aim(eye + f * .15, f)
            out.append(self.torch_light)
        if self.muzzle > 0:
            self.flash_gun.pos = eye + f * .6
            self.flash_gun.intensity = 8.0 * (self.muzzle / .07)
            out.append(self.flash_gun)
            self.nong_light.pos = eye + f * .8
            self.nong_light.intensity = 3.4 * (self.muzzle / .07)
            out.append(self.nong_light)
        if getattr(self, 'quy_sang', False):
            self.quy_light.pos = self.quy.pos + np.array([0.0, 7.4, 1.6],
                                                         np.float32)
            self.quy_light.intensity = 2.3 + .35 * math.sin(self.total * 2.3)
            out.append(self.quy_light)
        # San dau den thui: con Quy Tuong phai tu toa sang, khong thi nguoi
        # choi khong nhin thay cai gi ma danh.
        if self.tps():
            self.nc_light.pos = np.array([float(self.pos[0]), 1.45,
                                          float(self.pos[2])], np.float32)
            self.nc_light.intensity = .85
            out.append(self.nc_light)
        if self.tr and self.tr['song'] and self.tuong_light.intensity > 0:
            out.append(self.tuong_light)
        if self.no_light.intensity > .01:
            out.append(self.no_light)
        if self.cong_ve.visible:
            self.cong_light.pos = self.cong_ve.pos + np.array([0.0, 3.0, -1.2],
                                                              np.float32)
            self.cong_light.intensity = 2.2
            out.append(self.cong_light)
        for L in (self.bua_light, self.xe_light):
            if L.intensity > .01:
                out.append(L)
        return out

    # ------------------------------------------------ goc nhin thu ba
    def tps(self):
        """Canh nay co nhin tu sau lung khong."""
        return self.zone == 'dau' and self.phase in C5_PHASE_TPS

    def cho_may(self):
        """Cho may quay NEN o, tinh ngay tai khung hinh nay."""
        eye = self.eye_pos()
        f = self.forward()
        ngang = np.array([-float(f[2]), 0.0, float(f[0])], np.float32)
        n = float(np.linalg.norm(ngang)) or 1.0
        ngang /= n
        cam = (np.array([float(eye[0]), float(eye[1]), float(eye[2])],
                        np.float32)
               - f * self.cam_xa
               + np.array([0.0, C5_TPS_CAO, 0.0], np.float32)
               + ngang * C5_TPS_NGANG)
        if float(cam[1]) < .45:        # dung de may quay chui xuong duoi san
            cam[1] = .45
        return cam

    def may_quay(self):
        """Cho may quay dang thuc su o.

        Khong phai cho "nen o": no duoi theo, tre lai mot nhip. Bat vit cung
        vao lung thi quay nguoi mot cai la ca khung hinh giat theo, nhin rat
        cung. Tia ngam cung lay tu dung cho nay nen tam ngam van khop."""
        if not self.tps():
            return self.eye_pos()
        if self.cam_p is None:
            self.cam_p = self.cho_may()
        return self.cam_p

    def duoi_may(self, dt):
        """Keo may quay dan ve cho no nen o."""
        if not self.tps():
            self.cam_p = None
            return
        can = self.cho_may()
        if self.cam_p is None:
            self.cam_p = can
            return
        k = 1.0 - math.exp(-C5_TPS_MEM * dt)
        self.cam_p = self.cam_p + (can - self.cam_p) * k
        if float(self.cam_p[1]) < .45:
            self.cam_p[1] = .45

    def keo_may(self, d):
        """Lan chuot: keo may quay ra xa hay lai gan, nhu trong Roblox."""
        self.cam_xa = max(C5_TPS_GAN,
                          min(C5_TPS_XA_NHAT,
                              self.cam_xa + (-d) * C5_TPS_BUOC))

    def tia_ngam(self):
        """Tia ban: dung dung tia cua may quay, tuc la dung cai tam ngam ma
        nguoi choi dang nhin thay.

        O goc nhin thu ba may quay lui ve sau va lech sang vai phai. Neu ban
        tu vai nhan vat theo huong nhin thi vien dan di lech han so voi tam
        ngam - ngam trung mat no ma dan bay sang ben. Nen tia tinh tu may
        quay; con XA bao nhieu thi van do tu nguoi choi (xem ban_tia)."""
        c = self.may_quay()
        return (np.array([float(c[0]), float(c[1]), float(c[2])], np.float32),
                self.forward())

    def dat_nguoi_choi(self):
        """Dat hinh nguoi choi theo vi tri, huong nhin va nhip chan."""
        hien = self.tps()
        for nd in self.nc_nodes:
            nd.visible = False
        if not hien:
            return
        p = np.array([float(self.pos[0]), float(self.pos[1]),
                      float(self.pos[2])], np.float32)
        yw = self.yaw + math.pi        # mesh ngo ve +Z, nguoi choi nhin -Z
        cs, sn = math.cos(yw), math.sin(yw)
        nga = self.phase == 'NGA'
        cui = 0.0
        if nga:                        # dang nam duoi dat: do nguoi ra sau
            cui = min(1.0, self.ct / .35) * 1.35
            if self.ct > C5_NGA_LAU * .72:
                cui *= max(0.0, 1.0 - (self.ct - C5_NGA_LAU * .72)
                           / (C5_NGA_LAU * .28))
        self.nc_than.pos = p
        self.nc_than.yaw = yw
        self.nc_than.pitch = -cui
        self.nc_than.visible = True
        # hai chan dua theo nhip buoc
        vun = math.sin(self.buoc) * (0.0 if nga else 1.0) * .55
        for i, nd in enumerate(self.nc_chan):
            ox = (-.13 if i == 0 else .13)
            nd.pos = p + np.array([ox * cs, .80, -ox * sn], np.float32)
            nd.yaw = yw
            nd.pitch = (vun if i == 0 else -vun) - cui
            nd.visible = True
        # canh tay phai + vu khi dang cam
        vai = p + np.array([.30 * cs + .10 * sn, 1.42 - cui * .5,
                            -.30 * sn + .10 * cs], np.float32)
        self.nc_tay.pos = vai
        self.nc_tay.yaw = yw
        self.nc_tay.pitch = self.pitch - cui
        self.nc_tay.visible = True
        vk = self.nc_vk.get(self.hR if self.hR in self.nc_vk else '')
        if vk is not None:
            tay_f = np.array([-math.sin(yw) * math.cos(self.pitch),
                              math.sin(self.pitch),
                              -math.cos(yw) * math.cos(self.pitch)],
                             np.float32)
            vk.pos = vai + tay_f * .46
            vk.yaw = yw
            vk.pitch = self.pitch - cui
            vk.visible = True

    def frame(self):
        eye = self.eye_pos()
        self.sync_hands(eye)
        fwd = self.forward()
        self.dat_nguoi_choi()
        cam = self.may_quay()
        nodes = self.pick_nodes(cam, fwd) + [n for n in self.vms if n.visible]
        yaw, pitch = self.yaw, self.pitch
        if self.shake:
            yaw += math.sin(self.total * 51) * self.shake
            pitch += math.sin(self.total * 43) * self.shake
        amb = C5_AMB_KHU.get(self.zone, C5_HOI_AMB)
        k = self.flash * 46
        if k:
            amb = (amb[0] + k, amb[1] + k, amb[2] + k * 1.2)
        if self.toi > .01:                      # toi sam lai luc nghi / hoi tuong
            m = max(0.06, 1.0 - self.toi)
            amb = (amb[0] * m, amb[1] * m, amb[2] * m)
        fog = C5_FOG_KHU.get(self.zone, C5_FOG_HOI)
        if not self.opt.get('fog', True):
            fog = (0.012, fog[1])
        return self.R.render(nodes, cam, yaw, pitch, self.lights(eye),
                             ambient=amb, fog=fog, grain=1.8)

    # ------------------------------------------------------------ giao dien
    def ve_mau(self, screen, ui, text_out):
        """Thanh mau nguoi choi o goc trai, thanh mau Quy Tuong tren dinh."""
        W, H = screen.get_size()
        sc = H / 720.0
        w, h = int(300 * sc), int(13 * sc)
        # Phai nam TREN ve_goc (bat dau o 0,86 chieu cao), khong thi thanh mau
        # de len dong "Den BAT - pin ..." cua goc trai.
        x, y = int(W * .030), int(H * .805)
        pygame.draw.rect(screen, (26, 14, 16), (x - 2, y - 2, w + 4, h + 4))
        k = max(0.0, min(1.0, self.hp / float(C5_HP)))
        col = (196, 44, 40) if k > .34 else (236, 90, 40)
        pygame.draw.rect(screen, (52, 26, 28), (x, y, w, h))
        pygame.draw.rect(screen, col, (x, y, int(w * k), h))
        text_out(screen, ui.f_small, "%d / %d" % (int(self.hp), C5_HP),
                 (228, 206, 200), x + w + int(40 * sc), y - int(3 * sc))
        if self.tang_toc:
            text_out(screen, ui.f_small, "hắn tăng tốc cho mình",
                     (214, 150, 96), x + int(w * .5), y - int(27 * sc))
        tr = self.tr
        if tr and tr['song']:
            bw, bh = int(W * .46), int(15 * sc)
            bx, by = (W - bw) // 2, int(34 * sc)
            kb = max(0.0, min(1.0, tr['hp'] / float(C5_T_MAU)))
            pygame.draw.rect(screen, (24, 14, 18),
                             (bx - 2, by - 2, bw + 4, bh + 4))
            pygame.draw.rect(screen, (50, 26, 30), (bx, by, bw, bh))
            pygame.draw.rect(screen, (236, 70, 48) if tr['dien']
                             else (176, 50, 46), (bx, by, int(bw * kb), bh))
            ghi = "QUỶ TƯỚNG"
            if tr['state'] == 'tuong':
                ghi += "   ·   đang hồi máu sau tường"
            elif tr['dien']:
                ghi += "   ·   nổi điên"
            text_out(screen, ui.f_small, ghi, (226, 198, 192),
                     W // 2, by + bh + int(5 * sc))

    def draw_hud(self, screen, ui, text_out, wrap):
        W, H = screen.get_size()
        if self.toi > .01:
            v = pygame.Surface((W, H))
            v.fill((0, 0, 0))
            v.set_alpha(int(225 * min(1.0, self.toi)))
            screen.blit(v, (0, 0))
        if self.red > .01:
            r = pygame.Surface((W, H))
            r.fill((120, 10, 10))
            r.set_alpha(int(150 * min(1.0, self.red)))
            screen.blit(r, (0, 0))
        if self.phase in C5_PHASE_DI:
            ui.ve_tam_ngam(screen, self.hR in ('sung', 'sot', 'sg'))
        if self.objective:
            ui.ve_muc_tieu(screen, self.objective)
        if self.prompt and not self.dlg:
            ui.ve_nhac(screen, self.prompt)
        entry = None
        if self.dlg:
            who, txt = self.dlg['lines'][self.dlg['i']]
            entry = (who, txt, True)
        elif self.sub and self.total >= self.sub[3]:
            entry = (self.sub[0], self.sub[1], False)
        if entry:
            ui.ve_thoai(screen, entry[0], entry[1], cho_bam=entry[2])
        if self.tps():
            v = math.hypot(float(self.pos[0]) - float(self.truoc_x),
                           float(self.pos[2]) - float(self.truoc_z))
            self.buoc += v * 3.1
            self.truoc_x, self.truoc_z = float(self.pos[0]), float(self.pos[2])
        if self.phase in C5_PHASE_DI:
            bits = []
            if self.co('den'):
                bits.append(f"Đèn {'BẬT' if self.torch_on else 'tắt'} · "
                            f"pin {max(0, min(100, int(self.torch_batt / 210 * 100)))}%"
                            f" · dự phòng {self.inv['batt']}")
            if self.hR == 'kiem':
                bits.append("Kiếm  ·  chuột trái để chém")
            elif self.hR == 'sot':
                if self.nap > 0:
                    n = int(round((1.0 - self.nap / C5_SOT_NAP) * 10))
                    bits.append("Nạp sốt  " + "█" * n + "·" * (10 - n))
                else:
                    bits.append(f"Súng sốt  {self.dan_sot}/{C5_SOT_BANG} viên"
                                f"  ·  {C5_SOT_VIEN} mảnh mỗi phát  ·  R nạp")
            elif self.hR in ('sung', 'sg'):
                bits.append(f"{self.TEN_DO[self.hR]}  ·  đạn ∞")
            if self.inv.get('chia'):
                bits.append("Chìa khoá  ·  trong túi")
            ui.ve_goc(screen, bits)
            ui.ve_thanh_do(screen, *self.thanh_do())
        if self.phase in ('DANH', 'NGA'):
            self.ve_mau(screen, ui, text_out)
        if self.note:
            ui.ve_ghi_chu(screen, self.note)
        if self.phase == 'END' and self.toi > .55:
            if hasattr(ui, 'chu_mau'):
                ui.chu_mau(screen, text_out, "CÒN TIẾP…")
            else:
                text_out(screen, ui.f_big, "CÒN TIẾP…", (158, 10, 14),
                         W // 2, int(H * .44))
            if self.toi >= 1.0:
                text_out(screen, ui.f_small, "[E] để ra menu",
                         (150, 148, 142), W // 2, int(H * .60))


# =============================================================================
# 11. CUA SO      - pygame: phim, chuot, chu
# =============================================================================


# Do dac cho san khi vao thang giua game (choi day du thi tu kiem duoc)
RW, RH = 448, 252
WIN = (1120, 630)
if getattr(sys, 'frozen', False):
    # Dong goi thanh .exe: __file__ luc do tro vao thu muc tam ma PyInstaller
    # giai nen ra, va thu muc do bi xoa khi thoat game -> file luu bay mat.
    # Phai ghi canh cai .exe moi giu duoc.
    HERE = os.path.dirname(sys.executable)
else:
    HERE = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(HERE, "sinhnhat18_save.json")

OPT = {'volume': 0.8, 'scanline': True, 'fog': True, 'fps': False, 'full': True,
       'net': 2, 'tu_giam': True}
# Do net: game ve o do phan giai nho roi phong to len. Nho hon = chay muot hon.
DO_NET = [(288, 162, "Thấp"), (352, 198, "Hơi thấp"), (448, 252, "Vừa"),
          (576, 324, "Cao")]


def dat_man_hinh():
    """Dung lai cua so theo OPT['full']. Chac an hon toggle_fullscreen."""
    flags = pygame.SCALED | pygame.DOUBLEBUF
    if OPT['full']:
        flags |= pygame.FULLSCREEN
    try:
        return pygame.display.set_mode(WIN, flags)
    except Exception as e:
        print("[hien thi]", e)
        OPT['full'] = False
        return pygame.display.set_mode(WIN, pygame.SCALED | pygame.DOUBLEBUF)


def doi_man_hinh():
    OPT['full'] = not OPT['full']
    dat_man_hinh()
    luu_cai_dat()


def doc_file():
    try:
        with open(SAVE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def ghi_file(d):
    try:
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(d, f)
    except Exception as e:
        print("[luu] khong ghi duoc:", e)


def nap_cai_dat():
    d = doc_file()
    OPT.update({k: v for k, v in d.get('opt', {}).items() if k in OPT})


def luu_cai_dat():
    d = doc_file()
    d['opt'] = dict(OPT)
    ghi_file(d)


def luu_tien_trinh(snap):
    d = doc_file()
    d['save'] = snap
    d['opt'] = dict(OPT)
    ghi_file(d)


def co_ban_luu():
    return bool(doc_file().get('save'))

# Thoai luc canh cong noi chuyen. Bam E de qua tung cau.
# {TEN} = ten cai cong, {VAT} = ten cuc do - ca hai deu la ki tu chay chay.
CONG_THOAI = [
    ("Cổng", "Muốn sống và rời khỏi nơi đây thì đưa cho ta trái tim của hắn."),
    ("Cổng", "Gợi ý cho ngươi là hắn bị mù, nên cứ yên tâm."),
    ("Cổng", "Hắn ăn kẹo đồng là nằm thôi ấy mà."),
    ("Cổng", "Ngươi chỉ việc mở két sắt là sẽ thấy khẩu dân chủ "
             "thích phát kẹo cho bé ngoan luôn ấy mà."),
]
DEN_NEM_TOI = (6.00, 1.05)    # (x, z) cho den pin roi xuong, giua minh va cong
GIAY_NEM_TOI = (6.35, 2.10)   # (x, z) cho manh giay roi xuong
NEM_DEN_T = 0.55              # den pin bay bao lau
NEM_GIAY_T = 0.85             # manh giay bay cham hon (giay nhe)
MA_CUA = "18"                 # ma khoa so o cua cau thang (2 so - doan duoc: tuoi 18)
# Chu tren tung manh giay (dong dau viet to). Them giay moi thi them vao day
# va them mot o do cung ten trong self.slots.
GIAY_DOC = {
    'giay':   ["Shift", "để đi rón rén"],
    'ma_cua': [" ".join(MA_CUA), "cửa cầu thang"],
    'ma_ket': [CODE, "két sắt"],
}
MON_WAKE = 30.0
# Hinh hoc o khoa / ket khi phong to: don vi = chieu cao man hinh, goc toa do
# o tam (W/2, 0.47H). UI ve theo day, chuot bam cung tinh theo day.
ZK = dict(bw=.40, bh=.32, ww=.085, wh=.17, gap=.022, r_cang=.12)
ZT = dict(sz=.66, dx=-.0528, R=.17, kx=.198, kr=.05)


def zk_banh(i, n):
    """(x trai, y tren, rong, cao) cua banh so thu i trong o khoa."""
    tong = n * ZK['ww'] + (n - 1) * ZK['gap']
    return (-tong / 2 + i * (ZK['ww'] + ZK['gap']), -ZK['wh'] / 2 + ZK['bh'] * .06,
            ZK['ww'], ZK['wh'])


BAO_DONG_LAU = 9.0         # ket hu bao lau khi nhap sai ma
GAN_QUAI_LAN_DAU = 5.5     # quai lai gan hon chung nay (m) lan dau thi nhan vat noi          # dung bang so giay cai cong noi o tren
SCARE_L = (0.30, -0.20, 1.30, 3.2)   # den roi vao mat no luc hu: (truoc, cao, do sang, tam)

# ki tu de lam cai ten khong doc duoc cua canh cong (doi lien tuc)
GLYPH_CONG = "ΛΔΞΨΩΣΓΦΘΠ/\\|~^<>"

SPEAKER_COL = {
    "Cổng": (226, 66, 54),
    "Minh": (150, 185, 235),
    "Thảo": (236, 160, 175),
    "Khoa": (160, 215, 170),
    # cung mot nhan vat, chi doi ten sau khi hop lai duoc thanh bo xuong
    "Đầu Lâu": (226, 220, 198),
    "Bộ Xương": (226, 220, 198),
    "Chúa Quỷ": (228, 64, 48),
    "Con quái": (214, 74, 82),
    "Chàng trai": (170, 196, 226),
    "Gã lạ mặt": (150, 140, 130),
    "Tên cầm đầu": (196, 120, 110),
    "Cái xác": (176, 184, 150),
    "Mẹ": (214, 150, 170),
    "": (190, 190, 195),
}


def pick_font(size, bold=False):
    for name in ("segoeui", "arial", "dejavusans", "notosans",
                 "liberationsans", "arialunicode", "freesans", "verdana"):
        try:
            p = pygame.font.match_font(name, bold=bold)
            if p:
                f = pygame.font.Font(p, size)
                if f.size("Ầ")[0] > 2:
                    return f
        except Exception:
            pass
    return pygame.font.SysFont(None, size, bold=bold)


def wrap(text, font, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.size(t)[0] <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_out(surf, font, txt, col, cx, y, shadow=(0, 0, 0), center=True):
    sh = font.render(txt, True, shadow)
    im = font.render(txt, True, col)
    x = cx - im.get_width() // 2 if center else cx
    for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        surf.blit(sh, (x + ox, y + oy))
    surf.blit(im, (x, y))
    return im.get_height()


# =============================================================================
#  ICON O DO (ve kieu pixel 16x16 nhu Minecraft) + TO GIAY NHAU
# =============================================================================
_ICON_CACHE = {}


def _icon_ve(ten):
    """Ve icon 16x16 cho mon do `ten`. Ve phan than truoc, cuoi cung tu
    vien mot lop mau toi quanh hinh cho no noi len - kieu do trong Minecraft."""
    S = pygame.Surface((16, 16), pygame.SRCALPHA)

    def px(x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            S.set_at((x, y), c)

    def hcn(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px(x, y, c)

    vien = (24, 20, 20)
    if ten == 'den':                               # den pin nam ngang, dau den ben phai
        hcn(1, 6, 9, 9, (64, 66, 74))
        hcn(1, 6, 9, 6, (112, 114, 124))           # vet sang tren than
        hcn(1, 9, 9, 9, (44, 46, 52))
        hcn(4, 5, 5, 5, (190, 44, 40))             # nut bam
        hcn(10, 4, 12, 11, (150, 148, 140))        # dau den
        hcn(10, 4, 12, 4, (196, 194, 186))
        hcn(13, 4, 13, 11, (255, 236, 150))        # mat kinh
        hcn(14, 5, 14, 10, (255, 250, 214))        # anh sang loe ra
        px(15, 6, (255, 250, 214, 150)); px(15, 9, (255, 250, 214, 150))
    elif ten in ('giay', 'ma_cua', 'ma_ket'):      # manh giay nhau, vang ua
        r = random.Random(7)
        shape = set()
        for y in range(2, 14):
            a = 3 + (1 if y in (2, 13) else 0) + r.choice((0, 0, 1))
            b = 12 - (1 if y in (2, 13) else 0) - r.choice((0, 0, 1))
            for x in range(a, b + 1):
                shape.add((x, y))
        for (x, y) in shape:
            v = r.choice((0, 0, 0, 1, -1))
            c = {0: (226, 204, 120), 1: (244, 228, 160), -1: (200, 176, 94)}[v]
            px(x, y, c)
        for k in range(10):                        # hai nep gap cheo
            px(4 + k, 3 + k, (186, 160, 84))
            px(4 + k, 2 + k, (246, 232, 170)) if (4 + k, 2 + k) in shape else None
            px(12 - k, 4 + k, (192, 166, 88)) if (12 - k, 4 + k) in shape else None
        if ten == 'giay':
            for y, x0, x1 in ((5, 5, 10), (8, 5, 11), (11, 5, 8)):   # dong chu
                for x in range(x0, x1 + 1):
                    if (x, y) in shape and r.random() < .8:
                        px(x, y, (96, 70, 40))
        elif ten == 'ma_cua':                      # hai con so to: 1 8
            hcn(5, 5, 5, 10, (70, 44, 24))
            hcn(8, 5, 10, 5, (70, 44, 24)); hcn(8, 7, 10, 7, (70, 44, 24))
            hcn(8, 10, 10, 10, (70, 44, 24)); hcn(8, 5, 8, 10, (70, 44, 24))
            hcn(10, 5, 10, 10, (70, 44, 24))
        else:                                      # bon cham so + dau do
            for x in (5, 7, 9, 11):
                hcn(x, 7, x, 8, (70, 44, 24))
            hcn(6, 10, 10, 11, (178, 32, 28))
        vien = (110, 84, 36)
    elif ten == 'sung':                            # sung ngan
        hcn(2, 4, 13, 6, (84, 86, 94))
        hcn(2, 4, 13, 4, (136, 138, 146))
        hcn(13, 4, 13, 5, (40, 40, 44))            # mieng nong
        hcn(3, 7, 6, 13, (96, 64, 40))             # bao sung
        hcn(3, 7, 3, 13, (126, 88, 56))
        hcn(7, 7, 9, 7, (60, 60, 66)); px(9, 8, (60, 60, 66)); px(8, 9, (60, 60, 66))
    elif ten == 'gay_sat':                         # gay sat cam cheo
        for k in range(13):
            hcn(2 + k, 13 - k, 3 + k, 13 - k, (120, 122, 132))
            px(2 + k, 12 - k, (170, 172, 182))
        hcn(1, 12, 4, 15, (80, 70, 60))
    elif ten == 'shotgun':                         # shotgun hai nong
        hcn(0, 5, 9, 5, (136, 138, 146))
        hcn(0, 6, 9, 6, (84, 86, 94))
        hcn(3, 7, 7, 7, (110, 76, 46))
        hcn(8, 5, 10, 8, (70, 72, 80))
        hcn(11, 7, 15, 9, (110, 76, 46))
        hcn(13, 10, 15, 11, (96, 64, 40))
        px(9, 9, (60, 60, 66))
    elif ten == 'sot':                             # sung sot nong dai
        hcn(1, 5, 14, 6, (84, 86, 94))
        hcn(1, 5, 14, 5, (136, 138, 146))
        hcn(6, 7, 10, 8, (110, 76, 46))            # tay bom
        hcn(0, 7, 4, 10, (96, 64, 40))             # bang
        hcn(0, 10, 2, 12, (96, 64, 40))
    elif ten in ('thanh', 'thanhgia'):             # thanh gia
        hcn(7, 1, 8, 14, (214, 184, 92))
        hcn(3, 4, 12, 5, (214, 184, 92))
        hcn(7, 1, 7, 14, (246, 224, 140))
        hcn(3, 4, 12, 4, (246, 224, 140))
    elif ten == 'cuon':                            # cuon giay
        hcn(3, 4, 12, 11, (222, 208, 168))
        for y in (6, 8, 10):
            hcn(5, y, 10, y, (120, 96, 66))
        hcn(2, 2, 13, 3, (150, 104, 60)); hcn(2, 12, 13, 13, (150, 104, 60))
        hcn(2, 2, 13, 2, (186, 136, 84)); hcn(2, 12, 13, 12, (186, 136, 84))
    elif ten == 'dau_lau':                         # dau lau
        hcn(4, 2, 11, 9, (226, 218, 196))
        hcn(3, 4, 12, 8, (226, 218, 196))
        hcn(5, 10, 10, 12, (210, 202, 180))
        hcn(5, 5, 6, 7, (30, 26, 26)); hcn(9, 5, 10, 7, (30, 26, 26))   # hoc mat
        px(7, 8, (60, 50, 50)); px(8, 8, (60, 50, 50))
        for x in (6, 8, 10):
            px(x, 11, (90, 80, 70))
        hcn(4, 2, 11, 2, (246, 240, 222))
        vien = (60, 54, 46)
    elif ten == 'xuong':                           # khuc xuong cheo
        for k in range(9):
            px(4 + k, 11 - k, (226, 218, 196)); px(4 + k, 12 - k, (200, 192, 170))
        hcn(2, 11, 4, 13, (226, 218, 196)); hcn(1, 12, 3, 14, (226, 218, 196))
        hcn(12, 2, 14, 4, (226, 218, 196)); hcn(13, 1, 15, 3, (226, 218, 196))
        vien = (60, 54, 46)
    elif ten == 'bua':                             # la bua vang, chu do
        hcn(5, 1, 10, 14, (232, 204, 96))
        hcn(5, 1, 5, 14, (250, 228, 140))
        for y in (3, 6, 9, 12):
            hcn(6, y, 9, y, (186, 24, 20))
        hcn(7, 2, 8, 13, (186, 24, 20))
        vien = (110, 70, 20)
    elif ten in ('khoa', 'khoa_ket', 'khoa_den'):  # chia khoa
        for (x, y) in ((3, 2), (4, 2), (5, 2), (2, 3), (6, 3), (2, 4), (6, 4),
                       (2, 5), (6, 5), (3, 6), (4, 6), (5, 6)):
            px(x, y, (220, 186, 80))
        for k in range(8):
            px(6 + k, 6 + k, (220, 186, 80)); px(7 + k, 6 + k, (176, 144, 58))
        px(11, 13, (220, 186, 80)); px(10, 13, (220, 186, 80)); px(13, 10, (220, 186, 80))
    elif ten == 'kiem':                            # kiem cheo
        for k in range(10):
            px(4 + k, 11 - k, (214, 218, 228)); px(5 + k, 11 - k, (150, 154, 166))
        px(14, 1, (240, 242, 248))
        for k in range(-2, 3):
            px(4 + k, 11 + k, (200, 170, 70))      # chan kiem
        hcn(1, 13, 2, 14, (96, 64, 40)); px(3, 12, (96, 64, 40))
    elif ten == 'tim':                             # trai tim that, do sam, mach mau
        for y, x0, x1 in ((3, 4, 6), (3, 9, 11), (4, 3, 12), (5, 2, 13), (6, 2, 13),
                          (7, 2, 13), (8, 3, 12), (9, 4, 11), (10, 5, 10), (11, 6, 9),
                          (12, 7, 8)):
            hcn(x0, y, x1, y, (150, 18, 24))
        hcn(4, 4, 6, 5, (196, 50, 52)); px(5, 6, (196, 50, 52))      # vet bong
        hcn(7, 1, 8, 3, (120, 30, 50)); hcn(10, 1, 10, 3, (90, 30, 60))  # mach mau phia tren
        for (x, y) in ((9, 6), (10, 7), (10, 8), (9, 9), (8, 10)):
            px(x, y, (100, 10, 16))
        vien = (40, 6, 8)
    else:
        return None
    # tu vien: o trong nao sat canh mot o co mau thi to mau vien
    goc = [(x, y) for y in range(16) for x in range(16) if S.get_at((x, y))[3] > 0]
    co = set(goc)
    for (x, y) in goc:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in co and 0 <= q[0] < 16 and 0 <= q[1] < 16 \
                    and S.get_at(q)[3] == 0:
                S.set_at(q, vien)
    return S


def icon_do(ten, size):
    """Icon da phong to (giu canh pixel sac net). None neu mon nay chua co icon."""
    k = (ten, size)
    if k not in _ICON_CACHE:
        g = _icon_ve(ten)
        _ICON_CACHE[k] = None if g is None else pygame.transform.scale(g, (size, size))
    return _ICON_CACHE[k]


def ve_to_giay(w, h, font, dong):
    """To giay nhau mau vang: mep rach, nep gap, vet o, chu viet tay."""
    r = random.Random(18)
    S = pygame.Surface((w, h), pygame.SRCALPHA)
    # vien rach nham nho
    pts = []
    n = 14
    for i in range(n):
        pts.append((int(w * i / n), r.randint(0, int(h * .025))))
    for i in range(n):
        pts.append((w - 1 - r.randint(0, int(w * .025)), int(h * i / n)))
    for i in range(n):
        pts.append((int(w * (n - i) / n), h - 1 - r.randint(0, int(h * .025))))
    for i in range(n):
        pts.append((r.randint(0, int(w * .025)), int(h * (n - i) / n)))
    pygame.draw.polygon(S, (224, 202, 128), pts)
    # cac mat gap: chia to giay bang vai duong gap, moi manh sang toi khac nhau
    a = pygame.surfarray.pixels3d(S)
    X, Y = np.meshgrid(np.arange(w), np.arange(h), indexing='ij')
    sang = np.ones((w, h), np.float32)
    for _ in range(5):
        x0, y0 = r.uniform(0, w), r.uniform(0, h)
        ang = r.uniform(0, math.pi)
        nx, ny = math.cos(ang), math.sin(ang)
        d = (X - x0) * nx + (Y - y0) * ny
        sang *= np.where(d > 0, 1.0 + r.uniform(.02, .07), 1.0 - r.uniform(.02, .07))
        nep = np.abs(d) < 1.3                       # vet gap: mot duong toi + mot duong sang
        sang[nep] *= .80
        sang[(d > 1.3) & (d < 2.6)] *= 1.08
    # vet o loang lo
    ox = np.zeros((w, h), np.float32)
    for _ in range(7):
        cx, cy, rr = r.uniform(0, w), r.uniform(0, h), r.uniform(.06, .22) * w
        ox += np.clip(1 - ((X - cx) ** 2 + (Y - cy) ** 2) / rr ** 2, 0, 1) * r.uniform(.05, .14)
    # mep toi hon giua
    mx = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)).astype(np.float32)
    mep = np.clip(mx / (min(w, h) * .12), 0, 1) * .22 + .78
    hat = np.random.default_rng(5).uniform(.95, 1.04, (w, h))
    k = (sang * mep * hat * .90 - ox)[..., None]     # dem toi: giay hoi tram xuong
    a[:] = np.clip(a * k, 0, 255).astype(np.uint8)
    del a
    # chu viet tay mau nau dam, hoi nghieng
    anh = []
    for i, ln in enumerate(dong):
        im = font.render(ln, True, (58, 38, 20))
        to = 2.6 if i == 0 else 1.55                  # dong dau to nhat
        im = pygame.transform.smoothscale(im, (int(im.get_width() * to),
                                               int(im.get_height() * to)))
        anh.append(pygame.transform.rotate(im, r.uniform(-5, 3)))
    cao = sum(im.get_height() for im in anh) + int(h * .03) * (len(anh) - 1)
    y = h // 2 - cao // 2 - int(h * .03)
    for im in anh:
        S.blit(im, (w // 2 - im.get_width() // 2 + r.randint(-8, 8), y))
        y += im.get_height() + int(h * .03)
    return S


def ve_to_giay_hinh(w, h, font):
    """To giay vang cu cua den: chia doi. Ben trai dau V: nguoi nhin thang vao
    con quai. Ben phai dau X: nguoi quay lung lai, con quai ap sat sau lung."""
    S = ve_to_giay(w, h, font, [])
    a = pygame.surfarray.pixels3d(S)                 # cu hon, ua hon, o nhieu hon
    a[:] = (a * np.array([.86, .80, .66])).astype(np.uint8)
    del a
    r = random.Random(44)
    for _ in range(9):
        x, y, rr = r.uniform(0, w), r.uniform(0, h), r.uniform(.03, .10) * w
        o = pygame.Surface((int(rr * 2), int(rr * 2)), pygame.SRCALPHA)
        pygame.draw.circle(o, (70, 40, 14, 60), (int(rr), int(rr)), int(rr))
        S.blit(o, (int(x - rr), int(y - rr)))
    MUC, MAU = (52, 30, 14), (128, 12, 10)
    lw = max(2, w // 150)
    pygame.draw.line(S, MUC, (w // 2, int(h * .12)), (w // 2, int(h * .90)), lw)

    def nguoi(cx, cy, s, quay_lung, huong):
        """Hinh que: dau, than, tay chan. huong = +1 nhin sang phai."""
        pygame.draw.circle(S, MUC, (int(cx), int(cy - s * .9)), int(s * .18), lw)
        if not quay_lung:                             # mat: hai cham nhin ve phia quai
            pygame.draw.circle(S, MUC, (int(cx + huong * s * .08), int(cy - s * .93)), lw)
        pygame.draw.line(S, MUC, (cx, cy - s * .72), (cx, cy - s * .15), lw)
        pygame.draw.line(S, MUC, (cx, cy - s * .15), (cx - s * .2, cy + s * .3), lw)
        pygame.draw.line(S, MUC, (cx, cy - s * .15), (cx + s * .2, cy + s * .3), lw)
        pygame.draw.line(S, MUC, (cx, cy - s * .58), (cx + huong * s * .3, cy - s * .38), lw)
        pygame.draw.line(S, MUC, (cx, cy - s * .58), (cx - huong * s * .25, cy - s * .30), lw)

    def quai(cx, cy, s):
        """Bong con quai trong den: than to, chum mat do, xuc tu."""
        pts = [(cx - s * .30, cy + s * .3), (cx - s * .34, cy - s * .55), (cx - s * .2, cy - s * 1.05),
               (cx + s * .2, cy - s * 1.05), (cx + s * .34, cy - s * .55), (cx + s * .30, cy + s * .3)]
        pygame.draw.polygon(S, (60, 40, 30), pts)
        for k in range(5):                                # chum mat do
            pygame.draw.circle(S, (170, 20, 16), (int(cx + (k - 2) * s * .07),
                                                  int(cy - s * (.86 + .05 * (k % 2)))), max(2, lw))
        pygame.draw.line(S, (230, 210, 160), (cx, cy - s * .74), (cx, cy - s * .58), lw)
        for sx in (-1, 1):                                # xuc tu
            pygame.draw.lines(S, (60, 40, 30), False,
                              [(cx + sx * s * .3, cy - s * .6), (cx + sx * s * .5, cy - s * .35),
                               (cx + sx * s * .45, cy - s * .05)], lw * 2)

    s_ = h * .30
    # ben trai: nhin vao no -> dung
    nguoi(w * .15, h * .66, s_, False, 1)
    quai(w * .36, h * .66, s_)
    for k in range(4):                                # duong nhin dut quang
        x0 = w * (.19 + k * .035)
        pygame.draw.line(S, MUC, (x0, h * .66 - s_ * .92), (x0 + w * .02, h * .66 - s_ * .92), lw)
    pygame.draw.lines(S, (40, 96, 34), False, [(w * .17, h * .22), (w * .23, h * .30),
                                                (w * .35, h * .12)], lw * 3)
    # ben phai: quay lung -> sai, no ap sat
    nguoi(w * .70, h * .66, s_, True, 1)
    quai(w * .60, h * .66, s_)
    pygame.draw.line(S, MAU, (w * .64, h * .12), (w * .82, h * .30), lw * 3)
    pygame.draw.line(S, MAU, (w * .82, h * .12), (w * .64, h * .30), lw * 3)
    return S


class UI:
    def __init__(self, screen):
        self.s = screen
        W, H = screen.get_size()
        self.W, self.H = W, H
        self.f_sub = pick_font(max(16, H // 30))
        self.f_name = pick_font(max(14, H // 36), bold=True)
        self.f_obj = pick_font(max(14, H // 38))
        self.f_msg = pick_font(max(26, H // 15), bold=True)
        self.f_big = pick_font(max(30, H // 12), bold=True)
        self.f_small = pick_font(max(13, H // 42))
        self.scan = pygame.Surface((W, H), pygame.SRCALPHA)
        for y in range(0, H, 3):
            pygame.draw.line(self.scan, (0, 0, 0, 26), (0, y), (W, y))
        self.red = pygame.Surface((W, H), pygame.SRCALPHA)
        self.red.fill((150, 8, 8, 255))
        self.black = pygame.Surface((W, H))
        self.black.fill((0, 0, 0))
        self.dread = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(26):
            a = int(8 + i * 5)
            pygame.draw.rect(self.dread, (90, 0, 0, a),
                             (i * 3, i * 2, W - i * 6, H - i * 4), 4)

    def chu_mau(self, s, text_out, msg, y=0.40):
        """Chu do kieu mau chay - dung cho man chuyen chuong."""
        W, H = s.get_size()
        sc = H / 720.0
        cy = int(H * y)
        tw, th = self.f_big.size(msg)
        x0, ybot = W // 2 - tw // 2, cy + th // 2 - int(8 * sc)
        rng = random.Random(len(msg) * 31 + 7)
        for _ in range(22):
            x = x0 + rng.randrange(max(1, tw))
            w = max(2, int(rng.randint(2, 6) * sc))
            h = rng.randint(int(8 * sc), int(78 * sc))
            pygame.draw.rect(s, (108, 5, 9), (x, ybot, w, h))
            pygame.draw.circle(s, (108, 5, 9), (x + w // 2, ybot + h),
                               max(2, int(w * .85)))
        text_out(s, self.f_big, msg, (158, 10, 14), W // 2, cy)

    def chu_mau_danh(self, s, text_out, full, n, y=0.44):
        """Chu do danh ra tung chu, mau chay xuong duoi.

        Chu neo theo ca cau nen khong truot ngang khi them chu. Giot mau
        seed co dinh nen dung yen, chi moc them o cho vua danh toi."""
        W, H = s.get_size()
        sc = H / 720.0
        f, txt = self.f_msg, full[:n]
        tw_full = f.size(full)[0]
        x0 = max(int(4 * sc), W // 2 - tw_full // 2)
        tw = f.size(txt)[0]
        cy = int(H * y)
        ybot = cy + f.size(full)[1] // 2 - int(6 * sc)
        rng = random.Random(1907)
        for _ in range(46):                      # tung giot mau chay xuong
            x = x0 + int(rng.random() * max(1, tw_full))
            w = max(2, int(rng.randint(2, 7) * sc))
            h = rng.randint(int(10 * sc), int(100 * sc))
            if x > x0 + tw:                      # chua danh toi thi chua chay
                continue
            pygame.draw.rect(s, (104, 4, 8), (x, ybot, w, h))
            pygame.draw.circle(s, (122, 6, 10), (x + w // 2, ybot + h),
                               max(2, int(w * .9)))
        jx, jy = random.randint(-2, 2), random.randint(-1, 1)
        im = f.render(txt, True, (178, 12, 16))
        bg = f.render(txt, True, (30, 0, 0))
        yt = cy - im.get_height() // 2
        s.blit(bg, (x0 + jx + int(3 * sc), yt + jy + int(3 * sc)))
        s.blit(im, (x0 + jx, yt + jy))

    # ---- cac manh giao dien dung chung cho MOI chuong -------------------
    # Truoc day moi chuong tu ve lay nen moi chuong mot kieu. Gio chi co
    # mot cho duy nhat, chuong nao cung goi vao day.

    def ve_thoai(self, s, sp, tx, cho_bam=False):
        """Thanh thoai. Khong co hop den: chu noi thang tren canh, nhu doan
        mo dau. Ten nguoi noi in dam, moi nhan vat mot mau."""
        W, H = s.get_size()
        col = SPEAKER_COL.get(sp, (210, 210, 210))
        y = int(H * .80)
        if sp:
            text_out(s, self.f_name, sp, col, W // 2, y - int(H * .045))
        for ln in wrap(tx, self.f_sub, int(W * .74)):
            body = col if sp else (180, 180, 188)
            y += text_out(s, self.f_sub, ln if sp else "( " + ln + " )",
                          body, W // 2, y) + 2
        if cho_bam:
            text_out(s, self.f_small, "[E] tiếp", (170, 168, 158),
                     W // 2, y + int(H * .018))

    def ve_muc_tieu(self, s, txt):
        W, H = s.get_size()
        text_out(s, self.f_small, "▸  " + txt, (230, 220, 190),
                 int(W * .025), int(H * .030), center=False)

    def ve_nhac(self, s, txt):
        """Dong nhac bam phim. Co nen den mo cho doc duoc tren nen sang."""
        W, H = s.get_size()
        im = self.f_obj.render(txt, True, (255, 240, 180))
        bx, by = W // 2 - im.get_width() // 2 - 14, int(H * .70)
        bg = pygame.Surface((im.get_width() + 28, im.get_height() + 12),
                            pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))
        s.blit(bg, (bx, by))
        s.blit(im, (bx + 14, by + 6))

    def ve_ghi_chu(self, s, txt):
        W, H = s.get_size()
        text_out(s, self.f_small, txt, (236, 206, 140), W // 2, int(H * .655))

    def ve_tam_ngam(self, s, co_sung):
        """Cam sung thi tam ngam that, khong thi chi mot cham nho."""
        W, H = s.get_size()
        cx, cy = W // 2, H // 2
        if not co_sung:
            pygame.draw.circle(s, (226, 226, 226), (cx, cy),
                               max(2, int(H / 360)))
            return
        pygame.draw.circle(s, (230, 226, 210), (cx, cy), 2)
        for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9)):
            pygame.draw.line(s, (200, 196, 180), (cx + dx, cy + dy),
                             (cx + dx // 2, cy + dy // 2), 1)

    def ve_goc(self, s, bits):
        W, H = s.get_size()
        y = int(H * .86)
        for ln in bits:
            text_out(s, self.f_small, ln, (176, 176, 170), int(W * .03), y,
                     center=False)
            y += int(H * .035)

    def ve_giay(self, s, k, tay, gid='giay'):
        """Cam manh giay kieu cam ban do Minecraft: binh thuong thi thap thoi o
        goc duoi man hinh, bam E / chuot trai thi gio len giua man hinh."""
        W, H = s.get_size()
        if not hasattr(self, '_giay_cache'):
            self._giay_cache = {}
        if gid not in self._giay_cache:
            ph = int(H * .74)
            if gid == 'giay_quy':                         # to giay co hinh (chuong 3)
                self._giay_cache[gid] = ve_to_giay_hinh(int(ph * 1.15), ph, self.f_sub)
            else:
                self._giay_cache[gid] = ve_to_giay(int(ph * .80), ph, self.f_sub,
                                                   GIAY_DOC.get(gid, ["?"]))
        self._giay = self._giay_cache[gid]
        k = k * k * (3 - 2 * k)
        sd = 1 if tay == 'R' else -1
        sc = .36 + .64 * k
        goc = (-14 * sd) * (1 - k) + (-1.5 * sd) * k
        im = pygame.transform.rotozoom(self._giay, goc, sc)
        cx = W // 2 + sd * int(W * .30 * (1 - k))
        cy = int(H * (1.02 * (1 - k) + .47 * k))
        bong = im.copy()                              # bong do mo phia sau
        bong.fill((0, 0, 0, 110), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(bong, (cx - im.get_width() // 2 + 6, cy - im.get_height() // 2 + 8))
        s.blit(im, (cx - im.get_width() // 2, cy - im.get_height() // 2))

    def ve_zoom(self, s, z):
        """O khoa so / mat ket sat phong to giua man hinh."""
        W, H = s.get_size()
        vao = min(1.0, z['t'] / .25)
        nen = pygame.Surface((W, H), pygame.SRCALPHA)
        nen.fill((0, 0, 0, int(175 * vao)))
        s.blit(nen, (0, 0))
        sc = .82 + .18 * vao * vao * (3 - 2 * vao)          # phong to dan len
        cx = W // 2 + int(math.sin(z['t'] * 70) * 9 * z['rung'])
        cy = int(H * .47)
        U = H * sc
        if z['kind'] == 'khoa_so':
            mo = min(1.0, max(0.0, z['ok']) * 3)
            bw, bh = int(U * ZK['bw']), int(U * ZK['bh'])
            # cang khoa (bat len khi dung ma)
            ky = int(cy - bh * .5 - U * .07 * mo)
            r = int(U * ZK['r_cang'])
            for d in range(int(U * .045)):
                pygame.draw.arc(s, (150 + d, 150 + d, 158 + d),
                                (cx - r - d // 2, ky - r - d // 2, 2 * r + d, 2 * r + d),
                                0, math.pi, 1)
            pygame.draw.rect(s, (150, 150, 158), (cx - r - int(U * .022), ky,
                                                   int(U * .045), int(U * .09)))
            pygame.draw.rect(s, (150, 150, 158), (cx + r - int(U * .022), ky,
                                                   int(U * .045), int(U * .09 * (1 - mo))))
            body = pygame.Rect(cx - bw // 2, cy - bh // 2, bw, bh)
            pygame.draw.rect(s, (120, 92, 34), body.inflate(8, 8), border_radius=int(U * .05))
            pygame.draw.rect(s, (196, 158, 66), body, border_radius=int(U * .045))
            pygame.draw.rect(s, (226, 192, 100), (body.x + 8, body.y + 6, bw - 16,
                                                  int(bh * .16)), border_radius=8)
            n = len(z['so'])
            for i in range(n):
                fx, fy, fw, fh = zk_banh(i, n)
                x, y = cx + int(fx * U), cy + int(fy * U)
                ww, wh = int(fw * U), int(fh * U)
                for sg in (-1, 1):                        # tam giac nho tren / duoi banh
                    ty = y - 8 if sg < 0 else y + wh + 8
                    pygame.draw.polygon(s, (120, 92, 34), [(x + ww // 2, ty + sg * 7),
                                                           (x + ww // 2 - 8, ty), (x + ww // 2 + 8, ty)])
                pygame.draw.rect(s, (26, 20, 14), (x, y, ww, wh), border_radius=6)
                v = z['so'][i]
                for dv, fz, col in ((-1, .55, (110, 100, 86)), (1, .55, (110, 100, 86)),
                                    (0, 1.0, (240, 232, 214))):
                    im = self.f_big.render(str((v + dv) % 10), True, col)
                    if fz != 1.0:
                        im = pygame.transform.smoothscale(
                            im, (int(im.get_width() * fz), int(im.get_height() * fz)))
                    s.blit(im, (x + ww // 2 - im.get_width() // 2,
                                y + wh // 2 - im.get_height() // 2 - int(dv * wh * .36)))
                if i == z['sel']:
                    pygame.draw.rect(s, (255, 236, 170), (x - 4, y - 4, ww + 8, wh + 8), 3,
                                     border_radius=8)
        else:
            chua_cam = z['chia'] < 1.0
            mo = min(1.0, max(0.0, z['ok']) * 1.6)
            sz = int(U * ZT['sz'])
            cua = pygame.Rect(cx - sz // 2, cy - sz // 2, sz, sz)
            pygame.draw.rect(s, (14, 14, 16), cua.inflate(16, 16))              # long ket
            rong = int(sz * (1 - .85 * mo))                                      # canh cua mo ra
            cua2 = pygame.Rect(cua.x, cua.y, max(6, rong), sz)
            pygame.draw.rect(s, (82, 86, 94), cua2)
            pygame.draw.rect(s, (112, 116, 126), (cua2.x, cua2.y, cua2.w, 10))
            pygame.draw.rect(s, (46, 48, 54), cua2, 6)
            if mo < .3:
                for (ox, oy) in ((.07, .07), (.93, .07), (.07, .93), (.93, .93)):  # dinh tan
                    pygame.draw.circle(s, (130, 134, 142),
                                       (int(cua.x + sz * ox), int(cua.y + sz * oy)), int(U * .012))
                # num xoay
                dx, dy, R = cx + int(ZT['dx'] * U), cy, int(U * ZT['R'])
                for sg in (-1, 1):                        # mui ten cong hai ben num
                    ax = dx + sg * (R + int(U * .045))
                    pygame.draw.polygon(s, (150, 154, 164), [(ax + sg * 9, dy), (ax, dy - 9),
                                                             (ax, dy + 9)])
                pygame.draw.circle(s, (30, 30, 34), (dx, dy), R + int(U * .02))
                pygame.draw.circle(s, (150, 152, 160), (dx, dy), R)
                pygame.draw.circle(s, (100, 102, 110), (dx, dy), int(R * .45))     # nut chot
                pygame.draw.circle(s, (138, 140, 150), (dx, dy - 2), int(R * .40))
                for so in range(10):
                    a = z['goc'] + so * 2 * math.pi / 10 - math.pi / 2
                    tx, ty = dx + math.cos(a) * R * .74, dy + math.sin(a) * R * .74
                    im = self.f_name.render(str(so), True, (20, 20, 24))
                    s.blit(im, (int(tx - im.get_width() / 2), int(ty - im.get_height() / 2)))
                    pygame.draw.line(s, (40, 40, 46), (dx + math.cos(a) * R * .92, dy + math.sin(a) * R * .92),
                                     (dx + math.cos(a) * R, dy + math.sin(a) * R), 2)
                pygame.draw.polygon(s, (200, 30, 26), [(dx, dy - R - int(U * .005)),
                                                       (dx - int(U * .02), dy - R - int(U * .045)),
                                                       (dx + int(U * .02), dy - R - int(U * .045))])
                # o so da chot
                n = len(CODE.split())
                for i in range(n):
                    bx = dx - (n * 26) // 2 + i * 26
                    by = dy + R + int(U * .045)
                    pygame.draw.rect(s, (24, 24, 28), (bx, by, 22, 22))
                    if i < len(z['nhap']):
                        pygame.draw.circle(s, (120, 230, 140), (bx + 11, by + 11), 6)
                # lo khoa + chia khoa
                kx, ky = cx + int(ZT['kx'] * U), cy
                pygame.draw.circle(s, (34, 34, 38), (kx, ky), int(U * ZT['kr']))
                pygame.draw.circle(s, (150, 130, 70), (kx, ky), int(U * ZT['kr']), 3)
                pygame.draw.rect(s, (6, 6, 8), (kx - 3, ky - int(U * .025), 6, int(U * .05)))
                if z['chia'] > 0:
                    k1 = min(1.0, z['chia'] / .55)
                    quay = max(0.0, (z['chia'] - .55) / .45)
                    ks = pygame.Surface((int(U * .30), int(U * .10)), pygame.SRCALPHA)
                    kw, kh = ks.get_size()
                    pygame.draw.rect(ks, (214, 180, 80), (0, kh // 2 - 4, int(kw * .62), 8))
                    pygame.draw.rect(ks, (214, 180, 80), (int(kw * .08), kh // 2 + 4, 8, 10))
                    pygame.draw.rect(ks, (214, 180, 80), (int(kw * .22), kh // 2 + 4, 8, 7))
                    pygame.draw.circle(ks, (214, 180, 80), (int(kw * .80), kh // 2), int(kh * .45))
                    pygame.draw.circle(ks, (0, 0, 0, 0), (int(kw * .80), kh // 2), int(kh * .2))
                    # xoay chia la xoay quanh than chia: nhin thang vao thi tay
                    # cam dep lai (nhu dong xu lat nghieng)
                    dep = max(.34, abs(math.cos(quay * math.pi / 2)))
                    ks = pygame.transform.smoothscale(ks, (kw, max(2, int(kh * dep))))
                    off = int((1 - k1) * U * .25)
                    s.blit(ks, (kx - int(U * .012) + off, ky - ks.get_height() // 2))
                # tay nam
                pygame.draw.rect(s, (60, 62, 68), (cua.x + int(sz * .06), cy - int(U * .10),
                                                   int(U * .035), int(U * .20)), border_radius=6)
            if z['bao'] and z['rung'] > 0:
                text_out(s, self.f_sub, z['bao'], (230, 200, 150), W // 2, int(H * .10))

    def ve_thanh_do(self, s, slots, hand):
        """Thanh do gon kieu Minecraft: chi co o so + icon. O dang cam tay
        phai vien trang dam, tay trai vien xanh mo - khong ghi chu gi them."""
        W, H = s.get_size()
        n = len(slots)
        bw = int(H * .074)
        gap = int(H * .008)
        tot = n * bw + (n - 1) * gap
        x0 = W // 2 - tot // 2
        yy = int(H * .905)
        for i, st in enumerate(slots):
            x = x0 + i * (bw + gap)
            isL, isR = (hand['L'] == i and i != 0), (hand['R'] == i)
            bg = pygame.Surface((bw, bw), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 150 if (isL or isR) else 95))
            s.blit(bg, (x, yy))
            if isR:
                pygame.draw.rect(s, (236, 232, 216), (x - 2, yy - 2, bw + 4, bw + 4), 3)
            elif isL:
                pygame.draw.rect(s, (130, 176, 220), (x - 1, yy - 1, bw + 2, bw + 2), 2)
            else:
                pygame.draw.rect(s, (84, 82, 80), (x, yy, bw, bw), 1)
            num = self.f_small.render(str(i + 1), True,
                                      (210, 206, 198) if (isL or isR) else (110, 108, 104))
            s.blit(num, (x + 3, yy + 1))
            ic = icon_do(st['id'], int(bw * .72)) if st['have'] else None
            if ic is not None:
                s.blit(ic, (x + bw // 2 - ic.get_width() // 2,
                            yy + bw // 2 - ic.get_height() // 2 + int(bw * .04)))
            if st.get('so', 0) > 1 and st['have']:          # so luong (vd: may khuc xuong)
                so = self.f_small.render(str(st['so']), True, (240, 236, 226))
                s.blit(so, (x + bw - so.get_width() - 3, yy + bw - so.get_height() - 1))

    def draw(self, scene):
        s, W, H = self.s, self.W, self.H
        if OPT['scanline']:
            s.blit(self.scan, (0, 0))
        if getattr(scene, 'eyelid', 0) > 0:
            h = int(scene.eyelid * (H / 2 + 2))
            pygame.draw.rect(s, (0, 0, 0), (0, 0, W, h))
            pygame.draw.rect(s, (0, 0, 0), (0, H - h, W, h))
        items = scene.hud()
        for kind, val in items:
            if kind == 'giay':                 # to giay nam duoi chu thoai / nhac
                self.ve_giay(s, val[0], val[1], val[2])
        for kind, val in items:
            if kind == 'dread':
                self.dread.set_alpha(int(190 * val))
                s.blit(self.dread, (0, 0))
            elif kind == 'red':
                self.red.set_alpha(int(235 * val))
                s.blit(self.red, (0, 0))
        if scene.fade > 0.001:
            self.black.set_alpha(int(255 * min(1, scene.fade)))
            s.blit(self.black, (0, 0))
        for kind, val in items:
            if kind == 'obj':
                self.ve_muc_tieu(s, val)
            elif kind == 'prompt':
                self.ve_nhac(s, val)
            elif kind == 'note':
                self.ve_ghi_chu(s, val)
            elif kind == 'sub':
                self.ve_thoai(s, val[0], val[1])
            elif kind == 'msg':
                text_out(s, self.f_msg, val, (172, 20, 24),
                         W // 2 + random.randint(-2, 2),
                         int(H * .44) + random.randint(-1, 1), shadow=(40, 0, 0))
            elif kind == 'corner':
                self.ve_goc(s, val)
            elif kind == 'cross':
                self.ve_tam_ngam(s, bool(val))
            elif kind == 'hotbar':
                self.ve_thanh_do(s, val[0], val[1])
            elif kind == 'zoom':
                self.ve_zoom(s, val)
            elif kind == 'canh_bao':               # TRON DI! nhay do
                if int(val * 7) % 2 == 0:
                    text_out(s, self.f_msg, "TRỐN ĐI!", (220, 24, 20),
                             W // 2 + random.randint(-3, 3), int(H * .36), shadow=(40, 0, 0))
            elif kind == 'title':
                text_out(s, self.f_big, val, (226, 222, 214), W // 2, int(H * .40))
            elif kind == 'msg_mau':
                self.chu_mau_danh(s, text_out, val[0], val[1])
            elif kind == 'title_mau':
                self.chu_mau(s, text_out, val)
            elif kind == 'title2':
                text_out(s, self.f_small, val, (128, 126, 126), W // 2, int(H * .54))


# ===================================================================== MENU
def _nen(screen, ui, bg, tieu_de, phu=None, tac_gia=False):
    """Ve nen cho menu: neu dang choi thi giu nguyen khung hinh phia sau."""
    W, H = screen.get_size()
    if bg is not None:
        screen.blit(bg, (0, 0))
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 185))
        screen.blit(ov, (0, 0))
    else:
        screen.fill((7, 6, 8))
    text_out(screen, ui.f_big, tieu_de, (226, 220, 208), W // 2, int(H * .15))
    if phu:
        text_out(screen, ui.f_small, phu, (126, 122, 120), W // 2, int(H * .26))
    if tac_gia:
        text_out(screen, ui.f_small, "một trò chơi của  khoichide9A8",
                 (104, 100, 98), W // 2, int(H * .935))


def _o_muc(screen, i, n):
    """Khung bam chuot cua muc thu i."""
    W, H = screen.get_size()
    w = int(W * .34)
    h = int(H * .070)
    x = W // 2 - w // 2
    y = int(H * .38) + i * int(H * .082)
    return pygame.Rect(x, y, w, h)


def man_chet(screen, ui, clock):
    """Bang bao chet. Chet la lam lai ca game tu dau."""
    if getattr(pygame, 'LA_GIA', False):
        return 0                      # dang test headless: khong cho bam phim
    pygame.mouse.set_visible(True)
    t0 = pygame.time.get_ticks()
    while True:
        clock.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return -2
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    doi_man_hinh()
                elif pygame.time.get_ticks() - t0 > 700:
                    return 0
            if (ev.type == pygame.MOUSEBUTTONDOWN
                    and pygame.time.get_ticks() - t0 > 700):
                return 0
        W, H = screen.get_size()
        screen.fill((9, 3, 4))
        ui.chu_mau(screen, text_out, "BẠN ĐÃ CHẾT")
        text_out(screen, ui.f_sub, "Làm lại từ đầu.", (168, 120, 112),
                 W // 2, int(H * .60))
        text_out(screen, ui.f_small,
                 "Ở đây không có hồi sinh. Chết là mất hết, kể cả bản đã lưu.",
                 (118, 92, 90), W // 2, int(H * .67))
        text_out(screen, ui.f_small, "bấm phím bất kỳ", (96, 76, 76),
                 W // 2, int(H * .86))
        pygame.display.flip()


def menu_loop(screen, ui, clock, tieu_de, muc, phu=None, cho_thoat=True, bg=None,
              tac_gia=False):
    """muc = [(nhan, bat_duoc)]. Dung duoc ca chuot lan ban phim.
    Tra ve chi so, -1 neu ESC, -2 neu dong cua so."""
    W, H = screen.get_size()
    sel = next((i for i, (_, ok) in enumerate(muc) if ok), 0)
    pygame.mouse.set_visible(True)
    while True:
        clock.tick(60)
        mp = pygame.mouse.get_pos()
        for i, (_, ok) in enumerate(muc):
            if ok and _o_muc(screen, i, len(muc)).collidepoint(mp):
                sel = i
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return -2
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, (_, ok) in enumerate(muc):
                    if ok and _o_muc(screen, i, len(muc)).collidepoint(ev.pos):
                        return i
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    doi_man_hinh()
                elif ev.key == pygame.K_ESCAPE and cho_thoat:
                    return -1
                elif ev.key in (pygame.K_UP, pygame.K_w):
                    for _ in range(len(muc)):
                        sel = (sel - 1) % len(muc)
                        if muc[sel][1]:
                            break
                elif ev.key in (pygame.K_DOWN, pygame.K_s):
                    for _ in range(len(muc)):
                        sel = (sel + 1) % len(muc)
                        if muc[sel][1]:
                            break
                elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                    if muc[sel][1]:
                        return sel
        _nen(screen, ui, bg, tieu_de, phu, tac_gia)
        for i, (nhan, ok) in enumerate(muc):
            r = _o_muc(screen, i, len(muc))
            if not ok:
                col, bgc = (74, 72, 70), None
            elif i == sel:
                col, bgc = (246, 240, 226), (255, 255, 255, 26)
            else:
                col, bgc = (162, 158, 152), None
            if bgc:
                sfc = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
                sfc.fill(bgc)
                screen.blit(sfc, r.topleft)
                pygame.draw.rect(screen, (214, 206, 190), r, 2)
            text_out(screen, ui.f_sub, nhan, col, r.centerx,
                     r.y + (r.h - ui.f_sub.get_height()) // 2)
        text_out(screen, ui.f_small, "bấm chuột hoặc W/S + ENTER" +
                 (" · ESC quay lại" if cho_thoat else ""),
                 (112, 110, 108), W // 2, int(H * .90))
        pygame.display.flip()


def man_cai_dat(screen, ui, clock, audio, bg=None):
    W, H = screen.get_size()
    sel = 0
    rows_n = 8

    def o_hang(i):
        w = int(W * .52)
        h = int(H * .070)
        return pygame.Rect(W // 2 - w // 2, int(H * .38) + i * int(H * .082), w, h)

    def chinh(i, plus):
        if i == 0:
            OPT['volume'] = round(min(1.0, max(0.0, OPT['volume'] + (0.1 if plus else -0.1))), 2)
            audio.set_master(OPT['volume'])
            audio.play('pickup', .6)
        elif i == 1:
            OPT['scanline'] = not OPT['scanline']
        elif i == 2:
            OPT['fog'] = not OPT['fog']
        elif i == 3:
            OPT['net'] = (OPT['net'] + (1 if plus else -1)) % len(DO_NET)
        elif i == 4:
            OPT['tu_giam'] = not OPT['tu_giam']
        elif i == 5:
            OPT['fps'] = not OPT['fps']
        elif i == 6:
            doi_man_hinh()

    pygame.mouse.set_visible(True)
    while True:
        clock.tick(60)
        mp = pygame.mouse.get_pos()
        for i in range(rows_n):
            if o_hang(i).collidepoint(mp):
                sel = i
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return -2
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i in range(rows_n):
                    r = o_hang(i)
                    if r.collidepoint(ev.pos):
                        if i == rows_n - 1:          # hang "Xong"
                            luu_cai_dat()
                            return 0
                        chinh(i, ev.pos[0] > r.centerx)
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    doi_man_hinh()
                elif ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    luu_cai_dat()
                    return 0
                elif ev.key in (pygame.K_UP, pygame.K_w):
                    sel = (sel - 1) % rows_n
                elif ev.key in (pygame.K_DOWN, pygame.K_s):
                    sel = (sel + 1) % rows_n
                elif ev.key in (pygame.K_LEFT, pygame.K_a):
                    chinh(sel, False)
                elif ev.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN, pygame.K_SPACE):
                    if sel == rows_n - 1:            # hang "Xong"
                        luu_cai_dat()
                        return 0
                    chinh(sel, True)

        def onoff(b):
            return "BẬT" if b else "tắt"
        rows = [("Âm lượng", "◄ " + "█" * int(round(OPT['volume'] * 10)) +
                 "·" * (10 - int(round(OPT['volume'] * 10))) + " ►"),
                ("Hiệu ứng sọc quét", onoff(OPT['scanline'])),
                ("Sương mù", onoff(OPT['fog'])),
                ("Độ nét  ◄ ►", DO_NET[OPT['net']][2]),
                ("Tự hạ độ nét khi máy yếu", onoff(OPT['tu_giam'])),
                ("Hiện số khung hình (FPS)", onoff(OPT['fps'])),
                ("Toàn màn hình  (F11)", onoff(OPT['full'])),
                ("Xong", "")]
        _nen(screen, ui, bg, "CÀI ĐẶT",
             "Độ nét là mức cao nhất; máy yếu thì game tự hạ xuống rồi tự nâng lại")
        for i, (nhan, gt) in enumerate(rows):
            r = o_hang(i)
            on = (i == sel)
            if on:
                sfc = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
                sfc.fill((255, 255, 255, 24))
                screen.blit(sfc, r.topleft)
                pygame.draw.rect(screen, (214, 206, 190), r, 2)
            col = (246, 240, 226) if on else (162, 158, 152)
            ty = r.y + (r.h - ui.f_sub.get_height()) // 2
            text_out(screen, ui.f_sub, nhan, col, r.x + int(W * .02), ty, center=False)
            if gt:
                text_out(screen, ui.f_sub, gt, col, r.right - int(W * .02) - 1, ty,
                         center=False)
        text_out(screen, ui.f_small, "bấm vào nửa trái / nửa phải của hàng để chỉnh · ESC quay lại",
                 (112, 110, 108), W // 2, int(H * .90))
        pygame.display.flip()


def man_ba_lo(screen, ui, clock, scene, bg):
    """Mo ba lo: bo do xuong tay hoac cat do vao ba lo."""
    W, H = screen.get_size()

    def o_tay(i):
        w, h = int(W * .26), int(H * .085)
        gap = int(W * .02)
        x0 = W // 2 - w - gap // 2
        return pygame.Rect(x0 + i * (w + gap), int(H * .26), w, h)

    def o_do(i):
        w, h = int(W * .46), int(H * .055)
        return pygame.Rect(W // 2 - w // 2, int(H * .42) + i * int(H * .062), w, h)

    pygame.mouse.set_visible(True)
    while True:
        clock.tick(60)
        v = scene.pack_view()
        n = min(len(v['do']), 9)
        mp = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return -2
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    doi_man_hinh()
                elif ev.key in (pygame.K_ESCAPE, pygame.K_b, pygame.K_TAB, pygame.K_RETURN):
                    return 0
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, h in enumerate(('L', 'R')):
                    if o_tay(i).collidepoint(ev.pos) and v['tay'][i][0]:
                        scene.pack_unequip(h)
                for i in range(n):
                    if o_do(i).collidepoint(ev.pos):
                        iid = v['do'][i][1]
                        if iid:
                            scene.pack_equip(iid)
        _nen(screen, ui, bg, v['ten'], "bấm vào tay để cất đồ xuống · bấm món trong ba lô để cầm lên")
        for i, (nhan, _iid) in enumerate(v['tay']):
            r = o_tay(i)
            hover = r.collidepoint(mp) and nhan
            sfc = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            sfc.fill((255, 255, 255, 30 if hover else 16))
            screen.blit(sfc, r.topleft)
            pygame.draw.rect(screen, (226, 220, 204) if hover else (120, 118, 112), r, 2)
            text_out(screen, ui.f_small, "TAY TRÁI" if i == 0 else "TAY PHẢI",
                     (150, 180, 210) if i == 0 else (206, 200, 186), r.centerx, r.y + 6)
            text_out(screen, ui.f_sub, nhan or "—", (240, 236, 226) if nhan else (104, 102, 98),
                     r.centerx, r.y + int(H * .036))
        if not v['do']:
            text_out(screen, ui.f_small, "ba lô đang trống", (112, 110, 106),
                     W // 2, int(H * .46))
        for i in range(n):
            nhan, iid = v['do'][i]
            r = o_do(i)
            hover = r.collidepoint(mp) and iid
            sfc = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            sfc.fill((255, 255, 255, 26 if hover else 12))
            screen.blit(sfc, r.topleft)
            pygame.draw.rect(screen, (226, 220, 204) if hover else (92, 90, 86), r, 2)
            col = (242, 238, 228) if iid else (166, 162, 156)
            text_out(screen, ui.f_small, nhan, col, r.x + int(W * .02),
                     r.y + (r.h - ui.f_small.get_height()) // 2, center=False)
            if iid:
                text_out(screen, ui.f_small, "cầm lên", (150, 180, 210),
                         r.right - int(W * .07), r.y + (r.h - ui.f_small.get_height()) // 2,
                         center=False)
        text_out(screen, ui.f_small, "B hoặc TAB để đóng", (112, 110, 108),
                 W // 2, int(H * .90))
        pygame.display.flip()


# ================================================================== CHOI
def run(scene, screen, ui, audio, clock, chapter=False):
    """Chay mot canh. Tra ve 'xong' | 'menu' | 'thoat'."""
    W, H = screen.get_size()
    last_w, sprint = -9.0, False
    con_tro = False
    pygame.mouse.get_rel()
    first = True
    da_luu_nha = False
    net_now = OPT['net']        # muc do net dang dung that su
    net_doi = -99.0             # lan cuoi doi muc
    net_bao = -99.0             # luc hien dong chu bao da doi
    net_t0 = pygame.time.get_ticks() / 1000.0   # cho may chay on dinh da
    dang_go, co_ti = False, False               # dang go chu vao o (chuong 3)
    while not scene.done:
        dt = clock.tick(60) / 1000.0
        now = pygame.time.get_ticks() / 1000.0
        interact = jump = shoot = torch = battery = swap = hand_l = False
        reload_ = False
        scroll = 0
        slot = 0
        zoom = 0
        go_now = bool(getattr(scene, 'go_chu', False))
        if go_now != dang_go:
            dang_go = go_now
            try:
                if go_now:
                    pygame.key.start_text_input()
                else:
                    pygame.key.stop_text_input()
            except Exception:
                pass
        chu_go, chu_kd, bksp, enter_go = "", "", 0, False
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return 'thoat'
            if dang_go:                          # dang go chu: phim la chu, khong phai lenh
                if ev.type == pygame.TEXTINPUT:
                    chu_go += ev.text
                    co_ti = True
                    continue
                if ev.type == pygame.KEYDOWN and ev.key != pygame.K_ESCAPE:
                    if ev.key == pygame.K_BACKSPACE:
                        bksp += 1
                    elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        enter_go = True
                    elif ev.unicode and ev.unicode.isprintable():
                        chu_kd += ev.unicode
                    continue
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    if hasattr(scene, 'snapshot'):
                        luu_tien_trinh(scene.snapshot())
                    nen = screen.copy()          # giu nguyen canh game phia sau
                    pygame.event.set_grab(False)
                    pygame.mouse.set_visible(True)
                    while True:
                        ch = menu_loop(screen, ui, clock, "TẠM DỪNG",
                                       [("Tiếp tục chơi", True), ("Cài đặt", True),
                                        ("Về menu chính", True), ("Thoát game", True)],
                                       cho_thoat=True, bg=nen)
                        if ch == 1:
                            if man_cai_dat(screen, ui, clock, audio, bg=nen) == -2:
                                return 'thoat'
                            continue
                        break
                    if ch == -2 or ch == 3:
                        return 'thoat'
                    if ch == 2:
                        return 'menu'
                    pygame.event.set_grab(True)
                    pygame.mouse.set_visible(False)
                    pygame.mouse.get_rel()
                    clock.tick(60)
                    continue
                elif ev.key == pygame.K_F11:
                    doi_man_hinh()
                elif ev.key == pygame.K_m:
                    OPT['volume'] = 0.0 if OPT['volume'] > 0 else 0.8
                    audio.set_master(OPT['volume'])
                elif ev.key in (pygame.K_e, pygame.K_RETURN):
                    interact = True
                elif ev.key == pygame.K_SPACE:
                    if chapter:
                        jump = True
                    else:
                        interact = True
                elif ev.key == pygame.K_f:
                    torch = True
                elif ev.key in (pygame.K_b, pygame.K_TAB):
                    if hasattr(scene, 'pack_view'):
                        nen = screen.copy()
                        pygame.event.set_grab(False)
                        pygame.mouse.set_visible(True)
                        if man_ba_lo(screen, ui, clock, scene, nen) == -2:
                            return 'thoat'
                        pygame.event.set_grab(True)
                        pygame.mouse.set_visible(False)
                        pygame.mouse.get_rel()
                        clock.tick(60)
                        continue
                elif ev.key == pygame.K_r:
                    reload_ = True
                    battery = True          # khong cam sung thi R van la thay pin
                elif ev.key == pygame.K_g:
                    battery = True
                elif ev.key == pygame.K_c:
                    swap = True
                elif ev.key == pygame.K_q:
                    hand_l = True
                elif ev.key in (pygame.K_MINUS, pygame.K_LEFTBRACKET):
                    zoom = -1            # keo may quay ra xa (goc nhin thu ba)
                elif ev.key in (pygame.K_EQUALS, pygame.K_RIGHTBRACKET):
                    zoom = 1             # keo may quay lai gan
                elif pygame.K_1 <= ev.key <= pygame.K_8:
                    slot = ev.key - pygame.K_1 + 1
                elif ev.key == pygame.K_w:
                    if now - last_w < 0.33:
                        sprint = True
                    last_w = now
            elif ev.type == pygame.KEYUP and ev.key == pygame.K_w:
                sprint = False
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:
                    shoot = True
                elif ev.button == 4:
                    scroll += 1
                elif ev.button == 5:
                    scroll -= 1
            elif ev.type == pygame.MOUSEWHEEL:
                scroll += ev.y

        if not co_ti:
            chu_go += chu_kd
        k = pygame.key.get_pressed()
        mx = (k[pygame.K_d] or k[pygame.K_RIGHT]) - (k[pygame.K_a] or k[pygame.K_LEFT])
        mz = (k[pygame.K_w] or k[pygame.K_UP]) - (k[pygame.K_s] or k[pygame.K_DOWN])
        if not (k[pygame.K_w] or k[pygame.K_UP]):
            sprint = False
        crouch = bool(k[pygame.K_LSHIFT] or k[pygame.K_RSHIFT])
        rel = pygame.mouse.get_rel()
        if first:
            rel, first = (0, 0), False

        scene.opt['fog'] = OPT['fog']
        scene.opt['volume'] = OPT['volume']
        # --- tu len xuong muc do net theo suc may.
        # Nut "Do net" trong cai dat la muc CAO NHAT; may chay khong noi thi
        # game tu tut xuong, cho nao nhe lai tu nang len.
        net_now = min(net_now, OPT['net'])
        if OPT['tu_giam'] and now - net_t0 > 1.5:
            f = clock.get_fps()
            if f > 1 and now - net_doi > 2.5:
                if f < 24 and net_now > 0:
                    net_now -= 1
                    net_doi = net_bao = now
                elif f > 52 and net_now < OPT['net'] and now - net_doi > 6.0:
                    net_now += 1
                    net_doi = net_bao = now
        else:
            net_now = OPT['net']
        rw, rh, _ = DO_NET[net_now]
        if (scene.R.w, scene.R.h) != (rw, rh):
            scene.R = Renderer(rw, rh, scene.R.fov)
        # dang cam o khoa / ket: hien con tro chuot de bam vao no
        zm = bool(getattr(scene, 'zoom', None))
        if zm != con_tro or (zm and not pygame.mouse.get_visible()):
            con_tro = zm
            pygame.event.set_grab(not zm)
            pygame.mouse.set_visible(zm)
            if zm:
                pygame.mouse.set_pos((W // 2, int(H * .62)))
            pygame.mouse.get_rel()
            rel = (0, 0)
        cmx, cmy = pygame.mouse.get_pos()
        chuot = ((cmx - W / 2) / H, (cmy - H * .47) / H)
        scene.update(dt, {'move': (mx, mz), 'look': rel, 'interact': interact,
                          'chuot': chuot,
                          'jump': jump, 'crouch': crouch, 'sprint': sprint,
                          'shoot': shoot, 'click': shoot, 'torch': torch,
                          'battery': battery, 'scroll': scroll, 'slot': slot,
                          'swap': swap, 'hand_l': hand_l, 'reload': reload_,
                          'zoom': zoom,
                          'mpos': (cmx / W, cmy / H), 'text': chu_go,
                          'bksp': bksp, 'enter': enter_go,
                          'hold': bool(k[pygame.K_e]),
                          'hold_click': bool(pygame.mouse.get_pressed()[0]),
                          'rmb': bool(pygame.mouse.get_pressed()[2])})
        for e in scene.events:
            if isinstance(e, tuple):
                audio.play(e[0], e[1])
            else:
                audio.play(e)

        if chapter and scene.area in ('house', 'temple', 'pet') and not da_luu_nha:
            da_luu_nha = True
            luu_tien_trinh(scene.snapshot())

        img = scene.frame()
        surf = pygame.surfarray.make_surface(np.ascontiguousarray(img.swapaxes(0, 1)))
        pygame.transform.scale(surf, (W, H), screen)
        if hasattr(scene, 'draw_hud'):
            if OPT['scanline']:
                screen.blit(ui.scan, (0, 0))
            scene.draw_hud(screen, ui, text_out, wrap)
        else:
            ui.draw(scene)
        if now - net_bao < 2.2:
            text_out(screen, ui.f_small,
                     "Độ nét: " + DO_NET[net_now][2] + "  (tự chỉnh theo sức máy"
                     " — tắt được trong Cài đặt)",
                     (150, 148, 142), W // 2, int(H * .055))
        if OPT['fps']:
            f = clock.get_fps()
            col = (150, 220, 150) if f >= 45 else ((226, 210, 120) if f >= 28 else (226, 120, 110))
            text_out(screen, ui.f_small, f"{f:.0f} FPS · {DO_NET[net_now][0]}p", col,
                     int(W * .94), int(H * .035))
        pygame.display.flip()
    return 'xong'


def choi(screen, ui, audio, clock, tiep_tuc):
    """Chay het mach game. tiep_tuc = None (choi moi) hoac snapshot da luu."""
    buoc = []
    if tiep_tuc is None:
        buoc = [('intro', None), ('ch1', None)]
    elif tiep_tuc.get('stage') == 'quy':
        buoc = [('ch5', tiep_tuc)]
    elif tiep_tuc.get('stage') == 'pet':
        buoc = [('ch4', tiep_tuc)]
    elif tiep_tuc.get('stage') == 'temple':
        buoc = [('ch3', tiep_tuc)]
    elif tiep_tuc.get('stage') == 'graveyard':
        buoc = [('ch2', tiep_tuc)]
    elif tiep_tuc.get('stage') == 'house':
        buoc = [('ch1', tiep_tuc)]
    else:
        buoc = [('ch1', None)]
    for kind, snap in buoc:
        while True:      # chet thi lam lai tu dau chuong nay, khong phai ca game
            if kind == 'intro':
                scene = Game(RW, RH)
            elif kind == 'ch2':
                scene = Chapter2(RW, RH, inv=(snap or {}).get('inv'))
                if snap:
                    scene.restore(snap)
            elif kind == 'ch3':
                scene = Chapter3(RW, RH, inv=(snap or {}).get('inv'))
                if snap:
                    scene.restore(snap)
            elif kind == 'ch4':
                scene = Chapter4(RW, RH, inv=(snap or {}).get('inv'))
                if snap:
                    scene.restore(snap)
            elif kind == 'ch5':
                scene = Chapter5(RW, RH, inv=(snap or {}).get('inv'))
                if snap:
                    scene.restore(snap)
            else:
                scene = Chapter(RW, RH)
                if snap:
                    scene.restore(snap)
            # (khong con bang huong dan: huong dan nam trong game, tren manh giay vang)
            pygame.event.set_grab(True)
            pygame.mouse.set_visible(False)
            r = run(scene, screen, ui, audio, clock, chapter=(kind != 'intro'))
            if r != 'xong':
                return r
            if not getattr(scene, 'chet_han', False):
                break
            if getattr(scene, 'diem_luu', None):     # den chuong 3: lam lai tu moc gan nhat
                snap = dict(scene.diem_luu, deaths=int(getattr(scene, 'deaths', 0)))
            d0 = doc_file()           # bo ban luu giua chuong di
            d0.pop('save', None)
            ghi_file(d0)
            audio.stop()
            if man_chet(screen, ui, clock) == -2:
                return 'thoat'
        audio.stop()
        if kind == 'intro':
            luu_tien_trinh({'stage': 'chasm'})
        elif kind == 'ch1' and getattr(scene, 'next_chapter', False):
            mang = dict(scene.inv)                 # do chuong 1 mang sang chuong 2
            mang['torch_batt'] = float(scene.torch_batt)
            luu_tien_trinh({'stage': 'graveyard', 'inv': mang})
            buoc.append(('ch2', {'stage': 'graveyard', 'inv': mang}))
        elif kind == 'ch4' and getattr(scene, 'next_chapter', False):
            mang = dict(scene.inv)                 # do chuong 4 mang sang chuong 5
            mang['torch_batt'] = float(scene.torch_batt)
            luu_tien_trinh({'stage': 'quy', 'inv': mang})
            buoc.append(('ch5', {'stage': 'quy', 'inv': mang}))
        elif kind == 'ch3' and getattr(scene, 'next_chapter', False):
            mang = dict(scene.inv)                 # do chuong 3 mang sang chuong 4
            mang['torch_batt'] = float(scene.torch_batt)
            luu_tien_trinh({'stage': 'pet', 'inv': mang})
            buoc.append(('ch4', {'stage': 'pet', 'inv': mang}))
        elif kind == 'ch2' and getattr(scene, 'next_chapter', False):
            mang = dict(scene.inv)                 # do chuong 2 mang sang chuong 3
            mang['torch_batt'] = float(scene.torch_batt)
            luu_tien_trinh({'stage': 'temple', 'inv': mang})
            buoc.append(('ch3', {'stage': 'temple', 'inv': mang}))
    d = doc_file()
    d.pop('save', None)
    ghi_file(d)
    return 'xong'


def main():
    pygame.init()
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
    except Exception:
        pass
    nap_cai_dat()
    if "--window" in sys.argv or "-w" in sys.argv:
        OPT['full'] = False
    screen = dat_man_hinh()
    pygame.display.set_caption("Sinh nhật thứ 18")
    clock = pygame.time.Clock()
    ui = UI(screen)
    audio = Audio(pygame)
    audio.set_master(OPT['volume'])

    nen_menu = None
    try:
        _c = Chapter(RW, RH)
        _c.fade = 0.0
        _c.pos[:] = (0.0, 0.0, 8.0)
        _c.yaw, _c.pitch = 0.12, -0.06
        _c.phase = "JUMP"
        _c.cull()
        _im = _c.frame()
        _s = pygame.surfarray.make_surface(np.ascontiguousarray(_im.swapaxes(0, 1)))
        nen_menu = pygame.transform.scale(_s, screen.get_size())
        del _c
    except Exception:
        nen_menu = None

    while True:
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        muc = [("Tiếp tục", co_ban_luu()), ("Chơi mới", True),
               ("Cài đặt", True), ("Thoát", True)]
        ch = menu_loop(screen, ui, clock, "SINH NHẬT THỨ 18",
                       muc, phu="một đêm sinh nhật không ai chúc mừng",
                       cho_thoat=False, bg=nen_menu, tac_gia=True)
        if ch in (-2, 3):
            break
        if ch == 2:
            if man_cai_dat(screen, ui, clock, audio, bg=nen_menu) == -2:
                break
            continue
        if ch == 0:
            snap = doc_file().get('save') or {'stage': 'chasm'}
        else:
            d = doc_file()
            d.pop('save', None)
            ghi_file(d)
            snap = None
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
        # Chet thi choi() tu cho lam lai tu dau chuong do, khong ra toi day.
        r = choi(screen, ui, audio, clock, snap)
        audio.stop()
        if r == 'thoat':
            break

    luu_cai_dat()
    pygame.quit()


if __name__ == "__main__":
    main()
