# Predicting Student Outcomes at Enrollment

**David L. San Jose**  
DSE 6214: Cloud Computing  
December 2026  
**Draft - updated December 10, 2026 HST**

[View the DSE6214 Final Project on GitHub](https://github.com/dsanjose8989/DSE6214_Fall02/tree/main/Final_Project)

## Executive summary

I built this model to explore how college advisors could offer support early in a student’s program, before first-semester grades are available. I used *Predict Students’ Dropout and Academic Success* from the UCI Machine Learning Repository [1]. The dataset contains 4,424 undergraduate student records from a Portuguese higher education institution. I selected eight fields available at enrollment to predict each student’s status at the normal end of the program: Dropout, Enrolled, or Graduate.

On the 664 held-out records, my random forest correctly classified 394 students (**59.34%**). Always predicting Graduate would classify 331 correctly (**49.85%**). The gain of 63 correct predictions is meaningful for a prototype, but the model identified only 10 of 119 students who remained enrolled and missed 93 of 214 who dropped out. I would improve and validate the model on new cohorts before using its predictions to prioritize individual students for support.

One practical use for an advising team would be to design a pilot around early check-ins. After validating the model on local cohorts, advisors could use its predictions alongside student requests and their own judgment to offer optional appointments. During a check-in, the student could identify a barrier, such as a course schedule that conflicts with work. The advisor could then help adjust the schedule and follow up before registration closes. All students should retain access to advising because the model misses students who later drop out. To learn whether outreach helps students persist, I would evaluate next-term re-enrollment against a comparable group receiving usual advising. The current dataset does not establish the effect of that intervention.

**Deployment outcome.** My November 24 and December 8 HST attempts both failed at managed endpoint creation with `SubscriptionNotRegistered [N/A]`. I retained those failures and continued troubleshooting. On December 10 HST, endpoint creation succeeded after additional provider registrations, but deployment with my custom workspace environment failed with container-registry authorization errors. Synchronizing workspace keys and recreating the deployment did not resolve that error. Switching to Microsoft’s public curated `sklearn-1.5` environment, version 58, produced a healthy one-replica deployment. Both direct Azure ML inference and the deployed Azure Function returned HTTP 200 with `["Graduate"]` for the same saved enrollment example. The original Lab 6 `hello` function remained available.

**Microsoft support investigation.** I opened Azure Support case 2612090010001707. Microsoft confirmed that the paid subscription was active. The later successful deployment establishes a working route through a public curated environment; it does not identify the precise missing backend check in the two earlier endpoint failures or the credential that caused the custom-environment registry errors.

## 1. Problem and dataset

The task is supervised, three-class classification: predict **Dropout, Enrolled, or Graduate** from eight fields available at enrollment. The target describes status at the normal end of the course. Enrolled means the student was still enrolled then, not that eventual completion is known. The intended use is an exploratory early-support prototype: identify patterns that could inform a human-reviewed support process. It is not validated for admissions, eligibility, placement, or automatic intervention decisions.

The public UCI Predict Students' Dropout and Academic Success dataset contains **4,424 students**, 36 original predictors and one target (37 columns in the audited semicolon-delimited file). It originates from a Portuguese higher education institution and includes both enrollment information and later semester performance. Only the enrollment subset is used here. The source is credited under CC BY 4.0 [1].

| Outcome | Records | Share |
| --- | --- | --- |
| Dropout | 1421 | 32.12% |
| Enrolled | 794 | 17.95% |
| Graduate | 2209 | 49.93% |

**Assumptions and limitations.** The retained fields are assumed to be available at the intended prediction time and to retain the source definitions. Categories such as program and qualification are institution-specific. A random split does not test a future cohort or another university. The data are observational and cannot establish why a student leaves or whether a particular intervention would help. Historical differences and proxies such as age and program require fairness and governance review before use. No calibration, subgroup fairness, or intervention-effectiveness claim is made.

The original target balance favors Graduate, which makes accuracy alone inadequate. Macro F1 gives each class equal weight and was chosen before opening the final test results. The public data contain no names or direct identifiers in the included request; no UH student records were used.

## 2. Data preparation

The preparation code verifies the exact raw-file SHA-256, trims column-name whitespace, checks the expected **4,424 x 37** shape, checks all three target labels, and asserts **zero missing values and zero exact duplicate rows**. I verified these counts against the source file. The package preserves the original bytes and row IDs; it does not silently download a different revision or resplit the data.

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

## 3. Training

I trained the three candidates in experiment **dse6214-student-outcomes** in workspace **mlw-davidsanjose-final**, resource group **rg-ml-davidsanjose**, West US 2. I used a Standard_A2_v2 cluster configured for zero to one node. In parent run **purple_drop_d1r0fd6ryr**, I tracked candidate parameters, validation metrics, input hashes, and each fitted preprocessing and classifier pipeline with MLflow.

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

![Figure 1. Completed Azure ML parent comparison run, saved November 20, 2026. The successful run is purple_drop_d1r0fd6ryr.](evidence/03_training_completed.jpg)

*Figure 1. Completed Azure ML parent comparison run, saved November 20, 2026. The successful run is purple_drop_d1r0fd6ryr.*

![Figure 2. Validation macro F1 from the saved completed comparison. Validation, rather than test performance, selected the model.](evidence/validation_comparison.png)

*Figure 2. Validation macro F1 from the saved completed comparison. Validation, rather than test performance, selected the model.*

## 4. Evaluation

The frozen selected Pipeline was evaluated once in completed Azure job **final_student_outcomes_20261120_v1**. The job loads the saved pipeline and predicts on 664 held-out records; it does not fit, select, tune or refit. Saved test accuracy is **0.5933735 (59.34%)**, and macro F1 is **0.4665872 (0.4666)**. These results and their limitations are unchanged.

| Actual class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Dropout | 0.5628 | 0.5654 | 0.5641 | 214 |
| Enrolled | 0.3125 | 0.0840 | 0.1325 | 119 |
| Graduate | 0.6307 | 0.7946 | 0.7032 | 331 |

![Figure 3. Held-out confusion matrix from the saved Azure predictions. Rows are actual classes; columns are predicted classes.](evidence/confusion_matrix.png)

*Figure 3. Held-out confusion matrix from the saved Azure predictions. Rows are actual classes; columns are predicted classes.*

There were **270 errors**. The model identified only **10 of 119 Enrolled students (8.4% recall)**; 39 were predicted Dropout and 70 Graduate. If used to organize support, 109 still-enrolled students would not be recognized as such, and a Graduate prediction could create false reassurance. The model also missed 93 of 214 Dropout cases, including 84 labeled Graduate. Graduate recall of 79.46% partly explains why aggregate accuracy looks better than minority-class detection. The successful live serving checks demonstrate technical integration; they do not resolve these predictive weaknesses.

Further work would require new development/validation data, temporal and external validation, calibrated probabilities, class-sensitive objectives and an appropriate human review process. Repeatedly tuning against this test set would invalidate its held-out role; no such tuning was performed.

![Figure 4. Azure ML completed held-out evaluation with recorded accuracy and macro F1, saved November 20, 2026.](evidence/04_final_evaluation_completed.jpg)

*Figure 4. Azure ML completed held-out evaluation with recorded accuracy and macro F1, saved November 20, 2026.*

The package includes machine-readable final_test_metrics.json, classification_report.json, confusion_matrix.csv and test_predictions.csv. The matrix diagonal is 121 Dropout, 10 Enrolled and 263 Graduate, totaling 394 correct out of 664. Matrix rows sum to the reported class supports. Precision, recall and F1 in the report are taken from the saved classification report, not estimated from a screenshot.

**Reproducibility boundary.** Opening this notebook does not start Azure jobs or execute inference. Report construction reads saved metrics and figures only. The original model bytes and evaluation outputs are preserved. Any future model improvement should be treated as a new experiment with a new evaluation plan, rather than a revision of these observed results.

## 5. Deployment

I followed the Azure ML SDK v2 tutorial’s model-registration, managed-endpoint, deployment, invocation and traffic workflow [2]. The initial SDK attempts stopped at endpoint creation. I then used Azure CLI v2 in Cloud Shell to isolate prerequisites, capture service errors and test a public curated environment. The final report preserves both endpoint failures and the later successful deployment rather than replacing the failures with a success-only account.

### 5.1 Two failed endpoint-creation attempts

| Attempt | Observed failure | Exact record |
| --- | --- | --- |
| November 24, 2026, 20:27 UTC (10:27 a.m. HST) | Endpoint creation failed with ResourceOperationFailure and SubscriptionNotRegistered [N/A]. No inference was possible. | Correlation cbcca604-9718-4d89-a90a-5161e58f3088; evidence/azure_failure.json |
| December 9, 2026, 06:28 UTC (December 8, 8:28 p.m. HST) | The SDK v2 retry failed at the same endpoint-creation stage with SubscriptionNotRegistered [N/A]. | Correlation fdcc1444-f1ea-411a-ada6-f2773478db3d; evidence/new_deployment_failure.json |

Azure named the missing provider and subscription only as [N/A]. The second operation ran from 06:27:55.674 to 06:28:01.465 UTC. Its polling HTTP response was 200 while the operation itself was Failed; that transport status was not a successful prediction. I deleted each partial endpoint and verified empty inventories after those attempts. These are historical cleanup observations, not the final resource state.

![Figure 5. First managed endpoint-creation failure, November 24, 2026.](evidence/deployment_failed.jpg)

*Figure 5. First managed endpoint-creation failure, November 24, 2026. No deployment or scoring request was reached.*

![Figure 6. Second endpoint-creation failure, captured December 8 HST.](evidence/new_deployment_failure.jpg)

*Figure 6. Second endpoint-creation failure, captured December 8 HST. The operation is Failed even though the operation-status retrieval used HTTP 200.*

### 5.2 Prerequisite checks and a different failure boundary

On December 10 HST, Cloud Shell reported Azure CLI 2.91.0 and ML extension 2.45.2. I set the paid subscription and workspace context and confirmed inherited Owner access. Six of the nine providers checked were already registered. I registered Microsoft.ApiManagement, Microsoft.Cdn and Microsoft.PolicyInsights and then observed all nine as Registered. The new endpoint `endpt-20261211-061941` reached Succeeded. This sequence does not isolate which registration, propagation or other service change enabled it, so I do not claim a proven provider-level root cause for the earlier failures.

The requested DSv2 and alternative FSv2 dedicated core limits were zero in West US 2. DASv4 had a limit of four cores and current usage zero; the regional dedicated limit was twenty, also with usage zero. I used one Standard_D2as_v4 replica, preserving capacity for Azure’s upgrade reservation [3].

My original custom environment `dse6214-rf-serving:1` had a completed image build (`imgbldrun_264f11f`), but deploying it failed with `ImageBuildFailure`: “Authorization failed for container registry to access image details.” This was a later stage than the two endpoint failures: the endpoint now existed, but the model-serving deployment failed. The registry had public network access enabled, no private endpoints or network rule set, and the endpoint identity already had AcrPull. No returned policy assignment targeted the chosen SKU, tags or public network access.

I synchronized the workspace keys successfully. Azure marked the failed `blue` deployment unrecoverable, requiring deletion and recreation. The fresh one-replica deployment still returned the same ImageBuildFailure. Its exact operation response is preserved in `evidence/20261210_key_sync_retry_operation.json`. Empty nested details did not identify the specific denied principal or credential.

### 5.3 Curated-environment workaround and successful serving

I replaced the custom environment reference with `azureml://registries/azureml/environments/sklearn-1.5/labels/latest`, which resolved to version 58. The sklearn-1.0 fallback was unnecessary. I retained the registered model and original scoring script; no model fitting or final-test evaluation was repeated. The script imports MLflow’s sklearn loader and pandas, loads the frozen Pipeline, converts the eight input fields to their expected types, and calls predict.

The new deployment pulled the curated image, downloaded the model, initialized the user script and became ready. The create operation started at December 11, 06:54:41 UTC (December 10, 8:54 p.m. HST) and completed successfully. I routed 100% of endpoint traffic to `blue`. The reproduction YAML pins curated version 58; the preserved submitted YAML records the original latest-label reference.

| Asset / operation | Final verified state |
| --- | --- |
| Model | dse6214-student-outcomes:1; original frozen artifact |
| Endpoint | endpt-20261211-061941; Succeeded; key authentication |
| Deployment | blue; Succeeded; 100% traffic |
| Environment | Public azureml registry sklearn-1.5, version 58 |
| Compute | One Standard_D2as_v4 replica |
| Direct inference | HTTP 200; ["Graduate"] |
| Function integration | func-lab-dsj, POST /api/predict; HTTP 200; ["Graduate"] |
| Existing hello function | Preserved; HTTP 200; Hello, David! |

This is a demonstrated workaround for this model’s custom-environment resolution path, not proof that every private-registry authorization issue is resolved. Multi-replica scaling, a second deployment and blue/green rollout were not tested. The single replica remains live at the last verification and continues to incur charges until removed.

## 6. Endpoint testing

The following sanitized enrollment record is the first prepared training example, not a held-out test record. The direct SDK/HTTPS request uses input_data.columns/data in the eight-field order. The deployed Function request uses data:[record] and maps to exactly the same ordered feature vector. This consistency is necessary to compare live results without confounding the input.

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
| Local inference server | HTTP 200; Graduate x 3 | Historical fallback checks using three training examples |
| Local Python Function handler | HTTP 200; Graduate x 3 | Historical handler test, not a deployed Functions host |
| Live Azure ML, CLI invocation | Exit 0; ["Graduate"] | Same single saved sample |
| Live Azure ML, authenticated HTTPS | HTTP 200; ["Graduate"] | Explicit scoring response, not a health probe |
| Live Azure Function to Azure ML | HTTP 200; ["Graduate"] | POST /api/predict, December 11, 07:13:11 UTC |
| Invalid Function enrollment fields | HTTP 400 | Input validation |
| Function request without key | HTTP 401 | Function-level authentication |
| Existing hello, before and after | HTTP 200; Hello, David! | Original route preserved |

I created a separate Node.js 24 `predict` function in the existing Function App using a function-scoped management API call. I did not publish an app-wide replacement package or modify hello. The handler accepts `data:[record]`, validates the eight numeric fields, translates them into the ordered Azure ML `input_data` schema, and forwards the HTTPS request. The ML scoring URI and key are configured in Function App settings. Neither the ML key nor the Function key appears in the report, notebook or repository.

The valid end-to-end request succeeded on its first recorded attempt, returning ["Graduate"]. It matches the direct ML response for the identical sample. This checks serialization and service integration; it is not an additional held-out model evaluation. The original local three-record results remain explicitly labeled as historical fallback evidence.

![Figure 7. Successful live Azure Function prediction and preservation checks.](evidence/20261210_function_integration_http200.jpg)

*Figure 7. Cloud Shell evidence captured after the live test: Function prediction HTTP 200 with Graduate; hello HTTP 200; invalid input 400; missing key 401; one healthy curated-environment replica and 100% blue traffic.*

The before/after hello metadata matches for configuration, language, script reference, invocation URL and enabled state, and its live response remains HTTP 200. Source-file export returned 401, so no byte-for-byte code hash comparison is claimed. The function-scoped change and live preservation test are recorded in `evidence/20261210_hello_preservation.json` and `evidence/20261210_function_test.json`.

Application Insights trace export was blocked because the Cloud Shell credential could not request the `https://api.applicationinsights.io` token audience. I preserved that error rather than claiming a traces export. The HTTP responses, code, function bindings, ML operation response and serving-state records provide the available live evidence. Automated load testing, drift monitoring and high availability remain future work.

## 7. Reflection

I wanted to understand what an advising team could reasonably learn when a student first enrolls. Semester grades would make prediction easier, but an advisor planning early outreach would not have them yet. I therefore restricted the model to eight enrollment fields. Before applying it at another college, I would check whether program and qualification codes carry the same meaning there.

I chose the random forest using validation macro F1 so each outcome counted equally in model selection. Its score of 0.4455 only narrowly exceeded logistic regression’s 0.4379. The held-out results showed why that distinction matters: the forest labeled 70 still-enrolled students as graduates. If an advisor took that prediction as reassurance, those students could be overlooked. I would use fresh development data to compare class weights and examine the tradeoff between missed cases and unnecessary outreach, then evaluate the chosen approach on a separate cohort.

Azure work showed that reproducibility includes dependencies, assets and operational records as well as source code. Earlier image-build errors required separating an authentication-looking summary from the dependency conflict shown in the detailed build log. Compatible pins and the completed image build created a reusable serving asset. Preserving the whole fitted Pipeline, raw-input schema, split hashes and Azure run IDs makes the model and its limitations easier to audit without rerunning the final test.

The two initial endpoint failures taught me to record the stage of a failure rather than treat every error as a model problem. Both stopped before inference with SubscriptionNotRegistered [N/A]. After additional provider registration, endpoint creation succeeded, exposing a separate ImageBuildFailure during custom-environment resolution. A successful workspace-key sync did not fix that error. Replacing the custom environment with the public curated sklearn-1.5 environment let the same model and scoring script initialize and serve. I could then verify the direct endpoint and the Function path with matching Graduate predictions. Preserving the failed and successful records makes the workaround auditable without pretending the earlier backend causes are fully known.

For production, I would first establish reliable predictions on new cohorts, review subgroup performance and calibration, and define how a human support team should interpret uncertainty. Operational scaling would then require measured latency and throughput, appropriate replica counts, controlled rollout, monitoring for errors and drift, private secret management and a clear retention policy. A single replica is economical for a demonstration but provides neither a scaling benchmark nor a high-availability guarantee. The live Function test now verifies that integration boundary for one sample, including input validation and authentication. Production use would still require monitored performance, failure handling and broader validation.

## References and attribution

[1] Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students’ Dropout and Academic Success* [Dataset]. UCI Machine Learning Repository. [DOI: 10.24432/C5MC89](https://doi.org/10.24432/C5MC89). CC BY 4.0. [Dataset page](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) accessed December 2026.

[2] Microsoft. Deploy a model as an online endpoint. Microsoft Learn, Python SDK azure-ai-ml v2 tutorial. https://learn.microsoft.com/en-us/azure/machine-learning/tutorial-deploy-model?view=azureml-api-2 . Accessed December 2026. Workflow adapted to this project's registered model, explicit scorer and constrained single-replica demonstration; live single-replica serving and Function inference were verified; scaling and blue/green steps remain unperformed.

[3] Microsoft. Managed online endpoint VM SKU list; manage resource quotas; Azure Functions Node.js developer guide. https://learn.microsoft.com/en-us/azure/machine-learning/reference-managed-online-endpoints-vm-sku-list ; https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-quotas ; https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-node . Accessed December 2026.

[4] Jeremiah Lowhorn. DSE6214 Syllabus FA2-26 and Project Requirements (course materials). The syllabus requires Azure Function integration, GitHub delivery and a notebook rendered to PDF. The project rubric assigns 10/15/20/15/20/10/10 points to the seven sections above.
