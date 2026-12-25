"""Komposisi 2D gaya After Effects: imej rata yang digelongsor berlapis (tiada kamera 3D, tiada blur, tiada glow kereta).
   python render.py assets | still T OUT.png ... | frames A B OUT.mp4"""
import sys, os, subprocess
import numpy as np, cv2
import car_front, car_rear, wheel, world
from vec import *
cv2.setNumThreads(1)
BUILD = os.environ.get('BUILD', '../build')
W, H, FPS = 1080, 1920, 30
BPM = 130; BAR = 240/BPM; DUR = 24*BAR; FADE = 1.25
F = lambda x: np.asarray(x, np.float32); P = lambda n: f'{BUILD}/{n}.png'
# kind, bar mula, kedudukan latar pada mula babak (px)
SHOTS = [dict(kind='shop', a=0), dict(kind='front', a=2, bg=1240), dict(kind='rear', a=6.5, bg=330),
         dict(kind='front', a=9.5, bg=3560), dict(kind='rear', a=13.5, bg=2860), dict(kind='front', a=20, bg=1750)]
CARS = dict(front=(car_front, .48, 64, 506), rear=(car_rear, .432, -46, 363))   # modul, skala, x, y
STEP = .42                                                                      # unit jalan / frame
VPX, UK, LAMP = 2700., 103800., 12.2                                            # perspektif tepi jalan (diukur dari video rujukan)
LEDS = ('BUKA SEKARANG', '24 JAM', 'SELAMAT DATANG')

def assets():
    os.makedirs(BUILD, exist_ok=True); a = []
    def add(n, s, k=1): open(f'{BUILD}/{n}.svg', 'w').write(s); a.extend([f'{BUILD}/{n}.svg', P(n), str(k)])
    add('skyline', world.skyline(), 1.25); add('side', world.side(), 1); add('lamps', world.lamps(), 1.2); add('shop', world.shop(), 1.6); add('mamat', world.mamat(), 1.4)
    add('rimbase', wheel.base()); add('rim', wheel.rim())
    for n, (c, s, _, _) in CARS.items(): add(n+'_under', svg(*c.SIZE, c.under()), s*2); add(n+'_body', svg(*c.SIZE, c.body()), s*2)
    for i, t in enumerate(LEDS):
        add(f'led{i}', svg(376, 44, f'<rect width="376" height="44" fill="#050506"/><text x="188" y="33" font-family="DejaVu Sans Mono,monospace" font-weight="700" font-size="32" fill="#f4f8fa" text-anchor="middle">{t}</text>'), 1.6)
    subprocess.run(['node', 'render_svg.js']+a, check=True)
    import bg; bg.build(P('skyline'), P('strip'))

def load(n):
    i = F(cv2.imread(P(n), -1))/255
    if i.shape[2] == 4: i[..., :3] *= i[..., 3:]
    return i
def over(dst, src, g=1.): dst *= 1-src[..., 3:]; dst += src[..., :3]*g
def place(im, k, x, y): return cv2.warpAffine(im, np.float32([[k, 0, x], [0, k, y]]), (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
def shrink(im, k, x, y):
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); return place(im, 1, x, y)
def pmask(p, lebar=0):
    """topeng poligon / garisan licin (OpenCV hanya antialias pada 8-bit)"""
    z = np.zeros((H, W), np.uint8); q = [np.int32(np.array(p)*16)]
    cv2.polylines(z, q, False, 255, lebar, cv2.LINE_AA, 4) if lebar else cv2.fillPoly(z, q, 255, cv2.LINE_AA, 4)
    return F(z)[..., None]/255
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- satah jalan: homografi (u ke arah kanan jauh, v ke arah penonton) ----------
O, VU, VV = (712., 1040.), (2050., 800.), (-1950., 800.); GA, GB = .0713, -.08
HM = np.array([[VU[0]*GA, VV[0]*GB, O[0]], [VU[1]*GA, VV[1]*GB, O[1]], [GA, GB, 1]]); HI = np.linalg.inv(HM)
_d = HI[2, 0]*X+HI[2, 1]*Y+HI[2, 2]; GUU = F((HI[0, 0]*X+HI[0, 1]*Y+HI[0, 2])/_d); GVV = F((HI[1, 0]*X+HI[1, 1]*Y+HI[1, 2])/_d)
def vat(x, y): q = HI@np.array([x, y, 1.]); return q[1]/q[2]
GP, GL = 48, 14*LAMP/3                                                          # px/unit, panjang ulang
class Road:
    tex = None
def road_tex():
    v0, v1 = -6., 12.; pv = 96; h, w = int((v1-v0)*pv), int(round(GL*GP)); rng = np.random.default_rng(3)
    ns = lambda a, b: cv2.resize(F(rng.normal(size=(h//a+1, w//b))), (w, h), interpolation=cv2.INTER_LINEAR)
    n = ns(3, 8)*.45+ns(9, 40)*.6+ns(60, 160)*.8+ns(200, 60)*.5; t = np.ones((h, w, 3), np.float32)*F([.150, .143, .146])*(1+.085*n[..., None])
    def box(u0, u1, a, b, c, m=.92):
        y0, y1 = int((a-v0)*pv), int((b-v0)*pv); x0, x1 = int(u0*GP), int(u1*GP); r = t[y0:y1, x0:x1]; k = np.clip(m+.05*n[y0:y1, x0:x1], 0, 1)[..., None]; r[:] = r*(1-k)+F(c)*k
    va, vb = vat(0, 1176), vat(0, 1186); box(0, GL, va, vb, (.60, .60, .61))                    # garisan nipis
    d0, d1 = vat(0, 1128), vat(0, 1142); q = GL/14
    for i in range(14): box(i*q, i*q+q*.55, d0, d1, (.50, .50, .51))                             # garisan putus
    c0, c1 = vat(560, 1660), vat(760, 1660); e0, e1 = vat(960, 1660), vat(1150, 1660)
    for a, b in ((c0, c1), (e0, e1)): box(0, GL, a, b, (.285, .285, .29), .85)                   # jalur tebal kanan bawah
    for i in range(5): box(20+i*2.15, 20+i*2.15+1.05, vat(0, 1200), c0-.12*(c0-vb), (.20, .30, .60), .93)
    return np.concatenate([t, t[:, :4]], 1), v0, pv

# ---------- tepi jalan (dinding / tiang) ----------
SD = VPX-X[0]; SU = UK/SD; SK = SD/2160.; CURB = 992-.050*X[0]
class World2D:
    def __init__(s):
        s.strip = load('strip')[..., :3]; s.road, s.v0, s.pv = road_tex(); s.side = load('side'); s.lamp = load('lamps')
        s.gy = F((GVV-s.v0)*s.pv); s.mask = F(np.clip(Y-CURB[None], 0, 1))[..., None]
        s.fade = F(np.interp(Y[:, :1], [900, 1060, 1300, 1920], [.92, 1., .96, .80]))[..., None]
        s.sy0, s.sy1 = 780, 1000; yy = Y[s.sy0:s.sy1]; s.sty = F(s.side.shape[0]-(CURB[None]+3-yy)/SK[None])
        s.stx = F(np.broadcast_to(SU*45, yy.shape)); s.sw = s.side.shape[1]; s.sidew = np.concatenate([s.side, s.side[:, :4]], 1)
        s.beac = [(x*1.25, y*1.25+968-950) for x, y in world.BEACONS]
        ys, xs = np.mgrid[0:360, -150:150].astype(np.float32); w_ = 16+ys*.36                    # kon cahaya lampu
        s.cone = F(np.exp(-(np.abs(xs)/w_)**3)*np.exp(-ys/120)*.62+np.exp(-(xs**2+ys**2)/220.)*.9)
    def frame(s, sh, t, n, d):
        """d = +1 (pandangan depan: dunia ke kanan) atau -1 (belakang)"""
        wst = s.strip.shape[1]; bx = sh['bg']-d*t*FPS*(4.7 if d > 0 else 1.75); xs = (np.arange(W)+bx) % (wst-1); i0 = xs.astype(int); fx = F(xs-i0)[None, :, None]
        OY = 95; q = s.strip[OY:OY+985]; fr = np.zeros((H, W, 3), np.float32); fr[:985] = q[:, i0]*(1-fx)+q[:, np.minimum(i0+1, wst-1)]*fx
        if (n//14) % 2 == 0:
            for a, b in s.beac:
                x, y = (a-bx) % wst, b-OY
                if x < W+20 and y > -10: cv2.circle(fr, (int(x), int(y)), 4, (.15, .12, 1.), -1); ya, xa = max(int(y)-22, 0), max(int(x)-22, 0); g = fr[ya:int(y)+22, xa:int(x)+22]; gy, gx = np.mgrid[ya:ya+g.shape[0], xa:xa+g.shape[1]]; g += F(np.exp(-((gx-x)**2+(gy-y)**2)/70.))[..., None]*F([.05, .05, .45])
        # lampu jalan
        ph = d*n*STEP; heads = []
        for k in range(int((SU[0]-ph)/LAMP)-2, int((SU[-1]-ph)/LAMP)+3):
            u = k*LAMP+ph
            if u <= 30: continue
            D = UK/u; x = VPX-D; heads.append((x, 904-.168*D, D/2637.))
        lit = np.zeros((H//8, W//8), np.float32); Yq, Xq = Y[::8, ::8][:H//8, :W//8], X[::8, ::8][:H//8, :W//8]
        for x, y, k in heads: lit += np.exp(-((Xq-x)/(150*k))**2-((Yq-y-120*k)/(190*k))**2)
        fr[:985] *= (.80+cv2.resize(lit, (W, H))[:985, :, None]*F([.72, .92, .95]))
        for x, y, k in sorted(heads, key=lambda h: h[2]):
            if x < -260 or x > W+260: continue
            L = s.lamp; lh = 1.2; hx, hy = world.LAMP_HEADS[0][0]*60*lh, 42*lh; kk = k*.92/lh; m = np.float32([[kk, 0, x-hx*kk], [0, kk, y-hy*kk]])
            over(fr[:1000], cv2.warpAffine(L, m, (W, 1000), flags=cv2.INTER_AREA))
            c = cv2.resize(s.cone, None, fx=k, fy=k); x0, y0 = int(x-c.shape[1]/2), int(y+2); a0, a1 = max(x0, 0), min(x0+c.shape[1], W); b1 = min(y0+c.shape[0], H)
            if a1 > a0: fr[y0:b1, a0:a1] += c[:b1-y0, a0-x0:a1-x0, None]*F([.62, .78, .80])*(1-.5*fr[y0:b1, a0:a1])
        # dinding
        w_ = cv2.remap(s.sidew, F((s.stx-ph*45) % s.sw), s.sty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lw = F(.62+.5*np.cos((SU-ph)/LAMP*2*np.pi)**2*(np.cos((SU-ph)/LAMP*2*np.pi) > 0))[None, :, None]; w_[..., :3] *= lw; over(fr[s.sy0:s.sy1], w_)
        # jalan raya: tekstur meluncur, cahaya lampu berselang gelap-terang
        g = cv2.remap(s.road, F((GUU-ph) % GL*GP), s.gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        c = np.cos((GUU-ph)/LAMP*2*np.pi)*.5+.5; g = g*F(.50+.95*c*c)[..., None]*s.fade
        return fr*(1-s.mask)+g*s.mask

class Car:
    def __init__(s, k):
        c, sc, ox, oy = CARS[k]; s.c, s.k, s.sc, s.ox, s.oy = c, k, sc, ox, oy
        s.under, s.body = shrink(load(k+'_under'), .5, ox, oy), shrink(load(k+'_body'), .5, ox, oy); s.base, s.rim = load('rimbase'), load('rim')
        q = c.WHEELS['front' if k == 'front' else 'rear']['tyre']; p = c.WHEELS['rear' if k == 'front' else 'front']['tyre']; T = lambda x, y: (ox+x*sc, oy+y*sc)
        a, b = T(q[0], q[1]+q[3]), T(p[0], p[1]+p[3]); left = T(110 if k == 'front' else 440, 1050 if k == 'front' else 1500)
        sh = np.zeros((H, W), np.float32); poly = [(left[0]-26, left[1]-20), (left[0]-8, left[1]+14), (a[0]-10, a[1]+12), (a[0]+26, a[1]+4), (b[0]+34, b[1]+5), (b[0]+30, b[1]-40), (left[0], left[1]-60)]
        cv2.fillPoly(sh, [np.int32(poly)], 1.); s.shadow = F(1-.88*cv2.GaussianBlur(sh, (0, 0), 7))[..., None]
        # tayar 2D rata
        ty = np.zeros((H*2, W*2, 4), np.float32); s.whl = []
        E = lambda x, y, rx, ry, r, col: cv2.ellipse(ty, ((2*(ox+x*sc), 2*(oy+y*sc)), (4*rx*sc, 4*ry*sc), r), (*[v/255 for v in col], 1.), -1, cv2.LINE_AA)
        for w in c.WHEELS.values():
            x, y, rx, ry, r = w['tyre']; dx = w['tread'][0]
            for q in np.linspace(1, 0, 24): E(x+dx*q, y, rx, ry, r, (36, 34, 34))
            E(x, y, rx, ry, r, (68, 64, 63)); E(x, y, rx*.95, ry*.97, r, (54, 51, 50)); E(x, y, rx*.84, ry*.88, r, (43, 40, 40)); s.whl.append(w['rim'])
        s.tyre = cv2.resize(ty, (W, H), interpolation=cv2.INTER_AREA)
        s.lampred = None
        if k == 'front': x, y = T(1838, 600); s.lampred = F(np.exp(-((X-x-10)/34)**2-((Y-y)/38)**2))[..., None]*F([.01, .01, .13])
    def draw(s, fr, n, gain, shadow=True, spin=True):
        if shadow: fr *= s.shadow
        if s.lampred is not None and spin: fr += s.lampred
        over(fr, s.under); over(fr, s.tyre); a = (n*12) % 36*(1 if s.k == 'front' else -1) if spin else 0
        for x, y, rx, ry, r in s.whl:
            sx, sy, cx, cy = rx*s.sc/250, ry*s.sc/250, s.ox+x*s.sc, s.oy+y*s.sc; x0, x1, y0, y1 = int(cx-rx*s.sc-4), min(int(cx+rx*s.sc+5), W), int(cy-ry*s.sc-4), int(cy+ry*s.sc+5)
            for im, an in ((s.base, 0), (s.rim, a)):
                R = lambda q: np.array([[np.cos(q), -np.sin(q)], [np.sin(q), np.cos(q)]]); M = R(np.radians(r))@np.diag([sx, sy])@R(np.radians(-an)); SS = 3
                z = np.array([cx-x0, cy-y0])-M@np.array([256, 256]); m = np.float32(np.hstack([M*SS, (z*SS)[:, None]]))
                src = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); m[:, :2] *= 2
                q = cv2.warpAffine(src, m, ((x1-x0)*SS, (y1-y0)*SS), flags=cv2.INTER_LINEAR); over(fr[y0:y1, x0:x1], cv2.resize(q, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA))
        over(fr, s.body, gain)

class Shop:
    def __init__(s):
        st = load('strip')[..., :3]; k = 1.62; m = np.float32([[k, 0, 345-1172*k], [0, k, -345*k]]); bg = cv2.warpAffine(st, m, (W, H), flags=cv2.INTER_CUBIC)*F([1.05, .85, .72])*.72
        rng = np.random.default_rng(4); cl = sum(cv2.resize(F(rng.normal(size=(6*2**j, 4*2**j))), (W, H), interpolation=cv2.INTER_CUBIC)/2**j for j in range(5)); sky = F(np.clip(bg.max(2)*4-.55, 0, 1))
        bg += F(np.clip(cl, 0, 1.4)*(1-sky))[..., None]*F([.085, .055, .035])
        for (x0, y0), (x1, y1), sag in (((-10, -8), (1090, 150), 40), ((-10, 40), (1090, 168), 52), ((-10, -40), (1090, 118), 30)):      # kabel
            q = np.linspace(0, 1, 60); m_ = pmask(np.stack([x0+(x1-x0)*q, y0+(y1-y0)*q+sag*4*q*(1-q)], 1), 3); bg = bg*(1-m_)+m_*F([.02, .015, .015])
        cv2.rectangle(bg, (1050, 60), (1080, 1000), (.03, .025, .025), -1); cv2.rectangle(bg, (1034, 86), (1080, 150), (.02, .015, .015), -1)
        # lantai: konkrit + asfalt rata
        g = np.ones((H, W, 3), np.float32)*F([.138, .130, .130]); g *= F(np.interp(Y[:, :1], [900, 1090, 1300, 1920], [1.5, 1.25, .98, .86]))[..., None]
        n = cv2.resize(F(rng.normal(size=(H//3, W//3))), (W, H)); g *= 1+.03*n[..., None]
        def poly(p, c): z = pmask(p); g[:] = g*(1-z)+F(c)*z
        poly([(-5, 900), (1085, 850), (1085, 942), (-5, 1040)], (.52, .50, .49)); poly([(-5, 1040), (1085, 942), (1085, 953), (-5, 1056)], (.80, .79, .78)); poly([(-5, 1056), (1085, 953), (1085, 962), (-5, 1070)], (.25, .24, .24))
        for x in range(0, 1100, 150): poly([(x, 1040-x*.09), (x+3, 1040-x*.09), (x+170, 860), (x+167, 860)], (.38, .37, .36))
        s.bg = np.where((Y > 930)[..., None], g, bg); hh = shop = load('shop'); h, w = shop.shape[:2]
        s.M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[-14, 176], [1130, 392], [1130, 930], [-14, 1002]])); s.shop = shop
        s.leds = [load(f'led{i}')[..., :3] for i in range(3)]; s.stat = {}
        kk = .70/1.4; s.man = shrink(load('mamat'), kk, 604, 552)
        s.msh = F(1-.6*np.exp(-((X-770)/140)**2-((Y-1092)/13)**2))[..., None]
        z = np.zeros((H, W, 4), np.float32)                                                       # penahan roda kuning-hitam
        def q(p, c): m_ = pmask(p); z[:] = z*(1-m_)+F([*c, 1.])*m_
        q([(-10, 1100), (170, 1106), (190, 1128), (188, 1146), (-10, 1152)], (.05, .04, .04))
        for i in range(4): x = i*46-6; q([(x, 1102+i), (x+22, 1102+i), (x+32, 1126), (x+32, 1144), (x+10, 1145), (x+10, 1126)], (.12, .52, .92)); q([(x+10, 1126), (x+32, 1126), (x+32, 1144), (x+10, 1145)], (.08, .38, .72))
        s.stop = z
    def base(s, led, on):
        if (led, on) not in s.stat:
            t = s.shop.copy(); x, y, w, h = [int(round(v*1.6)) for v in world.LED]; t[y:y+h, x:x+w, :3] = cv2.resize(s.leds[led], (w, h))
            if not on: t[..., :3] *= .86
            fr = s.bg.copy(); sc = cv2.warpPerspective(t, s.M, (W*2, H*2) if 0 else (W, H), flags=cv2.INTER_AREA); over(fr, sc, .97); s.stat[led, on] = fr
        return s.stat[led, on].copy()
    def frame(s, t, n, car):
        fr = s.base(int(t/1.25) % 3, not (16 <= n < 18 or 21 <= n < 22)); car.draw(fr, n, .90, True, False); fr *= s.msh; over(fr, s.man, .97); over(fr, s.stop); return fr

_W = {}
def get(k):
    if k not in _W: _W[k] = World2D() if k == 'w' else Shop() if k == 's' else Car(k)
    return _W[k]
def shot(j, n):
    sh = SHOTS[j]; t = n/FPS-sh['a']*BAR
    if sh['kind'] == 'shop':
        fr = get('s').frame(t, n, get('front')); z = 1+.018*t/4; return cv2.warpAffine(fr, np.float32([[z, 0, 540*(1-z)], [0, z, 900*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = 1 if sh['kind'] == 'front' else -1; fr = get('w').frame(sh, t, n, d); get(sh['kind']).draw(fr, n, .93); return fr
def compose(n):
    T = n/FPS; i = max(j for j, s in enumerate(SHOTS) if T >= s['a']*BAR-1e-6); fr = shot(i, n); t = T-SHOTS[i]['a']*BAR
    if i and t < FADE: q = t/FADE; fr = fr*q+shot(i-1, n)*(1-q)
    if T < .3: fr = fr*(T/.3)
    if T > DUR-.7: fr = fr*max(0, (DUR-T)/.7)
    return (np.clip(fr, 0, 1)*255+.5).astype(np.uint8)

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'assets': assets()
    elif m == 'still':
        for T, o in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(o, compose(round(float(T)*FPS)))
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; world.skyline()
        ff = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 12 -threads 1 -pix_fmt yuv420p {o}'.split(), stdin=subprocess.PIPE)
        for n in range(a, b): ff.stdin.write(compose(n).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
