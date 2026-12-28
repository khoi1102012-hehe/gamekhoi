"""Doi icon cua file .exe Windows (Godot xuat ra) sang logo cua game, chay duoc tren Linux.

Godot tren Linux can rcedit + wine moi doi duoc icon; o day ghi de thang du lieu icon
co san trong exe (cung kich thuoc => cung so byte, khong xe dich gi ca, goi .pck gan
o cuoi file van nguyen).

    python3 doi_icon_exe.py <file.exe> <logo.png>
"""
import io
import struct
import sys

import pefile
from PIL import Image

RT_ICON, RT_GROUP_ICON = 3, 14


def bmp_icon(anh: Image.Image, w: int) -> bytes:
    """Icon kieu BMP 32-bit (dau BITMAPINFOHEADER, chieu cao x2, mat na AND)."""
    im = anh.resize((w, w), Image.LANCZOS).convert("RGBA")
    dau = struct.pack("<IiiHHIIiiII", 40, w, w * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    px = bytearray()
    for y in range(w - 1, -1, -1):                 # BMP luu tu duoi len
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            px += bytes((b, g, r, a))
    hang = ((w + 31) // 32) * 4                    # mat na AND: toan 0 (dung alpha)
    return dau + bytes(px) + bytes(hang * w)


def png_icon(anh: Image.Image, w: int, toi_da: int) -> bytes:
    im = anh.resize((w, w), Image.LANCZOS).convert("RGBA")
    for kieu in (dict(optimize=True), dict(optimize=True, bits=8)):
        b = io.BytesIO()
        (im.quantize(256).convert("RGBA") if "bits" in kieu else im).save(b, "PNG", optimize=True)
        if len(b.getvalue()) <= toi_da:
            return b.getvalue()
    raise SystemExit(f"PNG {w}px qua lon ({len(b.getvalue())} > {toi_da})")


def main(exe: str, logo: str) -> None:
    anh = Image.open(logo).convert("RGBA")
    du = bytearray(open(exe, "rb").read())
    pe = pefile.PE(data=bytes(du), fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]])
    nhom = {}       # id icon -> (vi tri trong file cua so byte trong RT_GROUP_ICON)
    icon = {}       # id icon -> struct du lieu
    for e in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        for d in e.directory.entries:
            for l in d.directory.entries:
                if e.id == RT_ICON:
                    icon[d.id] = l.data.struct
                elif e.id == RT_GROUP_ICON:
                    rva = l.data.struct.OffsetToData
                    goc = pe.get_offset_from_rva(rva)
                    n = struct.unpack_from("<H", du, goc + 4)[0]
                    for i in range(n):
                        o = goc + 6 + i * 14
                        nid = struct.unpack_from("<H", du, o + 12)[0]
                        nhom[nid] = o
    if not icon:
        raise SystemExit("exe khong co icon nao")
    for nid, st in sorted(icon.items()):
        goc = pe.get_offset_from_rva(st.OffsetToData)
        cu = bytes(du[goc:goc + st.Size])
        if cu[:4] == b"\x89PNG":
            w = struct.unpack(">I", cu[16:20])[0]
            moi = png_icon(anh, w, st.Size)
        else:
            w = struct.unpack_from("<i", cu, 4)[0]
            moi = bmp_icon(anh, w)
            if len(moi) != st.Size:
                raise SystemExit(f"icon {w}px: {len(moi)} byte khac {st.Size}")
        du[goc:goc + len(moi)] = moi
        du[goc + len(moi):goc + st.Size] = bytes(st.Size - len(moi))
        # cap nhat so byte that (o bang du lieu tai nguyen + trong nhom icon)
        struct.pack_into("<I", du, st.get_file_offset() + 4, len(moi))
        if nid in nhom:
            struct.pack_into("<I", du, nhom[nid] + 8, len(moi))
        kieu = "png" if cu[:4] == b"\x89PNG" else "bmp"
        print(f"[doi_icon] icon {nid}: {w}px {kieu} {len(moi)}/{st.Size} byte")
    open(exe, "wb").write(du)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
