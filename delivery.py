"""Assemble a local, explicitly enumerated physical delivery. Never include model decks."""
import csv
import hashlib
import json
from pathlib import Path
import tarfile
import xml.etree.ElementTree as ET
from design import ROOT, TOP, design

BUILD=ROOT/'build'
PHY=BUILD/'physical'
REPORTS=BUILD/'reports'


def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def check_physical():
    if (PHY/'core.spice').read_text()!=design().cell().spice(): raise ValueError('Outdated layout source')
    result={}
    for key,expected in [('drc',629),('ant',28)]:
        errors=ET.parse(PHY/(key+'.lyrdb')).findall('.//item')
        if errors or f'{expected} rules executed, 0 failed' not in (PHY/(key+'.log')).read_text():
            raise ValueError(key)
        result[key+'_rules']=expected
    if 'Congratulations! Netlists match' not in (PHY/'lvs.log').read_text(): raise ValueError('LVS')
    result['lvs']='match'
    erc=ET.parse(PHY/'lvs.erc.lyrdb').findall('.//item')
    if len(erc)!=9 or any(r.findtext('category')!='erc_nTap_to_ground' for r in erc):
        raise ValueError('Review changed ERC results')
    result['erc_nTap_to_ground']=len(erc)
    result['netlist_sha256']=digest(PHY/'core.spice')
    result['gds_sha256']=digest(PHY/'core.gds')
    return result


def tables():
    rows=[line.split() for line in (BUILD/'pvt/tt_tt_tt/trim/data').read_text().splitlines()]
    if [float(r[0]) for r in rows]!=list(range(32)): raise ValueError('Trim codes')
    (REPORTS/'trim.csv').write_text('code,vref_V\n'+''.join(f'{i},{r[2]}\n' for i,r in enumerate(rows)))
    (BUILD/'tt_mv.hex').write_text(''.join(f'{round(float(r[2])*1000):04x}\n' for r in rows))


def package():
    tables()
    meta=check_physical()
    (REPORTS/'physical.json').write_text(json.dumps(meta,indent=2)+'\n')
    for name in ('connectivity.csv','reduced.csv'):
        (REPORTS/name).write_text((PHY/name).read_text())
    for name,n in zip('pvt ac tran mc mc_1001 mc_start mixed post reduction stress'.split(),
                      [135,270,180,128,128,24,20,15,5,6],strict=True):
        with (REPORTS/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        if len(rows)!=n or any(r['failures'] for r in rows): raise ValueError(name)
    for name in ('connectivity','reduced'):
        with (REPORTS/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        if len(rows)!=5 or any(r['devices']!='104' or r['nets']!='65' for r in rows): raise ValueError(name)
    if (BUILD/'tt_mv.hex').read_bytes()!=(ROOT/'models/tt_mv.hex').read_bytes():
        raise ValueError('Review updated trim table')
    paths=[PHY/name for name in ('core.gds','core.spice','core.cdl','ports.json','placement.json',
                                  TOP+'.lib',TOP+'.lef','drc.lyrdb','ant.lyrdb','lvs.erc.lyrdb','lvs.lvsdb')]
    paths+=[PHY/(c+suffix) for c in ('typ','cbest','cworst','rcbest','rcworst')
            for suffix in ('.spice','.reduced.spice')]
    paths += [REPORTS/(name+'.csv') for name in 'pvt ac tran mc mc_1001 mc_start mixed post reduction stress connectivity reduced trim'.split()]
    paths.append(REPORTS/'physical.json')
    manifest=BUILD/'SHA256SUMS'
    manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(BUILD)}\n' for p in paths))
    path=BUILD/(TOP+'-'+(ROOT/'VERSION').read_text().strip()+'-internal.tar.gz')
    with tarfile.open(path,'w:gz') as tar:
        for p in [*paths,manifest]: tar.add(p,arcname=str(p.relative_to(BUILD)))
    with tarfile.open(path) as tar:
        for p in paths:
            if tar.extractfile(str(p.relative_to(BUILD))).read()!=p.read_bytes(): raise ValueError(p)
    print(path.name,digest(path))


if __name__=='__main__': package()
