"""Generate a portable, self-contained dashboard and BI-ready tables."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def main():
    model=json.loads((ROOT/'reports/model_results.json').read_text())
    experiment=json.loads((ROOT/'reports/experiment_analysis.json').read_text())
    payload=json.dumps({'model':model,'experiment':experiment},allow_nan=False).replace('</','<\\/')
    template=(ROOT/'dashboard/template.html').read_text(encoding='utf-8')
    (ROOT/'dashboard/index.html').write_text(template.replace('__PAYLOAD__',payload),encoding='utf-8')
    rows=[]; curves=[]
    for label,res in [('Any email',model['pooled']),*model['campaigns'].items()]:
        for row in res['test']:rows.append({'comparison':label,'selected_model':res['selected'],**row})
        for name,c in res['curves'].items():
            curves.extend({'comparison':label,'model':name,'fraction':x,'gain_per_customer':y} for x,y in zip(c['fraction'],c['gain_per_customer']))
    pd.DataFrame(rows).to_csv(ROOT/'reports/model_comparison.csv',index=False)
    pd.DataFrame(curves).to_csv(ROOT/'reports/uplift_curves.csv',index=False)
    pd.DataFrame([{'policy':name,**{k:v for k,v in p.items() if k not in ('arm_counts','conversion_rate_ci_95','net_value_ci_95')},'net_ci_low':p['net_value_ci_95'][0],'net_ci_high':p['net_value_ci_95'][1]} for name,p in model['policies'].items()]).to_csv(ROOT/'reports/policy_comparison.csv',index=False)
    print('Dashboard and BI tables generated.')

if __name__=='__main__':main()
