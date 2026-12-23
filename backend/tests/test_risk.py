import pytest
from app.features import FEATURES, validate_features
from app.risk import score

def sample(n=0):
    base=[180,35,90,18,.19,420,110,12,520,42,.68,.2]
    return {k:v+n for k,v in zip(FEATURES,base)}

def test_schema_validation():
    with pytest.raises(ValueError): validate_features({'bad':1})

def test_risk_is_bounded():
    result=score([sample(i*.1) for i in range(10)],sample(.2))
    assert 0<=result['risk_score']<=100 and result['model_used']

def test_anomaly_increases_risk():
    baseline=[sample(i*.1) for i in range(10)]
    odd=sample(.2); odd['key_interval_mean_ms']=900; odd['mouse_speed_mean_px_s']=1800
    assert score(baseline,odd)['risk_score']>score(baseline,sample(.2))['risk_score']
