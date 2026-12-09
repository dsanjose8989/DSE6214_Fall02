"""SDK v2 preparation only by default. Does not create compute or endpoints."""
import argparse
from pathlib import Path

def main():
    from azure.ai.ml import MLClient, Input, Output, command
    from azure.ai.ml.entities import Environment, CommandJobLimits
    from azure.identity import DefaultAzureCredential
    parser = argparse.ArgumentParser()
    parser.add_argument('--compute', default='cpu-student-outcomes')
    parser.add_argument('--submit-approved-job', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    if not (root/'data/train_val/train.csv').exists():
        raise FileNotFoundError('Run prepare_data.py before submission.')
    client = MLClient(DefaultAzureCredential(), '483b3370-66f6-4b98-b256-e0fab7ad451f',
                      'rg-ml-davidsanjose', 'mlw-davidsanjose-final')
    job = command(
        code=str(root/'src'),  # test.csv and raw dataset are OUTSIDE code upload
        command='python train.py --data ${{inputs.train_val}} --output ${{outputs.results}}',
        inputs={'train_val': Input(type='uri_folder', path=str(root/'data/train_val'), mode='download')},
        outputs={'results': Output(type='uri_folder', mode='rw_mount')},
        environment=Environment(name='dse6214-student-outcomes-env',
             image='mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu22.04@sha256:b0f944e91073d89724c569a44484bbdc9045a16a0034a9260e647052e73d365a',
             conda_file=str(root/'environment.yml')),
        compute=args.compute, experiment_name='dse6214-student-outcomes',
        display_name='enrollment-baseline-logreg-forest',
        description='Training-only preprocessing; validation macro F1 selection; no test input.',
        limits=CommandJobLimits(timeout=1800),
    )
    if not args.submit_approved_job:
        print('Prepared only. No job submitted. After compute approval, pass --submit-approved-job.')
        return
    client.compute.get(args.compute)  # fail if compute is missing; never provision it implicitly
    submitted = client.jobs.create_or_update(job)
    print(submitted.name)
    print(submitted.studio_url)

if __name__ == '__main__':
    main()
