import os
import sys
import pandas as pd
import logging

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.db import get_engine
from src.validation.schema import raw_data_schema, cleaned_data_schema
from src.preprocessing.etl import clean_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    raw_data_path = "data/raw/Telco-Customer-Churn.csv"
    processed_data_path = "data/processed/Telco-Customer-Churn-Cleaned.csv"
    
    if not os.path.exists(raw_data_path):
        logger.error(f"Raw data file not found at {raw_data_path}. Please download it first.")
        return

    logger.info("Loading raw data...")
    df_raw = pd.read_csv(raw_data_path)
    
    logger.info("Validating raw data schema...")
    try:
        raw_data_schema.validate(df_raw)
        logger.info("Raw data validation passed.")
    except Exception as e:
        logger.error(f"Raw data validation failed: {e}")
        return

    # engine = get_engine()
    # logger.info("Uploading raw data to PostgreSQL...")
    # try:
    #     df_raw.to_sql('raw_customers', engine, if_exists='replace', index=False)
    #     logger.info("Raw data uploaded successfully.")
    # except Exception as e:
    #     logger.error(f"Database upload failed: {e}")
    #     logger.warning("Proceeding with local processing (ensure DB is running for full functionality).")

    logger.info("Cleaning and transforming data...")
    df_clean = clean_data(df_raw)

    logger.info("Validating cleaned data schema...")
    try:
        cleaned_data_schema.validate(df_clean)
        logger.info("Cleaned data validation passed.")
    except Exception as e:
        logger.error(f"Cleaned data validation failed: {e}")
        return

    logger.info("Saving cleaned data to local processed folder...")
    df_clean.to_csv(processed_data_path, index=False)
    logger.info(f"Cleaned data saved to {processed_data_path}")

    # logger.info("Uploading cleaned data to PostgreSQL...")
    # try:
    #     df_clean.to_sql('processed_customers', engine, if_exists='replace', index=False)
    #     logger.info("Cleaned data uploaded successfully.")
    # except Exception as e:
    #     logger.error(f"Database upload failed: {e}")

if __name__ == "__main__":
    main()
