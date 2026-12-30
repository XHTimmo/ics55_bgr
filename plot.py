"""Render a dependency-free temperature envelope and trim chart from measured data."""
from pathlib import Path
import csv

root=Path(__file__).resolve().parent/'build'
reports=root/'reports'
with (reports/'pvt.csv').open() as f: cases=list(csv.DictReader(f))
curves=[]
for case in cases:
    data=root/'pvt'/case['corner']/case['vdd']/'data'
    curves.append([(float(s.split()[0]),float(s.split()[2])*1000) for s in data.read_text().splitlines()])
with (reports/'trim.csv').open() as f: trim=[(int(r['code']),float(r['vref_V'])*1000) for r in csv.DictReader(f)]
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 350">',
     '<rect width="1000" height="350" rx="16" fill="#111d30"/>',
     '<g font-family="sans-serif" fill="#e3ecfa" font-size="13">']
for origin,title,x0,x1,y0,y1,ticks,steps,unit in [
        (75,'Calibrated VREF  /  135 sweeps',-40,125,1194,1212,[-40,0,40,80,125],6,'Temperature (°C)'),
        (568,'Trim transfer  /  TT, 27 °C, 3.3 V',0,31,1160,1280,[0,8,16,23,31],30,'Trim code')]:
    def px(x):return origin+(x-x0)/(x1-x0)*385
    def py(y):return 270-(y-y0)/(y1-y0)*198
    def points(series):return ' '.join(f'{px(x):.1f},{py(y):.1f}' for x,y in series)
    svg.append(f'<text x="{origin}" y="36" font-size="19" font-weight="bold">{title}</text>')
    for y in range(y0,y1+1,steps):
        svg.append(f'<path d="M{origin} {py(y)}h385" stroke="#36475d"/><text x="{origin-8}" y="{py(y)+4}" text-anchor="end">{y}</text>')
    for x in ticks:svg.append(f'<text x="{px(x)}" y="290" text-anchor="middle">{x}</text>')
    svg.append(f'<text x="{origin-52}" y="57">mV</text><text x="{origin+193}" y="324" text-anchor="middle">{unit}</text>')
    if x0<0:
        upper=[max(col) for col in zip(*curves)]
        lower=[min(col) for col in zip(*curves)]
        svg.append(f'<polygon points="{points(upper+lower[::-1])}" fill="#2bc4c9" fill-opacity="0.46"/>')
        line=curves[next(i for i,r in enumerate(cases) if r['corner']=='tt_tt_tt' and r['vdd']=='3.3')]
    else:
        line=trim
        for x,y in line:svg.append(f'<circle cx="{px(x)}" cy="{py(y)}" r="2.5" fill="#38d2d6"/>')
    svg.append(f'<polyline points="{points(line)}" fill="none" stroke="#f9c65d" stroke-width="2.5"/>')
    svg.append(f'<path d="M{origin} {py(1200)}h385" stroke="#e6f3ff" stroke-dasharray="4 5"/>')
svg.append('</g></svg>')
(reports/'summary.svg').write_text('\n'.join(svg)+'\n')
