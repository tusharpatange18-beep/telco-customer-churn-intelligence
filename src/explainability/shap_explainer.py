import shap
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib


def get_feature_names(column_transformer):
    """
    Extracts feature names from a trained ColumnTransformer.
    """
    output_features = []

    for name, pipe, features in column_transformer.transformers_:
        if name == "remainder":
            continue

        if hasattr(pipe, "get_feature_names_out"):
            feats = pipe.get_feature_names_out(features)
            output_features.extend(feats)
        else:
            output_features.extend(features)

    return output_features


def explain_model(pipeline, X_test):
    """
    Generates SHAP explanations for the model.
    """
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["classifier"]

    X_test_transformed = preprocessor.transform(X_test)

    if hasattr(X_test_transformed, "toarray"):
        X_test_transformed = X_test_transformed.toarray()

    feature_names = get_feature_names(preprocessor)

    if type(model).__name__ in ["RandomForestClassifier", "XGBClassifier"]:
        explainer = shap.TreeExplainer(model)
    else:
        explainer = shap.LinearExplainer(model, X_test_transformed)

    shap_values = explainer.shap_values(X_test_transformed)

    plt.figure(figsize=(10, 8))

    if isinstance(shap_values, list):
        shap_values_to_plot = shap_values[1]
    else:
        shap_values_to_plot = shap_values

    shap.summary_plot(
        shap_values_to_plot,
        X_test_transformed,
        feature_names=feature_names,
        show=False
    )

    plt.tight_layout()
    plt.savefig("docs/images/shap_summary.png")
    plt.close()

    joblib.dump(explainer, "models/shap_explainer.joblib")
    joblib.dump(feature_names, "models/feature_names.joblib")

    return (
        explainer,
        shap_values,
        feature_names,
        X_test_transformed
    )


def get_top_risk_factors(
    shap_values_row,
    feature_names,
    feature_values=None,
    top_n=3
):
    """
    Extracts the top positive SHAP drivers for a specific customer.

    For one-hot encoded categorical features, only features that are
    actually active for the customer are considered valid risk factors.
    """

    if isinstance(shap_values_row, list):
        shap_values_row = shap_values_row[1]

    feature_impacts = list(zip(feature_names, shap_values_row))

    positive_impacts = []

    for index, (feature, shap_value) in enumerate(feature_impacts):

        if shap_value <= 0:
            continue

        if feature_values is not None:
            value = feature_values[index]

            if "_" in feature and value == 0:
                continue

        positive_impacts.append((feature, shap_value))

    positive_impacts.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return [
        feature
        for feature, _ in positive_impacts[:top_n]
    ]