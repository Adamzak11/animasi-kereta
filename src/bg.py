"""Jalur latar malam 2D (langit + bangunan + pokok) dalam SATU imej, digelongsor macam layer AE."""
import cv2, numpy as np, world
K = 1.25; W, H = int(world.SKY_W*K), 1080
def build(sky_png, out):
    rng = np.random.default_rng(35); f = np.float32
    def noise(gx, gy, n=1):
        a = f(rng.normal(size=(gy, gx))); a[:, -1] = a[:, 0]; return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)*n
    y = np.linspace(0, 1, H)[:, None, None]
    im = f(np.array([30, 14, 5])*(1-y)+np.array([70, 44, 22])*y)+np.zeros((H, W, 3), f)
    for _ in range(1100):
        x, yy = int(rng.integers(0, W)), int(rng.integers(0, 720)); b = rng.uniform(40, 170); cv2.circle(im, (x, yy), 1 if rng.random() < .88 else 2, (b, b*.95, b*.85), -1, cv2.LINE_AA)
    # awan kumulus keperangan
    for cx, cy, r in ((700, 570, 150), (1500, 530, 130), (2050, 580, 170), (3000, 550, 160), (3900, 570, 150), (4350, 530, 120)):
        m = np.zeros((H, W), f)
        for _ in range(26): a, d = rng.uniform(0, 6.28), rng.random()**.6*r; cv2.circle(m, (int(cx+np.cos(a)*d*1.3), int(cy+np.sin(a)*d*.7)), int(rng.uniform(.18, .42)*r), 1., -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]; g = np.clip((np.arange(H)[:, None, None]-(cy-r))/(2*r), 0, 1)
        im = im*(1-m*.8)+m*.8*(np.array([46, 58, 64])*(1-g)+np.array([32, 34, 33])*g+noise(W//40, H//40, 5)[..., None])
    # bangunan: kelabu, bertekstur, bintik cahaya
    s = f(cv2.imread(sky_png, -1)); al = s[..., 3:]/255; c = s[..., :3]; g = c.mean(2, keepdims=True); c = g*.72+c*.28
    h = c.shape[0]; oy = 968-h; lum = np.where(g > 175, .92, .62)
    tex = 1+.16*noise(W//3, H//2)+.12*noise(W//4, H//60)
    fl = np.where((np.arange(h) % 9 < 2)[:, None, None], .72, 1.); glow = np.clip(cv2.resize(f(rng.random((h//9+1, c.shape[1]//46+1))), (c.shape[1], h), interpolation=cv2.INTER_NEAREST)-.86, 0, 1)[..., None]*7
    c = c*fl+glow*np.where((np.arange(h) % 9 > 4)[:, None, None], 1., 0)*np.array([120, 140, 150])*(g < 175)*(g > 12)*(np.sin(np.arange(c.shape[1])*.9)[None, :, None]*.4+.6)
    c = c*lum*tex[oy:oy+h, :c.shape[1], None]; im[oy:oy+h] = im[oy:oy+h]*(1-al)+c*al
    # pokok: beribu daun kecil
    def tree(cx, base, rw, rh, dark, lite, n, sz):
        for k in (-W, 0, W): cv2.ellipse(im, (int(cx+k), int(base-rh*.92)), (int(rw*.8), int(rh*.84)), 0, 0, 360, tuple(float(v*1.15) for v in dark), -1, cv2.LINE_AA)
        t = rng.random(n)*6.283; d = rng.random(n)**.55; edge = 1+.22*np.sin(t*5+cx)+.14*np.sin(t*11+cx*2)
        px, py = cx+np.cos(t)*d*rw*edge, base-rh+np.sin(t)*d*rh*edge
        cl = np.sin(px*.055+cx)*np.cos(py*.07+cx*.7)*.5+np.sin(px*.021+py*.03)*.4             # rumpun daun
        v = np.clip(.42-(py-(base-rh))/rh*.38+cl*.42+rng.normal(size=n)*.16, 0, 1); o = np.argsort(v+rng.random(n)*.35)
        L, D = np.array(lite), np.array(dark)
        for i in o:
            col = D+(L-D)*v[i]**1.5; a = rng.uniform(0, 180); w = sz*rng.uniform(.6, 1.5)
            for k in ((0,) if rw*1.5 < px[i] < W-rw*1.5 else (-W, 0, W)): cv2.ellipse(im, (int(px[i]+k), int(py[i])), (max(int(w), 1), max(int(w*.45), 1)), a, 0, 360, col.tolist(), -1, cv2.LINE_AA)
    for i in range(23):
        x = i*W/23+rng.integers(-50, 50); hh = rng.integers(205, 262); cv2.rectangle(im, (int(x)-3, 800), (int(x)+4, 1000), (12, 14, 14), -1); tree(x, 980, rng.integers(105, 160), hh, (8, 10, 8), (32, 44, 36), 8200, 4.2)
    cv2.rectangle(im, (0, 950), (W, H), (12, 17, 15), -1)
    for i in range(27): tree(i*W/27+rng.integers(-40, 40), 1030, rng.integers(90, 130), rng.integers(150, 200), (8, 14, 13), (28, 58, 57), 7600, 3.8)
    im *= (1+.05*noise(W//2, H//2))[..., None]
    cv2.imwrite(out, np.clip(im, 0, 255).astype(np.uint8))
