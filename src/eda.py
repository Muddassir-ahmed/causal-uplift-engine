"""Export descriptive EDA for the raw, unchanged dataset."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from src.modeling import FEATURES, ARMS

ROOT=Path(__file__).resolve().parents[1]

def main():
    df=pd.read_csv(ROOT/'data/raw/hillstrom.csv')
    out=ROOT/'reports'; out.mkdir(exist_ok=True)
    summary=df.groupby('segment').agg(customers=('conversion','size'),conversions=('conversion','sum'),conversion_rate=('conversion','mean'),visit_rate=('visit','mean'),total_spend=('spend','sum'),mean_spend=('spend','mean')).reindex(ARMS)
    summary.to_csv(out/'experimental_summary.csv')
    df.describe(include='all').to_csv(out/'feature_summary.csv')
    pieces=[]
    for col in FEATURES:
        if col=='history':continue
        g=df.groupby([col,'segment']).conversion.agg(['size','sum','mean']).reset_index().rename(columns={col:'level','size':'customers','sum':'conversions','mean':'conversion_rate'})
        g.insert(0,'feature',col); pieces.append(g)
    pd.concat(pieces,ignore_index=True).to_csv(out/'subgroup_summary.csv',index=False)
    fig,axes=plt.subplots(2,2,figsize=(11,7))
    df.recency.value_counts().sort_index().plot.bar(ax=axes[0,0],color='#2466b2',title='Months since last purchase')
    df.history.plot.hist(bins=40,ax=axes[0,1],color='#2466b2',title='Past spend distribution')
    df.channel.value_counts().plot.bar(ax=axes[1,0],color='#2466b2',title='Purchase channel')
    (summary[['visit_rate','conversion_rate']]*100).plot.bar(ax=axes[1,1],title='Outcomes by assigned campaign'); axes[1,1].set_ylabel('%')
    fig.tight_layout(); fig.savefig(out/'eda.png',dpi=150); plt.close(fig)

if __name__=='__main__':main()
