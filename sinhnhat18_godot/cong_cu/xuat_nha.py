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


def xuat_node(nodes, ten_file):
    ds, chunks, off = [], [], 0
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
        off += n
    np.concatenate(chunks).tofile(os.path.join(RA, ten_file))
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


def main():
    os.makedirs(RA, exist_ok=True)
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            globals()['xuat_' + a]()
        return
    xuat_mo_dau()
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
    # --- icon thanh do (16x16 pixel) + to giay cam tren tay
    import pygame
    pygame.init()
    hinh = os.path.join(RA, 'hinh')
    os.makedirs(hinh, exist_ok=True)
    for st in ch.slots:
        ic = g._icon_ve(st['id'])
        if ic is not None:
            pygame.image.save(ic, os.path.join(hinh, 'icon_' + st['id'] + '.png'))
    ph = 700
    f_sub = g.pick_font(max(16, 900 // 30))
    for gid, dong in g.GIAY_DOC.items():
        pygame.image.save(g.ve_to_giay(int(ph * .80), ph, f_sub, dong),
                          os.path.join(hinh, 'giay_' + gid + '.png'))
    print('xong: vuc', len(nodes_vuc), 'node', n1, 'tam giac; nha', len(nodes_nha), 'node', n2,
          'tam giac;', len(bang), 'tieng')


if __name__ == '__main__':
    main()
