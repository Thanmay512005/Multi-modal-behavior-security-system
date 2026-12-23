from statistics import median
import numpy as np
from sklearn.ensemble import IsolationForest
from .features import FEATURES, KEYBOARD, MOUSE

def deviation(value, values):
    center=median(values); mad=median([abs(x-center) for x in values])
    scale=max(1.4826*mad,abs(center)*0.05,5.0)
    return abs(value-center)/scale

def score(baseline,current):
    if len(baseline)<3: raise ValueError('Collect at least 3 trusted baseline samples first')
    dev={k:deviation(current[k],[x[k] for x in baseline]) for k in FEATURES}
    keyboard=sum(dev[k] for k in KEYBOARD)/len(KEYBOARD)
    mouse=sum(dev[k] for k in MOUSE)/len(MOUSE)
    weighted=sum(min(dev[k],8) for k in FEATURES)/len(FEATURES)
    statistical=float(np.clip((weighted-1)/3.5,0,1)*100)
    model_used=len(baseline)>=8; model_score=0
    if model_used:
        matrix=np.array([[x[k] for k in FEATURES] for x in baseline])
        model=IsolationForest(n_estimators=120,contamination=.12,random_state=42).fit(matrix)
        raw=float(model.decision_function(np.array([[current[k] for k in FEATURES]]))[0])
        model_score=float(np.clip((.12-raw)/.24,0,1))
    risk=float(np.clip(statistical*.8+model_score*20,0,100))
    return {'risk_score':round(risk,1),'keyboard_deviation':round(min(keyboard/4,1)*100,1),'mouse_deviation':round(min(mouse/4,1)*100,1),'feature_deviations':{k:round(v,2) for k,v in dev.items()},'model_used':model_used,'baseline_samples':len(baseline),'confidence':'high' if len(baseline)>=12 else 'moderate' if len(baseline)>=6 else 'initial'}
