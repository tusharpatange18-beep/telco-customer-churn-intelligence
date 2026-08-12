# Cloud Deployment Architecture

This document describes how the Customer Churn & Retention Intelligence Platform would be deployed in a production cloud environment. It is designed to demonstrate architectural thinking for ML Engineer, Data Engineer, and MLOps interviews.

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        PRODUCTION ARCHITECTURE                         │
│                                                                        │
│  ┌─────────────┐    ┌─────────────────┐    ┌──────────────────────┐    │
│  │  Data Lake   │───▶│  ETL Pipeline   │───▶│  Feature Store       │    │
│  │  (S3 / GCS)  │    │  (Airflow DAG)  │    │  (BigQuery / Redis)  │    │
│  └─────────────┘    └─────────────────┘    └──────────┬───────────┘    │
│                                                       │                │
│                                                       ▼                │
│  ┌─────────────┐    ┌─────────────────┐    ┌──────────────────────┐    │
│  │  Model       │◀──│  Training Job   │◀──│  Experiment Tracker  │    │
│  │  Registry    │    │  (SageMaker /   │    │  (MLflow / W&B)      │    │
│  │  (MLflow)    │    │   Vertex AI)    │    └──────────────────────┘    │
│  └──────┬──────┘    └─────────────────┘                               │
│         │                                                              │
│         ▼                                                              │
│  ┌─────────────────────────────────────────┐                           │
│  │  Serving Layer                           │                          │
│  │  ┌───────────────┐  ┌────────────────┐  │    ┌──────────────┐      │
│  │  │  FastAPI       │  │  Load Balancer │  │───▶│  Power BI    │      │
│  │  │  (Docker on    │  │  (ALB / Cloud  │  │    │  Dashboard   │      │
│  │  │   Cloud Run /  │  │   Load Bal.)   │  │    └──────────────┘      │
│  │  │   ECS Fargate) │  └────────────────┘  │                          │
│  │  └───────────────┘                       │                          │
│  └─────────────────────────────────────────┘                           │
│                                                                        │
│  ┌─────────────────────────────────────────┐                           │
│  │  Monitoring & Observability              │                          │
│  │  Prometheus + Grafana │ CloudWatch       │                          │
│  │  Model Drift Detection (Evidently AI)    │                          │
│  └─────────────────────────────────────────┘                           │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. Data Ingestion & Storage
| Component | Technology | Purpose |
|:---|:---|:---|
| Raw Data Lake | AWS S3 / GCP Cloud Storage | Store raw CSV/Parquet files from CRM systems |
| Processed Data | BigQuery / Redshift | Cleaned, feature-engineered tables for analytics |
| Feature Store | Feast / Vertex AI Feature Store | Serve precomputed features for real-time inference |

### 2. ETL / Data Pipeline
| Component | Technology | Purpose |
|:---|:---|:---|
| Orchestrator | Apache Airflow (Cloud Composer) | Schedule and monitor ETL DAGs |
| Data Validation | Pandera / Great Expectations | Schema enforcement before training |
| Transformations | dbt / Custom Python (our `etl.py`) | Clean, validate, and feature-engineer data |

**Our implementation**: `src/preprocessing/etl.py` + `src/features/build_features.py` + `src/validation/schema.py`

### 3. Model Training & Experimentation
| Component | Technology | Purpose |
|:---|:---|:---|
| Training | SageMaker Training Jobs / Vertex AI | Distributed, GPU-accelerated model training |
| Experiment Tracking | MLflow / Weights & Biases | Log hyperparameters, metrics, and artifacts |
| Model Registry | MLflow Model Registry | Version, stage (Staging → Production), and audit models |

**Our implementation**: `src/models/train.py` trains LR, RF, XGBoost; selects best by F1; serializes via `joblib`.

### 4. Model Serving (Real-Time Inference)
| Component | Technology | Purpose |
|:---|:---|:---|
| API Framework | FastAPI + Uvicorn | Serve predictions via REST API |
| Container Runtime | Docker | Reproducible, portable deployment unit |
| Cloud Hosting | GCP Cloud Run / AWS ECS Fargate | Serverless container execution with auto-scaling |
| Load Balancer | Cloud Load Balancing / ALB | Distribute traffic across container instances |

**Our implementation**: `src/api/app.py` (FastAPI) + `Dockerfile`

**Deployment Command (GCP Cloud Run)**:
```bash
# Build and push to Artifact Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/churn-api:v1

# Deploy to Cloud Run
gcloud run deploy churn-api \
  --image gcr.io/PROJECT_ID/churn-api:v1 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2
```

### 5. Monitoring & Observability
| Component | Technology | Purpose |
|:---|:---|:---|
| API Metrics | Prometheus + Grafana | Latency (p50/p95/p99), throughput, error rates |
| Model Drift | Evidently AI | Detect feature/prediction drift over time |
| Alerting | PagerDuty / Cloud Monitoring | Alert on SLA breaches or model degradation |
| Logging | Cloud Logging / ELK Stack | Structured JSON logs for debugging |

### 6. CI/CD Pipeline
```
┌──────────┐    ┌──────────────┐    ┌──────────────┐    ┌───────────┐
│  GitHub   │───▶│  GitHub      │───▶│  Run Tests   │───▶│  Deploy   │
│  Push     │    │  Actions     │    │  (pytest)    │    │  to Cloud │
│           │    │  Trigger     │    │  + Linting   │    │  Run/ECS  │
└──────────┘    └──────────────┘    └──────────────┘    └───────────┘
```

**Sample GitHub Actions Workflow** (`ci-cd.yml`):
```yaml
name: CI/CD Pipeline
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: google-github-actions/auth@v2
        with:
          credentials_json: ${{ secrets.GCP_SA_KEY }}
      - run: |
          gcloud builds submit --tag gcr.io/$PROJECT_ID/churn-api:${{ github.sha }}
          gcloud run deploy churn-api --image gcr.io/$PROJECT_ID/churn-api:${{ github.sha }} --region us-central1
```

---

## Retraining Strategy

| Trigger | Frequency | Method |
|:---|:---|:---|
| **Scheduled** | Weekly / Monthly | Airflow DAG triggers `train.py` on fresh data |
| **Drift-Based** | On-demand | Evidently AI detects distribution shift → triggers retraining |
| **Manual** | As needed | Data scientist pushes new model to MLflow Registry |

### Retraining Workflow
1. Airflow DAG pulls latest data from data lake
2. Runs `etl.py` → `build_features.py` → `train.py`
3. New model is logged to MLflow with metrics
4. If new model F1 > current production model F1 by > 1%:
   - Promote to `Production` stage in MLflow Registry
   - Trigger Cloud Run redeployment with new model artifact
5. Otherwise: log as `Staging` for manual review

---

## Cost Estimate (Monthly, Moderate Usage)

| Service | Estimated Monthly Cost |
|:---|:---|
| Cloud Run (2 vCPU, 2 GB, ~100k req/mo) | ~$15 |
| Cloud Storage (10 GB raw data) | ~$0.50 |
| BigQuery (1 TB queried/mo) | ~$5 |
| Artifact Registry (Docker images) | ~$2 |
| Cloud Build (CI/CD, 120 min/mo) | Free tier |
| **Total** | **~$23/month** |

---

## Security Considerations

- **Secrets**: API keys and DB credentials stored in GCP Secret Manager / AWS Secrets Manager. Never committed to Git.
- **Network**: API runs behind a load balancer with HTTPS (TLS 1.3). Internal services communicate over VPC.
- **IAM**: Principle of least privilege. Service accounts have only the permissions they need.
- **Data**: Customer PII is encrypted at rest (AES-256) and in transit (TLS).
