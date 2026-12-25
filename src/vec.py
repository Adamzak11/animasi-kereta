"""Mini 'pen tool': titik -> path SVG licin. Tambah '*' pada titik untuk bucu tajam."""
import re

def pts(s):
    out = []
    for m in re.finditer(r'(-?[\d.]+),(-?[\d.]+)(\*?)', s):
        out.append((float(m[1]), float(m[2]), bool(m[3])))
    return out

def path(s, closed=True, k=1/6):
    P = pts(s); n = len(P); d = f'M{P[0][0]:.1f} {P[0][1]:.1f}'
    rng = n if closed else n-1
    for i in range(rng):
        p1, p2 = P[i], P[(i+1) % n]
        p0 = P[i-1] if (closed or i > 0) else p1
        p3 = P[(i+2) % n] if (closed or i+2 < n) else p2
        c1 = p1 if p1[2] else (p1[0]+(p2[0]-p0[0])*k, p1[1]+(p2[1]-p0[1])*k)
        c2 = p2 if p2[2] else (p2[0]-(p3[0]-p1[0])*k, p2[1]-(p3[1]-p1[1])*k)
        # hadkan tangent supaya segmen pendek tak terlajak
        L = ((p2[0]-p1[0])**2+(p2[1]-p1[1])**2)**.5
        def lim(c, p):
            dx, dy = c[0]-p[0], c[1]-p[1]; l = (dx*dx+dy*dy)**.5
            f = min(1, .42*L/l) if l > 0 else 1
            return p[0]+dx*f, p[1]+dy*f
        c1, c2 = lim(c1, p1), lim(c2, p2)
        d += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d+('Z' if closed else '')

INK = '#0b0e14'
def fill(s, c, sw=0, ink=INK, op=1, extra=''):
    st = f' stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"' if sw else ''
    return f'<path d="{path(s)}" fill="{c}" opacity="{op}"{st} {extra}/>'
def line(s, c=INK, w=2.2, op=1, extra=''):
    return f'<path d="{path(s, False)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}" {extra}/>'
def ell(cx, cy, rx, ry, c, rot=0, sw=0, ink=INK, op=1, extra=''):
    st = f' stroke="{ink}" stroke-width="{sw}"' if sw else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{op}" transform="rotate({rot} {cx} {cy})"{st} {extra}/>'
def clip(i, s, inner):
    return f'<clipPath id="{i}"><path d="{path(s)}"/></clipPath><g clip-path="url(#{i})">{inner}</g>'
def svg(w, h, body, defs=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'
