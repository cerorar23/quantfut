import sys,pandas as pd,numpy as np
from qf.eval import backtest_mercados as m
from qf.eval.evaluacion_goles import MERCADOS_EXCLUYENTES
L='gb.championship'; fam=sys.argv[1]
if fam in('goles','1t'):
    o=pd.read_csv('pit17c_oos.csv',parse_dates=['kickoff_utc']); o=o[o.both_known.astype(bool)&(o.league_id==L)]
    g,t=m.tablas_goles_y_1t(o,m.cargar_primer_tiempo(o.match_id.astype(str).tolist())); T=g if fam=='goles' else t
    ex=set(MERCADOS_EXCLUYENTES) if fam=='goles' else {'ganador_1t'}
else:
    p=m.cargar_partidos_estadisticas(); e=m.tablas_estadisticas(p[p.league_id==L]); T=e['corners' if fam=='corners' else 'cards']; ex=set()
T.to_csv(f'tabla_{fam}.csv.gz',index=False)
a=m.alta_probabilidad(T,ex)
print(f"\n### {fam} partidos={T.evento.nunique()} n_alta={a['n_alta']} pred={a['predicha']:.3f} real={a['real']:.3f} promesa={a['promesa']:+.3f} -> {m.veredicto_familia(a)}  A2 fuera={m.mercados_fuera(a)}")
for b in m.bandas(T,ex): print('  banda',b['banda'],b['partidos'],b['promesa'] and f"{b['promesa']:+.3f} [{b['ic_inf']:+.3f},{b['ic_sup']:+.3f}]",b['estado'])
# skill de Brier frente a la frecuencia de la propia liga, IC95 remuestreando partidos
rng=np.random.default_rng(7); T=T.dropna(subset=['prob','resultado']); cv=[]
sel='seleccion' if 'seleccion' in T else 'mercado'
al={(x['mercado'],x['lado']):x for x in a['mercados']}
for k,g in T.groupby('mercado'):
    f=g.groupby(sel).resultado.transform('mean'); d=pd.DataFrame({'e':g.evento,'a':(g.prob-g.resultado)**2,'b':(f-g.resultado)**2}).groupby('e')[['a','b']].sum().to_numpy()
    if d[:,1].sum()==0: continue
    i=rng.integers(0,len(d),(1000,len(d))); s=1-d[i,0].sum(1)/d[i,1].sum(1); q=np.percentile(s,[2.5,97.5])
    x=[al.get((k,l)) for l in('directo','complemento')]; tx=' '.join(f"{l[:4]}:n={y['n']},{y['promesa']:+.3f}" for l,y in zip(('directo','complemento'),x) if y and y['n']>=30)
    print(f"  {k:26s} n={len(d)} media={g.prob.mean():.3f} real={g.resultado.mean():.3f} skill={100*(1-d[:,0].sum()/d[:,1].sum()):+.1f}% [{100*q[0]:+.1f},{100*q[1]:+.1f}] | alta {tx}")
