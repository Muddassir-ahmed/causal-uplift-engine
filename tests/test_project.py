import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from contextlib import closing
from fastapi.testclient import TestClient
from api.main import app
from database.store import ROOT
from database.ingestion import main as ingest
from src.modeling import FEATURES,ARMS
from src.evaluation import gain_curve, uplift_metrics, policy_delta,evaluate_policy
from src.intervention import recommend,score_customers

SAMPLE={'recency':3,'history':125,'mens':1,'womens':0,'zip_code':'Suburban','newbie':0,'channel':'Web'}

class EvaluationTests(unittest.TestCase):
    def test_ipw_constant_score_equals_random_curve(self):
        metrics=uplift_metrics([1,0,1,0],[1,1,0,0],[0,0,0,0],.5)
        self.assertAlmostEqual(metrics['qini_ipw'],0.)
        x,g=gain_curve([1,0,0,0],[1,1,0,0],[4,3,2,1],.5)
        self.assertAlmostEqual(g[-1],.5)
        self.assertAlmostEqual(x[-1],1.)

    def test_policy_delta_no_email_zero_and_known_example(self):
        np.testing.assert_array_equal(policy_delta([1,1,1],[0,1,2],[0,0,0]),[0,0,0])
        np.testing.assert_array_equal(policy_delta([1,1,1],[0,1,2],[1,1,1]),[-3,3,0])
        result=evaluate_policy([1,1,1],[0,1,2],[1,1,1],100,.15,False)
        self.assertAlmostEqual(result['net_value'],-.45)

    def test_recommendation_respects_contact_cap_and_positive_value(self):
        s=pd.DataFrame({'uplift_men':[.03,-.02,.01,.04],'uplift_women':[.01,-.01,.02,-.01]})
        out=recommend(s,100,.15,.5)
        self.assertEqual(out.action_code.tolist(),[1,0,0,1])
        self.assertTrue((out.expected_net_value>=0).all())
        self.assertEqual(recommend(s,100,100,1).action_code.sum(),0)

class ArtifactTests(unittest.TestCase):
    def test_split_disjoint_and_complete(self):
        s=pd.read_csv(ROOT/'data/processed/splits.csv')
        self.assertEqual(len(s),64000)
        self.assertTrue(s.row_id.is_unique)
        self.assertEqual(s.split.value_counts().to_dict(),{'train':38400,'validation':12800,'test':12800})
        p=pd.read_csv(ROOT/'data/processed/test_recommendations.csv')
        self.assertEqual(set(p.row_id),set(s.loc[s.split=='test','row_id']))

    def test_outcomes_do_not_change_scores(self):
        bundle=joblib.load(ROOT/'models/uplift.joblib')
        d=pd.read_csv(ROOT/'data/raw/hillstrom.csv',nrows=20)
        a=score_customers(bundle,d)
        d[['visit','conversion','spend']]=999
        b=score_customers(bundle,d)
        pd.testing.assert_frame_equal(a,b)
        self.assertEqual(bundle['features'],FEATURES)
        self.assertTrue(a[['uplift_men','uplift_women']].abs().le(1).all().all())

    def test_selection_based_on_validation(self):
        result=json.loads((ROOT/'reports/model_results.json').read_text())
        for r in [result['pooled'],*result['campaigns'].values()]:
            expected=max((x for x in r['validation'] if 'Learner' in x['model']),key=lambda x:x['auuc'])
            self.assertEqual(r['selected'],expected['model'])

class IntegrationTests(unittest.TestCase):
    def test_api_batch_db_and_validation(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'SQLITE_PATH':str(Path(d)/'test.db'),'DATABASE_URL':''}):
            ingest()
            with TestClient(app) as client:
                self.assertEqual(client.get('/health').status_code,200)
                self.assertEqual(client.get('/').status_code,200)
                res=client.post('/predict/batch',json={'customers':[SAMPLE,SAMPLE],'budget_fraction':.5})
                self.assertEqual(res.status_code,200,res.text)
                preds=res.json()['predictions']
                self.assertEqual(len(preds),2)
                self.assertLessEqual(sum(p['action_code']!=0 for p in preds),1)
                self.assertEqual(client.post('/predict',json={**SAMPLE,'recency':0}).status_code,422)
                self.assertEqual(client.post('/predict',json={**SAMPLE,'conversion':1}).status_code,422)
            with closing(sqlite3.connect(str(Path(d)/'test.db'))) as conn:
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM experiment_customer').fetchone()[0],64000)
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM recommendation').fetchone()[0],12800)
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM scoring_event').fetchone()[0],1)
                queries=(ROOT/'database/analytical_queries.sql').read_text().split(';')
                for q in queries:
                    if q.strip(): self.assertIsNotNone(conn.execute(q).fetchone())

if __name__=='__main__':unittest.main()
