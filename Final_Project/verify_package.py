"""Verify preserved artifacts and report inputs; never fit, score or call Azure."""
from pathlib import Path
import csv,json,hashlib,math

r=Path(__file__).resolve().parent
raw=r/'data/raw/data.csv'
assert hashlib.sha256(raw.read_bytes()).hexdigest()=='3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae'
rows=list(csv.DictReader(raw.open(),delimiter=';'))
assert len(rows)==4424 and len(rows[0])==37
assert not any(v=='' for row in rows for v in row.values())
assert len({tuple(row.values()) for row in rows})==4424
m=json.loads((r/'data/split_manifest.json').read_text())
sets=[]
for name,size in [('train',3096),('validation',664),('test',664)]:
 p=r/'data'/('holdout' if name=='test' else 'train_val')/(name+'.csv')
 entry=m['splits'][name]
 assert entry['rows']==size
 assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256']
 sets.append(set(entry['source_row_ids']))
assert len(set.union(*sets))==4424
assert not (sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
s=json.loads((r/'results/training/selection.json').read_text())
assert s['selected_candidate']=='random_forest' and s['test_used'] is False and s['refit_on_validation'] is False
assert s['encoded_features']==58
assert math.isclose(s['results'][2]['validation_macro_f1'],0.4454869099548058)
report=json.loads((r/'results/final/classification_report.json').read_text())
assert math.isclose(report['accuracy'],394/664)
assert math.isclose(report['macro avg']['f1-score'],0.4665871504593748)
assert math.isclose(report['Enrolled']['recall'],10/119)
cm=list(csv.reader((r/'results/final/confusion_matrix.csv').open()))
assert [[int(x) for x in row[1:]] for row in cm[1:]]==[[121,9,84],[39,10,70],[55,13,263]]
d=json.loads((r/'sample_direct_request.json').read_text())['input_data']
f=json.loads((r/'sample_function_request.json').read_text())['data'][0]
assert d['data']==[[f[k] for k in d['columns']]]
assert len(d['columns'])==8
local=json.loads((r/'evidence/local_http_response.json').read_text())
assert local['status']==200 and local['response']==['Graduate']*3
failure=json.loads((r/'evidence/new_deployment_failure.json').read_text())
assert failure['error']['status']=='Failed'
assert failure['error']['error']['code']=='SubscriptionNotRegistered'
nb=json.loads((r/'DSE6214_Final_Project_SanJose_Draft.ipynb').read_text())
assert nb['nbformat']==4 and all(c['cell_type']=='markdown' for c in nb['cells'])
assert all(c['attachments'] for c in nb['cells'] if 'attachment:' in c['source'])
live=json.loads((r/'evidence/20261210_direct_http_response.json').read_text())
assert live['http_status']==200 and json.loads(live['response_body'])==['Graduate']
fn=json.loads((r/'evidence/20261210_function_test.json').read_text())
assert fn['prediction']['http_status']==200 and json.loads(fn['prediction']['body'])==['Graduate']
assert fn['hello_after']['http_status']==200
assert fn['invalid_input']['http_status']==400 and fn['without_function_key']['http_status']==401
assert all(json.loads((r/'evidence/20261210_hello_preservation.json').read_text()).values())
dep=json.loads((r/'evidence/20261210_curated_deployment.json').read_text())
assert dep['provisioning_state']=='Succeeded' and dep['instance_count']==1
assert dep['environment'].endswith('/sklearn-1.5/versions/58')
assert len([c for c in nb['cells'] if c.get('attachments')])==7
assert '## Executive summary' in (r/'REPORT.md').read_text()
print('PASS: data/split/model provenance, saved metrics, both endpoint failures, curated deployment, direct and Function HTTP 200, hello preservation, authentication/validation and seven embedded notebook figures. No Azure calls or retraining executed.')
