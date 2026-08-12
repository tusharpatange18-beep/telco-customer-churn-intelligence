import os
import sys
import pandas as pd
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.features.build_features import engineer_features, prepare_for_clustering
from src.segmentation.clustering import perform_segmentation, assign_personas

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    data_path = "data/processed/Telco-Customer-Churn-Cleaned.csv"
    output_path = "data/processed/Telco-Customer-Churn-Engineered.csv"
    
    if not os.path.exists(data_path):
        logger.error(f"Data not found at {data_path}. Run data pipeline first.")
        return
        
    logger.info("Loading cleaned data...")
    df = pd.read_csv(data_path)
    
    logger.info("Engineering new features...")
    df_engineered = engineer_features(df)
    
    logger.info("Preparing data for clustering (scaling)...")
    df_scaled = prepare_for_clustering(df_engineered)
    
    logger.info("Running K-Means segmentation (K=4)...")
    df_engineered['Cluster'] = perform_segmentation(df_scaled, n_clusters=4)
    
    logger.info("Assigning Business Personas...")
    df_final = assign_personas(df_engineered)
    
    logger.info("Saving engineered dataset with cluster labels...")
    df_final.to_csv(output_path, index=False)
    
    logger.info(f"Successfully saved to {output_path}")
    
    # Print a quick summary of personas
    logger.info("Persona Distribution:")
    logger.info(df_final['Persona'].value_counts())

if __name__ == "__main__":
    main()
