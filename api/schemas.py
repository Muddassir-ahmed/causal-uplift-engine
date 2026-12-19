from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

class Customer(BaseModel):
    model_config=ConfigDict(extra='forbid')
    recency:int=Field(ge=1,le=12)
    history:float=Field(ge=0,le=100000,allow_inf_nan=False)
    mens:Literal[0,1]
    womens:Literal[0,1]
    zip_code:Literal['Urban','Rural','Surburban','Suburban']
    newbie:Literal[0,1]
    channel:Literal['Web','Phone','Multichannel']

    def features(self):
        d=self.model_dump()
        d['zip_code']='Surburban' if d['zip_code']=='Suburban' else d['zip_code']
        bands=['1) $0 - $100','2) $100 - $200','3) $200 - $350','4) $350 - $500','5) $500 - $750','6) $750 - $1,000','7) $1,000 +']
        d['history_segment']=bands[sum(d['history']>=b for b in (100,200,350,500,750,1000))]
        return d

class BatchRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    customers:list[Customer]=Field(min_length=1,max_length=5000)
    contribution_per_conversion:float=Field(default=100,ge=0,le=100000,allow_inf_nan=False)
    contact_cost:float=Field(default=.15,ge=0,le=100000,allow_inf_nan=False)
    budget_fraction:float=Field(default=1,ge=0,le=1,allow_inf_nan=False)
