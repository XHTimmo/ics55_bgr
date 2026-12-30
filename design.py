"""Kuijk feedback bandgap. All dimensions are in drawn micrometres."""
from pathlib import Path
from analoglib import Params
from circuit import Circuit

ROOT = Path(__file__).resolve().parent
TOP = 'ics55_bgr'
PORTS = 'vdd g vref t0 t1 t2 t3 t4'


def design(pt=20.02, feed=21, top=6, base=43, unit=34, bias=110, width=9, length=3,
           copies=4, load=3, drive=7, cap=30, caps=4, n=8, scale=1.8, nw=10, nl=8):
    c = Circuit(TOP, PORTS)
    c.use('bias', 'pmos_mirror', 'bp tail vdd vdd', Params(wp_um=4, length_um=4, mirror_ratio=2))
    c.string('bias', 'bp', 'g', 'g', 5, bias)
    for i in range(load):
        c.add(f'load{i}', 'vref bp vdd vdd', 'pmod3p3_lp', 'w=4u', 'l=4u', 'nf=1', 'mr=1')
    for i in range(copies):
        c.use(f'dp{i}', 'pmos_diffpair', 'bank single diode amp tail vdd', Params(wp_um=width, length_um=length))
        c.use(f'nm{i}', 'nmos_mirror', 'diode amp g g', Params(wn_um=nw, length_um=nl))
    for i in range(drive):
        c.add(f'pull{i}', 'vref amp g g', 'nmod3p3_lp', f'w={nw}u', f'l={nl}u', 'nf=1', 'mr=1')
    c.add('wake', 'kick bp vdd vdd', 'pmod3p3_lp', 'w=1u', 'l=4u', 'nf=1', 'mr=1')
    c.add('sense', 'kick vref g g', 'nmod3p3_lp', 'w=1u', 'l=2u', 'nf=1', 'mr=1')
    c.add('start', 'amp kick g g', 'nmod3p3_lp', 'w=0.5u', 'l=8u', 'nf=1', 'mr=1')
    c.use('pair', 'ptat_core', 'single emit g', Params(pnp_ratio=n))
    def scaled(x):
        return round(x*scale*200)/200
    c.string('feed', 'vref', 'mid', 'g', 1, scaled(feed))
    c.string('one', 'mid', 'single', 'g', top, scaled(20))
    c.string('many', 'mid', 'bank', 'g', top, scaled(20))
    c.string('ptat', 'bank', 'emit', 'g', 1, scaled(pt))
    c.string('base', 'mid', 'trim4', 'g', 4, scaled(base))
    for i in range(5):
        a, b = f'trim{i}', f'trim{i-1}' if i else 'g'
        c.string(f'code{i}', a, b, 'g', 1 << i, scaled(unit))
        c.add(f'sw{i}', f'{a} t{i} {b} g', 'nmod3p3_lp', 'w=4u', 'l=0.5u', 'nf=1', 'mr=1')
    for i in range(caps):
        c.add(f'comp{i}', 'amp vref g', 'mom_3t', f'lf={cap}u', 'nf=80', 'bm=1', 'tm=3', 'mr=1', 'shielding=0')
    return c


if __name__ == '__main__':
    design().write(ROOT / 'views')
