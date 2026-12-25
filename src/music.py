"""Phonk asli 130 BPM (disintesis sepenuhnya, bebas hak cipta) + bunyi enjin.  python music.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; BPM = 130; B = 60/BPM; BARS = 24; N = int(BARS*4*B*SR); rng = np.random.default_rng(1)
mix = np.zeros((N+SR*2, 2)); duck = np.ones(N+SR*2)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def put(x, beat, g=1., pan=0., bus=None):
    i = int(beat*B*SR); b = mix if bus is None else bus; b[i:i+len(x), 0] += x*g*(1-max(pan, 0)); b[i:i+len(x), 1] += x*g*(1+min(pan, 0))
T = lambda d: np.arange(int(d*SR))/SR
hz = lambda m: 440*2**((m-69)/12)
def cow(m, d=.34):
    t = T(d); f = hz(m); x = np.sign(np.sin(2*np.pi*f*t))*.6+np.sign(np.sin(2*np.pi*f*1.504*t))*.45
    return np.tanh(filt(x, [f*.8, min(f*6, 15000)], 'band')*(np.exp(-t*9)+.5*np.exp(-t*45))*2.2)*np.minimum((d-t)*60, 1)
def bass(m, d, slide=0):
    t = T(d); f = hz(m)*2**(slide*np.clip(t/d*1.6-.6, 0, 1)/12); p = 2*np.pi*np.cumsum(f)/SR
    return np.tanh(np.sin(p)*4.5*np.exp(-t*1.3))*np.minimum(t*400, 1)*np.minimum((d-t)*50, 1)
def kick():
    t = T(.32); return np.tanh(np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*32))))*np.exp(-t*9)*3)
def clap():
    t = T(.22); e = sum(np.exp(-np.clip(t-o, 0, 9)*(120 if o < .02 else 20))*(t >= o) for o in (0, .011, .022)); return filt(rng.normal(size=len(t))*e, [900, 7000], 'band')*.8
def hat(d=.05): t = T(d); return filt(rng.normal(size=len(t)), 7500, 'high')*np.exp(-t*4/d)
# not asal: gelung 2 bar dalam G# minor
MEL = [(0, 80), (.75, 80), (1.5, 83), (2, 80), (2.75, 78), (3.5, 75), (4, 76), (4.75, 76), (5.5, 80), (6, 78), (6.5, 75), (7, 73), (7.5, 75)]
BAS = [(0, 32, .7, 0), (.75, 32, .7, 0), (1.5, 32, .45, 0), (2.5, 35, .9, -3), (4, 28, .7, 0), (4.75, 28, .7, 0), (5.5, 28, .45, 0), (6.5, 30, 1.3, 2)]
mel = np.zeros_like(mix)
for bar in range(0, BARS, 2):
    for b, m in MEL:
        if bar == BARS-2 and b >= 7: continue
        put(cow(m), bar*4+b, .30, .12 if b % 1 else -.12, mel)
        if bar >= 6: put(cow(m+12, .2), bar*4+b, .09, .5, mel)
intro = int(8*B*SR); lp = np.stack([filt(mel[:intro, c], 750, 'low') for c in (0, 1)], 1); mel[:intro] = lp*1.5
for d_, g in ((.75, .28), (1.5, .13)): k = int(d_*B*SR); mel[k:] += mel[:-k][:, ::-1]*g
for bar in range(2, BARS):
    brk = bar in (9, 17)                                                    # bar dekat: rentak dikosongkan
    for b in ((0, 1.5, 2.5) if not brk else (0,)): put(kick(), bar*4+b, .85); i = int((bar*4+b)*B*SR); n = int(.2*SR); duck[i:i+n] = np.minimum(duck[i:i+n], np.linspace(.25, 1, n))
    for b in (1, 3): put(clap(), bar*4+b, .42)
    for q in range(16 if bar % 2 else 8): put(hat(.05 if q % 4 != 2 else .13), bar*4+q*(4/(16 if bar % 2 else 8)), .13 if q % 2 else .19, .25*(-1)**q)
    if bar % 2 == 0 and bar < BARS:
        for b, m, d, s in BAS: put(bass(m+12, d*B*1.0, s), bar*4+b, .42) if bar*4+b < BARS*4-.6 else None
mix += mel; mix *= duck[:, None]
# enjin: hidup pada saat 1.85, idle, menderum masuk drop
t = np.arange(len(mix))/SR; drop = 8*B
rpm = np.where(t < 1.85, 0, 34+60*np.exp(-np.clip(t-1.95, 0, 9)*4)*(t > 1.95)+75*np.clip((t-drop+.7)/.7, 0, 1)*(t < drop+.05)+(t >= drop+.05)*(48+30*((t-drop)/4 % 1)))
ph = 2*np.pi*np.cumsum(rpm)/SR; e = sum(np.sin(ph*k+k*k)/k**.7 for k in (1, 1.5, 2, 3, 4.5, 6)); e = np.tanh(e*.9)+.10*rng.normal(size=len(t))*(rpm > 0)
g = np.where(t < 1.85, 0, np.where(t < drop, .20, .055))*np.clip((t-1.85)*8, 0, 1); e = filt(e, 1400, 'low')*g; mix += e[:, None]
k = T(.55); st = filt(rng.normal(size=len(k)), [300, 2500], 'band')*(.5+.5*np.sign(np.sin(2*np.pi*11*k)))*.12; put(st, 1.32/B)
# riser + hentaman
k = T(1.2); put(filt(rng.normal(size=len(k)), 1500, 'high')*(k/1.2)**3*.20, 8-1.2/B)
for b in (8, 28, 40, 56, 72): k = T(1.6); put(filt(rng.normal(size=len(k)), 3500, 'high')*np.exp(-k*3), b, .17)
mix = np.tanh(mix[:N]*1.05); fo = int(.7*SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]; mix *= .89/np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
