import pandera as pa
from pandera import Column, Check

# Schema for the raw data (as ingested from CSV)
raw_data_schema = pa.DataFrameSchema({
    "customerID": Column(str, Check(lambda s: s.str.len() > 0)),
    "gender": Column(str, Check.isin(["Male", "Female"])),
    "SeniorCitizen": Column(int, Check.isin([0, 1])),
    "Partner": Column(str, Check.isin(["Yes", "No"])),
    "Dependents": Column(str, Check.isin(["Yes", "No"])),
    "tenure": Column(int, Check.ge(0)),
    "PhoneService": Column(str, Check.isin(["Yes", "No"])),
    "MultipleLines": Column(str),
    "InternetService": Column(str),
    "OnlineSecurity": Column(str),
    "OnlineBackup": Column(str),
    "DeviceProtection": Column(str),
    "TechSupport": Column(str),
    "StreamingTV": Column(str),
    "StreamingMovies": Column(str),
    "Contract": Column(str, Check.isin(["Month-to-month", "One year", "Two year"])),
    "PaperlessBilling": Column(str, Check.isin(["Yes", "No"])),
    "PaymentMethod": Column(str),
    "MonthlyCharges": Column(float, Check.ge(0.0)),
    "TotalCharges": Column(str, nullable=True), # Raw data has empty spaces instead of nulls
    "Churn": Column(str, Check.isin(["Yes", "No"]))
})

# Schema for the cleaned data
cleaned_data_schema = pa.DataFrameSchema({
    "customerID": Column(str, Check(lambda s: s.str.len() > 0)),
    "gender": Column(str, Check.isin(["Male", "Female"])),
    "SeniorCitizen": Column(int, Check.isin([0, 1])),
    "Partner": Column(str, Check.isin(["Yes", "No"])),
    "Dependents": Column(str, Check.isin(["Yes", "No"])),
    "tenure": Column(int, Check.ge(0)),
    "PhoneService": Column(str, Check.isin(["Yes", "No"])),
    "MultipleLines": Column(str),
    "InternetService": Column(str),
    "OnlineSecurity": Column(str),
    "OnlineBackup": Column(str),
    "DeviceProtection": Column(str),
    "TechSupport": Column(str),
    "StreamingTV": Column(str),
    "StreamingMovies": Column(str),
    "Contract": Column(str, Check.isin(["Month-to-month", "One year", "Two year"])),
    "PaperlessBilling": Column(str, Check.isin(["Yes", "No"])),
    "PaymentMethod": Column(str),
    "MonthlyCharges": Column(float, Check.ge(0.0)),
    "TotalCharges": Column(float, Check.ge(0.0), nullable=True),
    "Churn": Column(str, Check.isin(["Yes", "No"]))
})
