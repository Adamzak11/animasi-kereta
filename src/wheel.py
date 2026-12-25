"""Rim R35 gaya 10 jejari kembar 'Y'. Dilukis dalam bulatan r=250 (tekstur 512) - diputar & di-affine masa render."""
import math
from vec import *
def rim():
    def P(r, a): return 256+r*math.cos(math.radians(a)), 256+r*math.sin(math.radians(a))
    def poly(L): return ' '.join('%.1f,%.1f*' % P(r, a) for r, a in L)
    s = ell(256, 256, 250, 250, '#0b0d12') + ell(256, 256, 244, 244, 'none', 0, 7, '#8b97ab') + ell(256, 256, 232, 232, 'none', 0, 3, '#343c4b')
    s += ell(256, 256, 165, 165, '#2b313c') + ell(256, 256, 165, 165, 'none', 0, 4, '#4b5565') + ell(256, 256, 95, 95, '#171b23')  # cakera brek
    for i in range(10):
        a = i*36
        s += fill(poly([(48, a-13), (120, a-6), (234, a-12), (238, a-6), (140, a+0), (238, a+7), (234, a+13), (118, a+7), (48, a+13)]), '#3b4453', 3)
        s += fill(poly([(60, a-7), (125, a-4), (234, a-11.5), (236, a-8.5), (135, a-1)]), '#c3cddb')
        s += fill(poly([(140, a+1.5), (237, a+7.5), (235, a+10), (128, a+4)]), '#8492a8')
    s += ell(256, 256, 58, 58, '#262c37', 0, 3) + ell(256, 256, 30, 30, '#8b97ab', 0, 2)
    s += ''.join(ell(round(P(43, a)[0], 1), round(P(43, a)[1], 1), 6, 6, '#0b0d12') for a in range(18, 378, 72))
    return svg(512, 512, s)
