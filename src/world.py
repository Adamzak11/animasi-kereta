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
def layar(cx):
    y = SKY_H; s = fill(f'{cx-58},{y}* {cx-46},{y-330} {cx-30},{y-560} {cx-22},{y-640}* {cx+2},{y-560} {cx+30},{y-440}* {cx+34},{y}*', '#6b6e75') + fill(f'{cx-20},{y-630}* {cx+2},{y-560} {cx+30},{y-440}* {cx-14},{y-440}*', '#c3c7cd')
    s += fill(f'{cx-14},{y-430}* {cx+76},{y-436}* {cx+58},{y-404}* {cx+4},{y-400}*', '#dfe6ea') + rect(cx-14, y-396, 88, 396, '#33363d') + windows(cx-10, y-388, 80, 380, 13, 17, .75, ('#ffe9bd', '#fff6dc'))
    s += ''.join(line(f'{cx-54+i*1.6},{y-40-i*46} {cx-16},{y-40-i*46}', '#3e4148', 3) for i in range(9)); BEACONS.append((cx-22, y-644)); return s
def skyline():
    s = ''
    x = 0
    while x < SKY_W-60:
        w = R.randint(70, 130); s += block(x, w, R.randint(130, 290), R.choice(('#0f1728', '#121b2e', '#0d1423')), .16); x += w+R.randint(0, 50)
    s += merdeka(330) + block(520, 90, 370, '#1a2540', .35, '#ff9d4d') + block(640, 70, 300) + petronas(1000) + block(1190, 100, 390, '#1c2741', .4) + block(1300, 80, 320, '#18223a', .3, '#58c7d8')
    s += layar(1290) + exchange(1560) + block(1680, 110, 330, '#1a2540', .35) + block(1840, 80, 410, '#17213a', .3, '#e85a6a') + kltower(2150) + block(2300, 120, 300, '#1c2741', .4) + block(2450, 70, 380, '#17213a', .35)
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

# ---------- kedai mamak 12 m x 5.4 m @ 110 ----------
SHOP_M, SHOP_HM, SHOP_P = 12, 5.4, 110
LED = (372, 200, 376, 44)   # kotak papan LED dalam tekstur
SHOP_DEFS = """<linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f6f8"/><stop offset=".35" stop-color="#8d939b"/><stop offset="1" stop-color="#5a5f68"/></linearGradient>
<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9efe9"/><stop offset="1" stop-color="#6fa39d"/></linearGradient>
<linearGradient id="or" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb27a"/><stop offset=".45" stop-color="#ef7d2b"/><stop offset="1" stop-color="#a84a12"/></linearGradient>
<linearGradient id="tl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fe3d4"/><stop offset=".45" stop-color="#1f9d8d"/><stop offset="1" stop-color="#0d5a50"/></linearGradient>
<linearGradient id="cr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#f6ecd2"/><stop offset="1" stop-color="#b9aa86"/></linearGradient>"""
def shop():
    W, H = SHOP_M*SHOP_P, int(SHOP_HM*SHOP_P); s = rect(0, 150, W, H-150, 'url(#wl)')
    # cermin kedai
    for x, ww in ((176, 190), (372, 190), (568, 190), (764, 170), (940, 200)):
        s += rect(x, 262, ww, H-262, 'url(#gd)', 0, 1, 3) + rect(x, 262, ww, 12, '#50565f') + fill(f'{x+20},{274}* {x+60},{274}* {x+20},{420}* {x+4},{420}*', '#ffffff', op=.35)
        for i in range(3): s += line(f'{x+30+i*50},292 {x+62+i*50},290', '#ffffff', 6, .9)
    for i, (t, c) in enumerate((('ROTI', '#d8902f'), ('NASI', '#b5432a'), ('MEE', '#c96a1e'), ('TEH', '#a8693a'))):
        x = 384+i*92; s += rect(x, 312, 80, 66, '#14312d', 3, 1, 2) + ell(x+40, 338, 26, 15, '#f3efe2', 0, 1.5) + ell(x+40, 337, 18, 9, c) + text(x+40, 371, t, 14, '#ffd34d')
    # peti minuman
    s += rect(8, 262, 160, 332, '#1c4f8f', 5, 1, 4) + rect(20, 304, 136, 250, '#a9c9e8', 0, 1, 3) + text(88, 293, 'SEJUK', 28, '#ffffff')
    for r in range(5):
        s += rect(20, 346+r*50, 136, 5, '#4a6f98')
        for q in range(8): s += rect(25+q*16.4, 317+r*50, 12, 29, ('#4f83bd', '#e6eef6', '#3a6499', '#c8323a', '#6fa0d0')[(q*2+r) % 5], 2) + rect(27+q*16.4, 320+r*50, 3, 20, '#fff', 1, .6)
    s += rect(168, 156, 10, H-156, '#3a3f47', 0, 1, 2) + rect(938, 156, 10, H-156, '#3a3f47', 0, 1, 2)
    # bawah bumbung
    s += rect(0, 150, W, 14, '#2a2d33') + rect(0, 164, W, 16, '#c9ced6') + rect(0, 180, W, 3, '#50565f')
    for i in range(4): s += rect(40+i*330, 171, 230, 9, '#ffffff', 4, 1, 1.5, '#8b9098')
    # papan tanda berjalur
    s += rect(0, 16, W, 136, '#2a2d33', 0, 1, 4) + rect(0, 20, W, 44, 'url(#or)') + rect(0, 64, W, 46, 'url(#cr)') + rect(0, 110, W, 40, 'url(#tl)')
    s += text(560, 104, 'MAMAK MAJU', 44, '#b01824', 'middle', 900, 'textLength="420" lengthAdjust="spacingAndGlyphs"')
    s += ell(118, 92, 100, 88, '#17181b', 0, 4) + ell(112, 90, 95, 83, '#f6f7f8', 0, 3)
    s += rect(66, 58, 74, 76, '#a8693a', 8, 1, 5) + rect(66, 48, 74, 28, '#fff3dc', 10, 1, 5) + line('142,74 172,80 166,116 142,120', INK, 9) + line('142,74 172,80 166,116 142,120', '#e9dfc9', 3.5) + fill('74,84* 84,84* 84,126* 76,126*', '#d09a66')
    s += line('90,38 84,26 92,14', '#8b9098', 5) + line('114,38 108,26 116,14', '#8b9098', 5)
    s += rect(LED[0]-9, LED[1]-9, LED[2]+18, LED[3]+18, '#2a2d33', 3, 1, 3) + rect(*LED, '#050506')
    s += rect(960, 214, 92, 104, '#e0a82a', 4, 1, 4) + text(1006, 276, 'TAPAU', 25, '#2a2310', 'middle', 900)
    return svg(W, H, s, SHOP_DEFS)

# ---------- mamat bersandar ----------
def mamat():
    SK, SK2 = '#c08a62', '#8f5d40'; H0, H1, H2, H3 = '#f4f5f7', '#d9dce1', '#aeb3bc', '#7c828d'; J0, J1, J2 = '#4a4f59', '#2c2f36', '#17191d'
    o = 2.6; s = ''
    # kaki belakang (lurus)
    s += fill('158,392* 226,388* 240,470 252,560 268,650 276,706* 236,716* 214,630 190,540 168,470', J2, o)
    s += fill('234,712* 278,702* 286,734 316,752 322,768* 236,772*', '#22252b', o) + fill('236,764* 322,760* 322,772* 236,776*', '#f4f5f7', o) + fill('292,742* 312,750 321,761* 296,762*', '#f4f5f7', 1.6)
    # kaki depan (menyilang)
    s += fill('122,386* 200,392* 214,470 218,548 208,620 196,690* 154,684* 156,610 150,540 130,470', J1, o)
    s += fill('138,400* 160,404* 176,480 180,548 172,620 168,684* 156,682* 156,610 150,540 132,470', J0)
    s += line('192,420 200,470 204,520', J2, 3) + line('160,540 186,552 210,544', J2, 3) + line('162,600 184,610 204,602', J2, 2.6) + line('166,660 184,668 198,660', J2, 2.6)
    s += fill('152,682* 200,692* 206,726 240,752 246,768* 152,770*', '#2c2f36', o) + fill('152,760* 246,758* 246,772* 152,774*', '#f4f5f7', o) + fill('216,738* 236,750 245,760* 218,760*', '#f4f5f7', 1.6)
    for i in range(4): s += line(f'{176+i*7},{700+i*10} {200+i*7},{698+i*11}', '#f4f5f7', 3)
    # badan hoodie
    s += fill('62,176 92,154 150,150 180,168 200,220 212,300 214,396* 118,400* 104,330 84,260', H1, o)
    s += fill('66,176* 92,156 118,152* 112,220 122,300 132,396* 118,400* 104,330 84,260', H0) + fill('168,162* 182,170 200,220 212,300 214,396* 190,397* 188,310 180,230', H2)
    s += fill('116,378* 214,374* 215,400* 118,404*', H2, o) + line('130,384 131,400', H3, 2) + line('160,382 161,400', H3, 2) + line('190,380 191,398', H3, 2)
    s += line('108,300 126,318 150,322', H3, 2.6) + line('100,250 120,262', H3, 2.6) + line('196,300 180,316', H3, 2.6)
    s += fill('124,318* 196,314* 208,368* 128,372*', H1, o)
    # lengan
    s += fill('64,176 50,214 46,262 60,306 104,352* 128,330* 104,296 92,262 96,214 92,184', H0, o) + fill('60,240 58,266 70,300 106,340* 104,352* 60,306 47,262*', H2) + line('54,262 70,272 88,264', H3, 2.6) + line('58,282 74,290', H3, 2.4)
    s += fill('180,168 204,196 224,250 228,300 204,356* 184,334* 194,296 186,256 176,214', H2, o) + line('224,268 208,276 194,268', H3, 2.6) + line('226,292 210,298', H3, 2.4)
    s += fill('104,340* 126,326* 136,340 124,356*', SK, o) + fill('186,334* 204,346* 196,360 180,350*', SK2, o)
    # leher, hud, kepala
    s += fill('96,122* 136,118* 142,160 122,176 100,164', SK2, o)
    s += fill('82,150* 98,140 108,160 124,170 140,156 144,136 162,150* 160,176 128,196 96,184', H1, o) + fill('82,150* 96,142 104,168 122,186 110,188 94,182', H0) + line('112,188 116,236', '#ffffff', 3.4) + line('136,188 144,232', '#ffffff', 3.4)
    s += fill('78,66* 140,62* 142,98 134,120 116,136 98,130 84,112 80,92', SK, o) + fill('122,64* 140,62* 142,98 134,120 116,136* 124,110', SK2)
    s += fill('84,110* 98,112 112,106* 122,112 132,106* 132,122 116,137 98,131', '#3a2a20') + line('98,116 108,117 118,114', SK, 3)
    s += line('104,84 100,100 107,102', SK2, 2.4) + fill('78,72* 140,66* 140,84* 112,88 82,90*', '#5b3b29', op=.85)
    s += fill('76,72* 78,42 96,24 122,20 142,34 148,64* 112,64', '#2c2f36', o) + fill('78,68* 82,42 98,26 114,22* 100,44 98,66*', '#50555f') + fill('76,72* 112,62 146,64* 150,72 110,74 62,88 54,82', '#1b1d22', o)
    return svg(340, 790, f'<g transform="translate(2 4)">{s}</g>')

# ---------- tepi jalan 2D: dinding konkrit, penghadang, bebendul ----------
def side():
    W, H = SIDE_M*SIDE_P, int(SIDE_HM*SIDE_P); s = rect(0, H-96, W, 84, '#4b4c4f') + rect(0, H-100, W, 9, '#77797d') + rect(0, H-91, W, 3, '#2b2c2f')
    for i in range(28): s += rect(i*180+60, H-91, 3, 76, '#36373a') + rect(i*180+100, H-70+(i*13) % 24, 40, 8, '#434447')
    for i in range(9):
        x = i*140+900; c, d = (('#b3202a', '#6b1118'), ('#c9ccd0', '#85888d'))[i % 2]
        s += fill(f'{x},{H-12}* {x+10},{H-66}* {x+124},{H-66}* {x+134},{H-12}*', c, 3) + rect(x+3, H-30, 128, 17, d)
    for x in (3000, 3260, 3700): s += rect(x, H-126, 7, 116, '#c9ccd0', 0, 1, 1.5)
    s += rect(0, H-16, W, 16, '#6b6d5a')
    for i in range(28): s += rect(i*180, H-16, 90, 16, '#1b1c1e')
    s += rect(0, H-17, W, 3, '#8d9079')
    return svg(W, H, s)
LAMP_M = 14
def lamps():
    W, H = LAMP_M*LAMP_P, LAMP_HM*LAMP_P; x = W/2-60
    s = rect(x-6, 66, 12, H-66, '#8d929b', 0, 1, 1.5) + rect(x+1, 66, 4, H-66, '#54585f') + line(f'{x},74 {x+6},46 {x+44},32 {x+126},30', INK, 14) + line(f'{x},74 {x+6},46 {x+44},32 {x+126},30', '#7d93ad', 9)
    s += fill(f'{x+92},24* {x+136},26* {x+138},40* {x+96},42*', '#dfe3e8', 2) + rect(x+98, 38, 36, 7, '#ffffff', 2)
    return svg(W, H, s)
LAMP_HEADS = [(LAMP_M/2+56/60, LAMP_HM-42/60)]
