"""Reproducible pre/post-layout BGR screens. Reports remain in build until reviewed."""
import argparse
import cmath
import csv
import math
import os
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from sim import run, BUILD, LIB, design
from mismatch import local_models, draw

MODELS = ('tt','ss','ff')
CORNERS = list(product((*MODELS,'snfp','fnsp'), MODELS, MODELS))
RC = ('typ','cbest','cworst','rcbest','rcworst')
OUT = BUILD/'reports'
NOM = 1.2


def corner(case):
    mos,bjt,res=case
    return mos,bjt,res,res


def label(case): return '_'.join(case)


def calibration(path, **kw):
    rows = run(path+'/trim',code=None,cmd='dc Vcode 0 31 1',**kw)
    if [r[0] for r in rows]!=list(range(32)):
        raise ValueError(path)
    values = [r[2] for r in rows]
    code = min(range(32),key=lambda i:abs(values[i]-NOM))
    return dict(code=code, v0=values[0], v31=values[-1], min_step_mV=1000*min(
        b-a for a,b in zip(values,values[1:])), calibrated=values[code])


def thermal(path, **kw):
    rows=run(path,cmd='dc temp -40 125 5',**kw)
    if [r[0] for r in rows] != list(range(-40,126,5)): raise ValueError(path)
    v=[r[2] for r in rows]
    return v, dict(vmin=min(v),vmax=max(v),tc_ppm=(max(v)-min(v))/165/NOM*1e6,
                   iq_uA=max(-r[3]*1e6 for r in rows))


def limits(row):
    checks = dict(voltage=1.176 <= row['vmin'] <= row['vmax'] <= 1.224,
                  tc=row['tc_ppm']<=50, iq=0<row['iq_uA']<=30,
                  trim=row.get('min_step_mV',1)>0, line=row.get('line_mV_V',0)<=5)
    return ' '.join(k for k,v in checks.items() if not v)


def pvt(case):
    path='pvt/'+label(case)
    cr=corner(case)
    cal=calibration(path,corner=cr)
    data=[thermal(path+'/'+str(v),corner=cr,code=cal['code'],voltage=v) for v in (3,3.3,3.6)]
    line=max(abs(a-b) for (first,_),(second,_) in zip(data,data[1:])
             for a,b in zip(first,second))/.3*1000
    rows=[]
    for v,(_,info) in zip((3,3.3,3.6),data):
        r=dict(corner=label(case),vdd=v,**cal,**info,line_mV_V=line)
        rows.append(dict(**r,failures=limits(r)))
    return rows


def trim_map():
    with (OUT/'pvt.csv').open() as f:
        return {r['corner']:int(r['code']) for r in csv.DictReader(f)}


def ac(args):
    case,v,t,code=args
    path=f'ac/{label(case)}_{v}_{t}'
    kw=dict(voltage=v,temp=t,corner=corner(case),code=code)
    psrr=-run(path+'/psrr',cmd='ac lin 1 1k 1k',probes='vdb(ref)',**kw)[0][1]
    # A voltage injection at the high impedance feedback divider approximates
    # the loop return ratio. Include the full divider loading at the output.
    deck=design().cell().spice()
    if deck.count('XRfeed_0 vref ')!=1: raise ValueError('Injection point missing')
    deck=deck.replace('XRfeed_0 vref ','Vloop inject vref dc 0 ac 1\nXRfeed_0 inject ')
    data=run(path+'/loop',ramp=f'{v} ac 0',cl=5,deck=deck,cmd='ac dec 50 1 1G',
             probes='v(ref) v(xd.inject)',**kw)
    gains=[(f,-complex(a,b)/complex(c,d)) for f,a,b,c,d in data]
    crossings=[(p,q) for p,q in zip(gains,gains[1:]) if abs(p[1])>=1>abs(q[1])]
    if not crossings: raise ValueError(path)
    (f1,g1),(f2,g2)=crossings[0]
    w=math.log(abs(g1))/math.log(abs(g1/g2))
    unity=f1*(f2/f1)**w
    pm=180+math.degrees(cmath.phase(g1)+w*cmath.phase(g2/g1))
    checks=dict(psrr=psrr>=50,stability=55<=pm<180 and len(crossings)==1 and gains[0][1].real>1)
    return [dict(corner=label(case),vdd=v,temp=t,code=code,psrr_dB=psrr,unity_Hz=unity,
                 pm_est_deg=pm,failures=' '.join(k for k,v in checks.items() if not v))]


def startup(path,rise,v,**kw):
    stop=rise+120
    rows=run(path,cmd=f'tran .15u {stop}u 0 .2u',ramp=f'pwl(0 0 {rise}u {v})',
             probes='v(rail) v(ref) i(vd)',**kw)
    if abs(rows[-1][0]*1e6-stop)>0.001: raise ValueError(path)
    last_bad=max((i for i,r in enumerate(rows) if abs(r[2]-NOM)>0.024),default=-1)
    settled=rows[min(len(rows)-1,last_bad+1)][0]*1e6
    return dict(settle_us=max(0,settled-rise),peak_V=max(r[2] for r in rows),
                final_V=rows[-1][2],failures='startup' if settled>rise+100 else '')


def transient(args):
    case,v,t,code,rise,cl=args
    path=f'tran/{label(case)}_{v}_{t}_{rise}_{cl}'
    info=startup(path,rise,v,corner=corner(case),code=code,temp=t,cl=cl)
    return [dict(corner=label(case),vdd=v,temp=t,code=code,rise_us=rise,cl_pF=cl,**info)]


def mc(seed):
    path=f'mc/{seed}'
    net=draw(CIRCUIT,seed,DEFS)
    cal=calibration(path,deck=net)
    _,info=thermal(path+'/temp',deck=net,code=cal['code'])
    row=dict(seed=seed,**cal,**info)
    return [dict(**row,failures=limits(row))]


def rc_deck(rc):
    return (BUILD/'physical'/(rc+'.reduced.spice')).read_text().replace('\\$','zz').replace('$','zz')


def post(args):
    rc,code=args
    path='post/'+rc
    kw=dict(deck=rc_deck(rc),code=code)
    probes='v(rail) v(ref) i(vd)'
    data=[thermal(path+'/'+str(v),probes=probes,voltage=v,**kw) for v in (3,3.3,3.6)]
    line=max(abs(a-b) for (first,_),(second,_) in zip(data,data[1:])
             for a,b in zip(first,second))/.3*1000
    psrr=-run(path+'/ac',cmd='ac lin 1 1k 1k',probes='vdb(ref)',**kw)[0][1]
    start=startup(path+'/tran',10,3.3,**kw)
    err=start.pop('failures')
    results=[]
    for v,(_,info) in zip((3,3.3,3.6),data):
        r=dict(rc=rc,code=code,vdd=v,**info,line_mV_V=line,psrr_3p3_dB=psrr,**start)
        errors=[limits(r),err,'psrr' if psrr<50 else '']
        results.append(dict(**r,failures=' '.join(filter(None,errors))))
    return results


def execute(name,fn,cases):
    output=OUT/(name+'.csv')
    output.unlink(missing_ok=True)
    with ThreadPoolExecutor(int(os.environ.get('JOBS',8))) as pool:
        rows=[r for case in pool.map(fn,cases) for r in case]
    with output.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    failed=sum(bool(r['failures']) for r in rows)
    print(name,len(rows),'failed',failed,flush=True)
    if failed: raise SystemExit(1)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('target',choices=['pvt','ac','tran','mc','post'])
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--count',type=int,default=128)
    args=parser.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    if args.target=='pvt': execute('pvt',pvt,CORNERS)
    elif args.target=='mc':
        CIRCUIT=design()
        DEFS=local_models(LIB,CIRCUIT)
        execute('mc' if args.first==1 else f'mc_{args.first}',mc,range(args.first,args.first+args.count))
    else:
        codes=trim_map()
        points=[(case,v,t,codes[label(case)]) for case,v,t in product(CORNERS,[3,3.6],[-40,27,125])]
        if args.target=='ac': execute('ac',ac,points)
        elif args.target=='post': execute('post',post,[(rc,codes['tt_tt_tt']) for rc in RC])
        else:
            selected=[('tt','tt','tt'),('ss','ss','ss'),('ff','ff','ff'),('snfp','ss','ff'),('fnsp','ff','ss')]
            execute('tran',transient,[(c,v,t,code,rise,cl) for c,v,t,code in points if c in selected
                                      for rise,cl in product([.1,10,100],[.2,5])])
