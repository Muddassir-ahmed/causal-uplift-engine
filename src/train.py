"""Train, select on validation AUUC, report held-out results, and save artifacts."""
from pathlib import Path
import json
import hashlib
import platform
import importlib.metadata
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from src.modeling import FEATURES, ARMS, ARM_CODE, candidates, MetaLearner
from src.evaluation import uplift_metrics,gain_curve,evaluate_policy
from src.intervention import score_customers,recommend

ROOT=Path(__file__).resolve().parents[1]
SEED=42
CONTRIBUTION=100.
COST=.15
CAP=.40


def binary_view(df,arm=None):
    if arm is None:
        return df,(df.segment!='No E-Mail').astype(int).to_numpy(),2/3
    subset=df[df.segment.isin(['No E-Mail',arm])]
    return subset,(subset.segment==arm).astype(int).to_numpy(),.5


def select(train,val,test,arm=None):
    tr,t,e=binary_view(train,arm); va,tv,_=binary_view(val,arm); te,tt,_=binary_view(test,arm)
    fits={}; ranking=[]
    for name,model in candidates(e):
        model.fit(tr,t,tr.conversion)
        fits[name]=model
        score=model.predict(va)['score']
        ranking.append({'model':name,**uplift_metrics(va.conversion,tv,score,e)})
    # ATE/propensity baselines can be compared but only causal meta-learners selected.
    winner=max((r for r in ranking if 'Learner' in r['model']),key=lambda r:r['auuc'])['model']
    selected_models=['ATE baseline','Purchase propensity',winner]
    tests=[]; curves={}
    for name in selected_models:
        score=fits[name].predict(te)['score']
        tests.append({'model':name,**uplift_metrics(te.conversion,tt,score,e)})
        x,g=gain_curve(te.conversion,tt,score,e)
        grid=np.linspace(0,1,101)
        curves[name]={'fraction':grid.tolist(),'gain_per_customer':np.interp(grid,x,g).tolist()}
    rng=np.random.default_rng(SEED)
    importance=[]
    baseline=next(r['auuc'] for r in ranking if r['model']==winner)
    for feature in FEATURES:
        permuted=va[FEATURES].copy()
        permuted[feature]=rng.permutation(permuted[feature].to_numpy())
        value=uplift_metrics(va.conversion,tv,fits[winner].predict(permuted)['score'],e)['auuc']
        importance.append({'feature':feature,'validation_auuc_decrease':float(baseline-value)})
    return fits[winner],{'validation_permutation_importance':importance,'selected':winner,'validation':sorted(ranking,key=lambda r:-r['auuc']),
                        'test':tests,'curves':curves,'test_rows':len(te)}


def main():
    for f in ['models','reports','data/processed']:(ROOT/f).mkdir(parents=True,exist_ok=True)
    raw=ROOT/'data/raw/hillstrom.csv'
    df=pd.read_csv(raw).reset_index(names='row_id')
    strata=df.segment+'_'+df.conversion.astype(str)
    tr,rest=train_test_split(df,test_size=.4,random_state=SEED,stratify=strata)
    va,te=train_test_split(rest,test_size=.5,random_state=SEED,stratify=rest.segment+'_'+rest.conversion.astype(str))
    splits=pd.concat([tr[['row_id']].assign(split='train'),va[['row_id']].assign(split='validation'),te[['row_id']].assign(split='test')])
    splits.sort_values('row_id').to_csv(ROOT/'data/processed/splits.csv',index=False)
    base, pooled=select(tr,va,te)
    campaign_models={}; comparisons={}
    for arm in ARMS[1:]:
        campaign_models[arm],comparisons[arm]=select(tr,va,te,arm)
    model_id='hillstrom-v1'
    bundle={'version':model_id,'pooled_model':base,'campaign_models':campaign_models,
            'features':FEATURES,'source_sha256':hashlib.sha256(raw.read_bytes()).hexdigest()}
    joblib.dump(bundle,ROOT/'models/uplift.joblib',compress=3)
    scores=score_customers(bundle,te)
    assigned=te.segment.map(ARM_CODE).to_numpy(); y=te.conversion.to_numpy()
    rec=recommend(scores,CONTRIBUTION,COST,CAP)
    rng=np.random.default_rng(SEED)
    random_action=np.zeros(len(te),dtype=int)
    random_action[rng.permutation(len(te))[:int(len(te)*CAP)]]=rng.integers(1,3,int(len(te)*CAP))
    traditional=MetaLearner('propensity',.1,2/3).fit(tr,(tr.segment!='No E-Mail').astype(int),tr.conversion)
    propensity_rank=np.argsort(-traditional.predict(te)['score'],kind='stable')[:int(len(te)*CAP)]
    propensity_action=np.zeros(len(te),dtype=int); propensity_action[propensity_rank]=1
    random_men=np.where(random_action!=0,1,0)
    policies={'No email':np.zeros(len(te),dtype=int),'Blanket men':np.ones(len(te),dtype=int),
              'Blanket women':np.full(len(te),2,dtype=int),'Random contact (40% cap)':random_action,
              'Random men (40% cap)':random_men,'Propensity men (40% cap)':propensity_action,
              'Uplift policy (40% cap)':rec.action_code.to_numpy()}
    results={name:evaluate_policy(y,assigned,act,CONTRIBUTION,COST) for name,act in policies.items()}
    scenario=[]
    for cap in [.1,.2,.4,.6,1.]:
        for cost in [.05,.15,.30,.55,1.]:
            action=recommend(scores,CONTRIBUTION,cost,cap).action_code.to_numpy()
            scenario.append({'cap':cap,'cost':cost,**evaluate_policy(y,assigned,action,CONTRIBUTION,cost,False)})
    pd.DataFrame(scenario).drop(columns='arm_counts').to_csv(ROOT/'reports/sensitivity.csv',index=False)
    pred=pd.concat([te[['row_id']+FEATURES+['segment','visit','conversion','spend']],rec],axis=1)
    pred['model_version']=model_id
    pred.to_csv(ROOT/'data/processed/test_recommendations.csv',index=False)
    # Row-aligned predictions for evaluation; observed outcomes never used in scoring.
    segment_summary=pred.groupby('profile').agg(customers=('row_id','size'),mean_uplift_men=('uplift_men','mean'),mean_uplift_women=('uplift_women','mean'),mean_recency=('recency','mean'),mean_history=('history','mean')).reset_index()
    segment_summary.to_csv(ROOT/'reports/segment_summary.csv',index=False)
    report={'source_rows':len(df),'seed':SEED,'split_counts':{'train':len(tr),'validation':len(va),'test':len(te)},
            'split_conversions':{'train':int(tr.conversion.sum()),'validation':int(va.conversion.sum()),'test':int(te.conversion.sum())},
            'pooled':pooled,'campaigns':comparisons,'policy_assumptions':{'contribution_per_conversion':CONTRIBUTION,'contact_cost':COST,'contact_cap':CAP},
            'policies':results,'scenarios':scenario,'profiles':segment_summary.to_dict('records'),
            'environment':{'python':platform.python_version(),**{p:importlib.metadata.version(p) for p in ['numpy','pandas','scikit-learn','scipy','joblib']}},
            'limitations':['Exploratory full-dataset summaries preceded the split; test was not used to tune models.','Low conversion count limits precision.','No observed profit or campaign cost; economics use illustrative assumptions.','The bootstrap conditions on the trained models and fixed test policies.']}
    (ROOT/'reports/model_results.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    print('Selected',pooled['selected'],{k:v['selected'] for k,v in comparisons.items()})
    for name,r in results.items(): print(name,round(r['incremental_conversions'],2),round(r['net_value'],2),r['contacts'])

if __name__=='__main__':main()
