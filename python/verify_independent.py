"""Independent cross-check of the synthetic control results.

Builds the panel straight from the raw CSVs (no build_panel.py), solves the donor-weight
problem with SciPy NNLS instead of pysyncon, and searches predictor weights with 200 random
starts plus Nelder-Mead polishing. Writes results/independent_check.json.

    cd python && python verify_independent.py
"""
import sys, json, warnings, numpy as np, pandas as pd
from scipy.optimize import nnls
warnings.filterwarnings('ignore')
from pathlib import Path
D=str(Path(__file__).resolve().parent.parent / 'data') + '/'
b=pd.read_csv(D+'bds_retail_44-45_by_state_year.csv',dtype=str)
b['st']=b.st.astype(int); b['year']=b.year.astype(int); b['y']=b.estabs_exit_rate.astype(float)
m=pd.read_csv(D+'macro-variables-by-state-v4.csv',encoding='latin1')
df=b[['st','year','y']].merge(m,left_on=['st','year'],right_on=['statenum','year'])
df=df.sort_values(['st','year'])
df['gdppc']=df.gdp/df['pop']; df['pce_pc']=df.pce/df['pop']
df['pop_growth']=df.groupby('st')['pop'].pct_change(); df['pop_change']=df.groupby('st')['pop'].diff()
df['age']=df.age15_29/1000/df['pop']
df=df[df.year.between(2000,2019)]
Y=df.pivot(index='year',columns='st',values='y')
PRE=list(range(2000,2014))
def X(units,preds):
    rows=[df[df.year.isin(PRE)].groupby('st')[p].mean().loc[units] for p in preds]
    rows+= [Y.loc[yr,units] for yr in (2013,2006,2000)]
    return np.array(rows,dtype=float)   # k x n
def solve_w(X1,X0,v):
    # min (X1-X0w)' diag(v) (X1-X0w), w>=0, sum w=1  -> NNLS with heavy penalty row for sum constraint
    s=np.sqrt(v)[:,None]; A=np.vstack([s*X0, 1e4*np.ones((1,X0.shape[1]))]); bb=np.concatenate([s[:,0]*X1,[1e4]])
    w,_=nnls(A,bb,maxiter=5000); return w/w.sum()
def synth(treated,donors,preds,v):
    Xa=X([treated]+donors,preds); Xa=Xa/Xa.std(axis=1,ddof=1,keepdims=True)
    w=solve_w(Xa[:,0],Xa[:,1:],v); gap=Y[treated]-Y[donors].values@w
    return w,gap
from scipy.optimize import minimize
ORIG13=[12,16,19,23,25,26,34,36,37,42,51,54,55]
PB=['gdppc','age','pce_pc','pop_growth','unemp']; PA=['gdppc','age','pce','pop_change','unemp']
def pre_rmspe(gap): return float(np.sqrt((gap.loc[PRE]**2).mean()))
def best_fit(treated,donors,preds,n_rand=400,seed=0):
    rng=np.random.default_rng(seed); k=len(preds)+3
    Xa=X([treated]+donors,preds); Xa=Xa/Xa.std(axis=1,ddof=1,keepdims=True)
    Z1=Y.loc[PRE,treated].values; Z0=Y.loc[PRE,donors].values
    def loss(v):
        v=np.abs(v); v=v/v.sum(); w=solve_w(Xa[:,0],Xa[:,1:],v); return float(np.mean((Z1-Z0@w)**2))
    cands=[np.ones(k)/k]+[rng.dirichlet(np.ones(k)) for _ in range(n_rand)]
    scored=sorted(cands,key=loss)[:5]
    best=None
    for v0 in scored:
        r=minimize(loss,v0,method='Nelder-Mead',options={'maxiter':2000,'xatol':1e-6,'fatol':1e-10})
        if best is None or r.fun<best.fun: best=r
    v=np.abs(best.x); v/=v.sum(); w=solve_w(Xa[:,0],Xa[:,1:],v); gap=Y[treated]-Y[donors].values@w
    return v,w,gap
specs={
 'A. Original predictors, 13-state pool, 2015-2019':(ORIG13,PA,range(2015,2020)),
 'B. Corrected predictors, 13-state pool, 2015-2019':(ORIG13,PB,range(2015,2020)),
 'C. Corrected predictors, 13-state pool, 2015-2018':(ORIG13,PB,range(2015,2019)),
 'D. Corrected predictors, 11 states with no law change in the window, 2015-2019':([s for s in ORIG13 if s not in (25,51)],PB,range(2015,2020)),
 'E. Corrected predictors, 9 states with no change 2000 to March 2019, 2015-2019':([s for s in ORIG13 if s not in (25,51,23,55)],PB,range(2015,2020)),
 'F. Corrected predictors, 7 states with no change in any calendar year 2000-2019, 2015-2019':([16,26,34,36,37,42,54],PB,range(2015,2020)),
}
cache={}; out={}
for name,(pool,preds,post) in specs.items():
    units=[6]+pool; post=list(post); res={}
    for u in units:
        key=(u,tuple(sorted(units)),tuple(preds))
        if key not in cache: cache[key]=best_fit(u,[x for x in units if x!=u],preds,n_rand=200)
        v,w,gap=cache[key]
        pre=pre_rmspe(gap); po=float(np.sqrt((gap.loc[post]**2).mean())); mn=float(gap.loc[post].mean())
        res[u]=dict(pre=pre,ratio=po/pre,mean=mn,gap={int(k):float(x) for k,x in gap.items()},w={int(d):float(x) for d,x in zip([x for x in units if x!=u],w) if x>0.005})
    n=len(units); rr=sorted(res,key=lambda u:res[u]['ratio'],reverse=True).index(6)+1; rm=sorted(res,key=lambda u:res[u]['mean'],reverse=True).index(6)+1
    out[name]=dict(n=n,ratio_rank=rr,mean_rank=rm,p_ratio=rr/n,p_mean=rm/n,units=res)
    ca=res[6]; print(f"{name}: n={n} CA pre={ca['pre']:.3f} mean={ca['mean']:+.3f} ratio rank {rr}/{n} p={rr/n:.2f} | mean rank {rm}/{n} p={rm/n:.2f} | w={ {k:round(x,2) for k,x in ca['w'].items()} }",flush=True)
json.dump(out,open(str(Path(__file__).resolve().parent.parent / 'results' / 'independent_check.json'),'w'))
