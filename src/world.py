"""Tekstur persekitaran (SVG). Satah menegak: 1 unit = piksel, skala px/m di bawah."""
import random, math
from vec import *
R = random.Random(35)
def rect(x, y, w, h, c, rx=0, op=1, sw=0, ink=INK):
    st = f' stroke="{ink}" stroke-width="{sw}"' if sw else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{c}" opacity="{op}"{st}/>'
def text(x, y, t, size, c, anchor='middle', w=800, extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial" font-weight="{w}" font-size="{size}" fill="{c}" text-anchor="{anchor}" {extra}>{t}</text>'

# ---------- langit KL (2D, berulang) ----------
SKY_W, SKY_H = 3600, 760
def windows(x, y, w, h, dx, dy, p, cols=('#ffd489', '#ffe9bd', '#9fc4e8')):
    s = ''
    yy = y
    while yy < y+h-dy*.5:
        xx = x
        while xx < x+w-dx*.5:
            if R.random() < p: s += rect(xx, yy, dx*.55, dy*.45, R.choice(cols), 0, round(R.uniform(.35, .95), 2))
            xx += dx
        yy += dy
    return s
def block(x, w, h, c='#141c2e', p=.3, top=None):
    y = SKY_H-h; s = rect(x, y, w, h, c) + rect(x+w*.72, y, w*.28, h, '#0c1220') + windows(x+6, y+12, w*.68, h-20, 11, 15, p)
    if top: s += rect(x, y, w, 5, top)
    if R.random() < .5: s += rect(x+w*.35, y-22, 4, 22, '#0c1220')
    return s
BEACONS = []
def petronas(cx):
    s = ''
    for ox in (-62, 62):
        c = cx+ox; y = SKY_H
        s += rect(c-34, y-430, 68, 430, '#5d6c86') + rect(c+10, y-430, 24, 430, '#3d4a62') + rect(c-28, y-478, 56, 50, '#6c7c97') + rect(c+9, y-478, 19, 50, '#46546d')
        s += rect(c-21, y-518, 42, 42, '#7c8da9') + rect(c-14, y-548, 28, 32, '#8d9fbb') + rect(c-8, y-568, 16, 22, '#a4b6d0')
        s += fill(f'{c-5},{y-568}* {c},{y-640}* {c+5},{y-568}*', '#c4d3e8')
        for i in range(34): s += rect(c-34, y-426+i*12.6, 68, 2.6, '#a9bcd8', 0, .55)
        for i in range(4): s += rect(c-28, y-474+i*12, 56, 2.6, '#cfe0f5', 0, .7)
        s += windows(c-30, y-424, 60, 420, 8, 12.6, .42, ('#fff2cf', '#e7f2ff'))
        BEACONS.append((c, y-642))
    s += rect(cx-30, SKY_H-262, 60, 15, '#b9cbe4') + line(f'{cx-28},{SKY_H-200} {cx},{SKY_H-248} {cx+28},{SKY_H-200}', '#8ea2c0', 4)
    return s
def kltower(cx):
    y = SKY_H; s = fill(f'{cx-13},{y}* {cx-8},{y-390}* {cx+8},{y-390}* {cx+13},{y}*', '#8a7566') + fill(f'{cx+2},{y}* {cx+2},{y-390}* {cx+8},{y-390}* {cx+13},{y}*', '#5d4d45')
    s += fill(f'{cx-10},{y-388}* {cx-42},{y-428}* {cx-46},{y-446}* {cx-34},{y-472}* {cx+34},{y-472}* {cx+46},{y-446}* {cx+42},{y-428}* {cx+10},{y-388}*', '#3c3550')
    for i, (w, c) in enumerate(((44, '#ffcf87'), (45, '#d98cff'), (40, '#ffe2b0'))): s += rect(cx-w, y-434-i*13, 2*w, 5, c, 2, .95)
    s += rect(cx-15, y-496, 30, 26, '#7d6d80') + rect(cx-7, y-560, 14, 66, '#a9b3c7') + rect(cx-3, y-650, 6, 92, '#cdd6e6')
    BEACONS.append((cx, y-652)); return s
def merdeka(cx):
    y = SKY_H; s = fill(f'{cx-62},{y}* {cx-50},{y-470}* {cx-18},{y-560}* {cx+6},{y-575}* {cx+46},{y-480}* {cx+58},{y}*', '#53627c')
    s += fill(f'{cx+4},{y}* {cx-14},{y-300}* {cx+6},{y-575}* {cx+46},{y-480}* {cx+58},{y}*', '#33405a') + fill(f'{cx-62},{y}* {cx-50},{y-470}* {cx-34},{y-300}* {cx-30},{y}*', '#7183a0')
    s += fill(f'{cx-1},{y-572}* {cx+5},{y-728}* {cx+10},{y-572}*', '#a9bcd6')
    s += ''.join(line(f'{cx-55+i*.6},{y-60-i*42} {cx+50-i*.6},{y-52-i*42}', '#93a8c8', 1.6, .5) for i in range(10)) + windows(cx-46, y-450, 90, 440, 10, 14, .2, ('#fff2cf', '#cfe4ff'))
    BEACONS.append((cx+5, y-730)); return s
def exchange(cx):
    y = SKY_H; return rect(cx-46, y-500, 92, 500, '#1f2c45') + rect(cx+14, y-500, 32, 500, '#141d30') + windows(cx-42, y-440, 84, 430, 9, 13, .35) + rect(cx-46, y-528, 92, 74, '#dff0ff', 2) + rect(cx+14, y-528, 32, 74, '#8fb3d9') + ''.join(rect(cx-46, y-518+i*14, 92, 3, '#6b8db5') for i in range(5))
def skyline():
    s = ''
    x = 0
    while x < SKY_W-60:
        w = R.randint(70, 130); s += block(x, w, R.randint(130, 290), R.choice(('#0f1728', '#121b2e', '#0d1423')), .16); x += w+R.randint(0, 50)
    s += merdeka(330) + block(520, 90, 370, '#1a2540', .35, '#ff9d4d') + block(640, 70, 300) + petronas(1000) + block(1190, 100, 390, '#1c2741', .4) + block(1300, 80, 320, '#18223a', .3, '#58c7d8')
    s += exchange(1560) + block(1680, 110, 330, '#1a2540', .35) + block(1840, 80, 410, '#17213a', .3, '#e85a6a') + kltower(2150) + block(2300, 120, 300, '#1c2741', .4) + block(2450, 70, 380, '#17213a', .35)
    s += petronas(2860) + block(3040, 100, 350, '#1a2540', .35, '#58c7d8') + block(3190, 90, 290) + block(3330, 120, 400, '#1c2741', .4)
    return svg(SKY_W, SKY_H, s)

# ---------- pokok (satah menegak) 56 m x 9 m @ 40 px/m ----------
TREE_M, TREE_HM, TREE_P = 56, 9, 40
def trees():
    W, H = TREE_M*TREE_P, TREE_HM*TREE_P; s = ''
    def blob(cx, cy, r, cols, n):
        o = ''
        for c, f, dy in cols:
            for _ in range(n):
                a = R.random()*6.283; d = R.random()**.5*r*f; rr = r*R.uniform(.16, .3)
                x, y = cx+math.cos(a)*d, cy+dy*r+math.sin(a)*d*.75
                for k in (-W, 0, W):
                    if -80 < x+k < W+80: o += f'<circle cx="{x+k:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{c}"/>'
        return o
    back = (('#08110f', 1, 0), ('#0d1a16', .85, -.08), ('#13241c', .6, -.2))
    front = (('#0b1711', 1, 0), ('#14241b', .85, -.08), ('#1f3522', .62, -.2), ('#324c2b', .4, -.32))
    s += rect(0, H-130, W, 130, '#08110f')
    for i in range(17): s += blob(i*W/17+R.randint(-30, 30), H-R.randint(150, 230), R.randint(75, 115), back, 26)
    for i in range(20): s += blob(i*W/20+R.randint(-25, 25), H-R.randint(60, 115), R.randint(60, 85), front, 26)
    return svg(W, H, s)

# ---------- tepi jalan: bebendul, penghadang, rel 56 m x 1.4 m @ 90 ----------
SIDE_M, SIDE_HM, SIDE_P = 56, 1.4, 90
def side():
    W, H = SIDE_M*SIDE_P, SIDE_HM*SIDE_P; s = ''
    for i in range(28): s += rect(i*180+20, H-95, 12, 80, '#59657a')
    s += rect(0, H-92, W, 30, '#8c99b0') + rect(0, H-82, W, 9, '#5f6c84') + rect(0, H-92, W, 5, '#c5d0e2')
    for i in range(12):
        x = i*160+900; c = ('#c8202a', '#e6ebf2')[i % 2]; d = ('#8a121b', '#a5b0c2')[i % 2]
        s += fill(f'{x},{H-14}* {x+12},{H-84}* {x+140},{H-84}* {x+152},{H-14}*', c, 3) + rect(x+4, H-34, 144, 18, d) + rect(x+22, H-76, 108, 8, '#fff', 3, .35)
    for i in range(56): s += rect(i*90, H-17, 90, 17, ('#d9dee6', '#15181e')[i % 2])
    return svg(W, H, s)

# ---------- lampu jalan 28 m x 8 m @ 60 ----------
LAMP_M, LAMP_HM, LAMP_P = 28, 8, 60
def lamps():
    W, H = LAMP_M*LAMP_P, LAMP_HM*LAMP_P; x = W/2; s = ''
    s += rect(x-5, 60, 10, H-60, '#8a97ad') + rect(x+1, 60, 4, H-60, '#4e5a70')
    s += line(f'{x},{70} {x+14},{38} {x+60},{26} {x+100},{30}', '#8a97ad', 8) + line(f'{x},{70} {x-14},{38} {x-60},{26} {x-100},{30}', '#8a97ad', 8)
    for k in (1, -1): s += rect(x+k*112-26, 24, 52, 11, '#c3cde0', 5) + rect(x+k*112-20, 32, 40, 7, '#fffbe8', 3)
    return svg(W, H, s)
LAMP_HEADS = [(LAMP_M/2+112/60, LAMP_HM-36/60), (LAMP_M/2-112/60, LAMP_HM-36/60)]

# ---------- kedai mamak 18 m x 5.4 m @ 110 ----------
SHOP_M, SHOP_HM, SHOP_P = 18, 5.4, 110
LED = (790, 196, 470, 58)   # kotak papan LED dalam tekstur
def shop():
    W, H = SHOP_M*SHOP_P, int(SHOP_HM*SHOP_P); s = ''
    s += rect(0, 120, W, H-120, '#e9ead9')                                       # dinding dalam
    for x in range(0, W, 44): s += rect(x, 380, 1.5, H-380, '#b9c4b8')
    for y in range(380, H, 36): s += rect(0, y, W, 1.5, '#b9c4b8')
    s += rect(0, 372, W, 9, '#1d8f86') + rect(0, 172, W, 34, '#7f8b92', 0, .55)
    # menu bergambar
    for i, (t, p, c) in enumerate((('ROTI CANAI', 'RM1.80', '#d8902f'), ('NASI KANDAR', 'RM8.00', '#b5432a'), ('MEE GORENG', 'RM6.50', '#c96a1e'), ('TEH TARIK', 'RM2.20', '#a8693a'), ('MAGGI TOM YAM', 'RM7.00', '#c23a2b'))):
        x = 60+i*142
        s += rect(x, 262, 128, 96, '#17332f', 4, 1, 2) + ell(x+64, 298, 36, 22, '#f3efe2', 0, 1.5) + ell(x+64, 296, 25, 13, c) + ell(x+58, 292, 9, 4, '#ffd98a')
        s += text(x+64, 335, t, 13, '#fff') + text(x+64, 351, p, 13, '#ffd34d')
    # kaunter + tukang teh tarik (peralatan)
    s += rect(40, 420, 520, 174, '#aebac6', 0, 1, 3) + rect(40, 420, 520, 16, '#e3eaf0') + rect(60, 460, 480, 60, '#8d9aa8') + rect(60, 466, 480, 8, '#dfe7ee')
    s += rect(80, 372, 90, 48, '#c5ced8', 6, 1, 2) + rect(190, 345, 60, 75, '#d7dee5', 8, 1, 2) + rect(204, 330, 32, 16, '#8d9aa8', 0, 1, 2) + rect(290, 356, 230, 64, '#cfe4ea', 4, .75, 2)
    for i in range(6): s += ell(312+i*36, 408, 15, 9, ('#d8902f', '#b5432a', '#8a5a2a')[i % 3], 0, 1.5)
    # peti minuman
    for k, (x, c) in enumerate(((610, '#b01824'), (1420, '#1d5fa8'))):
        s += rect(x, 256, 150, 338, c, 6, 1, 3) + rect(x+12, 296, 126, 262, '#eaf6ff', 0, 1, 2) + text(x+75, 285, ('SEJUK', 'AIS BATU')[k], 24, '#fff')
        for r in range(5):
            s += rect(x+12, 340+r*52, 126, 5, '#8d9aa8')
            for q in range(7): s += rect(x+17+q*17, 310+r*52, 12, 30, ('#e23b3b', '#f2a324', '#2f9e58', '#2c6fd1', '#7c3fb0')[(q+r*2) % 5], 3) + rect(x+19+q*17, 313+r*52, 3, 20, '#fff', 1, .6)
    # TV
    s += rect(1120, 268, 200, 112, '#0b0e14', 5, 1, 3) + rect(1128, 276, 184, 96, '#2f9e4a') + rect(1219, 276, 2, 96, '#fff', 0, .8) + ell(1220, 324, 20, 18, 'none', 0, 2, '#ffffff')
    for i in range(9): s += ell(1140+i*20, 292+(i*37) % 70, 3, 5, ('#ffe14d', '#e23b3b')[i % 2])
    # meja + kerusi
    for x in (840, 1130, 1640, 1840):
        s += rect(x, 480, 130, 10, '#e4e9ee', 2, 1, 2) + rect(x+58, 490, 12, 100, '#8d9aa8') + rect(x+22, 456, 14, 24, '#c98242', 2, 1, 1.5) + rect(x+80, 452, 14, 28, '#d9e8f0', 2, 1, 1.5)
        for k in (-44, 138): s += rect(x+k, 440, 38, 60, '#d5202c', 6, 1, 2) + rect(x+k, 500, 38, 9, '#8a121b') + rect(x+k+2, 508, 5, 84, '#8a121b') + rect(x+k+31, 508, 5, 84, '#8a121b')
    for x in (0, 590, 1385, 1600): s += rect(x, 150, 16, H-150, '#5b6878', 0, 1, 2)
    # bumbung + tiub lampu
    s += rect(0, 150, W, 26, '#39434f') + rect(0, 176, W, 5, '#11151c')
    for i in range(7): s += rect(60+i*290, 181, 200, 9, '#ffffff', 4) 
    # papan tanda
    s += rect(0, 20, W, 134, '#f4ead2', 0, 1, 4) + rect(0, 26, W, 26, '#e8711c') + rect(0, 56, W, 10, '#f2b21d') + rect(0, 124, W, 26, '#12867d')
    s += rect(0, 20, W, 5, '#fffbe8')
    s += ell(110, 88, 92, 82, '#12867d', 0, 6) + ell(110, 88, 80, 70, '#f4ead2') + rect(76, 66, 58, 58, '#a8693a', 6, 1, 4) + rect(76, 60, 58, 20, '#fff3dc', 8, 1, 4) + line('134,78 156,82 152,106 134,110', INK, 7)
    s += text(560, 118, 'MAMAK MAJU', 74, '#b01824', 'middle', 900, 'textLength="560" lengthAdjust="spacingAndGlyphs" stroke="#fff" stroke-width="7" paint-order="stroke"')
    s += text(1130, 112, 'BUKA 24 JAM', 50, '#12867d', 'middle', 900) + text(1640, 118, 'MAMAK MAJU', 74, '#b01824', 'middle', 900, 'textLength="500" lengthAdjust="spacingAndGlyphs"')
    s += rect(LED[0]-8, LED[1]-8, LED[2]+16, LED[3]+16, '#11151c', 4, 1, 3) + rect(*LED, '#050608')
    return svg(W, H, s)

# ---------- mamat bersandar (300 x 760) ----------
def mamat():
    SK, SK2 = '#b9805a', '#8a583c'; H1, H2, H3 = '#f1e7d2', '#d3c5a8', '#a99a7d'; J1, J2 = '#28324a', '#182033'
    s = fill('118,420* 200,424* 204,520 176,610 150,690* 112,682* 124,600 116,510', J2, 4)                      # kaki belakang
    s += fill('112,676* 154,684* 160,706 204,724 208,738* 110,738*', '#e9edf2', 4) + line('112,732 206,733', '#d5202c', 5)
    s += fill('92,414* 188,424* 180,500 128,590 78,694* 36,684* 58,590 78,500', J1, 4) + line('140,440 118,540 70,650', '#41506e', 4) + fill('150,430* 186,428* 178,498 130,586 116,600* 150,510', J2)
    s += fill('38,678* 82,690* 78,712 30,738* -6,738* -4,724 24,706', '#e9edf2', 4) + line('-2,733 32,733', '#d5202c', 5)
    s = f'<g transform="translate(40 0)">{s}</g>'
    s += fill('108,190 150,172 214,172 258,196 268,262 262,350 250,438* 122,434* 112,350 100,262', H1, 4.5)      # badan hoodie
    s += fill('214,176 258,196 268,262 262,350 250,438* 206,438* 222,350 226,262', H2)
    s += fill('122,410* 251,414* 250,440* 122,436*', H3, 3)
    s += fill('134,344* 226,346* 240,404* 122,402*', H2, 3)                                                      # poket
    s += fill('108,192 88,226 76,290 88,344 132,390* 150,362* 124,326 122,284 134,236', H1, 4.5) + line('90,300 104,310 122,300', H3, 3)
    s += fill('258,196 280,232 290,296 276,350 232,392* 214,364* 244,326 246,284 236,236', H2, 4.5) + line('276,306 260,314 246,304', H3, 3)
    s += fill('136,184* 150,164 214,164 230,184* 206,214 182,222 158,214', H2, 4) + line('170,216 168,268', '#fff', 4) + line('196,216 200,262', '#fff', 4)
    s += fill('158,140* 206,140* 208,182 182,200 158,182', SK2, 3)                                                # leher
    s += fill('146,84* 218,84* 218,128 206,152 182,166 160,154 148,130', SK, 4) + fill('196,86* 218,86* 218,128 206,152 182,166* 198,130', SK2)
    s += fill('143,86* 219,86* 218,104 180,112 146,106', SK2, 0, INK, .9)
    s += line('166,140 178,143 190,139', INK, 3) + line('180,116 176,128 183,130', SK2, 3)
    s += fill('214,88* 224,84 226,112 218,120*', '#14181f') 
    s += fill('142,92* 144,56 166,34 196,32 220,50 226,90* 190,82', '#161b25', 4) + fill('142,92* 190,80 200,88* 170,96 118,108 108,102', '#232b3a', 4) + line('166,40 160,60 158,80', '#3b465a', 4)
    return svg(340, 760, f'<g transform="translate(16 4)">{s}</g>')
