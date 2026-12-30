"""Xuat cua 1 tu ban Python (sinhnhat18.py) sang file cho Godot doc.

Chay:  python3 sinhnhat18_godot/cong_cu/xuat_nha.py
Ra (thu muc sinhnhat18_godot/du_lieu/):
  vuc.json / vuc.bin   cai vuc (luc tinh day + luc quay lai)
  nha.json / nha.bin   can nha + san + cong + quai + mau + tim ... (moi node cua Chapter)
  chung.json           hang so, loi thoai, chu tren giay ...
  am/*.ogg + am.json   am thanh: tieng tong hop bang numpy duoc ghi ra ogg,
                       tieng thu that (sinhnhat18/am) chep sang
File .bin: moi tam giac 13 so float32 = 9 toa do + 3 mau 0..255 + 1 do tu sang.
"""
import os, sys, json, shutil, subprocess, importlib.util, wave
import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
spec = importlib.util.spec_from_file_location('g', os.path.join(GOC, 'sinhnhat18', 'sinhnhat18.py'))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
g.NK_MIN[0] = True          # nguoi ve min (tron, nhieu mat) cho ban Godot; ban Python van ve nhu cu
g.MON_SHO = g.MON_SHO_MIN
g.MON_HIP = g.MON_HIP_MIN   # thang mu ban min: khop vai sat than
RA = os.path.join(GOC, 'sinhnhat18_godot', 'du_lieu')


def so(v):
    if isinstance(v, np.ndarray):
        return so(v.tolist())
    if isinstance(v, (list, tuple)):
        return [so(x) for x in v]
    if isinstance(v, (np.floating, float)):
        return round(float(v), 5)
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, dict):
        return {str(k): so(x) for k, x in v.items()}
    if isinstance(v, set):
        return sorted(so(x) for x in v)
    return v


def den(L):
    if L is None:
        return None
    d = dict(pos=so(L.pos), col=so(L.color), it=so(L.intensity), r=so(L.radius))
    if L.dir is not None:
        d.update(dir=so(L.dir), cos_in=so(L.cos_in), cos_out=so(L.cos_out))
    return d


def phap_tuyen_muot(V, goc_gay=62.0):
    """Phap tuyen theo dinh cho mesh nguoi: trung binh mat ke ben (theo dien tich), nhung
    giu canh gay khi hai mat lech nhau qua goc_gay do (mep giay, vanh mu ...). V: (n, 3, 3)."""
    n = len(V)
    fn = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]).astype(np.float64)
    dl = np.linalg.norm(fn, axis=1, keepdims=True)
    fu = fn / np.maximum(dl, 1e-12)
    P = V.reshape(-1, 3).astype(np.float64)
    key = np.round(P / 2e-4).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    order = np.argsort(inv, kind='stable')
    ranh = np.flatnonzero(np.diff(inv[order])) + 1
    out = np.repeat(fu, 3, axis=0)
    cg = np.cos(np.radians(goc_gay))
    for nhom in np.split(order, ranh):
        if len(nhom) < 2:
            continue
        f = nhom // 3
        U = fu[f]
        W = fn[f]
        hop = (U @ U.T) > cg                     # mat nao du gan nhau thi gop
        S = hop.astype(np.float64) @ W
        S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-12)
        out[nhom] = S
    return out.astype(np.float32).reshape(n, 3, 3)


def xuat_node(nodes, ten_file):
    ds, chunks, off = [], [], 0
    nrm, noff = [], 0
    for ten, nd in nodes.items():
        if len(nd.V) == 0:
            continue
        n = len(nd.V)
        a = np.empty((n, 13), np.float32)
        a[:, :9] = nd.V.reshape(n, 9)
        a[:, 9:12] = nd.C
        a[:, 12] = nd.E
        chunks.append(a)
        Rm = getattr(nd, 'Rm', None)
        vm = bool(getattr(nd, '_vm', False))
        ds.append(dict(ten=ten, off=off, n=n, pos=so(nd.pos), yaw=so(nd.yaw), pitch=so(nd.pitch),
                       Rm=so(Rm) if Rm is not None else None, vm=vm,
                       gone=bool(getattr(nd, '_gone', False)),
                       hien=bool(nd.visible), cat_y=so(getattr(nd, 'cat_y', None))))
        if getattr(nd, 'muot', False):
            nrm.append(phap_tuyen_muot(nd.V.reshape(n, 3, 3)))
            ds[-1]['noff'] = noff
            noff += n
        off += n
    np.concatenate(chunks).tofile(os.path.join(RA, ten_file))
    f_nrm = os.path.join(RA, ten_file[:-4] + '.nrm')
    if nrm:
        np.concatenate(nrm).tofile(f_nrm)
    elif os.path.exists(f_nrm):
        os.remove(f_nrm)
    return ds, off


def ghi_json(ten, d):
    json.dump(so(d), open(os.path.join(RA, ten), 'w', encoding='utf8'),
              ensure_ascii=False, separators=(',', ':'))


def xuat_mo_dau():
    """Canh tiec sinh nhat (class Game)."""
    gm = g.Game(g.RW, g.RH)
    nodes, n = xuat_node(gm.N, 'md.bin')
    hang = {}
    for k in """EYE_H SPEED CAKE SWITCH BED PARTY_LINES WISH_LINES CLOCK_LINES LEAVE_LINES ALONE_LINES
            LIE_LINES MSG_NGU MSG_TOC MSG_LICH BLOCK LR_ROOMS PAD NECK_Y NECK_SIT HIP SHO EYE_Y
            CLOCK_PT DOOR_OUT LR SPEAKER_IDX""".split():
        hang[k] = getattr(g, k)
    d = dict(nodes=nodes, hang=hang, home=gm.home, tx=gm.tx, tz=gm.tz,
             lamp=den(gm.lamp), cand=den(gm.cand), moon=den(gm.moon), moon2=den(gm.moon2),
             lamp_E=[float(x) for x in gm.N['lamp'].E])
    ghi_json('md.json', d)
    print('mo dau', len(nodes), 'node', n, 'tam giac')


def xuat_bang_am(ten_bang, sfx):
    """Bo tieng cua mot cua (NgSfx, DnSfx...): tieng tong hop ghi ra ogg, tieng thu that
    (AmThat) thi chep file. Ghi am_<ten_bang>.json: ten -> danh sach file."""
    import pygame
    am_ra = os.path.join(RA, 'am')
    os.makedirs(am_ra, exist_ok=True)
    bang = {}
    for k, v in sfx.s.items():
        if isinstance(v, g.AmThat):
            fs = []
            for snd in v.ds if hasattr(v, 'ds') else []:
                pass
            fs = [f for f in getattr(v, 'ten', [])]
            if not fs:
                fs = _file_that(k, ten_bang)
            for f in fs:
                shutil.copy(os.path.join(g.AM_DIR, f), os.path.join(am_ra, f))
            bang[k] = fs
            continue
        a = pygame.sndarray.array(v)
        if a.ndim == 2:
            a = a[:, 0]
        sr = pygame.mixer.get_init()[0]
        ten = '%s_%s' % (ten_bang, k)
        wav = os.path.join(am_ra, ten + '.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(a.astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libvorbis', '-q:a', '3',
                        os.path.join(am_ra, ten + '.ogg')], check=True)
        os.remove(wav)
        bang[k] = [ten + '.ogg']
    json.dump(dict(bang=bang, lon=sorted(g.AM_LON)),
              open(os.path.join(RA, 'am_%s.json' % ten_bang), 'w', encoding='utf8'), ensure_ascii=False)
    return bang


def _file_that(k, tien_to):
    chung, rieng = [], []
    for f in sorted(os.listdir(g.AM_DIR)):
        if not f.endswith('.ogg') or f.startswith('nhac_'):
            continue
        t = f[:-4]
        noi = chung
        if '.' in t:
            tt, t = t.split('.', 1)
            if tt != tien_to:
                continue
            noi = rieng
        kk = t.rsplit('_', 1)[0] if t.rsplit('_', 1)[-1].isdigit() else t
        if kk == k:
            noi.append(f)
    return rieng or chung


def ten_hoa(ds_tinh, N, them=None):
    """Dat ten cho moi node: node co ten giu ten, con lai s0, s1..."""
    ten_cua = {id(v): k for k, v in N.items()}
    out = {}
    for i, nd in enumerate(ds_tinh):
        out[ten_cua.get(id(nd), 's%d' % i)] = nd
    if them:
        out.update(them)
    return out


def xuat_c2():
    """Cua 2: nghia trang (class Chapter2 + NgWorld)."""
    import pygame
    pygame.mixer.quit()
    pygame.mixer.init(22050, -16, 1, 512)
    c = g.Chapter2(g.RW, g.RH)
    W = c.W
    them = {'neck': c.neck, 'o_sang': c.o_sang}
    for i, (nd, s_) in enumerate(W.doors):
        them['cuasat%d' % i] = nd
    for i, nd in enumerate(W.khoi):
        them['khoi%d' % i] = nd
    for b in W.bones:
        them['bone_' + b['id']] = b['node']
    for k in ('vmL', 'vmR', 'vmB', 'vmTorch', 'vmLens', 'vmGun', 'vmBang', 'vmFlash'):
        nd = getattr(c, k)
        nd._vm = True
        them[k] = nd
    ds = [nd for nd in W.nodes + W.always if nd not in them.values()]
    nodes = ten_hoa(ds, W.N, them)
    out, n = xuat_node(nodes, 'c2.bin')
    hang = {}
    for k in dir(g):
        if k.startswith('NG_') and not callable(getattr(g, k)):
            hang[k] = getattr(g, k)
    hang['GLYPH_CONG'] = g.GLYPH_CONG
    d = dict(nodes=out, hang=hang, boxes=W.boxes, door_box=list(W.door_box),
             doors=[s_ for (nd, s_) in W.doors],
             bones=[{k: v for k, v in b.items() if k not in ('node',)} for b in W.bones],
             lights={k: den(getattr(c, k)) for k in ('lantern', 'skull_light', 'gate_light', 'flash_light',
                                                      'beam_light', 'torch_light', 'flash_gun', 'cong_do_light')},
             meet=c.meet_lines())
    ghi_json('c2.json', d)
    xuat_bang_am('c2', c.sfx)
    print('cua 2', len(out), 'node', n, 'tam giac')


# ---------------------------------------------------------------- xuat tu dong
# Di khap thuoc tinh cua mot doi tuong (Chapter3, DnWorld, DnMu ...) tim moi Node va
# Light, dat ten theo duong di (vd "lord.toc", "tia_nd.2", "W.seals.0.node"). Du lieu
# khac (hop va cham, seals, items ...) ghi ra JSON, Node thay bang {"_n": ten},
# Light thay bang {"_l": ten}.
BO_QUA = ('Renderer', 'DnSfx', 'NgSfx', 'Nav', 'AmThat', 'Random', 'C4Sfx', 'Q5Sfx', 'Surface', 'Font')


class Gom:
    def __init__(self):
        self.ten_n = {}     # id(node) -> ten
        self.nodes = {}     # ten -> node
        self.ten_l = {}
        self.dens = {}

    def them_n(self, nd, ten):
        if id(nd) in self.ten_n:
            return self.ten_n[id(nd)]
        t, k = ten, 2
        while t in self.nodes:
            t = '%s~%d' % (ten, k)
            k += 1
        self.ten_n[id(nd)] = t
        self.nodes[t] = nd
        return t

    def them_l(self, L, ten):
        if id(L) in self.ten_l:
            return self.ten_l[id(L)]
        t, k = ten, 2
        while t in self.dens:
            t = '%s~%d' % (ten, k)
            k += 1
        self.ten_l[id(L)] = t
        self.dens[t] = L
        return t

    def di(self, v, ten, sau=0):
        """Dang ky moi Node/Light ben trong v (theo ten duong di)."""
        if sau > 6:
            return
        if isinstance(v, g.Node):
            self.them_n(v, ten)
        elif isinstance(v, g.Light):
            self.them_l(v, ten)
        elif isinstance(v, (list, tuple)):
            for i, x in enumerate(v):
                self.di(x, '%s.%d' % (ten, i), sau + 1)
        elif isinstance(v, dict):
            for k, x in v.items():
                self.di(x, '%s.%s' % (ten, k), sau + 1)
        elif hasattr(v, '__dict__') and type(v).__module__ == 'g' and type(v).__name__ not in BO_QUA:
            for k, x in vars(v).items():
                self.di(x, ('%s.%s' % (ten, k)) if ten else k, sau + 1)

    def js(self, v, sau=0):
        """Doi v ra JSON; Node/Light thay bang ten."""
        if sau > 8:
            return None
        if isinstance(v, g.Node):
            return {'_n': self.ten_n.get(id(v))}
        if isinstance(v, g.Light):
            return {'_l': self.ten_l.get(id(v))}
        if isinstance(v, np.ndarray):
            return so(v)
        if isinstance(v, (list, tuple)):
            return [self.js(x, sau + 1) for x in v]
        if isinstance(v, dict):
            return {str(k): self.js(x, sau + 1) for k, x in v.items()}
        if isinstance(v, (bool, int, float, str, np.floating, np.integer, np.bool_)) or v is None:
            return so(v)
        if isinstance(v, set):
            return sorted(so(x) for x in v)
        if hasattr(v, '__dict__') and type(v).__module__ == 'g' and type(v).__name__ not in BO_QUA:
            return {k: self.js(x, sau + 1) for k, x in vars(v).items() if not callable(x)}
        return None

    def xuat(self, ten_file, du_lieu=None):
        out, n = xuat_node(self.nodes, ten_file + '.bin')
        for d in out:
            nd = self.nodes[d['ten']]
            d['zone'] = getattr(nd, 'zone', '')
            d['hien'] = bool(nd.visible)
        d = dict(nodes=out, lights={k: den(L) for k, L in self.dens.items()})
        if du_lieu:
            d.update(du_lieu)
        ghi_json(ten_file + '.json', d)
        print(ten_file, len(out), 'node', n, 'tam giac', len(self.dens), 'den')


def gom_canh(c, bo=()):
    """Gom node cua mot cua co c.W (DnWorld ...): ten N truoc, roi thuoc tinh, roi con lai."""
    gm = Gom()
    W = getattr(c, 'W', None)
    if W is not None:
        for k, nd in getattr(W, 'N', {}).items():
            gm.di(nd, k)
    for k, x in vars(c).items():
        if k in bo or k == 'W':
            continue
        gm.di(x, k)
    if W is not None:
        for k, x in vars(W).items():
            if k not in ('nodes', 'always', 'N'):
                gm.di(x, 'W.' + k)
        for i, nd in enumerate(W.nodes):
            gm.them_n(nd, 's%d' % i)
        for i, nd in enumerate(W.always):
            gm.them_n(nd, 'a%d' % i)
        xa = {id(nd) for nd in W.always}
    else:
        xa = set()
    return gm, xa


def xuat_c3():
    """Cua 3: den (Chapter3 + DnWorld + DnMu)."""
    import pygame
    pygame.mixer.quit()
    pygame.mixer.init(22050, -16, 1, 512)
    c = g.Chapter3(g.RW, g.RH, inv=dict(torch=True, batt=1, gun=True, ammo=8, box=1))
    for nd in c.vms:
        nd._vm = True
    # tay cam do: ca hai ben (cam tay trai thi mesh lat nguoc)
    c.vm_ben = {}
    for k, fn in (('vmTorch', g.vm_torch), ('vmLens', g.vm_torch_lens), ('vmGun', g.vm_gun),
                  ('vmFlash', g.vm_muzzle), ('vmBang', g.vm_bang_dan), ('vmSg', g.dn_vm_shotgun),
                  ('vmSgChop', g.dn_vm_sg_chop)):
        for sd in (1, -1):
            nd = g.Node(fn(sd))
            nd._vm = True
            nd.visible = False
            c.vm_ben['%s%s' % (k, 'R' if sd == 1 else 'L')] = nd
    # mau cho manh vo, giot mau (nhan ban luc chay)
    c.mau_manh = [g.Node(m) for m in c.manh_mesh]
    c.mau_cua = [g.Node(m) for m in c.manh_cua]
    c.mau_giot = g.Node(c.giot_mesh)
    for nd in c.mau_manh + c.mau_cua + [c.mau_giot]:
        nd.visible = False
        nd.zone = 'den'
    gm, xa = gom_canh(c, bo=('R', 'sfx', 'nav', 'vms', 'manh_mesh', 'manh_cua', 'giot_mesh'))
    W = c.W
    du = dict(W={k: gm.js(x) for k, x in vars(W).items() if k not in ('nodes', 'always', 'N', 'rng')},
              lord={k: gm.js(x) for k, x in vars(c.lord).items() if k not in ('nav',)},
              xa=[gm.ten_n[id(nd)] for nd in W.always],
              vms=[gm.ten_n[id(nd)] for nd in c.vms])
    gm.xuat('c3', du)
    xuat_bang_am('c3', c.sfx)


def xuat_c4():
    """Cua 4: duong do + dong co + Vat Te (Chapter4 + C4World + C4Ghep)."""
    import pygame
    pygame.mixer.quit()
    pygame.mixer.init(22050, -16, 1, 512)
    c = g.Chapter4(g.RW, g.RH, inv=dict(torch=True, batt=1))
    for nd in c.vms:
        nd._vm = True
    # tay cam sung: hai ben, hai loai
    c.vm_ben = {}
    for k, fn in (('luc', g.c4_vm_luc_bac), ('sgp', g.c4_vm_sg_phep), ('flash', g.vm_muzzle),
                  ('chop', g.dn_vm_sg_chop)):
        for sd in (1, -1):
            nd = g.Node(fn(sd))
            nd._vm = True
            nd.visible = False
            c.vm_ben['%s%s' % (k, 'R' if sd == 1 else 'L')] = nd
    c.vm_dua = {}
    for k in ('luc', 'sg'):
        nd = g.Node(g.c4_vm_dua(k))
        nd._vm = True
        nd.visible = False
        c.vm_dua[k] = nd
    # sung sau khi no (vo, chay xem)
    c.sung_vo = {'luc': g.Node(g.c4_mesh_sung_luc(True)), 'sg': g.Node(g.c4_mesh_shotgun(True))}
    for nd in c.sung_vo.values():
        nd.visible = False
        nd.zone = 'duong'
    gm, xa = gom_canh(c, bo=('R', 'sfx', 'vms', 'vmGun', 'vmFlash', 'vmDua'))
    for k in ('vmHand', 'vmBang'):
        gm.them_n(getattr(c, k), k)
    W = c.W
    em = {}
    for k in ('man_sau', 'man_cong', 'sang_moi', 'vong_phep'):
        E = W.N[k].E
        em[k] = float(E.max()) if len(E) else 0.0
    du = dict(W={k: gm.js(x) for k, x in vars(W).items() if k not in ('nodes', 'always', 'N', 'rng')},
              pet=[gm.ten_n[id(nd)] for nd in c.pet.nodes],
              em=em)
    gm.xuat('c4', du)
    xuat_bang_am('c4', c.sfx)


def xuat_c5():
    """Cua 5: hu khong + con mat + hoi tuong + nguc + bay len cong (Chapter5 + C5World)."""
    import pygame
    pygame.mixer.quit()
    pygame.mixer.init(22050, -16, 1, 512)
    c = g.Chapter5(g.RW, g.RH, inv=dict(torch=True, batt=1))
    c.mat_cuoi = g.Node(g.c5_build_mat(1.0))
    c.mat_cuoi.visible = False
    c.mat_cuoi.zone = 'hu'
    gm, xa = gom_canh(c, bo=('R', 'sfx', 'mat_V0', 'mat_V1', 'bua_C0', 'vong_E', 'ng'))
    W = c.W
    M, Fv, Rv, yw, tam = g.c5_khung_me()
    du = dict(W={k: gm.js(x) for k, x in vars(W).items() if k not in ('nodes', 'always', 'N', 'rng')},
              lamp_zone=[getattr(t[0], 'zone', '') for t in W.lamps],
              bua=[gm.ten_n[id(nd)] for nd in c.bua],
              bua_duong=[[so(d[0]), so(d[1]), so(d[2]), bool(d[3]),
                          gm.ten_n[id(d[4])] if d[4] is not None else None] for d in c.bua_duong],
              bua_tam=so(c.bua_tam), bua_dai=so(c.bua_dai),
              khung_me=dict(M=so(M), Fv=so(Fv), Rv=so(Rv), yaw=so(yw), tam=so(tam)),
              bua_c0=so(np.mean(np.concatenate([nd.C for nd in c.bua]), axis=0)),
              vong_em=float(c.vong_E.max()))
    gm.xuat('c5', du)
    xuat_bang_am('c5', c.sfx)


class _AmCam:
    """sfx gia cho KiUc luc xuat (khong phat gi)."""
    def play(self, *a, **k):
        pass

    def ki_uc(self, *a, **k):
        pass


def _ng_js(p):
    return dict(kieu=p.kieu, c=so(p.c), pos=so(p.pos), yaw=so(p.yaw), co_vay=bool(p.co_vay),
                buoc=so(p.buoc), ngoi=so(p.ngoi), quy=so(p.quy), than_x=so(p.than_x),
                than_z=so(p.than_z), dau_x=so(p.dau_x), dau_y=so(p.dau_y), dau_z=so(p.dau_z),
                nga=so(p.nga), y=so(p.y), vung_tay=bool(p.vung_tay),
                tay={k: so(v) for k, v in p.tay.items()})


def xuat_ku():
    """Ki uc cua con quai (KiUc): moi canh mot khu ku<i>.bin/json."""
    import random as _r
    PHAN = ('than', 'dau', 'tayL', 'tayR', 'duiL', 'duiR', 'cangL', 'cangR')
    for i in range(len(g.KU_CANH)):
        _r.seed(1234)
        ku = g.KiUc.__new__(g.KiUc)
        g.KiUc.__init__(ku, _AmCam())
        if i:
            ku.sang_canh_moi(i)
        gm = Gom()
        ds = []
        for k, p in enumerate(ku.nguoi):
            for ph in PHAN:
                gm.them_n(p.n[ph], 'ng.%d.%s' % (k, ph))
            ds.append(_ng_js(p))
        ten_ng = {id(p): k for k, p in enumerate(ku.nguoi)}
        for k in ('qua', 'sach', 'cua', 'chia', 'tim', 'gan'):
            if hasattr(ku, k):
                gm.di(getattr(ku, k), k)
        for j, nd in enumerate(ku.nodes):
            gm.them_n(nd, 'w.%d' % j)
        vai = {}
        for k in ('nam', 'nu', 'cha', 'gac'):
            if hasattr(ku, k) and id(getattr(ku, k)) in ten_ng:
                vai[k] = ten_ng[id(getattr(ku, k))]
        for k in ('khach', 'ac'):
            if hasattr(ku, k):
                vai[k] = [ten_ng[id(p)] for p in getattr(ku, k)]
        du = dict(nguoi=ds, vai=vai, amb=so(ku.amb), fog=so(ku.fog),
                  sang=[den(L) for L in ku.sang], eye=so(ku.eye), yaw=so(ku.yaw), pitch=so(ku.pitch))
        if g.KU_CANH[i][0] == 'nghi_le':
            # canh danh nhau: gay, tay moc, giot mau, ten ac them vao sau
            gay = g.Node(g.ku_build_gay_vm())
            gay._vm = True
            gay.visible = False
            gm.them_n(gay, 'gay_vm')
            tm = g.Node(g.ku_build_tay_moc())
            tm.visible = False
            gm.them_n(tm, 'tay_moc')
            gm_ = g.Mesh()
            gm_.box((0, 0, 0), (.05, .05, .05), (150, 8, 12), em=.6)
            gt = g.Node(gm_)
            gt.visible = False
            gm.them_n(gt, 'giot')
            them = []
            for seed in list(range(76, 84)) + list(range(86, 89)):
                p = g.KuNguoi('ac', seed, 1.0, (0, -50, 0), 0.0)
                p.visible = False
                p.sync()
                for ph in PHAN:
                    gm.them_n(p.n[ph], 'du.%d.%s' % (seed, ph))
                them.append(dict(seed=seed, **_ng_js(p)))
            du['du'] = them
        gm.xuat('ku%d' % i, du)


def xuat_ban():
    """Nhan vat nguoi choi kia (che do 2 nguoi): hai kieu nguoi, chu phong = ban.0, khach = ban.1."""
    PHAN = ('than', 'dau', 'tayL', 'tayR', 'duiL', 'duiR', 'cangL', 'cangR')
    gm = Gom()
    ds = []
    for k, seed in enumerate((3, 11)):
        p = g.KuNguoi('nam', seed, 1.0, (0, -50, 0), 0.0)
        p.sync()
        for ph in PHAN:
            gm.them_n(p.n[ph], 'ban.%d.%s' % (k, ph))
        ds.append(_ng_js(p))
    gm.xuat('ban', dict(nguoi=ds))


def xuat_hang():
    """Moi hang so viet hoa cua ban Python (DN_*, KU_*, C4_* ...) ra hang.json."""
    gm = Gom()
    out = {}
    for k, v in vars(g).items():
        if not k.isupper() or k.startswith('_') or callable(v):
            continue
        if isinstance(v, (g.Node, g.Light)) or type(v).__name__ in ('module',):
            continue
        try:
            x = gm.js(v)
            json.dumps(x)
        except Exception:
            continue
        if x is None and v is not None:
            continue
        out[k] = x
    ghi_json('hang.json', out)
    print('hang', len(out))


def xuat_icon():
    import pygame
    pygame.init()
    hinh = os.path.join(RA, 'hinh')
    os.makedirs(hinh, exist_ok=True)
    for k in ('den giay ma_cua ma_ket sung gay_sat shotgun sot thanh thanhgia cuon dau_lau xuong '
              'khoa_ket tim').split():
        ic = g._icon_ve(k)
        if ic is not None:
            pygame.image.save(ic, os.path.join(hinh, 'icon_' + k + '.png'))


def xuat_c1():
    """Cua 1: vuc + can nha (ca thang mu)."""
    ch = g.Chapter(g.RW, g.RH)                       # khoi dau o vuc
    # --- vuc (co cau, ca hai lan deu co cau)
    nodes_vuc, n1 = xuat_node(ch.N, 'vuc.bin')
    vuc = dict(nodes=nodes_vuc, platforms=so(ch.base_platforms), spawn=so(ch.spawn),
               respawn=so(ch.respawn_pt), lights=[den(L) for L in ch.lights_cache],
               amb=[11, 10, 12], fog=[0.064, [4, 4, 5]])
    json.dump(vuc, open(os.path.join(RA, 'vuc.json'), 'w', encoding='utf8'),
              ensure_ascii=False, separators=(',', ':'))
    # --- nha (moi node sau khi load_house: nha, quai, mau, tim, tay ...)
    ch.load_house()
    d = g.build_house()                              # lay lai du lieu goc (chua bi sua)
    nodes_nha, n2 = xuat_node(ch.N, 'nha.bin')
    m = ch.mon
    nha = dict(
        nodes=nodes_nha,
        platforms=so(d['platforms']), blockers=so(d['blockers']),
        items=so(d['items']), containers=so(d['containers']), trong_tu=so(d['trong_tu']),
        in_safe=so(d['in_safe']), cua=so(d['cua']), cua2_id=d['cua2']['id'] if d['cua2'] else None,
        noisy=so(d['noisy']), nav_blk=so(d['nav_blk']), nav_blk2=so(d['nav_blk2']),
        spawn=so(d['spawn']), safe_pt=so(d['safe_pt']), gate_pt=so(d['gate_pt']),
        safe_door=d['safe_door'], safe_yaw=so(d.get('safe_yaw', 0.0)),
        den_ngu=[den(L) for L in d['den_ngu']], moon=den(ch.moon), torch=den(ch.torch),
        flash=den(ch.flash), cong_den=den(ch.cong_den), den_bao=den(ch.den_bao),
        mon=dict(tents=[[nd.name if hasattr(nd, 'name') else None, so(root), so(ph)]
                        for (nd, root, ph) in m.tents]),
        amb=[11, 11, 15], fog=[0.095, [15, 17, 25]],
    )
    # ten node cua tung xuc tu (Node khong luu ten): tim lai trong ch.N
    ten_cua = {id(v): k for k, v in ch.N.items()}
    nha['mon']['tents'] = [[ten_cua[id(nd)], so(root), so(ph)] for (nd, root, ph) in m.tents]
    json.dump(nha, open(os.path.join(RA, 'nha.json'), 'w', encoding='utf8'),
              ensure_ascii=False, separators=(',', ':'))


def main():
    os.makedirs(RA, exist_ok=True)
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            globals()['xuat_' + a]()
        return
    xuat_mo_dau()
    xuat_c1()
    xuat_chung()
    xuat_am()


def xuat_chung():
    # --- hang so + loi thoai
    ten_hang = """GRAV JUMP_V SPD_CROUCH SPD_WALK SPD_RUN EYE_STAND EYE_CROUCH BODY_R FOOT_R COYOTE
        JUMP_BUF DEATH_Y MOUSE_SENS CODE BANG_DAN NAP_LAU NAP_TIENG HAM_KHOP MAU_GIOT MAU_VUNG
        MON_HIP MON_SHO MON_NECK STAIR LO2 FLOOR2_Y ROOF_Y WALL_H HOUSE YARD_R GATE_Z GATE_PT
        GATE_W GATE_H CONG_MAT_P DEN_NEM_TOI GIAY_NEM_TOI NEM_DEN_T NEM_GIAY_T MA_CUA MON_WAKE
        ZK ZT BAO_DONG_LAU GAN_QUAI_LAN_DAU HU_LUI HU_DUNG HU_LAO HU_XA_MAX SCARE_L
        CONG_THOAI GIAY_DOC KET_GOI_Y PILLARS TRICK_X GLYPH_CONG""".split()
    hang = {}
    for k in ten_hang:
        if hasattr(g, k):
            hang[k] = so(getattr(g, k))
    hang['FOV'] = 76.0
    json.dump(hang, open(os.path.join(RA, 'chung.json'), 'w', encoding='utf8'),
              ensure_ascii=False, indent=0)


def xuat_am():
    # --- am thanh
    am_ra = os.path.join(RA, 'am')
    if os.path.isdir(am_ra):
        shutil.rmtree(am_ra)
    os.makedirs(am_ra)
    bank = g.make_bank()
    bank.update(g.make_bank2())
    that = {}
    for f in sorted(os.listdir(g.AM_DIR)):
        if not f.endswith('.ogg'):
            continue
        ten = f[:-4]
        if f.startswith('nhac_'):
            that.setdefault('__nhac', []).append(f)
            continue
        if '.' in ten:                               # tieng rieng cua chuong khac
            continue
        k = ten.rsplit('_', 1)[0] if ten.rsplit('_', 1)[-1].isdigit() else ten
        that.setdefault(k, []).append(f)
    bang = {}
    for k, v in bank.items():
        if k in that:
            bang[k] = that[k]
            continue
        a = (np.clip(v, -1, 1) * 32767 * 0.8).astype(np.int16)
        wav = os.path.join(am_ra, k + '.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(g.SR)
            w.writeframes(a.tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libvorbis', '-q:a', '3',
                        os.path.join(am_ra, k + '.ogg')], check=True)
        os.remove(wav)
        bang[k] = [k + '.ogg']
    dung = {f for fs in bang.values() for f in fs} | set(that.get('__nhac', []))
    for f in dung:
        if os.path.exists(os.path.join(g.AM_DIR, f)):
            shutil.copy(os.path.join(g.AM_DIR, f), os.path.join(am_ra, f))
    json.dump(dict(bang=bang, nhac=that.get('__nhac', []), lon=sorted(g.AM_LON)),
              open(os.path.join(RA, 'am.json'), 'w', encoding='utf8'), ensure_ascii=False)
    print('xong: am', len(bang), 'tieng')
    # --- icon thanh do (16x16 pixel) + to giay cam tren tay
    import pygame
    pygame.init()
    hinh = os.path.join(RA, 'hinh')
    os.makedirs(hinh, exist_ok=True)
    xuat_icon()
    ph = 700
    f_sub = g.pick_font(max(16, 900 // 30))
    for gid, dong in g.GIAY_DOC.items():
        pygame.image.save(g.ve_to_giay(int(ph * .80), ph, f_sub, dong),
                          os.path.join(hinh, 'giay_' + gid + '.png'))

if __name__ == '__main__':
    main()
