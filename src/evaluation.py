"""Randomization-based inverse-probability-weighted evaluation."""
import numpy as np


def gain_curve(y,t,score,e):
    """Cumulative IPW incremental conversions per eligible customer; ties averaged."""
    y,t,score = map(np.asarray,(y,t,score))
    pseudo = y*(t/e-(1-t)/(1-e))
    order = np.argsort(-score, kind='stable')
    ends = np.r_[np.flatnonzero(np.diff(score[order]) != 0),len(y)-1]
    x = np.r_[0,(ends+1)/len(y)]
    gain = np.r_[0,np.cumsum(pseudo[order])[ends]/len(y)]
    return x,gain


def uplift_metrics(y,t,score,e):
    x,g = gain_curve(y,t,score,e)
    auuc = float(np.trapezoid(g,x))
    qini = auuc-float(g[-1])/2
    return {'auuc':auuc,'qini_ipw':qini,'ate_ipw':float(g[-1]),
            'uplift_at_40pct':float(np.interp(.4,x,g)/.4)}


def bootstrap_mean(values, seed=42, n_boot=1000):
    """Row bootstrap conditional on the fitted model and fixed policy."""
    values = np.asarray(values,dtype=float)
    rng = np.random.default_rng(seed)
    boot = np.empty(n_boot)
    for i in range(n_boot):
        boot[i] = values[rng.integers(0,len(values),len(values))].mean()
    return [float(x) for x in np.quantile(boot,[.025,.975])]


def policy_delta(y, assigned, action, p=1/3):
    y, assigned, action = map(np.asarray,(y,assigned,action))
    return y*((assigned==action).astype(float)-(assigned==0).astype(float))/p


def evaluate_policy(y,assigned,action,contribution,cost,bootstrap=True):
    action=np.asarray(action)
    delta=policy_delta(y,assigned,action)
    contact=(action!=0).astype(float)
    net=contribution*delta-cost*contact
    n=len(action)
    result={'n':n,'contact_rate':float(contact.mean()),'contacts':int(contact.sum()),
            'incremental_conversion_rate':float(delta.mean()),'incremental_conversions':float(delta.sum()),
            'incremental_contribution':float(contribution*delta.sum()),'campaign_cost':float(cost*contact.sum()),
            'net_value':float(net.sum()),'roi':float(net.sum()/(cost*contact.sum())) if cost*contact.sum()>0 else None,
            'arm_counts':{str(a):int((action==a).sum()) for a in range(3)}}
    if bootstrap:
        result['conversion_rate_ci_95']=bootstrap_mean(delta)
        result['net_value_ci_95']=[v*n for v in bootstrap_mean(net)]
    return result
