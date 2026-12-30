# R34-COL: Unicorn oracle for the ORIGINAL bytes of 0x102960114 (UpdateSolidVertices): runs the
# per-cell 3x3 normal/light generation (0x102960114..0x102960b44) on the replay map height field and
# dumps the 3W x 3H lightmap bytes and the W x H x 3 normals. Only to validate the JS port.
import sys, json, struct, math
sys.path.insert(0, '/private/tmp/pycam')
from unicorn import *
from unicorn.arm64_const import *
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data = open(BIN, 'rb').read(); TEXT_OFF = 0x14000; TEXT_VA = 0x100014000
m = json.load(open(ROOT + '/data/map.json'))
W = m['width']; H = m['height']
elev = m['initial']['elevLevel']; shape = m['initial'].get('shape') or [0]*(W*H)
cls = json.load(open(ROOT + '/work/r33/color/out/terrain-class.json'))['cls']
# TER-14 kernel (same as app.js TER_K, args (X,Y) = (fx,fy))
K=[[0,0],
 lambda X,Y: min(X,1-Y), lambda X,Y: min(Y,1-X), lambda X,Y: 1-max(X,Y), lambda X,Y: min(X,Y),
 lambda X,Y: 1-Y, lambda X,Y: 1-X, lambda X,Y: X, lambda X,Y: Y,
 lambda X,Y: max(0,X-Y), lambda X,Y: max(0,Y-X), lambda X,Y: max(0,1-X-Y), lambda X,Y: max(0,X+Y-1),
 lambda X,Y: max(X,1-Y), lambda X,Y: max(Y,1-X), lambda X,Y: max(X,Y), lambda X,Y: 1-min(X,Y)]
def k00(sh):
    k = K[sh] if 0 <= sh < len(K) else None
    if k is None: return 0
    if isinstance(k, list): return k[0]
    return k(0, 0)
hf = [((elev[i] or 0) + k00(shape[i])) * 0.4082483042 for i in range(W*H)]
BASE = 0x30000000; STK = BASE + 0x7e000
def start():
    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(0x102000000, 0x1000000); o = TEXT_OFF + (0x102000000 - TEXT_VA); mu.mem_write(0x102000000, data[o:o+0x1000000])
    mu.mem_write(0x102865b60, struct.pack('<I', 0xd65f03c0))  # rng seed/temper helper: no-op (queue pre-filled by stubs)
    mu.mem_map(0x104610000, 0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    mu.mem_map(0x104450000, 0x1000); mu.mem_write(0x104450000, data[0x4450000:0x4451000])
    # helpers: normalize returns, terrain-class stub, terrain-flag query stub, log stub, random stub
    for a in (0x1028d0698, 0x102fb1590):
        pass
    mu.mem_write(0x1028d0698, struct.pack('<I', 0xd65f03c0)); mu.mem_write(0x102fb1590, struct.pack('<I', 0xd65f03c0))
    mu.mem_write(0x102f8de48, struct.pack('<I', 0xd65f03c0))
    mu.mem_map(0x103000000, 0x1400000)
    mu.mem_write(0x103000000, data[0x3000000:0x3000000+0x1400000])
    mu.mem_map(0x100000000, 0x2000000)
    mu.mem_write(0x100000000, data[0:0x2000000])
    mu.mem_map(BASE, 0x1000000)
    # random stream stub: 0x102865c5c called; we stub it to do nothing but fill queue in hook
    mu.mem_write(0x102865c5c if False else 0, b'') if False else None
    return mu
mu = start()
OBJ = BASE + 0x1000; TERR = OBJ + 0x100; HF = BASE + 0x20000; NB = BASE + 0x80000; LM = BASE + 0x1000000 - 0x400000
# NOTE: LM region must be mapped; map a separate area
mu.mem_map(0x40000000, 0x100000); LM = 0x40000000
mu.mem_write(OBJ + 0x108, struct.pack('<Q', OBJ + 0x2000))
mu.mem_write(OBJ + 0x110, struct.pack('<i', W)); mu.mem_write(OBJ + 0x114, struct.pack('<i', H))
mu.mem_write(OBJ + 0x370, struct.pack('<f', 0.4082483042)); mu.mem_write(OBJ + 0x374, struct.pack('<f', 0.8426970544))
mu.mem_write(OBJ + 0x388, struct.pack('<Q', HF)); mu.mem_write(OBJ + 0x3a8, struct.pack('<Q', NB))
mu.mem_write(OBJ + 0x320, struct.pack('<Q', LM)); mu.mem_write(OBJ + 0x2f8, struct.pack('<Q', LM))
mu.mem_write(OBJ + 0x3a0, struct.pack('<i', W)); mu.mem_write(OBJ + 0x3a4, struct.pack('<i', H))
mu.mem_write(OBJ + 0x4dc, struct.pack('<i', 0)); mu.mem_write(OBJ + 0x4e0, struct.pack('<i', 0))
mu.mem_write(OBJ + 0x4e4, struct.pack('<i', W)); mu.mem_write(OBJ + 0x4e8, struct.pack('<i', H))
mu.mem_write(OBJ + 0x2ec, struct.pack('<i', 3 * W)); mu.mem_write(OBJ + 0x2f0, struct.pack('<i', 3 * H))
mu.mem_write(HF, struct.pack('<%df' % (W * H), *hf))
cls_ptr = OBJ + 0x3000
mu.mem_write(cls_ptr, struct.pack('<%dB' % (W * H), *[c & 0xff for c in cls]))
# global random queue: make 0x1055a7440 read ptr == tail ptr so it goes the slow path; stub 0x102865c5c to return zeros
mu.mem_map(0x1055a6000, 0x2000)
mu.mem_map(0x105700000, 0x10000)
mu.mem_write(0x102865c5c, struct.pack('<I', 0xd65f03c0))
RV = BASE + 0x5000; mu.mem_write(RV, b'\0' * 0x1000)
mu.mem_write(0x1055a6a80 + 0x9c0, struct.pack('<Q', RV)); mu.mem_write(0x1055a6a80 + 0x9c8, struct.pack('<Q', RV + 0x800))
mu.mem_write(0x1055a7440, struct.pack('<Q', RV)); mu.mem_write(0x1055a7448, struct.pack('<Q', RV))
# hook: normalize in place, terrain class -> cls[y*W+x], terrain flag -> 0 (not in bitmask -> jitter path)
def hk_norm(uc, addr, size, ud):
    p = uc.reg_read(UC_ARM64_REG_X0); v = struct.unpack('<3f', uc.mem_read(p, 12)); l = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])
    if l > 0: uc.mem_write(p, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
def hk_cls(uc, addr, size, ud):
    x = uc.reg_read(UC_ARM64_REG_W1) & 0xffff; y = uc.reg_read(UC_ARM64_REG_W2) & 0xffff
    if x >= 0x8000: x -= 0x10000
    if y >= 0x8000: y -= 0x10000
    uc.reg_write(UC_ARM64_REG_W0, cls[y*W + x] if 0 <= x < W and 0 <= y < H else 0)
def hk_flag(uc, addr, size, ud): uc.reg_write(UC_ARM64_REG_W0, 0)
def hk_log(uc, addr, size, ud): uc.reg_write(UC_ARM64_REG_X0, 0)
mu.hook_add(UC_HOOK_CODE, hk_norm, begin=0x1028d0698, end=0x1028d0698)
mu.hook_add(UC_HOOK_CODE, hk_cls, begin=0x102fb1590, end=0x102fb1590)
mu.hook_add(UC_HOOK_CODE, hk_flag, begin=0x102fb05c4, end=0x102fb05c4)
mu.hook_add(UC_HOOK_CODE, hk_log, begin=0x102f8de48, end=0x102f8de48)
def hk_ldap(uc, addr, size, ud):
    reg = uc.reg_read(UC_ARM64_REG_X8) if addr == 0x102960184 else uc.reg_read(UC_ARM64_REG_X20)
    v = uc.mem_read(reg, 1)[0]
    uc.reg_write(UC_ARM64_REG_W8, v)
    uc.reg_write(UC_ARM64_REG_PC, addr + 4)
for a in (0x102960184, 0x10296019c, 0x102960210):
    mu.hook_add(UC_HOOK_CODE, hk_ldap, begin=a, end=a)
mu.reg_write(UC_ARM64_REG_SP, STK); mu.reg_write(UC_ARM64_REG_X0, OBJ)
mu.reg_write(UC_ARM64_REG_LR, BASE + 0x900)
try:
    mu.emu_start(0x102960114, BASE + 0x900)
except UcError as e:
    print('FAULT', e, hex(mu.reg_read(UC_ARM64_REG_PC)))
    # dump the instruction bytes at PC
    pc = mu.reg_read(UC_ARM64_REG_PC); print('PC', hex(pc))
    raise SystemExit(1)
# dump
lmw = 3 * W; lmh = 3 * H
# output rows: the code writes columns x*4 with the byte at +3 relative? check layout: sturb w5,[x0,#-1]; strb wzr,[x0],#4
buf = bytes(mu.mem_read(LM, lmw * lmh * 4))
b = bytearray(lmw * lmh)
for i in range(lmw * lmh): b[i] = buf[i * 4 + 3] if False else buf[i*4]
json.dump({'W': W, 'H': H, 'lmW': lmw, 'lmH': lmh, 'b': list(bytes(mu.mem_read(LM, lmw*lmh))), 'rawFirst64': list(buf[:64])}, open(ROOT + '/work/r34/color2/out/oracle-lm.json', 'w')) if False else None
print('done', len(buf), buf[:16].hex())
