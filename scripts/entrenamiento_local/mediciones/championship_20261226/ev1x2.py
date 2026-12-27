import pandas as pd,numpy as np
from qf.eval import backtest_ligas_nuevas as b
L='gb.championship'; A=pd.Timestamp(b.INICIO,tz='UTC'); h=pd.read_pickle('pit21_datos.pkl')
o={v:pd.read_csv(f'{v}_oos.csv',parse_dates=['kickoff_utc']) for v in('pit17c','pit21','control17')}
base=b.frecuencia_previa(h,L,A); print('base',base.round(3))
corte=pd.Timestamp('2026-11-09',tz='UTC')
def f(n,t):
    r=b.evaluar_liga(t[t.league_id==L],base)
    print(f"{n:28s} n={r['n']} ll={r['log_loss']:.4f} base={r['ll_base']:.4f} skill={r['skill_ll']*100:.2f}% IC={[round(x,4) for x in r['dm_vs_base']['ic95']]} ece={r['ece']:.4f} sesgo={[round(x,3) for x in r['sesgo']]} C1={r['c1']} C2={r['c2']} C3={r['c3']} merc={ {k:round(v,4) for k,v in r.get('mercado',{}).items()} }")
for v in('pit17c','pit21'):
    t=o[v]; f(v,t); f(v+' hasta 8-nov',t[t.kickoff_utc<corte]); f(v+' desde 9-nov',t[t.kickoff_utc>=corte])
    f(v+' temp 25/26',t[t.kickoff_utc<'2026-07-01']); f(v+' temp 26/27',t[t.kickoff_utc>='2026-07-01'])
act=sorted(o['control17'].league_id.unique())
c4=b.regresion(o['pit17c'],o['control17'],act)
print('C4 peor:',[l for l,x in c4.items() if x['peor']]); print({l:round(x['delta'],4) for l,x in c4.items()})
x=h[h.league_id==L]; x=x[x.kickoff_utc>='2026-07-01']; r=(pd.to_datetime(x.xg_recorded_at,utc=True)-x.kickoff_utc).dt.total_seconds()/86400
print('xG 26/27: con xg',x.home_xg.notna().sum(),'/',len(x),'retraso dias', r.describe().round(1).to_dict())
