import pandas as pd
import joblib
from difflib import get_close_matches
import os

# Load data
db_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "ingredients_dataset.csv")
db = pd.read_csv(db_path)
db["ingredient_name"] = db["ingredient_name"].str.lower()

# Load models
models_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "models")
diabetes = joblib.load(os.path.join(models_path, "diabetes_model.pkl"))
hypertension = joblib.load(os.path.join(models_path, "hypertension_model.pkl"))
heart = joblib.load(os.path.join(models_path, "heart_model.pkl"))
obesity = joblib.load(os.path.join(models_path, "obesity_model.pkl"))
kidney = joblib.load(os.path.join(models_path, "kidney_model.pkl"))
enc = joblib.load(os.path.join(models_path, "label_encoders.pkl"))
scaler = joblib.load(os.path.join(models_path, "scaler.pkl"))

def safe_transform(encoder, value):
    if value in encoder.classes_:
        return encoder.transform([value])[0]
    else:
        return -1

def classify_ingredients(ingredients):
    """
    Classifies ingredients using hybrid approach: direct DB lookup + ML fallback.
    Returns product-level risk assessment for each health condition.
    """
    print(f"Classifying {len(ingredients)} ingredients")

    # Risk counter for product-level assessment
    risk_count = {
        "diabetes": 0,
        "hypertension": 0,
        "heart": 0,
        "obesity": 0,
        "kidney": 0
    }

    # Process each ingredient
    for ing in ingredients:
        ing_lower = ing.lower()
        match = db[db["ingredient_name"] == ing_lower]

        if match.empty:
            close = get_close_matches(ing_lower, db["ingredient_name"], n=1, cutoff=0.8)
            if close:
                match = db[db["ingredient_name"] == close[0]]

        # Direct database lookup
        if not match.empty:
            r = match.iloc[0]

            if r["unsafe_for_diabetes"] == "Yes":
                risk_count["diabetes"] += 1
            if r["unsafe_for_hypertension"] == "Yes":
                risk_count["hypertension"] += 1
            if r["unsafe_for_heart_disease"] == "Yes":
                risk_count["heart"] += 1
            if r["unsafe_for_obesity"] == "Yes":
                risk_count["obesity"] += 1
            if r["unsafe_for_kidney_disease"] == "Yes":
                risk_count["kidney"] += 1

        # ML fallback
        else:
            fake = {
                "ingredient_name": ing_lower,
                "ingredient_category": "Unknown",
                "harm_level": "Moderate",
                "toxicity_score": 5,
                "contains_gluten": 0,
                "contains_lactose": 0,
                "contains_nuts": 0,
                "common_allergen": 0
            }

            df = pd.DataFrame([fake])

            for c in ["ingredient_name", "ingredient_category", "harm_level"]:
                df[c] = df[c].apply(lambda x: safe_transform(enc[c], x))

            df = df.astype(float)
            df = df[scaler.feature_names_in_]
            X = scaler.transform(df)

            if diabetes.predict(X)[0] > 0.5:
                risk_count["diabetes"] += 1
            if hypertension.predict(X)[0] > 0.5:
                risk_count["hypertension"] += 1
            if heart.predict(X)[0] > 0.5:
                risk_count["heart"] += 1
            if obesity.predict(X)[0] > 0.5:
                risk_count["obesity"] += 1
            if kidney.predict(X)[0] > 0.5:
                risk_count["kidney"] += 1

    # Calculate final verdict for each condition
    total = len(ingredients)
    product_risks = {}

    for condition, count in risk_count.items():
        if count == 0:
            status = "safe"
        elif count <= total * 0.3:
            status = "caution"
        else:
            status = "harmful"

        product_risks[condition] = {
            "status": status,
            "risky_ingredients": count,
            "total_ingredients": total
        }

    print(f"Product risk assessment: {product_risks}")

    # Return both individual ingredients and product-level assessment
    results = []

    # Add product-level results
    for condition, data in product_risks.items():
        results.append({
            "ingredient": f"Product {condition.title()} Risk",
            "score": data["status"],
            "risk": f"{data['risky_ingredients']} out of {data['total_ingredients']} ingredients are risky for {condition}"
        })

    # Add individual ingredient results (optional - can be removed if not needed)
    for ing in ingredients:
        ing_lower = ing.lower()
        match = db[db["ingredient_name"] == ing_lower]

        if match.empty:
            close = get_close_matches(ing_lower, db["ingredient_name"], n=1, cutoff=0.8)
            if close:
                match = db[db["ingredient_name"] == close[0]]

        if not match.empty:
            r = match.iloc[0]
            risk_count = 0
            risks = []
            if r["unsafe_for_diabetes"] == "Yes":
                risk_count += 1
                risks.append("diabetes")
            if r["unsafe_for_hypertension"] == "Yes":
                risk_count += 1
                risks.append("hypertension")
            if r["unsafe_for_heart_disease"] == "Yes":
                risk_count += 1
                risks.append("heart")
            if r["unsafe_for_obesity"] == "Yes":
                risk_count += 1
                risks.append("obesity")
            if r["unsafe_for_kidney_disease"] == "Yes":
                risk_count += 1
                risks.append("kidney")

            if risk_count == 0:
                score = "safe"
                risk = "No known risks"
            elif risk_count <= 2:
                score = "caution"
                risk = f"Caution for: {', '.join(risks)}"
            else:
                score = "harmful"
                risk = f"Harmful for: {', '.join(risks)}"
        else:
            score = "unknown"
            risk = "Not found in database"

        results.append({
            "ingredient": ing,
            "score": score,
            "risk": risk
        })

    return results