# Deployment status - verified December 10, 2026 HST

**Succeeded:** endpoint endpt-20261211-061941 and blue deployment, public curated sklearn-1.5 version 58, one Standard_D2as_v4 replica, 100% traffic. Direct HTTPS inference and deployed Function /api/predict both returned HTTP 200 with ["Graduate"]. hello remains HTTP 200.

## Troubleshooting progression

1. November 24 UTC: endpoint creation failed with SubscriptionNotRegistered [N/A]; correlation cbcca604-9718-4d89-a90a-5161e58f3088.
2. December 9 UTC (December 8 HST): SDK v2 endpoint retry failed with the same error; correlation fdcc1444-f1ea-411a-ada6-f2773478db3d. Both partial endpoints were cleaned up.
3. December 11 UTC (December 10 HST): registered ApiManagement, Cdn and PolicyInsights after checking all nine providers; inherited Owner and available DASv4 quota confirmed. The new endpoint succeeded. These observations do not prove the exact cause of the earlier failures.
4. Custom workspace environment dse6214-rf-serving:1 failed during deployment with ImageBuildFailure / registry image metadata authorization. Workspace-key sync succeeded, but a fresh recreation failed identically.
5. Public curated sklearn-1.5 latest resolved to version 58. The same frozen model and scorer initialized and served successfully.
6. Added a key-protected predict function to func-lab-dsj, with the ML URI/key in app settings. End-to-end prediction returned Graduate. Invalid fields 400, missing Function key 401, hello preserved 200.

Exact records: evidence/20261210_attempt_timeline.json and evidence/20261210_EVIDENCE_INDEX.md. One replica remains live; no cleanup occurred after the successful demonstration. Multi-replica scaling and blue/green rollout remain untested. Application Insights CLI export was blocked by the Cloud Shell token audience. Existing support case 2612090010001707 was not closed by this workflow.
