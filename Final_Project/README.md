# Predicting Student Outcomes at Enrollment

David L. San Jose, DSE6214 Cloud Computing, December 2026.

**Final project: live Azure ML deployment and Azure Function integration succeeded.** This folder preserves the complete progression: two failed endpoint-creation attempts, later custom-environment ImageBuildFailure, unsuccessful workspace-key synchronization workaround, and successful serving through public curated sklearn-1.5 version 58.

- [Read the revised report PDF](DSE6214_Final_Project_SanJose_Draft.pdf)
- [Open the revised matching notebook](DSE6214_Final_Project_SanJose_Draft.ipynb)
- [Read the Markdown report](REPORT.md)
- [Deployment history and final status](DEPLOYMENT_STATUS.md)
- [New evidence index](evidence/20261210_EVIDENCE_INDEX.md)
- [Full attempt timeline](evidence/20261210_attempt_timeline.json)
- [Live Function test and hello preservation](evidence/20261210_function_test.json)

The PDF and notebook retain their historical filenames so existing links keep working. Screenshots and evidence logs redact account and subscription details where noted; test outcomes are unchanged.

## Final observed serving state

| Component | Verified result |
| --- | --- |
| Managed endpoint | endpt-20261211-061941; Succeeded |
| Deployment | blue; one Standard_D2as_v4; 100% traffic |
| Environment | azureml://registries/azureml/environments/sklearn-1.5/versions/58 |
| Direct ML inference | HTTP 200; ["Graduate"] |
| Function POST /api/predict | HTTP 200; ["Graduate"] |
| Existing hello | Preserved; HTTP 200 |
| Invalid fields / missing Function key | HTTP 400 / 401 |

The model remains the original frozen random forest. Test accuracy is 59.34%, macro F1 0.4666, and Enrolled recall 8.4%; deployment success does not improve those metrics. See the executive summary for dataset provenance, advising use and limitations.

## Reproduce the report without Azure calls

```bash
python -m pip install -r requirements-report.txt
python export_report.py DSE6214_Final_Project_SanJose_Draft.ipynb DSE6214_Final_Project_SanJose_Draft.pdf
python verify_package.py
```

The notebook is a report with embedded figures, not an automatic training or deployment job. Verification reads saved data, metrics and HTTP evidence only. The original model, splits, source-data hash and final evaluation remain unchanged. SHA256SUMS.json records the revised files.

## Code and evidence

`deployment/blue.yml` pins the working curated environment; `deployment/endpoint.yml` names the working endpoint. `function/predict/` contains the deployed Node.js handler and bindings. `sample_direct_request.json` and `sample_function_request.json` contain the same enrollment example. `COMMANDS.md` records the workflow. Custom environment files are retained as historical provenance. Model-training and final-test scripts retain their explicit execution guards.

Original endpoint errors are preserved in `evidence/azure_failure.json` and `evidence/new_deployment_failure.json`. New evidence uses the 20261210 prefix, reflecting the HST work date. Operation timestamps use UTC. Failed-attempt cleanup screenshots describe those earlier attempts, not the final live state.

The repository is public. No ML key or Function key is committed. The recorded endpoint and Function tests required authentication. These are saved results, not a live service. Scaling, blue/green rollout, load testing and Application Insights trace export were not demonstrated; the report explains the trace-export authentication limitation.

## Data attribution

Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). Predict Students’ Dropout and Academic Success [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89 (CC BY 4.0). Accessed December 2026. See DATA_PREPARATION.md and the report references.
