"""Choose the best campaign under cost and contact-cap assumptions."""
import numpy as np
import pandas as pd
from src.modeling import FEATURES, ARMS


def response_profile(p0,p1,tau,threshold=0.01):
    """Heuristic response profiles; no individual causal type is observed."""
    return np.where(tau > threshold,'Persuadable-like',np.where(tau < -threshold,'Sleeping-dog-like',
                    np.where(np.maximum(p0,p1)>=.02,'Sure-thing-like','Lost-cause-like')))


def score_customers(bundle, features):
    results = [bundle['campaign_models'][arm].predict(features[FEATURES]) for arm in ARMS[1:]]
    out=pd.DataFrame(index=features.index)
    for label,p in zip(('men','women'),results):
        out[f'p0_{label}']=p['p0']; out[f'p1_{label}']=p['p1']; out[f'uplift_{label}']=p['uplift']
    best = np.argmax(out[['uplift_men','uplift_women']].to_numpy(),axis=1)
    tau = np.max(out[['uplift_men','uplift_women']].to_numpy(),axis=1)
    p0=np.where(best==0,out.p0_men,out.p0_women); p1=np.where(best==0,out.p1_men,out.p1_women)
    # 'p0' and 'p1' may be companion response models for X-Learner, not equal to its CATE.
    out['profile']=response_profile(p0,p1,tau)
    return out


def recommend(scores, contribution=100., cost=.15, budget_fraction=1.):
    if contribution < 0 or cost < 0 or not 0<=budget_fraction<=1:
        raise ValueError('Nonnegative costs/contribution and contact fraction [0,1] required')
    uplift=scores[['uplift_men','uplift_women']].to_numpy()
    value=contribution*uplift-cost
    best=value.argmax(axis=1); best_value=value.max(axis=1)
    order=np.argsort(-best_value,kind='stable')
    selected=order[best_value[order]>0][:int(len(scores)*budget_fraction)]
    action=np.zeros(len(scores),dtype=int); action[selected]=best[selected]+1
    out=scores.copy(); out['action_code']=action
    out['recommended_action']=np.asarray(ARMS)[action]; out['expected_net_value']=np.where(action>0,best_value,0)
    return out
