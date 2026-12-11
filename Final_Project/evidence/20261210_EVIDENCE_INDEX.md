# December 10 HST deployment and integration evidence

The two earlier endpoint-creation failures remain in azure_failure.json and new_deployment_failure.json, with their original screenshots. 20261210_attempt_timeline.json distinguishes those failures from the later custom-environment deployment failures and the successful public-curated-environment workaround.

The 20261210 files contain exact Azure operation responses, successful endpoint/deployment state, direct HTTP response, deployed Function HTTP test, preservation checks, inference-server logs and the integration screenshot. All are saved observations; reading the report does not call Azure. The direct and Function sample responses are Graduate with HTTP 200.

The submitted curated deployment YAML used the latest label, resolved to version 58. deployment/blue.yml pins that version for reproduction and uses paths relative to deployment/. The source model and original custom-environment files are retained for provenance; the custom environment is not the successful serving environment.

No credentials are included. Application Insights query export was unavailable because the Cloud Shell token audience was unsupported; the exact error is retained. Original failed-attempt screenshots and cleanup are historical, not the final resource state.
