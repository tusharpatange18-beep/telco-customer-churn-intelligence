import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, roc_auc_score, average_precision_score, precision_recall_fscore_support
import joblib

def get_preprocessor():
    categorical_features = ['gender', 'Partner', 'Dependents', 'PhoneService', 
                            'MultipleLines', 'InternetService', 'OnlineSecurity', 
                            'OnlineBackup', 'DeviceProtection', 'TechSupport', 
                            'StreamingTV', 'StreamingMovies', 'Contract', 
                            'PaperlessBilling', 'PaymentMethod', 'TenureGroup', 'Persona']
                            
    numeric_features = ['SeniorCitizen', 'tenure', 'MonthlyCharges', 'TotalCharges', 
                        'TotalServices', 'MonthlyTotalRatio']
                        
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', drop='first'), categorical_features)
        ])
    return preprocessor

def evaluate_model(y_true, y_pred, y_prob):
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='binary')
    roc_auc = roc_auc_score(y_true, y_prob)
    pr_auc = average_precision_score(y_true, y_prob)
    return precision, recall, f1, roc_auc, pr_auc

def train_and_compare(df: pd.DataFrame):
    # Prepare X and y
    X = df.drop(columns=['customerID', 'Churn', 'Cluster']) # Cluster is redundant with Persona
    y = df['Churn'].map({'Yes': 1, 'No': 0})
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    preprocessor = get_preprocessor()
    
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=2),
        'XGBoost': XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42, n_jobs=2)
    }
    
    results = []
    best_f1 = 0
    best_model_name = ""
    best_pipeline = None
    
    for name, model in models.items():
        pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                                   ('classifier', model)])
        
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        
        precision, recall, f1, roc_auc, pr_auc = evaluate_model(y_test, y_pred, y_prob)
        
        results.append({
            'Model': name,
            'Precision': precision,
            'Recall': recall,
            'F1': f1,
            'ROC-AUC': roc_auc,
            'PR-AUC': pr_auc
        })
        
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_pipeline = pipeline

    results_df = pd.DataFrame(results)
    
    # Save best model
    joblib.dump(best_pipeline, 'models/best_churn_model.joblib')
    
    return results_df, best_model_name, best_pipeline, X_test, y_test
