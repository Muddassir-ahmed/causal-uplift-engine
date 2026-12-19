"""Train leakage-safe meta-learners on pre-campaign customer features."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression, Ridge

FEATURES = ['recency','history_segment','history','mens','womens','zip_code','newbie','channel']
NUMERIC = ['recency','history','mens','womens','newbie']
CATEGORICAL = ['history_segment','zip_code','channel']
ARMS = ['No E-Mail','Mens E-Mail','Womens E-Mail']
ARM_CODE = {name: i for i, name in enumerate(ARMS)}


def make_preprocessor():
    return ColumnTransformer([('numeric', StandardScaler(), NUMERIC),
                              ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL)])


def logistic(c):
    return LogisticRegression(C=c, max_iter=1000, solver='lbfgs')


class MetaLearner:
    """Binary randomized treatment learner. X-learner gives separate CATE and response estimates."""
    def __init__(self, kind, c=0.1, propensity=0.5):
        self.kind, self.c, self.propensity = kind, c, propensity

    @staticmethod
    def _s_design(x, t):
        t = np.asarray(t).reshape(-1, 1)
        return np.hstack([x, t, x*t])

    def fit(self, features, treatment, y):
        self.preprocessor = make_preprocessor()
        x = self.preprocessor.fit_transform(features[FEATURES])
        t, y = np.asarray(treatment, dtype=int), np.asarray(y, dtype=int)
        self.ate = float(y[t == 1].mean() - y[t == 0].mean())
        self.control_rate = float(y[t == 0].mean())
        if self.kind == 'ate':
            return self
        if self.kind == 'propensity':
            self.model = logistic(self.c).fit(x, y)
        elif self.kind == 's':
            self.model = logistic(self.c).fit(self._s_design(x,t), y)
        elif self.kind in ('t','x'):
            self.m0 = logistic(self.c).fit(x[t == 0], y[t == 0])
            self.m1 = logistic(self.c).fit(x[t == 1], y[t == 1])
            if self.kind == 'x':
                d0 = self.m1.predict_proba(x[t == 0])[:,1] - y[t == 0]
                d1 = y[t == 1] - self.m0.predict_proba(x[t == 1])[:,1]
                self.g0 = Ridge(alpha=1/self.c).fit(x[t == 0], d0)
                self.g1 = Ridge(alpha=1/self.c).fit(x[t == 1], d1)
        else:
            raise ValueError(f'Unknown learner: {self.kind}')
        return self

    def predict(self, features):
        x = self.preprocessor.transform(features[FEATURES])
        n = len(x)
        if self.kind == 'ate':
            p0 = np.full(n, self.control_rate); p1 = p0 + self.ate
            return self._result(p0, p1, p1-p0)
        if self.kind == 'propensity':
            # Ranking baseline only: no two potential response probabilities.
            return {'score': self.model.predict_proba(x)[:,1]}
        if self.kind == 's':
            p0 = self.model.predict_proba(self._s_design(x,np.zeros(n)))[:,1]
            p1 = self.model.predict_proba(self._s_design(x,np.ones(n)))[:,1]
            tau = p1-p0
        else:
            p0 = self.m0.predict_proba(x)[:,1]; p1 = self.m1.predict_proba(x)[:,1]
            tau = p1-p0 if self.kind == 't' else self.propensity*self.g0.predict(x)+(1-self.propensity)*self.g1.predict(x)
        return self._result(p0, p1, np.clip(tau,-1,1))

    @staticmethod
    def _result(p0,p1,tau):
        return {'p0':p0,'p1':p1,'uplift':tau,'score':tau}


def candidates(propensity):
    yield 'ATE baseline', MetaLearner('ate', propensity=propensity)
    yield 'Purchase propensity', MetaLearner('propensity', c=.1, propensity=propensity)
    for kind in ('s','t','x'):
        for c in (.01,.1,1.):
            yield f'{kind.upper()}-Learner (C={c:g})', MetaLearner(kind,c,propensity)
