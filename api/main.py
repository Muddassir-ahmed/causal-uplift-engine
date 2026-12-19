from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
import json
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from api.schemas import Customer,BatchRequest
from database.store import init_schema,log_score
from src.intervention import score_customers,recommend

ROOT=Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def load_model():
    return joblib.load(ROOT/'models/uplift.joblib')

@asynccontextmanager
async def lifespan(app):
    load_model(); init_schema(); yield

app=FastAPI(title='Causal Uplift & Intervention Engine',version='1.0',lifespan=lifespan)

@app.get('/',include_in_schema=False)
def dashboard():
    return FileResponse(ROOT/'dashboard/index.html')

@app.get('/health')
def health():
    return {'status':'ok','model_version':load_model()['version']}

@app.get('/metrics')
def metrics():
    return json.loads((ROOT/'reports/model_results.json').read_text(encoding='utf-8'))

@app.post('/predict')
def predict(customer:Customer):
    return predict_batch(BatchRequest(customers=[customer]))

@app.post('/predict/batch')
def predict_batch(request:BatchRequest):
    bundle=load_model()
    features=pd.DataFrame([c.features() for c in request.customers])
    scores=score_customers(bundle,features)
    decisions=recommend(scores,request.contribution_per_conversion,request.contact_cost,request.budget_fraction)
    response={'model_version':bundle['version'],'assumptions':{'contribution_per_conversion':request.contribution_per_conversion,'contact_cost':request.contact_cost,'budget_fraction':request.budget_fraction},'predictions':decisions.to_dict('records'),'note':'Uplift is estimated CATE; response profiles are heuristic. Economics are assumptions.'}
    try: response['event_id']=log_score(bundle['version'],request.model_dump(),response)
    except Exception as exc: raise HTTPException(status_code=503,detail='Scoring storage unavailable') from exc
    return response
