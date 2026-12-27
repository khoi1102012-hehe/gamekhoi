"""Xuat can nha cua 1 tu ban Python (sinhnhat18.py) sang file cho Godot doc.

Chay:  python3 sinhnhat18_godot/cong_cu/xuat_nha.py
Ra:    sinhnhat18_godot/du_lieu/nha.json  (thong tin: node, tuong, san, cua, tu, do...)
       sinhnhat18_godot/du_lieu/nha.bin   (tam giac: moi tam giac 13 so float32 =
                                           9 toa do + 3 mau 0..255 + 1 do tu sang)
"""
import os, sys, json, importlib.util
import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
spec = importlib.util.spec_from_file_location('g', os.path.join(GOC, 'sinhnhat18', 'sinhnhat18.py'))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def so(v):
    if isinstance(v, (np.ndarray, list, tuple)):
        return [so(x) for x in v]
    if isinstance(v, (np.floating, float)):
        return round(float(v), 4)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, dict):
        return {k: so(x) for k, x in v.items()}
    return v


def den(L):
    return dict(pos=so(L.pos), col=so(L.color), it=so(L.intensity), r=so(L.radius))


def xuat_node(nodes, bin_out, ten_file):
    ds, chunks, off = [], [], 0
    for ten, nd in nodes.items():
        if getattr(nd, '_vm', False) or len(nd.V) == 0:
            continue
        n = len(nd.V)
        a = np.empty((n, 13), np.float32)
        a[:, :9] = nd.V.reshape(n, 9)
        a[:, 9:12] = nd.C
        a[:, 12] = nd.E
        chunks.append(a)
        Rm = getattr(nd, 'Rm', None)
        ds.append(dict(ten=ten, off=off, n=n, pos=so(nd.pos), yaw=so(nd.yaw), pitch=so(nd.pitch),
                       Rm=so(Rm) if Rm is not None else None,
                       hien=bool(nd.visible and not getattr(nd, '_gone', False))))
        off += n
    np.concatenate(chunks).tofile(os.path.join(bin_out, ten_file))
    return ds, off


def main():
    ra = os.path.join(GOC, 'sinhnhat18_godot', 'du_lieu')
    os.makedirs(ra, exist_ok=True)
    d = g.build_house()
    tat_ca = dict(d['nodes'])
    for k, mesh in g.build_viewmodel().items():      # tay cam den / sung (theo camera)
        nd = g.Node(mesh)
        nd.visible = False
        tat_ca['vm_' + k] = nd
    nodes, ntri = xuat_node(tat_ca, ra, 'nha.bin')
    ch = g.Chapter(g.RW, g.RH)
    ch.load_house()
    js = dict(
        nodes=nodes,
        platforms=so(d['platforms']), blockers=so(d['blockers']),
        items=so(d['items']), containers=so(d['containers']), trong_tu=so(d['trong_tu']),
        in_safe=so(d['in_safe']), cua=so(d['cua']), cua2=so(d['cua2']),
        spawn=so(d['spawn']), safe_pt=so(d['safe_pt']), gate_pt=so(d['gate_pt']),
        den_ngu=[den(L) for L in d['den_ngu']], moon=den(ch.moon),
        torch=dict(den(ch.torch), cos_in=ch.torch.cos_in, cos_out=ch.torch.cos_out),
        house=so(g.HOUSE), roof_y=g.ROOF_Y, floor2_y=g.FLOOR2_Y, wall_h=g.WALL_H,
        hang=dict(GRAV=g.GRAV, JUMP_V=g.JUMP_V, SPD_CROUCH=g.SPD_CROUCH, SPD_WALK=g.SPD_WALK,
                  SPD_RUN=g.SPD_RUN, EYE_STAND=g.EYE_STAND, EYE_CROUCH=g.EYE_CROUCH,
                  BODY_R=g.BODY_R, FOOT_R=g.FOOT_R, COYOTE=g.COYOTE, JUMP_BUF=g.JUMP_BUF,
                  MOUSE_SENS=g.MOUSE_SENS, FOV=76.0),
        amb=[11, 11, 15], fog=[0.095, [15, 17, 25]],
    )
    with open(os.path.join(ra, 'nha.json'), 'w', encoding='utf8') as f:
        json.dump(js, f, ensure_ascii=False, separators=(',', ':'))
    print('xong:', len(nodes), 'node,', ntri, 'tam giac')


if __name__ == '__main__':
    main()
