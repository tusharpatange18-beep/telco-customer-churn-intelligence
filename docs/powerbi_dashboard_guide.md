# Power BI Dashboard Specification Guide

This guide provides the complete blueprint for building a **Customer Churn & Retention Intelligence Dashboard** in Power BI, using the exported data from this project.

---

## Data Source

**File**: `data/processed/PowerBI_ChurnDashboard_Export.csv`
**Rows**: 7,043 customers
**Key Columns**:

| Column | Type | Description |
|:---|:---|:---|
| `customerID` | Text | Unique identifier |
| `ChurnProbability` | Decimal | ML-predicted probability (0.0 to 1.0) |
| `RiskLevel` | Text | "High" (>50%) or "Low" (≤50%) |
| `ChurnActual` | Text | Ground truth: "Yes" or "No" |
| `Persona` | Text | Customer segment (e.g., "High-Value At-Risk") |
| `TopRiskFactors` | Text | Top 3 SHAP drivers, pipe-separated |
| `RecommendedAction` | Text | Business retention recommendation |
| `MonthlyCharges` | Decimal | Monthly billing amount |
| `TotalCharges` | Decimal | Lifetime billing amount |
| `tenure` | Integer | Months with the company |
| `Contract` | Text | Month-to-month / One year / Two year |
| `InternetService` | Text | DSL / Fiber optic / No |
| `TenureGroup` | Text | Binned tenure (0-1y, 1-2y, etc.) |
| `TotalServices` | Integer | Count of add-on services subscribed |

---

## Dashboard Layout (4 Pages)

### Page 1: Executive Summary

**Purpose**: High-level KPIs for leadership and stakeholders.

#### KPI Cards (Top Row)
| Card | DAX Measure |
|:---|:---|
| **Total Customers** | `Total Customers = COUNTROWS('Churn')` |
| **Churn Rate** | `Churn Rate = DIVIDE(CALCULATE(COUNTROWS('Churn'), 'Churn'[ChurnActual] = "Yes"), COUNTROWS('Churn'))` |
| **High-Risk Count** | `High Risk = CALCULATE(COUNTROWS('Churn'), 'Churn'[RiskLevel] = "High")` |
| **Revenue at Risk** | `Revenue at Risk = CALCULATE(SUM('Churn'[MonthlyCharges]), 'Churn'[RiskLevel] = "High")` |
| **Avg Churn Probability** | `Avg Churn Prob = AVERAGE('Churn'[ChurnProbability])` |

#### Visuals
1. **Donut Chart**: Churn vs. Non-Churn (actual) — shows the class distribution
2. **Stacked Bar Chart**: Churn Rate by Contract Type — highlights month-to-month risk
3. **Clustered Column Chart**: Customer Count by Persona — shows segment distribution
4. **Line Chart**: Average Churn Probability by Tenure Group — illustrates the tenure effect

---

### Page 2: Risk Deep-Dive

**Purpose**: Let the retention team explore which customers and segments are at highest risk.

#### Visuals
1. **Heat Map / Matrix**: Persona (rows) × Contract Type (columns), Values = Average Churn Probability
   - Conditional formatting: Red ≥ 0.5, Yellow 0.3–0.5, Green < 0.3
2. **Scatter Plot**: X = tenure, Y = ChurnProbability, Color = Persona, Size = MonthlyCharges
   - Reveals the "danger zone" of low-tenure, high-charge customers
3. **Table**: Top 20 highest-risk customers
   - Columns: customerID, Persona, ChurnProbability, TopRiskFactors, RecommendedAction
   - Sorted by ChurnProbability descending
   - Conditional formatting on ChurnProbability column
4. **Bar Chart**: Average Monthly Charges by Risk Level — quantifies the revenue difference

---

### Page 3: SHAP Explainability & Drivers

**Purpose**: Translate ML feature importances into business-understandable drivers.

#### Visuals
1. **Embedded Image**: `docs/images/shap_summary.png` — global SHAP feature importance plot
2. **Stacked Bar Chart**: Count of customers where each risk factor appears in `TopRiskFactors`
   - DAX Helper: Create a calculated table by splitting `TopRiskFactors` on " | "
   ```
   RiskFactorsSplit =
   ADDCOLUMNS(
       GENERATE(
           'Churn',
           VAR Factors = 'Churn'[TopRiskFactors]
           RETURN
               SELECTCOLUMNS(
                   GENERATESERIES(1, 3, 1),
                   "FactorIndex", [Value],
                   "Factor", TRIM(MID(Factors,
                       IF([Value]=1, 1,
                           FIND(" | ", Factors, 1, LEN(Factors)) +
                           IF([Value]=2, 3,
                               FIND(" | ", Factors, FIND(" | ", Factors, 1, LEN(Factors)) + 3, LEN(Factors)) + 3
                           )
                       ),
                       IFERROR(
                           FIND(" | ", Factors,
                               IF([Value]=1, 1,
                                   FIND(" | ", Factors, 1, LEN(Factors)) + 3
                               ),
                               LEN(Factors)
                           ) -
                           IF([Value]=1, 1,
                               FIND(" | ", Factors, 1, LEN(Factors)) + 3
                           ),
                           LEN(Factors)
                       )
                   ))
               )
       ),
       "CustomerID", 'Churn'[customerID]
   )
   ```
3. **Treemap**: Churn distribution by Internet Service type — quickly shows Fiber optic dominance
4. **Slicer Panel**: Filter by Persona, Contract, InternetService

---

### Page 4: Retention Action Center

**Purpose**: Operational dashboard for the CRM/retention team to act on recommendations.

#### Visuals
1. **Table with Action Items**:
   - Columns: customerID, Persona, ChurnProbability, RiskLevel, RecommendedAction
   - Filtered to `RiskLevel = "High"` by default
   - Data bars on ChurnProbability column
2. **Card**: Estimated Monthly Revenue Saved if 25% of High-Risk retained
   ```
   Revenue Saved (25%) =
   CALCULATE(SUM('Churn'[MonthlyCharges]), 'Churn'[RiskLevel] = "High") * 0.25
   ```
3. **Pie Chart**: Breakdown of Recommended Actions by count — shows which campaign type is most needed
4. **Clustered Bar**: High-Risk customer count by Persona — helps prioritize team resources

---

## Recommended Slicers (Global)

Add the following slicers to the dashboard page headers or a dedicated filter panel:
- **Persona** (dropdown)
- **Contract** (dropdown)
- **InternetService** (dropdown)
- **RiskLevel** (buttons: High / Low)
- **TenureGroup** (dropdown)

---

## Color Palette

For a consistent, professional look:

| Element | Color | Hex |
|:---|:---|:---|
| High Risk | Coral Red | `#E74C3C` |
| Low Risk | Emerald Green | `#2ECC71` |
| Primary Accent | Deep Blue | `#2C3E50` |
| Secondary Accent | Teal | `#1ABC9C` |
| Background | Off-White | `#F8F9FA` |
| Card Background | White | `#FFFFFF` |
| Text | Dark Gray | `#2D3436` |

---

## How to Load the Data in Power BI

1. Open Power BI Desktop
2. Click **Get Data** → **Text/CSV**
3. Navigate to `data/processed/PowerBI_ChurnDashboard_Export.csv`
4. Click **Load**
5. In the **Model** view, ensure:
   - `ChurnProbability` is set to **Decimal Number**
   - `MonthlyCharges` and `TotalCharges` are set to **Decimal Number**
   - `tenure` and `TotalServices` are set to **Whole Number**
   - All text columns are set to **Text**
6. Begin building visuals using the specifications above
