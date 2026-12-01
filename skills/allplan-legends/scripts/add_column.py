import struct, uuid, shutil, os, sys

SRC = os.environ.get('ALLPLAN_LEGEND_SRC', r'C:\Data\Allplan\Allplan 2027\Std\zle002.eng')
BAK = os.environ.get('ALLPLAN_LEGEND_BAK', SRC + '.orig')   # unmodified copy the edit is built from
OUT = sys.argv[1] if len(sys.argv) > 1 else SRC
COL_W = 2667.0                      # new column width (mm, legend units)
HDR_TXT = 'Panel type'
DISP = 'Panel type'.ljust(15)       # sample text shown in definition (A15), trailing spaces like Name
EXPR = '@1088@'
EXPR_ATTR = 1088
VAR_ID = 3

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
assert slots[2] == 3 and fat[3] == -3432, (slots, fat)
used = -fat[3]
s = bytes(b[3 * BS:4 * BS])

def rec(off, ln):
    r = s[off:off + ln]
    assert r[5] == 0 and r[6] == 0x58 and r[7] == 0x65, hex(off)
    return bytearray(r)

hdr_lines = [rec(0x3cc + i * 88, 88) for i in range(6)]
name_txt, qty_txt = rec(0x5dc, 240), rec(0x6cc, 240)
row_lines = [rec(0x884 + i * 88, 88) for i in range(5)]
wrap1, var_name = rec(0xa3c, 56), rec(0xa74, 384)
wrap2, var_qty = rec(0xbf4, 56), rec(0xc2c, 328)
assert s[0xd74:0xd78] == b'\0\0\0\0'
for w, v in ((wrap1, var_name), (wrap2, var_qty)):
    assert w[0x11] * 8 == len(v)
for t in (name_txt, qty_txt, var_name, var_qty):
    assert 168 + 8 * t[0x11] == len(t)

def dbl(r, i): return struct.unpack_from('<d', r, 0x38 + 8 * i)[0]
def setd(r, i, v): struct.pack_into('<d', r, 0x38 + 8 * i, v)
def newguid(r): r[0x28:0x38] = uuid.uuid4().bytes_le

xL = dbl(hdr_lines[3], 0)          # divider between Name and Qty
xR = dbl(hdr_lines[2], 0)          # right border
assert abs(xL + 247.0) < 1 and abs(xR - 1959.7) < 1

# shift everything at the right border / in the Qty column
for ln in hdr_lines + row_lines:
    for i in (0, 2):
        if abs(dbl(ln, i) - xR) < 0.01:
            setd(ln, i, dbl(ln, i) + COL_W)
for t in (qty_txt, var_qty):
    for i in range(0, 14, 2):
        setd(t, i, dbl(t, i) + COL_W)

def new_divider(tmpl):
    ln = bytearray(tmpl); newguid(ln)
    assert abs(dbl(ln, 0) - xL) < 0.01 and abs(dbl(ln, 2) - xL) < 0.01
    setd(ln, 0, xL + COL_W); setd(ln, 2, xL + COL_W)
    return ln

hdr_div = new_divider(hdr_lines[3])
row_div = new_divider(row_lines[2])

SCALE = (dbl(name_txt, 2) - dbl(name_txt, 0)) / 225.0     # mm per width unit
ARIAL = {'P': 667, 'a': 556, 'n': 556, 'e': 556, 'l': 222, ' ': 278, 't': 278,
         'y': 500, 'p': 556, '_': 556}

def width_units(txt):
    return round(sum(ARIAL[c] for c in txt.rstrip()) / 11.85)

def make_text(tmpl, string, disp_w, cx):
    t = bytearray(tmpl[:0xE0])
    newguid(t)
    n = len(string)
    area = 8 * -(-n // 4)
    body = string.encode('utf-16le').ljust(area, b'\0')
    tail = b'\0\0\0' + (0x1fe000 | (n << 5)).to_bytes(3, 'little') + b'\0\0'
    t += body + tail
    t[0x11] = (len(t) - 168) // 8
    k = t.find(b'\x64\xa0', 150)
    assert k == 0xE0 - 6
    t[k + 2:k + 5] = (0x1f | (n << 5) | (disp_w << 13)).to_bytes(3, 'little')
    m = t.find(b'\x00\x00\x00\x82\x70')
    assert m == 0xa8
    hi = struct.unpack_from('<I', t, m + 0x14)[0]
    hi = (hi & ~(0x7ff << 13)) | (disp_w << 13)
    struct.pack_into('<I', t, m + 0x14, hi)
    half = disp_w * SCALE / 2
    for i, x in zip(range(0, 14, 2), (cx - half, cx + half, cx + half, cx - half, cx - half, cx, cx)):
        setd(t, i, x)
    return t

cx = xL + COL_W / 2
hdr_new = make_text(name_txt, HDR_TXT, width_units(HDR_TXT), cx)

# variable text: keep template prefix (&T<2>V01,MC<fb>..<1><3>A25<2><2>), set A15 + expression
k = var_name.find(b'\x64\xa0', 150)
n_old = ((int.from_bytes(var_name[k + 2:k + 5], 'little')) >> 5) & 0xff
old = var_name[k + 6:k + 6 + 2 * n_old].decode('utf-16le')
assert old[17:20] == 'A25' and old[22] == chr(25), repr(old[:30])
var_str = old[:9] + chr(EXPR_ATTR & 0xff) + chr(EXPR_ATTR >> 8) + old[11:17] + 'A15' + old[20:22] + chr(len(EXPR)) + EXPR + '&T' + DISP
assert ord(old[9]) | ord(old[10]) << 8 == 507
var_new = make_text(var_name, var_str, width_units(DISP), cx)
wrap_new = bytearray(wrap1); newguid(wrap_new)
wrap_new[0x11] = len(var_new) // 8
struct.pack_into('<I', wrap_new, 0x24, VAR_ID)
assert struct.unpack_from('<I', wrap1, 0x24)[0] == 1

ns = bytearray(s[:0x3cc])
assert ns[0xa4 + 0x1a3:0xa4 + 0x1a6] == b'\xad\x07\x02'
ns[0xa4 + 0x1a5] = 3                 # column count in LISTE record
struct.pack_into('<I', ns, 0x6c + 0x24, VAR_ID)
for off in range(0xa4 + 0x38, 0xa4 + 0x200, 8):   # LISTE outline + extents
    if abs(struct.unpack_from('<d', ns, off)[0] - xR) < 0.01:
        struct.pack_into('<d', ns, off, xR + COL_W)
ns += b''.join(hdr_lines) + hdr_div + name_txt + qty_txt + hdr_new
row_group = bytearray(s[0x7bc:0x884])
row_word = struct.unpack_from('<H', row_group, 4)[0]
assert row_word == 0x0164
struct.pack_into('<H', row_group, 4, (row_word & 0x7f) | (3 << 7))
ns += row_group
ns += b''.join(row_lines) + row_div
ns += wrap1 + var_name + wrap2 + var_qty + wrap_new + var_new
delta = len(ns) - 0xd74
ns += s[0xd74:]
ns = ns[:used + 16 + delta + 64]
new_used = used + delta
print('delta', delta, 'new used', new_used)

nb_new = nblk + 1                    # slot 3 continues in new block 4
blk3, blk4 = ns[:BS], ns[BS:].ljust(BS, b'\0')
fat_new = fat[:] + [0]
fat_new[3] = 4
fat_new[4] = -(new_used - BS)
out = bytearray(b[:3 * BS]) + blk3 + blk4
struct.pack_into('<H', out, 8, 2 * nb_new)
out += bytes(14) + struct.pack('<%dH' % nslots, *slots) + struct.pack('<%dh' % nb_new, *fat_new) + titles
open(OUT, 'wb').write(out)
print('wrote', OUT, len(out))
