# 🔍 Customer Churn & Retention Intelligence Platform

> An end-to-end, production-grade ML system that predicts which customers are likely to churn, **explains why** using SHAP, assigns them to business personas via K-Means clustering, and recommends targeted retention actions — all served through a real-time FastAPI endpoint.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Table of Contents

- [Business Problem](#-business-problem)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Pipeline Walkthrough](#-pipeline-walkthrough)
- [Model Performance](#-model-performance)
- [API Usage](#-api-usage)
- [Power BI Dashboard](#-power-bi-dashboard)
- [Deployment](#-deployment)
- [Testing](#-testing)

---

## 🎯 Business Problem

> **Which customers are likely to churn, why are they likely to churn, which customer segments are at risk, and what retention action should the business take?**

This project goes beyond predicting a churn probability. It builds a complete intelligence layer that:

1. **Predicts** churn probability using an ensemble of ML models (Logistic Regression, Random Forest, XGBoost)
2. **Explains** individual predictions using SHAP (SHapley Additive exPlanations)
3. **Segments** customers into business personas using K-Means clustering
4. **Recommends** differentiated retention actions based on the customer's segment, risk level, and key drivers
5. **Summarizes** risk assessments via a GenAI-powered analyst module

---

## 🏗 Architecture

```
                    ┌─────────────────────────────────────────────┐
                    │           DATA ENGINEERING LAYER            │
                    │                                             │
  Raw CSV ──────▶  │  Ingestion → Pandera Validation → ETL      │
                    │  (schema.py)   (etl.py)                    │
                    └────────────────────┬────────────────────────┘
                                         │
                                         ▼
                    ┌─────────────────────────────────────────────┐
                    │         FEATURE ENGINEERING LAYER           │
                    │                                             │
                    │  Derived Features → K-Means Clustering     │
                    │  (build_features.py)  (clustering.py)      │
                    │  → Business Persona Assignment             │
                    └────────────────────┬────────────────────────┘
                                         │
                                         ▼
                    ┌─────────────────────────────────────────────┐
                    │          MACHINE LEARNING LAYER             │
                    │                                             │
                    │  LR vs RF vs XGBoost → Best Model Select  │
                    │  (train.py)                                 │
                    │  SHAP Explainability (shap_explainer.py)   │
                    └────────────────────┬────────────────────────┘
                                         │
                                         ▼
                    ┌─────────────────────────────────────────────┐
                    │        BUSINESS INTELLIGENCE LAYER          │
                    │                                             │
                    │  Churn Prob + Persona + SHAP Drivers       │
                    │  → Retention Recommendation Engine         │
                    │  (business_logic.py)                       │
                    └────────────────────┬────────────────────────┘
                                         │
                                         ▼
                    ┌─────────────────────────────────────────────┐
                    │            SERVING LAYER                    │
                    │                                             │
                    │  FastAPI + Pydantic + GenAI Analyst        │
                    │  (app.py, schemas.py, genai_service.py)    │
                    │  Docker → Cloud Run / ECS                  │
                    └─────────────────────────────────────────────┘
```

---

## 🛠 Tech Stack

| Category | Technologies |
|:---|:---|
| **Language** | Python 3.10+ |
| **Data Engineering** | Pandas, Pandera (schema validation), PostgreSQL |
| **Machine Learning** | Scikit-learn, XGBoost |
| **Explainability** | SHAP |
| **Unsupervised Learning** | K-Means (customer segmentation) |
| **Statistical Analysis** | SciPy (Chi-Square, t-tests) |
| **API** | FastAPI, Pydantic, Uvicorn |
| **GenAI** | LLM Integration (mock/real via API key) |
| **Visualization** | Matplotlib, Seaborn, Plotly |
| **Dashboarding** | Power BI (spec + exported data) |
| **Containerization** | Docker |
| **Testing** | Pytest |
| **Infrastructure** | Docker Compose (PostgreSQL) |

---

## 📁 Project Structure

```
Project_1/
├── data/
│   ├── raw/                          # Original IBM Telco dataset
│   └── processed/                    # Cleaned, engineered, and Power BI export CSVs
├── docs/
│   ├── business_insights.md          # EDA findings and statistical test results
│   ├── deployment_architecture.md    # Cloud deployment guide (GCP/AWS)
│   ├── powerbi_dashboard_guide.md    # Power BI dashboard blueprint with DAX
│   └── images/                       # SHAP summary plots, EDA charts
├── models/                           # Serialized model artifacts (.joblib)
│   ├── best_churn_model.joblib       # Best ML pipeline (preprocessor + classifier)
│   ├── kmeans_segmentation.joblib    # K-Means clustering model
│   ├── cluster_scaler.joblib         # StandardScaler for clustering features
│   ├── persona_mapping.joblib        # Cluster ID → Business Persona dictionary
│   ├── shap_explainer.joblib         # SHAP explainer for the best model
│   └── feature_names.joblib          # Transformed feature names array
├── scripts/
│   ├── run_data_pipeline.py          # Step 1: Ingest + Validate + Clean
│   ├── run_eda.py                    # Step 2: Statistical analysis + visualization
│   ├── run_feature_engineering.py    # Step 3: Feature engineering + clustering
│   ├── run_ml_pipeline.py            # Step 4: Train + Evaluate + SHAP + Business Logic
│   ├── export_powerbi_data.py        # Step 5: Export enriched data for Power BI
│   └── test_api.py                   # Quick API smoke test
├── src/
│   ├── api/
│   │   ├── app.py                    # FastAPI application
│   │   ├── schemas.py                # Pydantic request/response models
│   │   └── genai_service.py          # GenAI Risk Analyst module
│   ├── explainability/
│   │   └── shap_explainer.py         # SHAP integration and feature extraction
│   ├── features/
│   │   └── build_features.py         # Feature derivation (TotalServices, TenureGroup, etc.)
│   ├── inference/
│   │   └── business_logic.py         # Retention recommendation engine
│   ├── ingestion/                    # Data ingestion utilities
│   ├── models/
│   │   └── train.py                  # Multi-model training and comparison pipeline
│   ├── preprocessing/
│   │   └── etl.py                    # Data cleaning (TotalCharges conversion, imputation)
│   ├── segmentation/
│   │   └── clustering.py             # K-Means segmentation and persona assignment
│   └── validation/
│       └── schema.py                 # Pandera schema definitions
├── tests/
│   └── test_api.py                   # Pytest integration tests for FastAPI
├── Dockerfile                        # Container definition for deployment
├── docker-compose.yml                # Local PostgreSQL infrastructure
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Docker (optional, for PostgreSQL and containerized deployment)

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/churn-intelligence-platform.git
cd churn-intelligence-platform

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### Run the Full Pipeline

```bash
# Step 1: Ingest, validate, and clean data
python scripts/run_data_pipeline.py

# Step 2: Exploratory data analysis + statistical tests
python scripts/run_eda.py

# Step 3: Feature engineering + K-Means clustering
python scripts/run_feature_engineering.py

# Step 4: Train models, compare, select best, generate SHAP + business recommendations
python scripts/run_ml_pipeline.py

# Step 5: Export enriched data for Power BI
python scripts/export_powerbi_data.py
```

### Start the API

```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 8000
# Visit http://localhost:8000/docs for interactive Swagger UI
```

---

## 🔬 Pipeline Walkthrough

### Phase 1 — Data Engineering
- **Ingestion**: Raw IBM Telco CSV loaded and stored
- **Validation**: Pandera enforces column types, value ranges, and nullability constraints
- **ETL**: `TotalCharges` converted from string to numeric (handling whitespace → NaN → 0.0 for zero-tenure customers)

### Phase 2 — Exploratory Data Analysis
- Chi-Square tests on categorical features (Contract, InternetService, PaymentMethod) against Churn
- Independent t-tests on numerical features (tenure, MonthlyCharges)
- Key finding: **Month-to-month contracts** and **Fiber optic internet** are the strongest churn predictors

### Phase 3 — Feature Engineering & Segmentation
- **TotalServices**: Count of add-on services (OnlineSecurity, TechSupport, etc.)
- **TenureGroup**: Binned tenure into business-friendly buckets (0-1y, 1-2y, 2-4y, 4-5y, 5y+)
- **MonthlyTotalRatio**: Ratio of monthly to total charges (identifies pricing anomalies)
- **K-Means Clustering** (k=4) → Persona assignment:

| Persona | Profile |
|:---|:---|
| **High-Value Loyal** | Long tenure, high spend, low churn risk |
| **High-Value At-Risk** | Short tenure, high spend, high churn risk |
| **Low-Value Loyal** | Long tenure, low spend, stable |
| **Low-Value At-Risk** | Short tenure, low spend, high churn risk |

### Phase 4 — Machine Learning & Explainability
- Trained **Logistic Regression**, **Random Forest**, and **XGBoost** with a `ColumnTransformer` preprocessing pipeline
- Automated model selection based on F1-Score (best for imbalanced binary classification)
- **SHAP** integration provides per-customer feature attribution
- **Business Decision Engine** maps `(probability, persona, SHAP drivers)` → retention action

### Phase 5 — API & GenAI
- **FastAPI** service with strict **Pydantic** validation
- Real-time inference pipeline: clean → engineer → cluster → predict → explain → recommend
- **GenAI Risk Analyst**: translates SHAP + probability into stakeholder-friendly summaries
- Containerized with **Docker** for deployment portability

---

## 📊 Model Performance

| Model | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|:---|:---|:---|:---|:---|:---|
| **Logistic Regression** ✅ | 0.650 | 0.527 | **0.582** | **0.844** | **0.638** |
| Random Forest | 0.624 | 0.505 | 0.558 | 0.824 | 0.620 |
| XGBoost | 0.605 | 0.545 | 0.574 | 0.816 | 0.604 |

*Logistic Regression was selected as the champion model for its superior F1-Score and ROC-AUC, which aligns with the linear separability identified during EDA.*

---

## 🌐 API Usage

### Health Check
```bash
curl http://localhost:8000/health
# {"status": "ok", "models_loaded": true}
```

### Predict Churn
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "customerID": "9999-TEST",
    "gender": "Female",
    "SeniorCitizen": 0,
    "Partner": "Yes",
    "Dependents": "No",
    "tenure": 1,
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": "Fiber optic",
    "OnlineSecurity": "No",
    "OnlineBackup": "No",
    "DeviceProtection": "No",
    "TechSupport": "No",
    "StreamingTV": "No",
    "StreamingMovies": "No",
    "Contract": "Month-to-month",
    "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check",
    "MonthlyCharges": 70.7,
    "TotalCharges": "70.7"
  }'
```

### Response
```json
{
  "customer_id": "9999-TEST",
  "churn_probability": 0.7609,
  "risk_level": "High",
  "persona": "Low-Value At-Risk",
  "top_risk_factors": [
    "tenure",
    "InternetService_Fiber optic",
    "Contract_Two year"
  ],
  "recommended_action": "Send automated engagement emails. Do not deploy high-cost human interventions (negative ROI).",
  "ai_analyst_summary": "Customer 9999-TEST is in the 'Low-Value At-Risk' segment and has a 76.1% chance of churning..."
}
```

---

## 📈 Power BI Dashboard

A comprehensive **4-page Power BI dashboard** is designed for this project:

1. **Executive Summary** — KPI cards (churn rate, revenue at risk), churn by contract type
2. **Risk Deep-Dive** — Heatmap of persona × contract risk, scatter plot of tenure vs. probability
3. **SHAP Explainability** — Global feature importance, top risk factor frequency
4. **Retention Action Center** — Filterable table of high-risk customers with recommended actions

**Data source**: `data/processed/PowerBI_ChurnDashboard_Export.csv` (7,043 rows with predictions, SHAP drivers, personas, and recommendations)

Full specifications with DAX measures and visual layouts are in [`docs/powerbi_dashboard_guide.md`](docs/powerbi_dashboard_guide.md).

---

## ☁️ Deployment

### Docker
```bash
docker build -t churn-api .
docker run -p 8000:8000 churn-api
```

### GCP Cloud Run
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/churn-api:v1
gcloud run deploy churn-api --image gcr.io/PROJECT_ID/churn-api:v1 --region us-central1
```

Full cloud architecture with CI/CD, monitoring, and retraining strategy is documented in [`docs/deployment_architecture.md`](docs/deployment_architecture.md).

---

## ✅ Testing

```bash
# Run all tests
python -m pytest tests/

# Run with verbose output
python -m pytest tests/ -v
```

Tests cover:
- `/health` endpoint returns 200 with model status
- `/predict` endpoint accepts valid customer data and returns correct response schema

---

## 📜 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- **Dataset**: [IBM Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (Kaggle)
- **SHAP**: Lundberg & Lee, "A Unified Approach to Interpreting Model Predictions" (NeurIPS 2017)
