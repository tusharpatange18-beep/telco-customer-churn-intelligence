import pandas as pd
import numpy as np

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans the raw Telco churn dataset.
    """
    df_cleaned = df.copy()
    
    # TotalCharges is read as object because of empty spaces for new customers
    # Replace empty spaces with NaN and convert to float
    df_cleaned['TotalCharges'] = df_cleaned['TotalCharges'].replace(" ", np.nan)
    df_cleaned['TotalCharges'] = pd.to_numeric(df_cleaned['TotalCharges'], errors='coerce')
    
    # Impute missing TotalCharges with 0 (since they have tenure=0)
    df_cleaned['TotalCharges'] = df_cleaned['TotalCharges'].fillna(0.0)
    
    return df_cleaned
