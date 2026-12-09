"""Submit final evaluation once, only after validation selection is frozen."""
import argparse, hashlib, json
from pathlib import Path
from azure.ai.ml import MLClient, Input, Output, command
from azure.ai.ml.entities import CommandJobLimits
from azure.identity import AzureCliCredential
from azure.core.exceptions import ResourceNotFoundError

p=argparse.ArgumentParser()
p.add_argument('--training-job', required=True)
p.add_argument('--confirm-final-evaluation', action='store_true', required=True)
a=p.parse_args()
root=Path(__file__).resolve().parent
c=MLClient(AzureCliCredential(),'483b3370-66f6-4b98-b256-e0fab7ad451f','rg-ml-davidsanjose','mlw-davidsanjose-final')
t=c.jobs.get(a.training_job)
if t.status != 'Completed':
    raise RuntimeError(f'Training is {t.status}; no test evaluation submitted')
name='final_student_outcomes_20261120_v1'
try:
    existing=c.jobs.get(name)
except ResourceNotFoundError:
    pass
else:
    raise RuntimeError(f'Final evaluation already exists: {existing.name}: {existing.status}; do not rerun')
path=root/'azure_evidence'/a.training_job
c.jobs.download(a.training_job, output_name='results', download_path=str(path))
selection_path=next(path.rglob('selection.json'))
selection=json.loads(selection_path.read_text())
assert selection['test_used'] is False and selection['refit_on_validation'] is False
winner=max(selection['results'],key=lambda r:r['validation_macro_f1'])['candidate']
assert selection['selected_candidate']==winner
model_path=selection_path.parent/'model'
freeze={'training_job':a.training_job,'selection':selection,
        'model_sha256':{str(f.relative_to(model_path)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(model_path.rglob('*')) if f.is_file()}}
freeze_path=root/'azure_evidence'/'frozen_selection_before_test.json'
if freeze_path.exists():
    assert json.loads(freeze_path.read_text())==freeze, 'Existing selection freeze differs; stop'
    print('REUSING_IDENTICAL_SELECTION_FREEZE',flush=True)
else:
    freeze_path.write_text(json.dumps(freeze,indent=2))
print('FROZEN_SELECTION',json.dumps(selection),flush=True)
j=command(name=name,code=str(root/'src'),
    command='bash run_evaluation.sh ${{inputs.model}} ${{inputs.test}} ${{outputs.results}}',
    inputs={'model':Input(type='uri_folder',path=str(model_path),mode='download'),
            'test':Input(type='uri_file',path=str(root/'data/holdout/test.csv'),mode='download')},
    outputs={'results':Output(type='uri_folder',mode='rw_mount')},
    environment=t.environment,compute='cpu-student-outcomes',
    experiment_name='dse6214-student-outcomes',display_name='frozen-pipeline-final-test',
    description=f'One held-out test evaluation; selection frozen from {a.training_job}; no refitting.',
    limits=CommandJobLimits(timeout=1800))
s=c.jobs.create_or_update(j)
print('FINAL_JOB',s.name,flush=True)
print(s.studio_url,flush=True)
