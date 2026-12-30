"""ICS55 simulation harness. All model adaptations stay under build/."""
import os
from math import isfinite
from pathlib import Path
import re
import subprocess
from design import ROOT, TOP, design

BUILD = ROOT / 'build'
LIB = Path(os.environ['MODEL']).resolve()
NG = os.environ.get('NGSPICE', 'ngspice')


def mom_adapter():
    # Based on the numerical conditioning method in ics55_ecos_por/map_rc.py.
    text = (LIB.parent/'mom/mom.ckt').read_text()
    block = text[text.index('.subckt mom_3t'):text.index('.ends mom_3t')]
    def scale(match):
        tag, a, b, value = match.groups()
        return (f'E{tag} d{tag} 0 {b} {a} 1\nC{tag} d{tag} 0 1p\n'
                f'B{tag} {a} {b} I={{i(E{tag})*1e12*({value})}}')
    block, count = re.subn(r"(?m)^c(\w+) (\w+) (\w+) '([^']+)'", scale, block)
    if count != 3:
        raise ValueError('Unsupported MOM model')
    return (block+'.ends mom_3t\n').replace('mom_3t', 'bgr_mom')


def run(name, cmd='dc temp -40 125 5', voltage=3.3, temp=27, code=16, corner='tt',
        deck=None, ramp=None, cl=1, load=0, probes=None, extra='', **kwargs):
    path = BUILD / name
    path.mkdir(exist_ok=True, parents=True)
    (path/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\nsetseed 7781\n')
    if deck is None:
        deck = design(**kwargs).cell().spice()
    if probes is None:
        probes = 'v(rail) v(ref) i(vd) v(xd.single) v(xd.bank) v(xd.mid) v(xd.amp)'
    mos, bjt, res, mom = [corner]*4 if isinstance(corner, str) else corner
    supply = ramp or f'{voltage} ac 1'
    lines = ['ICS55 BGR'] + [f".lib '{LIB}' {c}_{k}" for c,k in zip((mos,bjt,res,mom),('mos','bjt','res','mom'))]
    lines += [mom_adapter(), deck.replace('mom_3t','bgr_mom'), f'.temp {temp}',
              '.options method=gear reltol=1e-5 abstol=1e-13', f'Vd rail 0 {supply}',
              f'Cl ref 0 {cl}p', f'Iload ref 0 {load}n', extra]
    if code is None:
        pins = 't0 t1 t2 t3 t4'
        lines.append('Vcode code 0 0')
        for bit in range(5):
            lines.append(f'B{bit} t{bit} 0 v=v(rail)*(floor(v(code)/{2**bit})-2*floor(v(code)/{2**(bit+1)}))')
    else:
        if not 0 <= code <= 31: raise ValueError(code)
        pins = ' '.join('rail' if code & (1 << bit) else '0' for bit in range(5))
    lines += [f'Xd rail 0 ref {pins} {TOP}', '.control', 'set wr_singlescale', 'set numdgt=12',
              cmd, 'wrdata data '+probes, 'quit', '.endc', '.end']
    (path/'test.cir').write_text('\n'.join(lines)+'\n')
    data = path/'data'
    data.unlink(missing_ok=True)
    with (path/'log').open('w') as log:
        result = subprocess.run([NG,'-b','test.cir'],cwd=path,stdout=log,stderr=subprocess.STDOUT,timeout=180)
    text = (path/'log').read_text(errors='replace').lower()
    if result.returncode or not data.exists() or any(s in text for s in ('error:', 'simulation(s) aborted', 'timestep too small')):
        raise RuntimeError(path/'log')
    rows = [tuple(map(float, line.split())) for line in data.read_text().splitlines()]
    if not rows or not all(isfinite(v) for row in rows for v in row):
        raise ValueError(data)
    return rows
