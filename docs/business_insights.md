# Business Insights & Statistical Analysis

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

- **tenure**: Significant (p-value: 1.1955e-232). Mean Churn: 17.98, Mean Retained: 37.57.
- **MonthlyCharges**: Significant (p-value: 8.5924e-73). Mean Churn: 74.44, Mean Retained: 61.27.
- **TotalCharges**: Significant (p-value: 5.9026e-75). Mean Churn: 1531.80, Mean Retained: 2549.91.

**Business Implication:** 
- Customers with **shorter tenure** churn much faster (average tenure of churned is significantly lower than retained).
- **Higher Monthly Charges** are a risk factor. Value perception might be an issue for premium tiers.

### Categorical Drivers (Chi-Square Test)
We tested independence between customer attributes and churn ($H_0$: Feature and Churn are independent).

- **Contract**: Significant (p-value: 5.8630e-258).
- **InternetService**: Significant (p-value: 9.5718e-160).
- **PaymentMethod**: Significant (p-value: 3.6824e-140).
- **OnlineSecurity**: Significant (p-value: 2.6611e-185).
- **TechSupport**: Significant (p-value: 1.4431e-180).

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
