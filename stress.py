"""Independent checks of loading, supply interruption and extracted views."""
from verify import (BUILD, OUT, LIB, RC, calibration, corner, design, draw, execute,
                    label, local_models, rc_deck, run, startup, trim_map)


def check_rc(rc):
    net=None if rc=='sch' else rc_deck(rc)
    code=codes['tt_tt_tt']
    path=f'stress/{rc}'
    info=dict(code=code,deck=net)
    noise=run(path+'/noise',cmd='noise v(ref) Vd dec 20 10 1Meg 1\nsetplot noise2',
              probes='onoise_total',**info)[0][-1]*1e6
    sweep=run(path+'/load',cmd='dc Iload -100n 100n 50n',probes='v(ref)',**info)
    if len(sweep)!=5 or noise<=0: raise ValueError(path)
    error=max(abs(v-sweep[2][1]) for _,v in sweep)*1e6
    rows=run(path+'/restart',ramp='pwl(0 0 10u 3.3 60u 3.3 65u 0 100u 0 110u 3.3 150u 3.3 151u 3 170u 3 171u 3.6)',
             cmd='tran 0.1u 210u 0 0.1u',probes='v(ref)',cl=5,extra='Rpassive ref 0 12meg',**info)
    if rows[-1][0] < 209.99e-6: raise ValueError(path)
    good=[v for t,v in rows if 45<=t*1e6<=60 or 145<=t*1e6<=150 or 165<=t*1e6<=170 or t*1e6>=200]
    off=max(abs(v) for t,v in rows if 95<=t*1e6<=100)
    checks=dict(load=error<1000,restart=min(good)>=1.176 and max(good)<=1.224 and off<.1)
    return [dict(rc=rc,code=code,noise_uVrms=noise,load_delta_uV=error,off_V=off,
                 steady_min_V=min(good),steady_max_V=max(good),peak_V=max(v for t,v in rows),
                 failures=' '.join(k for k,v in checks.items() if not v))]


def full(rc):
    net=(BUILD/'physical'/(rc+'.spice')).read_text().replace('\\$','zz').replace('$','zz')
    rows=[]
    for view,d in [('full',net),('reduced',rc_deck(rc))]:
        rows.append(run(f'compare/{rc}/{view}',cmd='dc Vd 3 3.6 0.3',deck=d,code=codes['tt_tt_tt'],
                        probes='v(ref) i(vd)'))
    if any(len(group)!=3 for group in rows): raise ValueError(rc)
    delta=max(abs(x[1]-y[1]) for x,y in zip(*rows))*1e6
    return [dict(rc=rc,delta_uV=delta,failures='reduction' if delta>100 else '')]


def mixed(case):
    rc,mc,v,t=case
    kw=dict(temp=t,corner=corner(mc),code=codes[label(mc)],deck=rc_deck(rc))
    path=f'mixed/{rc}_{label(mc)}_{v}_{t}'
    ac=-run(path+'/ac',cmd='ac lin 1 1k 1k',probes='vdb(ref)',voltage=v,**kw)[0][1]
    result=startup(path+'/start',.1,v,cl=5,**kw)
    if ac<50: result['failures']+=' psrr'
    return [dict(rc=rc,model=label(mc),vdd=v,temp=t,code=kw['code'],psrr_dB=ac,**result)]


def mc_start(seed):
    deck=draw(C,seed,DEF)
    path='mc_start/'+str(seed)
    code=calibration(path,deck=deck)['code']
    info=startup(path+'/start',100,3.3,deck=deck,code=code,cl=5)
    return [dict(seed=seed,code=code,**info)]


if __name__=='__main__':
    codes=trim_map()
    C=design()
    DEF=local_models(LIB,C)
    execute('mc_start',mc_start,list(range(1,17))+[31,62,63,92,1001,1010,1020,1128])
    execute('stress',check_rc,['sch',*RC])
    execute('reduction',full,RC)
    execute('mixed',mixed,[(rc,case,v,t) for rc in RC for case,v,t in [
        (('snfp','ss','ff'),3.6,-40),(('fnsp','ff','ss'),3,125),
        (('ss','ss','ss'),3,-40),(('ff','ff','ff'),3.6,125)]])
