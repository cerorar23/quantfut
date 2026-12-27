import psycopg, csv
from collections import defaultdict
ENV='../../.env'  # se ejecuta desde .local/championship_20261226
S="ent_champ_20261226"
dsn=[l.split('=',1)[1].strip() for l in open(ENV,encoding='utf-8') if l.startswith('PG_DSN=')][0]
cols=defaultdict(list)
for l in open('datos/columnas.txt',encoding='utf-8'):
    t,c,ty=l.rstrip('\n').split('|'); cols[t].append((c,ty))
with psycopg.connect(dsn) as con:
    con.execute(f'CREATE SCHEMA {S}')
    for t,cs in cols.items():
        con.execute(f'CREATE TABLE {S}.{t} ('+','.join(f'"{c}" {ty}' for c,ty in cs)+')')
        head=next(csv.reader(open(f'datos/{t}.csv',encoding='utf-8')))
        with open(f'datos/{t}.csv','rb') as f, con.cursor().copy(f'COPY {S}.{t} ('+','.join(f'"{h}"' for h in head)+') FROM STDIN (FORMAT csv, HEADER)') as cp:
            while b:=f.read(1<<20): cp.write(b)
    con.execute(f'CREATE INDEX ON {S}.odds_snapshots(match_id,selection)'); con.execute(f'ANALYZE {S}.matches'); con.execute(f'ANALYZE {S}.odds_snapshots')
    for t in cols: print(t,con.execute(f'select count(*) from {S}.{t}').fetchone())
