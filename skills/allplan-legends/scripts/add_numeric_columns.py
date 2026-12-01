import struct, uuid, shutil, os, sys

SRC = os.environ.get('ALLPLAN_LEGEND_SRC', r'C:\Data\Allplan\Allplan 2027\Std\zle002.eng')
BAK = os.environ.get('ALLPLAN_LEGEND_BAK', SRC + '.v2')     # Allplan-fixed version the edit is built from
OUT = sys.argv[1] if len(sys.argv) > 1 else SRC
COL_W = 2667.0
COLS = [('Depth (in)', 18272), ('Length (in)', 18271), ('Width (in)', 18277)]
FMT, SAMPLE, SAMPLE_F32 = 'F8.2', '  4.00  ', '\x01\x01\x80@'   # 4.0 as float32, zero bytes -> filler

if not os.path.exists(BAK):
    shutil.copy2(SRC, BAK)
b = bytearray(open(BAK, 'rb').read())
BS = 4096
nslots = struct.unpack_from('<H', b, 6)[0] // 2 - 1
nblk = struct.unpack_from('<H', b, 8)[0] // 2
ix = nblk * BS
slots = list(struct.unpack_from('<%dH' % nslots, b, ix + 0x0E))
fat = list(struct.unpack_from('<%dh' % nblk, b, ix + 0x0E + 2 * nslots))
titles = b[ix + 0x0E + 2 * nslots + 2 * nblk:]
assert slots[2] == 3 and fat[3] == 4 and fat[4] == -144 and nblk == 5, (slots, fat)
used = BS + 144
s = bytes(b[3 * BS:5 * BS])   # records end at used+12; bytes after that are stale

def rec(off, ln):
    r = s[off:off + ln]
    assert r[6] == 0x58 and r[7] == 0x65, hex(off)
    return bytearray(r)
def dbl(r, i): return struct.unpack_from('<d', r, 0x38 + 8 * i)[0]
def setd(r, i, v): struct.pack_into('<d', r, 0x38 + 8 * i, v)
def newguid(r): r[0x28:0x38] = uuid.uuid4().bytes_le

xD, xR = 2419.665, 4626.665            # Panel|Qty divider, right border
SH = COL_W * len(COLS)

# walk records
recs, o, nxt = [], 0x6c, None
while o < used + 12:
    t = s[o + 4]
    L = 56 if t in (0x64, 0xe4) else 88 if t == 0x82 else 168 + 8 * s[o + 0x11] if t in (0x8c, 0x8d) else nxt
    recs.append([o, t, bytearray(s[o:o + L])])
    nxt = s[o + 0x11] * 8 if t in (0x64, 0xe4) else None
    o += L
end = o
assert end == used + 12

maxid = {k: max(struct.unpack_from('<I', r, k)[0] for _, _, r in recs) for k in (0x18, 0x20, 0x24)}

def find(t, pred):
    m = [x for x in recs if x[1] == t and pred(x[2])]
    assert len(m) == 1, (hex(t), len(m)); return m[0]

vert = lambda r: abs(dbl(r, 0) - xD) < 1 and abs(dbl(r, 2) - xD) < 1
hdr_div = find(0x82, lambda r: vert(r) and max(dbl(r, 1), dbl(r, 3)) > 5448)
row_div = find(0x82, lambda r: vert(r) and max(dbl(r, 1), dbl(r, 3)) < 5448)
xD = dbl(hdr_div[2], 0)
hdr_panel = [x for x in recs if x[1] == 0x8c and 'Panel type'.encode('utf-16le') in x[2]][0]
var_panel = [x for x in recs if x[1] == 0x8d and 'MC@\x04'.encode('utf-16le') in x[2]][0]
wi = recs.index(var_panel) - 1
wrap_panel = recs[wi]
assert wrap_panel[1] in (0x64, 0xe4) and struct.unpack_from('<I', wrap_panel[2], 0x24)[0] == 3

# shift right part (Qty column + right border)
for o, t, r in recs:
    if t == 0x82:
        for i in (0, 2):
            if dbl(r, i) > xD + 1: setd(r, i, dbl(r, i) + SH)
    elif t in (0x8c, 0x8d) and dbl(r, 0) > xD and dbl(r, 1) > 4000:
        for i in range(0, 14, 2): setd(r, i, dbl(r, i) + SH)
liste = recs[1][2]
assert liste[4] == 0xef and liste[0x1a3:0x1a6] == b'\xad\x07\x03'
liste[0x1a5] = 3 + len(COLS)
row_groups = [
    recs[i - 1][2] for i, (_, t, r) in enumerate(recs)
    if t == 0xef and 'LISTENZEILE'.encode('utf-16le') in r
]
assert len(row_groups) == 1
row_word = struct.unpack_from('<H', row_groups[0], 4)[0]
assert row_word == 0x01e4
struct.pack_into('<H', row_groups[0], 4, (row_word & 0x7f) | ((3 + len(COLS)) << 7))
struct.pack_into('<I', recs[0][2], 0x24, 3 + len(COLS))
for off in range(0x38, 0x1a0, 8):
    if abs(struct.unpack_from('<d', liste, off)[0] - xR) < .01:
        struct.pack_into('<d', liste, off, xR + SH)

SCALE = 5.291666
ARIAL = dict(zip('DLWdehgintp ()0123456789.', [722, 556, 944, 556, 556, 556, 556, 222, 556, 278, 556, 278, 333, 333] + [556] * 10 + [278]))
def width_units(txt): return round(sum(ARIAL[c] for c in txt.rstrip()) / 11.85)

def make_text(tmpl, string, disp_w, cx):
    t = bytearray(tmpl[:0xE0]); newguid(t)
    n = len(string)
    body = string.encode('utf-16le').ljust(8 * -(-n // 4), b'\0')
    t += body + b'\0\0\0' + (0x1fe000 | (n << 5)).to_bytes(3, 'little') + b'\0\0'
    t[0x11] = (len(t) - 168) // 8
    assert t[0xDA:0xDC] == b'\x64\xa0'
    t[0xDC:0xDF] = (0x1f | (n << 5) | (disp_w << 13)).to_bytes(3, 'little')
    assert t[0xa8:0xad] == b'\x00\x00\x00\x82\x70'
    hi = struct.unpack_from('<I', t, 0xbc)[0]
    struct.pack_into('<I', t, 0xbc, (hi & ~(0x7ff << 13)) | (disp_w << 13))
    half = disp_w * SCALE / 2
    for i, x in zip(range(0, 14, 2), (cx - half, cx + half, cx + half, cx - half, cx - half, cx, cx)):
        setd(t, i, x)
    return t

new_hdr_lines, new_row_lines, new_hdr_txt, new_vars = [], [], [], []
for k, (title, attr) in enumerate(COLS):
    x = xD + COL_W * (k + 1)
    for tmpl, dst in ((hdr_div[2], new_hdr_lines), (row_div[2], new_row_lines)):
        ln = bytearray(tmpl); newguid(ln); setd(ln, 0, x); setd(ln, 2, x); dst.append(ln)
    cx = xD + COL_W * (k + 0.5)
    new_hdr_txt.append(make_text(hdr_panel[2], title, width_units(title), cx))
    expr = '@%d@/25.4' % attr
    vs = '&T\x01V01,MR' + '\x01' * 6 + '\x03' + chr(len(FMT)) + FMT + SAMPLE_F32 * 2 + '\x01' * 11 + chr(len(expr)) + expr + '&T' + SAMPLE
    v = make_text(var_panel[2], vs, width_units(SAMPLE), cx)
    for f in (0x18, 0x20, 0x24): struct.pack_into('<I', v, f, maxid[f] + 1 + k)
    w = bytearray(wrap_panel[2]); newguid(w); w[0x11] = len(v) // 8
    struct.pack_into('<I', w, 0x24, 4 + k)
    new_vars += [w, v]
    if k == 0: print(repr(vs))

out_s = bytearray(s[:0x6c])
for o, t, r in recs:
    out_s += r
    if r is hdr_div[2]: out_s += b''.join(new_hdr_lines)
    if r is hdr_panel[2]: out_s += b''.join(new_hdr_txt)
    if r is row_div[2]: out_s += b''.join(new_row_lines)
    if r is var_panel[2]: out_s += b''.join(new_vars)
new_used = len(out_s) - 12
out_s += b'\0\0\0\0'
assert new_used % 8 == 0 and new_used <= 2 * BS, new_used
print('used', used, '->', new_used)
blk = out_s.ljust(2 * BS, b'\0')
fat[4] = -(new_used - BS)
out = bytearray(b[:3 * BS]) + blk
out += bytes(14) + struct.pack('<%dH' % nslots, *slots) + struct.pack('<%dh' % nblk, *fat) + titles
open(OUT, 'wb').write(out)
print('wrote', OUT, len(out))
