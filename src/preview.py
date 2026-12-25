import sys, subprocess, wheel, car_front, car_rear
from vec import *
out = sys.argv[1]; a = []; rim = wheel.rim().split('</defs>')[1][:-6]
for n, c in (('front', car_front), ('rear', car_rear)):
    w = ''
    for v in c.WHEELS.values():
        x, y, p, q, r = v['tyre']; dx, dy = v['tread']; w += ell(x+dx, y+dy, p, q, '#1b1c1e', r)+fill(f'{x+dx},{y-q}* {x},{y-q}* {x},{y+q}* {x+dx},{y+q}*', '#1b1c1e')+ell(x, y, p, q, '#3a3b3e', r)+ell(x, y, p*.93, q*.96, '#2c2d30', r)
        x, y, p, q, r = v['rim']; w += f'<g transform="translate({x} {y}) rotate({r}) scale({p/250} {q/250}) translate(-256 -256)">{rim}</g>'
    open(f'{out}/{n}.svg', 'w').write(svg(*c.SIZE, f'<rect width="{c.SIZE[0]}" height="{c.SIZE[1]}" fill="#2a3038"/>'+c.under()+w+c.body())); a += [f'{out}/{n}.svg', f'{out}/{n}.png', '.9' if n == 'front' else '.7']
subprocess.run(['node', 'render_svg.js']+a, check=True)
