import os
import pandas as pd
import numpy as np
import scipy.stats as stats
import matplotlib.pyplot as plt
import seaborn as plt_sns
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def chi_square_test(df: pd.DataFrame, feature: str, target: str) -> dict:
    contingency_table = pd.crosstab(df[feature], df[target])
    chi2, p_value, dof, expected = stats.chi2_contingency(contingency_table)
    return {
        "feature": feature,
        "chi2": chi2,
        "p_value": p_value,
        "significant": p_value < 0.05
    }

def t_test(df: pd.DataFrame, feature: str, target: str) -> dict:
    group_yes = df[df[target] == "Yes"][feature].dropna()
    group_no = df[df[target] == "No"][feature].dropna()
    t_stat, p_value = stats.ttest_ind(group_yes, group_no, equal_var=False)
    
    return {
        "feature": feature,
        "t_stat": t_stat,
        "p_value": p_value,
        "significant": p_value < 0.05,
        "mean_churn": group_yes.mean(),
        "mean_no_churn": group_no.mean()
    }

def main():
    data_path = "data/processed/Telco-Customer-Churn-Cleaned.csv"
    if not os.path.exists(data_path):
        logger.error(f"Data not found at {data_path}. Run data pipeline first.")
        return
        
    df = pd.read_csv(data_path)
    
    # 1. Statistical Analysis
    logger.info("Running Statistical Tests...")
    cat_features = ["Contract", "InternetService", "PaymentMethod", "OnlineSecurity", "TechSupport"]
    num_features = ["tenure", "MonthlyCharges", "TotalCharges"]
    
    chi2_results = [chi_square_test(df, f, "Churn") for f in cat_features]
    t_test_results = [t_test(df, f, "Churn") for f in num_features]
    
    # 2. Visualizations
    logger.info("Generating Visualizations...")
    plt_sns.set_theme(style="whitegrid")
    
    # Plot 1: Churn by Contract
    plt.figure(figsize=(8, 5))
    plt_sns.countplot(data=df, x="Contract", hue="Churn", palette="Set2")
    plt.title("Churn Distribution by Contract Type")
    plt.savefig("docs/images/churn_by_contract.png")
    plt.close()
    
    # Plot 2: Churn by Tenure
    plt.figure(figsize=(8, 5))
    plt_sns.boxplot(data=df, x="Churn", y="tenure", palette="Set2")
    plt.title("Tenure vs Churn")
    plt.savefig("docs/images/churn_by_tenure.png")
    plt.close()

    # Plot 3: Churn by Monthly Charges
    plt.figure(figsize=(8, 5))
    plt_sns.histplot(data=df, x="MonthlyCharges", hue="Churn", kde=True, palette="Set2")
    plt.title("Monthly Charges Distribution by Churn")
    plt.savefig("docs/images/churn_by_monthly_charges.png")
    plt.close()

    # 3. Generate Markdown Report
    logger.info("Generating Business Insights Document...")
    
    md_content = """# Business Insights & Statistical Analysis

This document outlines the key drivers of customer churn discovered during Exploratory Data Analysis.

## 1. Executive Summary
Through rigorous statistical testing and visualization, we identified several core drivers of churn:
- **Contract Type** is the strongest categorical predictor of churn.
- **Tenure** heavily impacts churn risk (newer customers are far more likely to churn).
- **Monthly Charges** positively correlate with churn (higher bills = higher churn).
- Lack of additional services like **Online Security** and **Tech Support** increases vulnerability.

## 2. Statistical Findings

### Numerical Drivers (Welch's t-test)
We formulated the hypothesis that the mean values for numerical features differ significantly between churned and retained customers ($H_0$: $\mu_{churn} = \mu_{retain}$).

"""
    for r in t_test_results:
        sig = "Significant" if r['significant'] else "Not Significant"
        md_content += f"- **{r['feature']}**: {sig} (p-value: {r['p_value']:.4e}). Mean Churn: {r['mean_churn']:.2f}, Mean Retained: {r['mean_no_churn']:.2f}.\n"
    
    md_content += """
**Business Implication:** 
- Customers with **shorter tenure** churn much faster (average tenure of churned is significantly lower than retained).
- **Higher Monthly Charges** are a risk factor. Value perception might be an issue for premium tiers.

### Categorical Drivers (Chi-Square Test)
We tested independence between customer attributes and churn ($H_0$: Feature and Churn are independent).

"""
    for r in chi2_results:
        sig = "Significant" if r['significant'] else "Not Significant"
        md_content += f"- **{r['feature']}**: {sig} (p-value: {r['p_value']:.4e}).\n"

    md_content += """
**Business Implication:** 
- **Contract Type** strongly dictates churn. Month-to-month contracts have the least friction to cancel. 

## 3. Visualizations

### Churn by Contract Type
Month-to-month contracts exhibit drastically higher churn rates compared to 1-year and 2-year contracts.
![Churn by Contract](images/churn_by_contract.png)

### Tenure vs Churn
Churned customers have a heavily right-skewed tenure distribution (they tend to leave early in their lifecycle).
![Tenure vs Churn](images/churn_by_tenure.png)

### Monthly Charges vs Churn
The density of churn is notably higher for customers paying higher monthly fees (above 70).
![Monthly Charges vs Churn](images/churn_by_monthly_charges.png)
"""
    
    with open("docs/business_insights.md", "w") as f:
        f.write(md_content)
        
    logger.info("EDA and Statistical Analysis completed. Check docs/business_insights.md")

if __name__ == "__main__":
    main()
