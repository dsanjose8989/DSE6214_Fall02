# Reproducible commands and observed results
These commands document the actual scope. Do not include keys in command output or shell history. Deployment guard authorization was consumed by the December 8 attempt; another execution needs a new decision.

```bash
az ml online-endpoint list -g rg-ml-davidsanjose -w mlw-davidsanjose-final --query '[].{name:name,state:provisioning_state}' -o json
# Before test: []
python deploy_sdk_v2.py --deploy-after-approval
# Actual execution: SESSION_START_UTC=2026-12-09T06:27:46.536345+00:00
# OPERATION=endpoint_create
# SubscriptionNotRegistered [N/A]; no automatic retry. Exit 1.
az ml online-deployment list -g rg-ml-davidsanjose -w mlw-davidsanjose-final --endpoint-name dse6214-student-outcomes-dsj -o json
# Before cleanup: []
az ml online-endpoint delete -g rg-ml-davidsanjose -w mlw-davidsanjose-final -n dse6214-student-outcomes-dsj --yes --no-wait
az ml online-endpoint list -g rg-ml-davidsanjose -w mlw-davidsanjose-final --query '[].name' -o json
# After cleanup: []
az functionapp function list -g func-lab-rg -n func-lab-dsj --query '[].name' -o json
# ["func-lab-dsj/hello"]
az functionapp show -g func-lab-rg -n func-lab-dsj --query '{name:name,state:state}' -o json
# {"name":"func-lab-dsj","state":"Running"}
```

Future live scoring, only after healthy serving exists: load the endpoint key into memory privately, send sample_direct_request.json with an Authorization bearer header, retain only sanitized status/class/request IDs, then send sample_function_request.json through the Function with private function authentication. The two payloads represent the same enrollment record. No live response exists from this run.

Local fallback evidence: evidence/local_three_record_request.json and evidence/local_http_response.json record HTTP 200 and ["Graduate","Graduate","Graduate"] from a local Microsoft inference HTTP server. evidence/local_function_proxy_response.json records the local Python handler check, explicitly not the deployed Azure Functions host. The current Node route is prepared only.
