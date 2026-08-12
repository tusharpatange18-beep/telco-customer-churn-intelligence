import pandas as pd
from sklearn.cluster import KMeans
import joblib

def perform_segmentation(df_scaled: pd.DataFrame, n_clusters: int = 4) -> pd.Series:
    """
    Performs K-Means clustering to create customer segments.
    """
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(df_scaled)
    
    # Save model for future inference
    joblib.dump(kmeans, 'models/kmeans_segmentation.joblib')
    
    return pd.Series(clusters, index=df_scaled.index)

def assign_personas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Assigns human-readable persona names based on cluster properties.
    Requires domain interpretation.
    """
    # Assuming K=4, let's map based on average properties of clusters.
    # We will compute the means to map them dynamically.
    cluster_means = df.groupby('Cluster')[['tenure', 'MonthlyCharges']].mean()
    
    # Logic to name them:
    # High Tenure, High Charge -> High-Value Loyal
    # Low Tenure, High Charge -> High-Value At-Risk (Newer premium users)
    # High Tenure, Low Charge -> Low-Value Loyal
    # Low Tenure, Low Charge -> Low-Value At-Risk
    
    median_tenure = cluster_means['tenure'].median()
    median_charge = cluster_means['MonthlyCharges'].median()
    
    persona_mapping = {}
    for cluster_id, row in cluster_means.iterrows():
        is_high_tenure = row['tenure'] >= median_tenure
        is_high_charge = row['MonthlyCharges'] >= median_charge
        
        if is_high_tenure and is_high_charge:
            persona_mapping[cluster_id] = "High-Value Loyal"
        elif not is_high_tenure and is_high_charge:
            persona_mapping[cluster_id] = "High-Value At-Risk"
        elif is_high_tenure and not is_high_charge:
            persona_mapping[cluster_id] = "Low-Value Loyal"
        else:
            persona_mapping[cluster_id] = "Low-Value At-Risk"
            
    # Save the persona mapping for inference
    joblib.dump(persona_mapping, 'models/persona_mapping.joblib')
            
    df['Persona'] = df['Cluster'].map(persona_mapping)
    return df
