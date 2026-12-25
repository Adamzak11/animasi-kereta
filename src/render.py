"""Enjin 'After Effects' mini: setiap layer satu satah 3D yang ikut perspektif kereta.
   python render.py assets | frames A B OUT | still T OUT.png"""
import sys, os, json, math, subprocess
import numpy as np, cv2
import car_front, car_rear, wheel, world
from vec import svg
cv2.setNumThreads(1)
BUILD = os.environ.get('BUILD', '../build')
W, H, FPS = 1080, 1920, 30
BPM = 130; BAR = 240/BPM; DUR = 16*BAR
SPEED = 13.0
F = lambda x: x.astype(np.float32)
P = lambda n: f'{BUILD}/{n}.png'

# kind, bar mula, bar tamat, skala kereta, ox, oy, zoom (mula, tamat), pusat zoom, silang-pudar masuk (s)
SHOTS = [
    dict(kind='shop',  pan=120, a=0,  b=2,  s=.60, ox=-16,  oy=600, z=(1.0, 1.05), fade=0),
    dict(kind='front', a=2,  b=6,  s=.60, ox=-16,  oy=600, z=(1.06, 1.0), fade=.9),
    dict(kind='front', a=6,  b=7,  s=1.28, ox=-330, oy=130, z=(1.0, 1.05), fade=0),
    dict(kind='rear',  pan=-890, a=7,  b=11, s=.67, ox=-193, oy=490, z=(1.0, 1.05), fade=0),
    dict(kind='rear',  pan=-1900, a=11, b=12, s=1.30, ox=-640, oy=90, z=(1.05, 1.0), fade=0),
    dict(kind='front', pan=-930, a=12, b=16, s=.60, ox=-16,  oy=600, z=(1.0, 1.07), fade=.9),
]

def assets():
    os.makedirs(BUILD, exist_ok=True); a = []
    def add(n, s, k=1): open(f'{BUILD}/{n}.svg', 'w').write(s); a.extend([f'{BUILD}/{n}.svg', P(n), str(k)])
    for n in ('skyline', 'trees', 'side', 'lamps', 'shop'): add(n, getattr(world, n)())
    add('mamat', world.mamat(), 1); add('rim', wheel.rim())
    for n, c in (('front', car_front), ('rear', car_rear)):
        for k in sorted({sh['s'] for sh in SHOTS if sh['kind'] == n or (n == 'front' and sh['kind'] == 'shop')}):
            add(f'{n}_under_{k}', svg(1920, 1150, c.under()), k*1.05); add(f'{n}_body_{k}', svg(1920, 1150, c.body()), k*1.05)
    subprocess.run(['node', 'render_svg.js']+a, check=True)

def load(n):
    """RGBA -> float premultiplied BGR(A) 0..1"""
    i = F(cv2.imread(P(n), -1))/255; i[..., :3] *= i[..., 3:]; return i
def blur_u(t, px):
    px = int(px) | 1; n = px
    t = np.concatenate([t[:, -n:], t, t[:, :n]], 1); return cv2.blur(t, (px, 1))[:, n:-n]
def over(dst, src): dst *= 1-src[..., 3:]; dst += src[..., :3]

# ---------- jalan raya: tekstur (u ulang 56 m, v -9..13 m) @ 64 px/m ----------
GP, GU, V0, V1 = 64, 56, -9.0, 13.0
def ground_tex():
    h, w = int((V1-V0)*GP), GU*GP; rng = np.random.default_rng(3)
    n = sum(cv2.resize(F(rng.normal(size=(h//k+1, w//k))), (w, h), interpolation=cv2.INTER_LINEAR)*g for k, g in ((2, .4), (12, .5), (90, 1.1)))
    t = np.ones((h, w, 3), np.float32)*np.array([.215, .188, .180], np.float32)*(1+.13*n[..., None])
    def box(u0, u1, v0, v1, c, wear=.12):
        y0, y1 = sorted((int((v0-V0)*GP), int((v1-V0)*GP))); x0, x1 = int(u0*GP), int(u1*GP)
        r = t[y0:y1, x0:x1]; m = np.clip(.93+wear*n[y0:y1, x0:x1], .3, 1)[..., None]; r[:] = r*(1-m)+np.array(c, np.float32)*m
    WHT, ORG = (.80, .77, .76), (.16, .42, .86)
    for k in range(7): box(k*8, k*8+3.2, -1.02, -.88, WHT)
    box(0, 56, 3.55, 3.70, WHT); box(0, 56, -2.86, -2.70, WHT); box(0, 56, -3.12, -2.98, WHT)
    for k0 in (10, 38):
        for k in range(6): box(k0+k*.95, k0+.42+k*.95, -2.58, -1.12, ORG, .2)      # jalur amaran oren
    y = int((4.2-V0)*GP); t[y:] = np.array([.13, .17, .13])*(1+.12*n[y:, :, None])
    return t

class Scene:
    def __init__(s, sh):
        s.sh = sh; k = sh['kind']; s.car = c = car_rear if k == 'rear' else car_front; s.dir = 1 if k == 'rear' else -1   # arah jalan relatif u
        sc, ox, oy = sh['s'], sh['ox'], sh['oy']
        cx, cy = 960., 640.; vt, vl = c.VP_TRAVEL, c.VP_LATERAL
        f = math.sqrt(-(vt[0]-cx)*(vl[0]-cx)-(vt[1]-cy)*(vl[1]-cy))
        U = np.array([vt[0]-cx, vt[1]-cy, f]); U /= np.linalg.norm(U); L = np.array([vl[0]-cx, vl[1]-cy, f]); L /= np.linalg.norm(L)
        N = np.cross(U, L); N = N if N[1] > 0 else -N
        s.U, s.L, s.N, s.f, s.c = U, L, N, f, (cx, cy)
        def g(p, hh=1.):
            d = np.array([p[0]-cx, p[1]-cy, f]); t = hh/(d@N); return t*(d@U), t*(d@L)
        con = c.CONTACT; a, b = g(con['front']), g(con['rear']); s.Hc = 2.78/abs(a[0]-b[0])
        o = g(con['front'] if k != 'rear' else con['rear'], s.Hc); s.o = o
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        dx, dy = (X-ox)/sc-cx, (Y-oy)/sc-cy
        s.dU, s.dL, s.dN = (F(dx*q[0]+dy*q[1]+f*q[2]) for q in (U, L, N))
        s.dt = SPEED/FPS*.38                                                  # rana (motion blur)
        with np.errstate(all='ignore'):
            t = s.Hc/np.where(s.dN > 1e-3, s.dN, np.nan); s.gu, s.gv = F(t*s.dU-o[0]), F(t*s.dL-o[1])
        s.gmask = F(np.clip(np.nan_to_num(s.dN*0+ (s.dN > 1e-3)), 0, 1)); s.gu = np.nan_to_num(s.gu, posinf=0, neginf=0); s.gv = np.nan_to_num(s.gv, nan=99, posinf=99, neginf=99)
        still = k == 'shop'; mv = 0 if still else s.dt
        g0 = ground_tex()
        if still:                                                             # kaki lima konkrit depan kedai
            y0 = int((4.0-V0)*GP); m_ = g0[y0:].mean(2, keepdims=True); g0[y0:] = m_/m_.mean()*np.array([.42, .47, .50]); g0[y0:y0+10] = .75
            for x_ in range(0, g0.shape[1], 58): g0[y0:, x_:x_+2] *= .6
            for y_ in range(y0, g0.shape[0], 58): g0[y_:y_+2] *= .6
        s.gt = blur_u(g0, mv*GP*1.6+1); s.gtw = np.concatenate([s.gt, s.gt[:, :8]], 1)
        s.planes = []
        def plane(n, v, ppm, hm, wm, gain, base=0., wrap=True):
            tx = load(n); tx = blur_u(tx, mv*ppm+1) if wrap else tx
            tx = np.concatenate([tx, tx[:, :4]], 1) if wrap else tx
            with np.errstate(all='ignore'):
                t = (v+o[1])/np.where(s.dL > 1e-3, s.dL, np.nan)
            pu, ph = F(np.nan_to_num(t*s.dU-o[0], nan=0)), F(np.nan_to_num(s.Hc-t*s.dN, nan=-99))
            rows = np.where(((ph > base-.1) & (ph < base+hm+.1)).any(1))[0]
            if len(rows) == 0: return
            r0, r1 = rows[0], rows[-1]+1
            s.planes.append(dict(n=n, tx=tx, u=pu[r0:r1]*ppm, y=(base+hm-ph[r0:r1])*ppm, r=(r0, r1), w=wm*ppm if wrap else 0, ppm=ppm, gain=gain, pu=pu[r0:r1]))
        plane('trees', 13, world.TREE_P*1.45, world.TREE_HM/1.45, world.TREE_M/1.45, .8)
        if still: plane('shop', 5.6, world.SHOP_P, world.SHOP_HM, world.SHOP_M, 1., .12, False)
        else:
            plane('lamps', 6.2, world.LAMP_P, world.LAMP_HM, world.LAMP_M, .9); plane('side', 4.3, world.SIDE_P, world.SIDE_HM, world.SIDE_M, .8)
        # langit
        s.hz = oy+sc*vt[1]; q = np.clip(Y/max(s.hz, 1), 0, 1)[..., None]
        s.sky = F(np.array([.085, .035, .018])*(1-q)+np.array([.30, .150, .085])*q**1.6)
        rng = np.random.default_rng(8)
        for _ in range(170):
            x, y = rng.integers(3, W-3), int(rng.random()**1.4*max(s.hz*.75, 10))+2
            if y < H-3: cv2.circle(s.sky, (int(x), y), 1 if rng.random() < .85 else 2, (1*(b := rng.uniform(.25, .85)), .95*b, .85*b), -1, cv2.LINE_AA)
        cl = sum(cv2.resize(F(rng.normal(size=(6*2**j, 5*2**j))), (W, H), interpolation=cv2.INTER_CUBIC)/2**j for j in range(4))
        s.sky += F(np.clip(cl-.35, 0, 1)[..., None]*np.array([.10, .075, .075])*q)
        sl = load('skyline'); s.sks = sc/.60*.86; s.sl = cv2.resize(sl, None, fx=s.sks, fy=s.sks, interpolation=cv2.INTER_AREA); s.sly = int(s.hz-world.SKY_H*s.sks+10*s.sks)
        # kereta
        def cl_(n):
            i = load(f'{n}_{sc}'); m = np.float32([[1/1.05, 0, ox], [0, 1/1.05, oy]]); return cv2.warpAffine(i, m, (W, H), flags=cv2.INTER_AREA)
        nm = 'rear' if k == 'rear' else 'front'; s.under, s.body = cl_(nm+'_under'), cl_(nm+'_body')
        yy = np.clip((Y-oy)/sc, 0, 1100); s.shade = F(np.clip(1.06-(yy-250)/1500, .55, 1.06))[..., None]
        s.bodyx = (X-ox)/sc
        rim = load('rim')
        if not still:                                                        # motion blur putaran
            acc = np.zeros_like(rim)
            for a_ in np.linspace(-8, 8, 13): acc += cv2.warpAffine(rim, cv2.getRotationMatrix2D((256, 256), a_, 1), (512, 512))
            rim = acc/13
        s.rim = rim
        # bayang + cahaya atas jalan (ruang u,v)
        fu = lambda a0, b0, e: 1/(1+np.exp(np.clip(-(s.gu-a0)/e, -60, 60)))*(1/(1+np.exp(np.clip((s.gu-b0)/e, -60, 60))))
        fv = lambda a0, b0, e: 1/(1+np.exp(np.clip(-(s.gv-a0)/e, -60, 60)))*(1/(1+np.exp(np.clip((s.gv-b0)/e, -60, 60))))
        ua, ub = (-1.0, 3.75)
        s.shadow = F(1-.93*fu(ua, ub, .10)*fv(-.10, 1.95, .07)-.35*fu(ua-.3, ub+.3, .3)*fv(-.7, 2.2, .25))[..., None]
        if k == 'rear':
            hl = np.exp(-((s.gv-.9)/(.9+.12*np.clip(s.gu-3.6, 0, 40)))**2)*(s.gu > 3.6)*np.exp(-np.clip(s.gu-3.6, 0, 99)/12)
            red = np.exp(-((s.gv-.8)/1.5)**2)*(1/(1+np.exp(np.clip((s.gu+1.3)/.28, -50, 50))))*np.exp(-np.clip(-.7-s.gu, 0, 99)/1.5)
            s.beam = F(hl[..., None]*np.array([1.0, .95, .85])*1.5+red[..., None]*np.array([.10, .07, .9])*1.5)
        else:
            d = np.clip(-.95-s.gu, 0, 60); hl = np.exp(-((s.gv-.9)/(.85+.16*d))**2)*(s.gu < -.9)*np.exp(-d/9)*np.clip(d*2.2, .25, 1)
            s.beam = F(hl[..., None]*np.array([1.0, .95, .85])*1.9)
        s.vig = F(np.clip(1.08-.42*(((X-W/2)/(W*.75))**2+((Y-H*.47)/(H*.62))**2), .3, 1.05))[..., None]
        s.X, s.Y = X, Y
        if k == 'shop':
            m = cv2.imread(P('mamat'), -1); i = load('mamat'); hs = .98*sc; s.man = cv2.warpAffine(i, np.float32([[hs, 0, ox+1185*sc], [0, hs, oy+160*sc]]), (W, H), flags=cv2.INTER_AREA)
            s.mansh = F(1-.6*np.exp(-(((X-(ox+1330*sc))/(170*sc))**2+((Y-(oy+892*sc))/(24*sc))**2)))[..., None]
            s.shoplight = F(np.exp(-np.clip(5.6-s.gv, 0, 99)/3.6)*(s.gv < 5.7))[..., None]

    def proj(s, u, v, h):
        p = s.U*(u+s.o[0])+s.L*(v+s.o[1])+s.N*(s.Hc-h)
        if p[2] <= .3: return None
        sh = s.sh; return (p[0]/p[2]*s.f+s.c[0])*sh['s']+sh['ox'], (p[1]/p[2]*s.f+s.c[1])*sh['s']+sh['oy'], p[2]

    def frame(s, t, T, beat):
        """t = masa dalam shot, T = masa global"""
        sh = s.sh; k = sh['kind']; sc, ox, oy = sh['s'], sh['ox'], sh['oy']; still = k == 'shop'
        dist = 0 if still else T*SPEED; off = s.dir*dist
        fr = s.sky.copy()
        # skyline 2D, bergerak perlahan
        wsl = s.sl.shape[1]; pan = -s.dir*(T*26*sc/.6)+sh.get('pan', 0)
        xs = (np.arange(W)-pan) % (wsl-1); i0 = np.minimum(xs.astype(int), wsl-2); fx = F(xs-i0)[None, :, None]
        y0, y1 = max(s.sly, 0), min(s.sly+s.sl.shape[0], H)
        if y1 > y0:
            q = s.sl[y0-s.sly:y1-s.sly]; over(fr[y0:y1], (q[:, i0]*(1-fx)+q[:, i0+1]*fx)*np.array([1.05, .98, .94, 1], np.float32))
        yb = min(max(y1, 0), H); y_ = max(int(s.hz-105*s.sks), 0); q_ = F(np.clip((np.arange(y_, H)-y_)/(60*s.sks), 0, 1))[:, None, None]; fr[y_:] = fr[y_:]*(1-q_)+q_*np.array([.05, .06, .035], np.float32)
        glows = []
        if T % 1.6 < .8:
            for bx, by in world.BEACONS:
                x = (bx*s.sks+pan) % wsl; y = s.sly+by*s.sks
                if x < W+20: glows.append((x, y, 13*sc/.6, (.1, .1, 1.), 1.0))
        # jalan
        lampP = world.LAMP_M; ph = lambda u: ((u+off) % lampP)-lampP/2
        gg = cv2.remap(s.gtw, F(((s.gu+off) % GU)*GP), F((s.gv-V0)*GP), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if still: light = .50+1.35*s.shoplight*np.array([.92, 1.0, 1.02], np.float32)
        else:
            d = ph(s.gu); light = F(.55+1.05*np.exp(-(d/5.2)**2)*np.exp(-((s.gv-4.0)/6.5)**2))[..., None]
        on = 1. if not still else float(np.clip((t-1.85)*8, 0, 1))*(1 if not 1.98 < t < 2.05 else .3)
        gg = gg*light*s.shadow+gg*s.beam*on*(np.clip(s.shadow*1.2-.15, 0, 1))+s.beam*on*.035*s.shadow
        if still: gg *= s.mansh
        fr = fr*(1-s.gmask[..., None])+gg*s.gmask[..., None]
        # satah menegak
        for p in s.planes:
            r0, r1 = p['r']; mu = F((p['u']+off*p['ppm']) % p['w']) if p['w'] else F(p['u']+300)
            tx = p['tx']
            if p['n'] == 'shop': tx = s.ticker(tx, T)
            q = cv2.remap(tx, mu, F(p['y']), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            if p['n'] == 'shop': fl = .3 if .55 < T < .6 or .7 < T < .73 else 1.; q[..., :3] *= .93*(.9+.1*fl)
            elif still: q[..., :3] *= .5
            else: q[..., :3] *= F((.42 if p['n'] != 'lamps' else .75)+(.95 if p['n'] != 'lamps' else .3)*np.exp(-(ph(p['pu'])/4.6)**2))[..., None]*p['gain']
            over(fr[r0:r1], q)
            if p['n'] == 'lamps':
                for n_ in range(-4, 9):
                    for hu, hh in world.LAMP_HEADS:
                        z = s.proj(n_*lampP+hu-(off % lampP), 6.2, hh)
                        if z and -200 < z[0] < W+200 and z[1] > -200: glows.append((z[0], z[1], 46*sc/.6*min(12/z[2], 2.2), (.72, .92, 1.), .85))
        glows_bg = glows; s.glow(fr, glows_bg)
        # ---- kereta ----
        dl = [] if still else [ph(np.float32(u)) for u in (-1, 1, 3)]
        lum = .98 if still else .70+.34*max(math.exp(-(float(d)/5.)**2) for d in dl)
        tint = np.array([1.0, .97, .93], np.float32)
        bob = 0 if still else (1.5*math.sin(T*7.3)+.9*math.sin(T*12.1+1))*sc/.6
        mb = np.float32([[1, 0, 0], [0, 1, bob]]); mv = lambda im, b=1: im if still else cv2.warpAffine(im, mb, (W, H))
        u_ = mv(s.under).copy(); over(fr, u_)
        for n_, w in s.car.WHEELS.items():
            x, y, a, b, r = w['tyre']; tx_ = w['tread'][0]; R_ = b*1.03
            x0, x1 = max(int(ox+(x-R_+min(tx_, 0))*sc), 0), min(int(ox+(x+R_)*sc)+2, W); y0, y1 = max(int(oy+(y-R_)*sc), 0), min(int(oy+(y+R_)*sc)+2, H)
            if x1-x0 < 4 or y1-y0 < 4: continue
            fw = fr[y0:y1, x0:x1]
            for dd, col in ((w['tread'], (.030, .024, .022)), ((0, 0), (.105, .088, .080))):
                m = np.zeros(fw.shape[:2], np.uint8); cv2.ellipse(m, (int((ox+(x+dd[0])*sc-x0)*16), int((oy+(y+dd[1])*sc-y0)*16)), (int(a*sc*16), int(b*sc*16)), r, 0, 360, 255, -1, cv2.LINE_AA, 4)
                m = F(m)[..., None]/255; fw[:] = fw*(1-m)+m*np.array(col, np.float32)*np.float32(lum)
            x, y, a, b, r = w['rim']; c_, s_ = math.cos(math.radians(r)), math.sin(math.radians(r))
            th = 0 if still else math.radians(s.dir*11.5)*T*FPS; ct, st = math.cos(th), math.sin(th)
            A = np.array([[c_, -s_], [s_, c_]])@np.diag([a/250, b/250])@np.array([[ct, -st], [st, ct]])*sc
            m = np.float32(np.column_stack([A, np.array([ox+x*sc-x0, oy+y*sc-y0])-A@np.array([256, 256])]))
            q = cv2.warpAffine(s.rim, m, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); q[..., :3] *= lum*.95; over(fw, q)
        bd = mv(s.body).copy(); al = bd[..., 3:]
        sw = np.zeros((H, W, 1), np.float32)
        if not still:                                                        # pantulan lampu jalan menyapu badan
            for j in range(-2, 3):
                pos = 960+s.dir*-1*((((dist+j*lampP) % (5*lampP))-2.5*lampP)*170)
                if not -900 < pos < 2300: continue
                sw[..., 0] += np.exp(-((s.bodyx+(s.Y-oy)/sc*.55-pos-330)/95)**2)
        bd[..., :3] = bd[..., :3]*tint*lum*s.shade+np.minimum(sw, 1)*.30*(bd[..., :3]*.9+.10*al)
        over(fr, bd)
        if still: over(fr, s.man*np.array([1., .98, .96, 1], np.float32))
        # ---- lampu ----
        g2 = []; pulse = 1+.10*math.exp(-beat*5)
        if k == 'rear': g2 = [(ox+x*sc, oy+y*sc+bob, 95*sc*g_*pulse, (.12, .10, 1.), .55*g_+.1) for x, y, g_ in s.car.LAMPS]
        elif on > 0: g2 = [(ox+x*sc, oy+y*sc+bob, 120*sc*g_*pulse, (1., .94, .84), .75*g_*on) for x, y, g_ in s.car.LAMPS]
        s.glow(fr, g2)
        if k != 'rear' and on > 0:
            x, y = ox+700*sc, oy+628*sc+bob
            fr += F(.30*on*np.exp(-((s.Y-y)/(5*sc/.6))**2)*np.exp(-np.abs(s.X-x)/(230*sc/.6)))[..., None]*np.array([1., .85, .65], np.float32)
        return fr

    def ticker(s, tx, T):
        from PIL import Image, ImageDraw, ImageFont
        if not hasattr(s, 'tk'):
            msg = 'ROTI CANAI PANAS     TEH TARIK KAW     SELAMAT DATANG     BUKA 24 JAM     '; ft = ImageFont.load_default(13)
            w = int(ft.getlength(msg)); im = Image.new('L', (w, 14)); ImageDraw.Draw(im).text((0, -1), msg, 255, ft); s.tk = np.array(im) > 110
        x, y, w, h = world.LED; tx = tx.copy(); n = w//4; o_ = int(T*34)
        for r in range(14):
            for c_ in range(n):
                lit = s.tk[r, (c_+o_) % s.tk.shape[1]]
                tx[y+1+r*4:y+4+r*4, x+1+c_*4:x+4+c_*4, :3] = (.10, .72, 1.) if lit else (.03, .04, .05)
        return tx

    def glow(s, fr, L):
        for x, y, r, c, a in L:
            R = int(r*4)+2; x0, x1, y0, y1 = max(int(x)-R, 0), min(int(x)+R, W), max(int(y)-R, 0), min(int(y)+R, H)
            if x1 <= x0 or y1 <= y0: continue
            d2 = ((s.X[y0:y1, x0:x1]-x)**2+(s.Y[y0:y1, x0:x1]-y)**2)/(r*r)
            fr[y0:y1, x0:x1] += F(a*(.55*np.exp(-d2*3.2)+.75*np.exp(-d2*28)+.16*np.exp(-d2*.55)))[..., None]*np.array(c, np.float32)

CACHE = {}
def scene(i):
    if i not in CACHE:
        CACHE.clear() if len(CACHE) > 1 else None; CACHE[i] = Scene(SHOTS[i])
    return CACHE[i]

def finish(fr, vig, T, sh, t):
    b = cv2.resize(fr, (W//6, H//6), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(np.clip(b-.62, 0, 2), (0, 0), 7); fr = fr+cv2.resize(b, (W, H))*.55
    fr = fr*vig; fr = np.clip(fr, 0, None); fr = np.where(fr > .8, .8+.2*np.tanh((fr-.8)/.2), fr)
    d = (sh['b']-sh['a'])*BAR; q = np.clip(t/d, 0, 1); q = q*q*(3-2*q); z = sh['z'][0]+(sh['z'][1]-sh['z'][0])*q
    jx, jy = (0, 0) if sh['kind'] == 'shop' else (1.6*math.sin(T*3.1)+.8*math.sin(T*8.7), 1.3*math.sin(T*4.3+2)+.8*math.sin(T*10.9))
    z = max(z, 1.004); cx, cy = W/2, H*.52
    return cv2.warpAffine(F(fr), np.float32([[z, 0, cx-z*cx+jx], [0, z, cy-z*cy+jy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def compose(T):
    i = max(j for j, sh in enumerate(SHOTS) if T >= sh['a']*BAR-1e-6); beat = (T % (60/BPM))
    def one(j):
        sh = SHOTS[j]; t = T-sh['a']*BAR; sn = scene(j); return finish(sn.frame(t, T, beat), sn.vig, T, sh, t)
    fr = one(i); sh = SHOTS[i]; t = T-sh['a']*BAR
    if sh['fade'] and t < sh['fade']: q = t/sh['fade']; q = q*q*(3-2*q); fr = fr*q+one(i-1)*(1-q)
    elif i and not sh['fade'] and t < .16: fr = fr+(1-t/.16)*.35                                    # kilat pada potongan
    if T < .35: fr = fr*(T/.35)
    if T > DUR-.6: fr = fr*max(0, (DUR-T)/.6)
    rng = np.random.default_rng(int(T*FPS)); fr = fr+F(rng.normal(size=(H//2, W//2))).repeat(2, 0).repeat(2, 1)[..., None]*.006
    return (np.clip(fr, 0, 1)*255+.5).astype(np.uint8)

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'assets': assets()
    elif m == 'still':
        for T, o in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(o, compose(float(T)))
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 12 -threads 1 -pix_fmt yuv420p {o}'.split(), stdin=subprocess.PIPE)
        for n in range(a, b): ff.stdin.write(compose(n/FPS).tobytes())
        ff.stdin.close(); ff.wait()
