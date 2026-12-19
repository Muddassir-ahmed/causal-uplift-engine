"""Load original observations and scored test rows into a local or PostgreSQL DB."""
import pandas as pd
from database.store import ROOT,connect,init_schema
from src.modeling import FEATURES


def main():
    init_schema()
    df=pd.read_csv(ROOT/'data/raw/hillstrom.csv').reset_index(names='row_id')
    splits=pd.read_csv(ROOT/'data/processed/splits.csv')
    df=df.merge(splits,on='row_id',validate='one_to_one')
    preds=pd.read_csv(ROOT/'data/processed/test_recommendations.csv')
    tables=[('experiment_customer',df,['row_id']+FEATURES+['segment','visit','conversion','spend','split'],['row_id']),
            ('recommendation',preds,['row_id','model_version','p0_men','p1_men','p0_women','p1_women','uplift_men','uplift_women','profile','recommended_action','expected_net_value'],['row_id','model_version'])]
    with connect() as (conn,ph):
        with_cursor=conn.cursor()
        try:
            for table,frame,cols,keys in tables:
                updates=','.join(f'{c}=excluded.{c}' for c in cols if c not in keys)
                query=f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join([ph]*len(cols))}) ON CONFLICT ({','.join(keys)}) DO UPDATE SET {updates}"
                with_cursor.executemany(query,frame[cols].itertuples(index=False,name=None))
                print(f'Loaded {len(frame):,} rows into {table}')
        finally: with_cursor.close()

if __name__=='__main__':main()
