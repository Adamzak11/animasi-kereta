import sys, subprocess, wheel, car_front, car_rear
from vec import *
out = sys.argv[1]; a = []
open(out+'/rim.svg', 'w').write(wheel.rim()); a += [out+'/rim.svg', out+'/rim.png', '1']
rim = wheel.rim().split('</defs>')[1][:-6]
for n, c in (('front', car_front), ('rear', car_rear)):
    w = ''
    for v in c.WHEELS.values():
        x, y, p, q, r = v['tyre']; dx, dy = v['tread']; w += ell(x+dx, y+dy, p, q, '#050608', r)+ell(x, y, p, q, '#14171d', r)
        x, y, p, q, r = v['rim']; w += f'<g transform="translate({x} {y}) rotate({r}) scale({p/250} {q/250}) translate(-256 -256)">{rim}</g>'
    open(f'{out}/{n}.svg', 'w').write(svg(1920, 1080, '<rect width="1920" height="1080" fill="#28344a"/>'+c.under()+w+c.body())); a += [f'{out}/{n}.svg', f'{out}/{n}.png', '1']
subprocess.run(['node', 'render_svg.js']+a, check=True)
