# Deployment and report commands

The current report and notebook use saved observations. Rendering does not call Azure or retrain the model.

```bash
python export_report.py DSE6214_Final_Project_SanJose_Draft.ipynb DSE6214_Final_Project_SanJose_Draft.pdf
python verify_package.py
```

## Actual successful CLI workflow

```bash
az account set --subscription 483b3370-66f6-4b98-b256-e0fab7ad451f
az configure --defaults group=rg-ml-davidsanjose workspace=mlw-davidsanjose-final
az ml environment show -n sklearn-1.5 --label latest --registry-name azureml
az ml online-endpoint create -f deployment/endpoint.yml
az ml online-deployment create -n blue --endpoint-name endpt-20261211-061941 -f deployment/blue.yml --all-traffic
az ml online-endpoint invoke -n endpt-20261211-061941 --request-file sample_direct_request.json
```

The live latest-label reference resolved to curated version 58. The reproduction YAML pins version 58. Do not rerun endpoint creation or recreate an existing healthy deployment merely to render the report. The failed custom environment required deletion/recreation because Azure reported its initial provisioning state unrecoverable. That failed deployment was removed before the successful curated deployment.

## Function integration

The predict function was created with the Microsoft.Web function-scoped API, using the files in function/predict/. hello was not updated. AML_SCORING_URI and AML_ENDPOINT_KEY were configured in Function App settings; existing settings were retained. The Function and ML keys were used in memory/private configuration and are not in this repository.

```bash
curl -X POST "$FUNCTION_PREDICT_URL" \
  -H "Content-Type: application/json" \
  -H "x-functions-key: $FUNCTION_KEY" \
  --data @sample_function_request.json
```

Observed response: HTTP 200, ["Graduate"]. Endpoint key authentication remains enabled. See evidence/20261210_function_test.json for the exact test, validation/authentication checks and hello response.

## Diagnostic history

Both original endpoint-creation failures and subsequent ImageBuildFailure responses are preserved. Workspace sync-keys completed successfully but did not resolve the custom environment failure. The working solution used the public curated environment. No exact provider-level root cause is claimed. No model retraining or held-out re-evaluation occurred during deployment troubleshooting.
