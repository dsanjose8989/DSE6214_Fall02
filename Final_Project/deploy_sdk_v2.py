"""SDK v2 reproduction of the one-replica curated-environment deployment. Explicit --deploy required."""
import argparse
import json
import re
import requests
from datetime import datetime, timezone
from pathlib import Path
from azure.ai.ml import MLClient
from azure.ai.ml.entities import ManagedOnlineEndpoint, ManagedOnlineDeployment, CodeConfiguration, OnlineRequestSettings
from azure.identity import AzureCliCredential
from azure.core.exceptions import ResourceNotFoundError, HttpResponseError

ROOT = Path(__file__).resolve().parent
SUBSCRIPTION = '483b3370-66f6-4b98-b256-e0fab7ad451f'
GROUP = 'rg-ml-davidsanjose'
WORKSPACE = 'mlw-davidsanjose-final'
NAME = 'endpt-20261211-061941'

def safe(value):
    if isinstance(value, dict):
        return {k: ('[REDACTED]' if any(s in k.lower() for s in ['token','password','authorization','secret','primarykey','secondarykey']) else safe(v)) for k,v in value.items()}
    if isinstance(value, list):
        return [safe(v) for v in value]
    if isinstance(value, str):
        return re.sub(r'(https?://[^\s?"<>]+)\?[^\s"<>]+', r'\1?[REDACTED]', value)
    return value

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--deploy', action='store_true')
    args = parser.parse_args()
    if not args.deploy:
        parser.error('No deployment requested. Supply --deploy explicitly to perform Azure operations.')
    evidence = ROOT / 'live_evidence'
    evidence.mkdir(exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    (evidence/'session_start.json').write_text(json.dumps({'start_utc':started,'demonstration_window_minutes':60},indent=2))
    print('SESSION_START_UTC='+started,flush=True)
    client = MLClient(AzureCliCredential(), SUBSCRIPTION, GROUP, WORKSPACE)
    model = client.models.get('dse6214-student-outcomes','1')
    environment_uri = 'azureml://registries/azureml/environments/sklearn-1.5/versions/58'
    try:
        try:
            endpoint = client.online_endpoints.get(NAME)
            if endpoint.provisioning_state != 'Succeeded':
                raise RuntimeError('An existing endpoint is not Succeeded; inspect it before any write.')
        except ResourceNotFoundError:
            print('OPERATION=endpoint_create',flush=True)
            endpoint = client.online_endpoints.begin_create_or_update(ManagedOnlineEndpoint(name=NAME,location='westus2',auth_mode='key',public_network_access='enabled')).result()
        try:
            deployment = client.online_deployments.get('blue',NAME)
            if deployment.provisioning_state != 'Succeeded':
                raise RuntimeError('An existing blue deployment is not Succeeded; inspect instead of duplicating it.')
            if deployment.instance_type != 'Standard_D2as_v4' or deployment.instance_count != 1:
                raise RuntimeError('Existing deployment differs from the documented single-replica configuration.')
        except ResourceNotFoundError:
            print('OPERATION=blue_deployment_create',flush=True)
            deployment = client.online_deployments.begin_create_or_update(ManagedOnlineDeployment(name='blue',endpoint_name=NAME,model=model.id,environment=environment_uri,code_configuration=CodeConfiguration(code=str(ROOT/'deployment/code'),scoring_script='score.py'),instance_type='Standard_D2as_v4',instance_count=1,app_insights_enabled=False,request_settings=OnlineRequestSettings(request_timeout_ms=30000,max_concurrent_requests_per_instance=1))).result()
        if deployment.provisioning_state != 'Succeeded':
            raise RuntimeError('Deployment did not reach Succeeded. Save diagnostics before proceeding.')
        endpoint.traffic = {'blue':100}
        client.online_endpoints.begin_create_or_update(endpoint).result()
        endpoint = client.online_endpoints.get(NAME)
        key = client.online_endpoints.get_keys(NAME).primary_key
        response = requests.post(endpoint.scoring_uri,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},json=json.loads((ROOT/'sample_direct_request.json').read_text()),timeout=45)
        parsed = response.json()
        if response.status_code != 200:
            (evidence/'direct_http_failure.json').write_text(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'http_status':response.status_code,'response':safe(parsed)},indent=2))
            raise RuntimeError('Direct scoring failed; inspect sanitized response before Function deployment.')
        if not isinstance(parsed,list) or len(parsed)!=1:
            raise RuntimeError('Unexpected prediction shape; preserve the raw sanitized result.')
        (evidence/'direct_result.json').write_text(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'endpoint':NAME,'deployment':'blue','http_status':response.status_code,'response':parsed},indent=2))
        print(json.dumps({'endpoint':NAME,'deployment':'blue','state':deployment.provisioning_state,'prediction':parsed}))
    except HttpResponseError as error:
        response = error.response
        headers = dict(response.headers) if response is not None else {}
        try:
            body = response.json() if response is not None else None
        except Exception:
            body = str(error)
        record = {'timestamp_utc':datetime.now(timezone.utc).isoformat(),'operation':'managed online endpoint/deployment workflow','status':getattr(response,'status_code',None),'headers':{k:v for k,v in headers.items() if k.lower() in ['x-ms-correlation-request-id','x-ms-request-id','x-ms-client-request-id']},'error':safe(body)}
        (evidence/'deployment_failure.json').write_text(json.dumps(record,indent=2))
        print(json.dumps(record))
        raise SystemExit('Stopped after Azure failure; no automatic retry.')

if __name__ == '__main__':
    main()
