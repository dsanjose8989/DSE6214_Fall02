"""Serving wrapper only. Loads the frozen pipeline; never fits or evaluates it."""
import json, os
from pathlib import Path
import mlflow.sklearn
import pandas as pd
FEATURES=['Application mode','Course','Daytime/evening attendance','Previous qualification','Application order','Previous qualification (grade)','Admission grade','Age at enrollment']
INTEGER_FIELDS=FEATURES[:5]+[FEATURES[7]]
def init():
    global model
    roots=list(Path(os.environ['AZUREML_MODEL_DIR']).rglob('MLmodel'))
    if len(roots)!=1: raise RuntimeError('Expected exactly one frozen MLflow model')
    model=mlflow.sklearn.load_model(str(roots[0].parent))
def run(raw_data):
    body=json.loads(raw_data) if isinstance(raw_data,str) else raw_data
    payload=body['input_data']
    frame=pd.DataFrame(payload['data'],columns=payload['columns'])[FEATURES]
    for name in INTEGER_FIELDS: frame[name]=frame[name].astype('int64')
    for name in set(FEATURES)-set(INTEGER_FIELDS): frame[name]=frame[name].astype('float64')
    return model.predict(frame).tolist()
