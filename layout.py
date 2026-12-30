"""Initial matched placement and routing for the eight-terminal BGR."""
from collections import defaultdict
from design import design, ROOT
from physical import Macro


def build():
    c = design()
    m = Macro(c, 348000, 173000)
    x = 4000
    for prefix in ('Xbias', 'Xload', 'Xdp', 'Xnm', 'Xpull', 'Xsw', 'Xwake', 'Xsense', 'Xstart'):
        group = [d for d in c.parts if d.name.startswith(prefix)]
        if prefix in ('Xdp','Xnm'):
            group = [group[i] for i in (0,1,3,2,5,4,6,7)]
        for d in group:
            x=m.mos(d,x)
    print('MOS row end', x)
    m.pnp9([d for d in c.parts if d.model.startswith('vpnp')], x+2200, 21300)
    x=3000
    for d in c.parts:
        if d.model=='mom_3t': x=m.mom(d,x)
    groups=defaultdict(list)
    for d in c.parts:
        if d.model.startswith('re_'): groups[d.name.rsplit('_',1)[0]].append(d)
    one,many=groups.pop('XRone'),groups.pop('XRmany')
    strings=[one[:3],many[:3],many[3:],one[3:]] + list(groups.values())
    x=4500
    for group in strings:
        x=m.string(group,x,57500)
    m.guard(54800)
    m.save(ROOT/'build/physical',bus_y=39000)


if __name__=='__main__': build()
