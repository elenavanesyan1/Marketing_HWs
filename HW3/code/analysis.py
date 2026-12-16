import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import log_ndtr, gammainc, gammaincc, gammaln
from scipy.stats import norm
from statsmodels.tools.numdiff import approx_hess
import matplotlib.pyplot as plt
from pathlib import Path

MODELS = ['Exponential','Weibull','Log-normal','Log-logistic','Generalized gamma']

def distribution(z, extra, model, sign=1):
    # z = log(time) - predicted log lifetime; scale is positive.
    s = np.exp(extra[0]) if len(extra) else 1.
    w = z/s
    if model in ['Exponential','Weibull']:
        h = np.exp(np.clip(w,-700,700)); return -h, w-h-np.log(s)
    if model == 'Log-normal':
        return log_ndtr(-w), norm.logpdf(w)-np.log(s)
    if model == 'Log-logistic':
        return -np.logaddexp(0,w), -np.logaddexp(0,w)-np.logaddexp(0,-w)-np.log(s)
    # Prentice generalized gamma; q may be positive or negative.
    q = sign*np.exp(extra[1]); a = 1/q**2
    v = np.exp(np.clip(q*w,-700,700))*a
    surv = gammaincc(a,v) if q>0 else gammainc(a,v)
    return np.log(np.maximum(surv,1e-300)), np.log(abs(q))+a*np.log(a)+a*q*w-v-gammaln(a)-np.log(s)

def fit_model(X,t,e,model,start=None, inference=True):
    p=X.shape[1]; k=0 if model=='Exponential' else (2 if model=='Generalized gamma' else 1)
    logt=np.log(t)
    def objective(theta,sign):
        ls,lf=distribution(logt-X@theta[:p],theta[p:],model,sign)
        val=-np.sum(np.where(e==1,lf-logt,ls))
        return val if np.isfinite(val) else 1e100
    initial=np.r_[np.log(np.median(t)),np.zeros(p-1+k)] if start is None else start
    bounds=[(None,None)]*p + ([(-3,3)] if k else []) + ([(-3,2)] if k==2 else [])
    results=[(minimize(objective,initial,args=(sign,),method='L-BFGS-B',bounds=bounds,options={'maxiter':2000,'ftol':1e-12,'gtol':1e-5}),sign) for sign in ([1,-1] if k==2 else [1])]
    r,sign=min(results,key=lambda pair:pair[0].fun)
    if inference:
        h=approx_hess(r.x,lambda a:objective(a,sign)); cov=np.linalg.pinv(h)
        se=np.sqrt(np.where(np.diag(cov)>0,np.diag(cov),np.nan)); pv=2*norm.sf(abs(r.x/se))
    else:
        se=pv=np.full(len(r.x),np.nan)
    return dict(model=model,theta=r.x,sign=sign,p=p,nll=r.fun,aic=2*len(r.x)+2*r.fun,bic=np.log(len(t))*len(r.x)+2*r.fun,success=r.success,se=se,pvalues=pv)

def survival(fit,X,times):
    times=np.asarray(times); z=np.log(np.maximum(times,1e-12))- (X@fit['theta'][:fit['p']])[:,None]
    ls,_=distribution(z,fit['theta'][fit['p']:],fit['model'],fit['sign'])
    return np.where(times==0,1.,np.exp(ls))

def concordance(t,e,score):
    # Higher score = longer survival. Only earlier observed events are comparable.
    i,j=np.where((t[:,None]<t[None,:]) & (e[:,None]==1))
    return np.mean((score[i]<score[j])+.5*(score[i]==score[j]))

def km(t,e):
    times=np.sort(np.unique(t[e==1])); s=np.cumprod([1-np.sum((t==u)&(e==1))/np.sum(t>=u) for u in times]); return np.r_[0,times],np.r_[1,s]
