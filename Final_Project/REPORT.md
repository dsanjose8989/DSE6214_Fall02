# Predicting Student Outcomes at Enrollment

**David L. San Jose**

DSE6214 - Cloud Computing

**December 2026**

**DRAFT - live Azure deployment failed; Function evidence missing**

This report documents completed Azure ML training and held-out evaluation of a three-class enrollment-time classifier. The selected random forest achieved **59.34% test accuracy** and **0.4666 test macro F1**. Its very low recall for Enrolled students limits its usefulness for individual support decisions. The completed artifacts are preserved; no training or final evaluation was repeated for this report.

| Rubric category | Points | Evidence status |
| --- | --- | --- |
| 1. Problem and dataset | 10 | Documented |
| 2. Data preparation | 15 | Code, split provenance and checks |
| 3. Training | 20 | Completed Azure experiment and saved validation metrics |
| 4. Evaluation | 15 | Completed held-out run, per-class metrics and matrix |
| 5. Deployment | 20 | Model/environment/image verified; new endpoint attempt failed; healthy endpoint missing |
| 6. Endpoint testing | 10 | Local HTTP only; live direct and Function results missing |
| 7. Reflection | 10 | Five paragraphs; David review required |

**Audit basis.** Project Requirements.docx (five-page rubric), DSE6214 Syllabus FA2-26 Lowhorn.docx (project requirements and December 18 deadline), the latest saved Deployment Ready ZIP, the November 24 diagnosis, and the December 8 HST Azure inspection. The newest Deployment Ready copy matched the recovered source files. Figures and numbers below come from saved completed runs. This is a draft, not a claim that the deployment and endpoint-testing requirements have been met.

<!-- PAGEBREAK -->

## 1. Problem and dataset - 10 points

The task is supervised, three-class classification: predict **Dropout, Enrolled, or Graduate** from eight fields available at enrollment. The target describes status at the normal end of the course. Enrolled means the student was still enrolled then, not that eventual completion is known. The intended use is an exploratory early-support prototype: identify patterns that could inform a human-reviewed support process. It is not validated for admissions, eligibility, placement, or automatic intervention decisions.

The public UCI Predict Students' Dropout and Academic Success dataset contains **4,424 students**, 36 original predictors and one target (37 columns in the audited semicolon-delimited file). It originates from a Portuguese higher education institution and includes both enrollment information and later semester performance. Only the enrollment subset is used here. The source is credited under CC BY 4.0 [1].

| Outcome | Records | Share |
| --- | --- | --- |
| Dropout | 1421 | 32.12% |
| Enrolled | 794 | 17.95% |
| Graduate | 2209 | 49.93% |

**Assumptions and limitations.** The retained fields are assumed to be available at the intended prediction time and to retain the source definitions. Categories such as program and qualification are institution-specific. A random split does not test a future cohort or another university. The data are observational and cannot establish why a student leaves or whether a particular intervention would help. Historical differences and proxies such as age and program require fairness and governance review before use. No calibration, subgroup fairness, or intervention-effectiveness claim is made.

The original target balance favors Graduate, which makes accuracy alone inadequate. Macro F1 gives each class equal weight and was chosen before opening the final test results. The public data contain no names or direct identifiers in the included request; no UH student records were used.

<!-- PAGEBREAK -->

## 2. Data preparation - 15 points

The preparation code verifies the exact raw-file SHA-256, trims column-name whitespace, checks the expected **4,424 x 37** shape, checks all three target labels, and asserts **zero missing values and zero exact duplicate rows**. These file-level checks were reconfirmed during assembly. The package preserves the original bytes and row IDs; it does not silently download a different revision or resplit the data.

| Predictor | Treatment |
| --- | --- |
| Application mode | Categorical: mode imputation, one-hot encoding |
| Course | Categorical: mode imputation, one-hot encoding |
| Daytime/evening attendance | Categorical: mode imputation, one-hot encoding |
| Previous qualification | Categorical: mode imputation, one-hot encoding |
| Application order | Numeric: median imputation, standardization |
| Previous qualification (grade) | Numeric: median imputation, standardization |
| Admission grade | Numeric: median imputation, standardization |
| Age at enrollment | Numeric: median imputation, standardization |

Semester grades, curricular-unit credits, approvals and other post-enrollment outcomes were excluded to avoid information leakage. Financial/status fields with unclear enrollment-time availability were also excluded. Coded categories are treated as categories rather than ordered quantities; unknown categories at serving time are ignored by the fitted OneHotEncoder. Defensive imputation is retained even though this source file has no missing values.

| Split | Rows | How used |
| --- | --- | --- |
| Training | 3096 | Fit each candidate and its preprocessing |
| Validation | 664 | Select highest macro F1 |
| Test | 664 | One final held-out evaluation |

A two-stage stratified 70/15/15 split uses seed 42. Source-row ID sets are disjoint. For each candidate, imputation values, category vocabulary and scaling parameters were fitted only on the **3,096 training rows**. The fitted transformation yields **58 encoded features** (54 categorical outputs plus four numeric fields). Validation and test use transform/predict only. The winning pipeline was frozen without refitting on validation. The training job had no test-file input or test path. Hashes and exact row IDs are in data/split_manifest.json.

<!-- PAGEBREAK -->

## 3. Training - 20 points

Custom training ran in Azure ML experiment **dse6214-student-outcomes**, workspace **mlw-davidsanjose-final**, resource group **rg-ml-davidsanjose**, West US 2. The successful parent comparison run is **purple_drop_d1r0fd6ryr**. MLflow recorded candidate parameters, validation metrics, input hashes and the complete preprocessing-plus-classifier Pipeline. The retained training configuration used a Standard_A2_v2 cluster with minimum zero and maximum one node; no new training was required for assembly.

| Candidate | Key parameters | Validation accuracy | Macro F1 |
| --- | --- | --- | --- |
| Majority baseline | most_frequent | 50.00% | 0.2222 |
| Logistic regression | C=1; max_iter=3000; seed=42 | 57.23% | 0.4379 |
| Random forest | 300 trees; min leaf=2; seed=42; n_jobs=1 | 57.53% | 0.4455 |

The forest uses Gini splitting and sqrt feature selection. Logistic regression uses the lbfgs solver with L2 regularization. Highest validation macro F1 selected the random forest; its advantage over logistic regression is modest (about 0.0076), so the result should not be read as broad algorithm superiority. The baseline is needed to make the gain over always predicting Graduate visible. Ties would use the predeclared candidate order; no test-set search was performed.

| Recorded run | Azure run ID |
| --- | --- |
| Majority child | 26fa7a08-80f9-49c5-bae2-e81b98d625d6 |
| Logistic child | 111d2440-af7b-4827-a71c-841d43f8ae78 |
| Forest child | f998cab5-2fb1-46f5-9d5b-adf71cdaf06f |
| Final evaluation | final_student_outcomes_20261120_v1 |

After a temporary shell session expired, selection provenance was recovered by verifying model files against the versioned input used for final evaluation. The recovered record is labeled in the source package. The saved selection explicitly records test_used=false and refit_on_validation=false. Core model runtime pins are scikit-learn 1.5.2, MLflow 2.15.1, NumPy 1.26.4 and pandas 2.2.3; the full saved runtime freeze and serving environment accompany the code.

<!-- PAGEBREAK -->

## 3. Training evidence (continued)

![Figure 1. Completed Azure ML parent comparison run, saved November 20, 2026. The successful run is purple_drop_d1r0fd6ryr.](evidence/03_training_completed.jpg)

*Figure 1. Completed Azure ML parent comparison run, saved November 20, 2026. The successful run is purple_drop_d1r0fd6ryr.*

![Figure 2. Validation macro F1 from the saved completed comparison. Validation, rather than test performance, selected the model.](evidence/validation_comparison.png)

*Figure 2. Validation macro F1 from the saved completed comparison. Validation, rather than test performance, selected the model.*

<!-- PAGEBREAK -->

## 4. Evaluation - 15 points

The frozen selected Pipeline was evaluated once in completed Azure job **final_student_outcomes_20261120_v1**. The job loads the saved pipeline and predicts on 664 held-out records; it does not fit, select, tune or refit. Saved test accuracy is **0.5933735 (59.34%)**, and macro F1 is **0.4665872 (0.4666)**. These results and their limitations are unchanged.

| Actual class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Dropout | 0.5628 | 0.5654 | 0.5641 | 214 |
| Enrolled | 0.3125 | 0.0840 | 0.1325 | 119 |
| Graduate | 0.6307 | 0.7946 | 0.7032 | 331 |

![Figure 3. Held-out confusion matrix from the saved Azure predictions. Rows are actual classes; columns are predicted classes.](evidence/confusion_matrix.png)

*Figure 3. Held-out confusion matrix from the saved Azure predictions. Rows are actual classes; columns are predicted classes.*

There were **270 errors**. The model identified only **10 of 119 Enrolled students (8.4% recall)**; 39 were predicted Dropout and 70 Graduate. If used to organize support, 109 still-enrolled students would not be recognized as such, and a Graduate prediction could create false reassurance. The model also missed 93 of 214 Dropout cases, including 84 labeled Graduate. Graduate recall of 79.46% partly explains why aggregate accuracy looks better than minority-class detection. A serving success would demonstrate technical integration, not resolve these weaknesses.

Further work would require new development/validation data, temporal and external validation, calibrated probabilities, class-sensitive objectives and an appropriate human review process. Repeatedly tuning against this test set would invalidate its held-out role; no such tuning was performed.

<!-- PAGEBREAK -->

## 4. Completed final-test evidence (continued)

![Figure 4. Azure ML completed held-out evaluation with recorded accuracy and macro F1, saved November 20, 2026.](evidence/04_final_evaluation_completed.jpg)

*Figure 4. Azure ML completed held-out evaluation with recorded accuracy and macro F1, saved November 20, 2026.*

The package includes machine-readable final_test_metrics.json, classification_report.json, confusion_matrix.csv and test_predictions.csv. The matrix diagonal is 121 Dropout, 10 Enrolled and 263 Graduate, totaling 394 correct out of 664. Matrix rows sum to the reported class supports. Precision, recall and F1 in the report are taken from the saved classification report, not estimated from a screenshot.

**Reproducibility boundary.** Opening this notebook does not start Azure jobs or execute inference. Report construction reads saved metrics and figures only. The original model bytes and evaluation outputs are preserved. Any future model improvement should be treated as a new experiment with a new evaluation plan, rather than a revision of these observed results.

<!-- PAGEBREAK -->

## 5. Deployment - 20 points

The assigned Microsoft tutorial uses Python Azure ML SDK v2: create MLClient, register or reuse a model, create a managed online endpoint and deployment, invoke it, inspect it, and manage traffic [2]. This project adapts the model and scoring schema to the frozen enrollment pipeline. Registration and image build succeeded; the November endpoint creation failed before a deployment or scoring URI existed. A completed image build is not proof of a healthy endpoint.

| Asset / operation | Verified status |
| --- | --- |
| Model | dse6214-student-outcomes:1; registered custom model |
| Environment | dse6214-rf-serving:1 |
| Image build | imgbldrun_264f11f; Completed |
| Scorer | score.py loads frozen MLflow sklearn Pipeline; no fit |
| Endpoint inventory | Empty after approved December 8 HST retry and cleanup |
| Healthy serving deployment | Not yet achieved / no live evidence |
| Function prediction route | Prepared; not deployed or live-tested |

The serving environment uses Microsoft mlflow-py312-inference:51 with compatible pinned dependencies. Earlier build troubleshooting established a Python dependency conflict rather than proving a missing identity; the successful image is preserved. The new preparation uses azure-ai-ml 1.35.2 and azure-identity 1.27.1. The approved retry actually ran deploy_sdk_v2.py through endpoint creation; it failed before blue deployment creation. The saved operation and error record, rather than prepared code alone, substantiate this attempt.

**Approved configuration used for the attempt.** Endpoint dse6214-student-outcomes-dsj, deployment blue, West US 2, key-authenticated public HTTPS, one Standard_D2as_v4 replica (2 vCPUs, 8 GiB), 30-second request timeout and one concurrent request per replica. Reuse model/environment version 1; route 100% to blue only after healthy provisioning. The current DASv4 quota is 0/4 cores and regional dedicated quota 0/20; the four-core family limit accommodates the replica plus rounded service reservation. The reservation is not a continuously billed second replica. No autoscaling or second deployment is proposed.

Paid subscription state is Enabled, and the relevant ML, Compute, Registry, Storage, Web and Insights providers are Registered. The scoped policy query including parents returned no assignments. Those observations do not establish the cause of the earlier failure or guarantee service capacity. The original cause remains unknown. No provider, manual permission or quota change is authorized as part of this preparation.

The tutorial also demonstrates a second deployment, scaling and blue/green traffic changes. Those steps have not been performed and are outside the proposed single-replica test. The report does not claim the entire tutorial was demonstrated.

<!-- PAGEBREAK -->

## 5. Recorded failure and deployment status (continued)

![Figure 5. Failed managed endpoint creation on November 24, 2026. No healthy blue deployment or live scoring response resulted.](evidence/deployment_failed.jpg)

*Figure 5. Failed managed endpoint creation on November 24, 2026. No healthy blue deployment or live scoring response resulted.*

At **November 24, 2026, 10:27:32 a.m. HST**, endpoint write failed with **ResourceOperationFailure -> SubscriptionNotRegistered**. Azure named the missing resource provider and subscription only as **[N/A]**. Correlation ID: **cbcca604-9718-4d89-a90a-5161e58f3088**. ARM deployment: bbdb46c3-2057-476e-9677-d07f8e8e9e9f. The nested error has no additional detail. This is a control-plane failure before inference; it does not establish a scorer or model defect. The partial endpoint was deleted and an empty inventory was verified.

**Approved retry completed and cleaned up.** David approved a monitored single-replica test and cleanup on December 8 HST. The SDK v2 attempt again failed at endpoint creation; no second retry was made. Existing Lab 6 hello, the ML workspace, model, environment, registry, data and completed jobs are preserved. The failed endpoint was removed after saving evidence. Its blue deployment, serving compute, predict route and two AML settings were never created. Retention for grading is not assumed; whether captured evidence alone is acceptable is not established by the syllabus. A failed new attempt must preserve its exact nested error, time and new correlation ID before considering a retry.

<!-- PAGEBREAK -->

## 5. Approved SDK v2 retry and cleanup (continued)

![Figure 6. Actual SDK v2 endpoint operation failure captured December 8, 2026 HST. The transport response is HTTP 200 for operation-status retrieval, while the operation itself is Failed.](evidence/new_deployment_failure.jpg)

*Figure 6. Actual SDK v2 endpoint operation failure captured December 8, 2026 HST. The transport response is HTTP 200 for operation-status retrieval, while the operation itself is Failed.*

The session began **December 8, 2026, 8:27:46 p.m. HST** (December 9, 06:27:46 UTC). Azure recorded endpoint creation from 06:27:55.674 to 06:28:01.465 UTC, with **SubscriptionNotRegistered [N/A]** and empty details. The SDK captured the error at 06:28:26.854 UTC. New operation-status correlation/request ID: **fdcc1444-f1ea-411a-ada6-f2773478db3d**. Operation identifier: **oeidp:fee7ea03-aed6-471f-9a65-288dd2071c1f:5c706dc0-ea96-4fcd-bf0b-726b3b222caa**. The SDK polling response used HTTP 200, which must not be mistaken for successful provisioning or scoring. No model request was sent.

The blue-deployment inventory was empty before deletion. At **8:30:25 p.m. HST**, the endpoint inventory was empty after deletion and only func-lab-dsj/hello was listed. The Function App remained Running. No new predict route or AML settings were introduced. No serving VM, deployment, load balancer or public IP was created by this failed workflow. The project group retains its existing workspace, registry, storage, Key Vault, monitoring and identity. The session-to-cleanup verification interval was about **2 minutes 39 seconds**; no healthy serving window began. Exact incremental billing is not yet posted/established, so no zero-cost claim is made.

<!-- PAGEBREAK -->

## 6. Endpoint testing - 10 points

The following sanitized enrollment record is the first prepared training example, not a held-out test record. The direct SDK/HTTPS request uses input_data.columns/data in the eight-field order. The prepared Function request uses data:[record] and maps to exactly the same ordered feature vector. This consistency is necessary to compare live results without confounding the input.

| Field | Sample value |
| --- | --- |
| Application mode | 17 |
| Course | 9670 |
| Daytime/evening attendance | 1 |
| Previous qualification | 1 |
| Application order | 1 |
| Previous qualification (grade) | 118.0 |
| Admission grade | 113.5 |
| Age at enrollment | 19 |

| Test path | Observed result | Scope |
| --- | --- | --- |
| Local Microsoft inference HTTP server | HTTP 200; Graduate x 3 | Saved three training examples only |
| Local Python Function handler -> local server | HTTP 200; Graduate x 3 | Handler test; not deployed Functions host |
| Live Azure ML direct call | Not executed; response unavailable | No scoring URI from failed attempt |
| Live Azure Function -> Azure ML | Not executed; response unavailable | No verified live invocation or matching class |

The saved local server used inference server 1.5.1 and Gunicorn 23.0.0. Local predictions matched the saved expected predictions Graduate, Graduate, Graduate. The local handler check returned 400 for empty input and fractional age. These checks support serialization and proxy behavior in that environment, but do not demonstrate Azure endpoint health, Azure Function authentication or live integration. They are explicitly **local fallback evidence**.

**Required live checks still missing.** Capture healthy blue status and instance count on a future authorized attempt; direct sanitized request, HTTP status and class; Function invocation with upstream request/correlation evidence; the same-record Function response; and a screenshot demonstrating the complete path. Compare direct and Function classes and confirm they are valid labels. Matching the prior local prediction checks deployment consistency, not truth for an unknown student. Keep endpoint/Function keys and signed URLs out of files, screenshots and GitHub.

<!-- PAGEBREAK -->

## 7. Reflection - 10 points (David review required)

The first challenge was defining an honest prediction time. The source includes semester outcomes that would make classification easier, but those fields are unavailable at enrollment. Restricting the project to eight enrollment fields made the use case clearer and reduced leakage risk. It also exposed the difference between producing a higher score and answering the intended question. Before any institutional use, I would need to confirm how each field is collected and whether the source categories transfer to the receiving institution.

Separating training, validation and final testing made the model comparison interpretable. Each candidate fitted its own preprocessing only on training rows, and validation macro F1 selected the forest before the held-out evaluation. The forest improved on the majority baseline, but its advantage over logistic regression was small. More significantly, identifying only 10 of 119 Enrolled students means that a technically functioning system could still support poor decisions. I would not present the 59.34% accuracy as evidence that this model is ready to guide individual interventions.

Azure work showed that reproducibility includes dependencies, assets and operational records as well as source code. Earlier image-build errors required separating an authentication-looking summary from the dependency conflict shown in the detailed build log. Compatible pins and the completed image build created a reusable serving asset. Preserving the whole fitted Pipeline, raw-input schema, split hashes and Azure run IDs makes the model and its limitations easier to audit without rerunning the final test.

Deployment introduced a different failure boundary: a registered model and successful image did not guarantee that Azure could create a managed endpoint. The November write failed with an unspecified SubscriptionNotRegistered error before inference was possible. Saving the exact operation and cleaning up the partial endpoint was more defensible than guessing a provider or broadening access. The approved December 8 SDK v2 retry returned the same unspecified error despite paid activation and registered providers. I preserved the new correlation record and removed the failed endpoint without another attempt. This leaves the cause unresolved. Live Azure ML and Function results remain missing in this draft.

For production, I would first establish reliable predictions on new cohorts, review subgroup performance and calibration, and define how a human support team should interpret uncertainty. Operational scaling would then require measured latency and throughput, appropriate replica counts, controlled rollout, monitoring for errors and drift, private secret management and a clear retention policy. A single replica is economical for a demonstration but provides neither a scaling benchmark nor a high-availability guarantee. The Function adds an integration boundary that needs its own validation, monitoring and failure handling; a local proxy test is insufficient evidence that the full live path works.

**Review flag:** These five paragraphs were drafted with AI assistance from the actual project record. David must review and revise them to reflect his own understanding before submission.

<!-- PAGEBREAK -->

## References, attribution and evidence audit

[1] Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). Predict Students' Dropout and Academic Success [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89 . Dataset page: https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success . CC BY 4.0. Accessed December 2026.

[2] Microsoft. Deploy a model as an online endpoint. Microsoft Learn, Python SDK azure-ai-ml v2 tutorial. https://learn.microsoft.com/en-us/azure/machine-learning/tutorial-deploy-model?view=azureml-api-2 . Accessed December 2026. Workflow adapted to this project's registered model, explicit scorer and constrained single-replica demonstration; scaling and blue/green steps remain unperformed.

[3] Microsoft. Managed online endpoint VM SKU list; manage resource quotas; Azure Functions Node.js developer guide. https://learn.microsoft.com/en-us/azure/machine-learning/reference-managed-online-endpoints-vm-sku-list ; https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-quotas ; https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-node . Accessed December 2026.

[4] Jeremiah Lowhorn. DSE6214 Syllabus FA2-26 and Project Requirements (course materials). The syllabus requires Azure Function integration, GitHub delivery and a notebook rendered to PDF. The project rubric assigns 10/15/20/15/20/10/10 points to the seven sections above.

**AI attribution.** OpenAI ChatGPT (R2) assisted with planning, code preparation, Azure troubleshooting and inspection, evidence organization, report assembly and reflection drafting in November-December 2026. Reported metrics were checked against saved Azure outputs; no live result has been invented. AI-generated text and code require David review. This attribution includes assistance with ideas and procedures as required by the syllabus.

| Remaining submission check | Current status |
| --- | --- |
| Healthy managed deployment evidence | Missing; approved SDK v2 retry failed and was cleaned up |
| Direct live prediction | Missing |
| Azure Function end-to-end response | Missing |
| Reflection review | Required from David |
| GitHub folder / PDF byte match | Pending upload enablement; no files pushed |
| Instructor access | Private; jlow2499 invitation sent; Pending Invite, not accepted |

This PDF is self-contained for the evidence currently available. Missing live requirements are not satisfied by the local fallback or by prepared code. No coursework has been submitted on David's behalf.