import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df_feat = df.copy()
    
    # Feature 1: Number of additional services
    services = ['OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies']
    df_feat['TotalServices'] = df_feat[services].apply(lambda x: (x == 'Yes').sum(), axis=1)
    
    # Feature 2: Tenure Groups (Binning)
    bins = [0, 12, 24, 48, 60, np.inf]
    labels = ['0-1y', '1-2y', '2-4y', '4-5y', '5y+']
    df_feat['TenureGroup'] = pd.cut(df_feat['tenure'], bins=bins, labels=labels, right=False)
    
    # Feature 3: Monthly vs Total Ratio
    # Helps identify if they are paying standard rates consistently
    df_feat['MonthlyTotalRatio'] = df_feat['MonthlyCharges'] / (df_feat['TotalCharges'] + 1e-5)
    
    return df_feat

def prepare_for_clustering(df: pd.DataFrame) -> pd.DataFrame:
    # Select numeric features that represent value and engagement
    cluster_features = ['tenure', 'MonthlyCharges', 'TotalCharges', 'TotalServices']
    df_cluster = df[cluster_features].copy()
    
    # Scale features
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(df_cluster)
    
    # Save the scaler for inference
    joblib.dump(scaler, 'models/cluster_scaler.joblib')
    
    return pd.DataFrame(scaled_features, columns=cluster_features, index=df.index)
