[Open the self-contained report PDF (DRAFT)](DSE6214_Final_Project_SanJose_Draft.pdf)

# Week 08 - Final project: Predicting Student Outcomes at Enrollment
David L. San Jose | DSE6214 Cloud Computing | December 2026

**DRAFT: healthy Azure deployment and live inference are missing.** Completed training and final evaluation are preserved. The approved December 8 HST SDK v2 endpoint attempt failed again with `SubscriptionNotRegistered [N/A]`; the partial endpoint was deleted. No live prediction or Azure Function result is claimed. David must review the reflection before submission.

## File index

| File or folder | Purpose |
|---|---|
| [Matching notebook](DSE6214_Final_Project_SanJose_Draft.ipynb) | Report source with embedded evidence figures; no automatic Azure calls |
| [REPORT.md](REPORT.md) | Readable companion text; figures in evidence/ |
| [export_report.py](export_report.py) | Render the PDF directly from notebook Markdown/attachments |
| [DATA_PREPARATION.md](DATA_PREPARATION.md) | UCI source, license, hash checks and split policy |
| [prepare_data.py](prepare_data.py), [src/](src/) | Data preparation, candidate training and frozen final evaluation |
| [results/](results/) | Saved validation metrics, test metrics, predictions and confusion matrix |
| [artifacts/serving_pipeline/](artifacts/serving_pipeline/) | Frozen MLflow preprocessing-plus-classifier artifact; no refitting |
| [deployment/](deployment/), [deploy_sdk_v2.py](deploy_sdk_v2.py) | SDK v2 endpoint workflow, YAML and scoring script |
| [function/](function/) | Prepared Node 24 HTTP predict route and private configuration template |
| [sample_direct_request.json](sample_direct_request.json), [sample_function_request.json](sample_function_request.json) | Same enrollment record for future live comparison |
| [evidence/](evidence/) | Referenced figures, actual local fallback responses, and exact Azure failure |
| [DEPLOYMENT_STATUS.md](DEPLOYMENT_STATUS.md) | Approved retry, cleanup and current limitations |
| [COMMANDS.md](COMMANDS.md) | Reproducible commands and observed results |
| [requirements-client.txt](requirements-client.txt), [environment.yml](environment.yml), [requirements-runtime-lock.txt](requirements-runtime-lock.txt) | Pinned client/report and preserved training runtime dependencies |
| [INSTRUCTOR_ACCESS.md](INSTRUCTOR_ACCESS.md) | Private-repository access audit; invitation needs approval |

## Reproduce the report without retraining

Use Python 3.12 in an isolated environment. Open the notebook as a report; its Markdown cells include the figures as attachments. Rendering does not submit jobs or score students.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-report.txt
python export_report.py DSE6214_Final_Project_SanJose_Draft.ipynb DSE6214_Final_Project_SanJose_Draft.pdf
python verify_package.py
```

The verification script checks saved metrics, split disjointness, source-file hash, and the direct/Function sample equivalence. It never trains or evaluates the model. PDF export is deterministic in content/layout; Library provenance metadata can change final PDF bytes. SHA256SUMS.json identifies the delivered copy.

## Data and model reproduction

The included public UCI data are credited in DATA_PREPARATION.md. The raw file SHA-256 is `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae`. `python prepare_data.py` reproduces the stratified seed-42 3096/664/664 split after checking that hash. Do not substitute another download or resplit silently.

Training code fits preprocessing only on training rows. The complete fitted pipeline produces 58 encoded features from eight enrollment predictors. Saved model dependencies are in artifacts/serving_pipeline/requirements.txt; only load this trusted project artifact in an isolated environment. The full runtime freeze documents the actual training environment. Do not rerun the completed held-out evaluation to tune or replace these results.

Azure job submission files are provided for provenance and future authorized reproduction. They contain explicit submission guards. `submit_final.py` refuses to submit the existing final run again. Current completed runs should be reused rather than recreated.

## Azure run IDs and results

Experiment: `dse6214-student-outcomes`; workspace: `mlw-davidsanjose-final`; group: `rg-ml-davidsanjose`; region: West US 2.

| Run | ID |
|---|---|
| Successful parent comparison | `purple_drop_d1r0fd6ryr` |
| Majority baseline child | `26fa7a08-80f9-49c5-bae2-e81b98d625d6` |
| Logistic regression child | `111d2440-af7b-4827-a71c-841d43f8ae78` |
| Random forest child | `f998cab5-2fb1-46f5-9d5b-adf71cdaf06f` |
| Held-out final evaluation | `final_student_outcomes_20261120_v1` |
| Successful serving-image build | `imgbldrun_264f11f` |

Registered model `dse6214-student-outcomes:1`; environment `dse6214-rf-serving:1`. Reuse these assets. The selected forest's validation macro F1 is 0.4455; held-out accuracy is 59.34%, macro F1 0.4666, and Enrolled recall is only 10/119 (8.4%). See the report for implications and limitations.

## Deployment and test limitations

The approved one-replica SDK v2 attempt failed before blue deployment creation, scoring URI allocation or Function modification. New operation-status correlation ID: `fdcc1444-f1ea-411a-ada6-f2773478db3d`. No additional retry, provider registration, permission change or quota request was made. The old and new failures identify no specific missing provider. Current provider registration is not proof that the cause is resolved.

Local HTTP and local Python handler responses in evidence/ are real saved fallback results for three training examples. They are **not live Azure ML or deployed Azure Function results**. The prepared Node route has not been deployed/tested. There is no verified live response file. Scaling and blue/green rollout have not been demonstrated.

No endpoint is retained. Whether evidence-only grading is acceptable has not been confirmed with the instructor. GitHub publication/access status is recorded separately and must not be inferred merely from the presence of this README in a local package.

## Attribution

Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). Predict Students' Dropout and Academic Success [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89 (CC BY 4.0).

Microsoft Python SDK v2 tutorial: https://learn.microsoft.com/en-us/azure/machine-learning/tutorial-deploy-model?view=azureml-api-2 . The model/scorer were adapted; second deployment and scaling steps remain unperformed.

OpenAI ChatGPT (R2) assisted with code, workflow planning, Azure diagnosis, evidence organization, report assembly and reflection drafting, November-December 2026. Reported outputs were checked against saved Azure artifacts. David reviews and submits his coursework himself.
