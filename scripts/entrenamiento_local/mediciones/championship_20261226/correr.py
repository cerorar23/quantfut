"""Un paso por proceso del mismo walk-forward (walk_forward_oos con df recortado a su ventana)."""
import sys,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
D=Path(__file__).parent; INI=pd.Timestamp('2025-07-01',tz='UTC')
NO_ACTIVAS=['gb.championship','de.bundesliga2','no.eliteserien','ch.super_league']
V={'pit17c':['gb.championship'],'control17':[],'pit21':NO_ACTIVAS}
def paso(a):
    v,i=a
    from qf.eval.backtest import walk_forward_oos
    df=pd.read_pickle(D/f'{v}_datos.pkl'); c=INI+pd.Timedelta(days=30*i); n=c+pd.Timedelta(days=30)
    t=time.time(); d=df[df.kickoff_utc<n]
    if not (d.kickoff_utc>=c).any(): return v,i,None,0
    # una única vuelta: start=c y el último partido está antes de c+30
    return v,i,walk_forward_oos(d,c,step_days=30,halflife=270.,xg_blend=.65),time.time()-t
if __name__=='__main__':
    from qf.model.train import load_training_data
    from qf.eval.backtest import check_leakage
    tareas=[]
    for v,inc in V.items():
        df=load_training_data(incluir=inc); df.to_pickle(D/f'{v}_datos.pkl')
        print(v,len(df),df.league_id.nunique(),'fugas:',check_leakage(df),df.kickoff_utc.max(),flush=True)
        n=int((df.kickoff_utc.max()-INI).days//30)+1; tareas+=[(v,i) for i in range(n)]
    if '--uno' in sys.argv: tareas=[('pit17c',17)]
    out={}
    with ProcessPoolExecutor(6) as ex:
        for v,i,o,s in ex.map(paso,tareas):
            print(v,i,0 if o is None else len(o),round(s,1),flush=True)
            if o is not None: out.setdefault(v,[]).append(o)
    if '--uno' not in sys.argv:
        for v,l in out.items(): pd.concat(l,ignore_index=True).assign(variante=v).to_csv(D/f'{v}_oos.csv',index=False)
