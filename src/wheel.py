"""Rim gelap 2D: bulatan r=250 dalam tekstur 512."""
import math
from vec import *
P = lambda r, a: '%.1f,%.1f*' % (256+r*math.cos(math.radians(a)), 256+r*math.sin(math.radians(a)))
def base():
    """bahagian yang tidak berpusing: lubang gelap, cakera, kaliper"""
    s = ell(256, 256, 250, 250, '#0a0a0c')+ell(256, 256, 238, 238, 'none', 0, 12, '#4a4d53')+ell(256, 256, 150, 150, '#17181b')
    return svg(512, 512, s+fill(' '.join(P(r, a) for r, a in ((80, 20), (170, 5), (170, 45), (90, 60))), '#a81d27'))
def rim():
    s = ''
    for i in range(10):
        a = i*36; s += fill(' '.join(P(r, a+d) for r, d in ((50, -15), (232, -7), (234, 7), (50, 15))), '#2e3035', 4)+fill(' '.join(P(r, a+d) for r, d in ((60, -10), (228, -6), (228, -2), (60, -3))), '#50545c')
    return svg(512, 512, s+ell(256, 256, 60, 60, '#232529', 0, 4)+ell(256, 256, 26, 26, '#70747c'))
