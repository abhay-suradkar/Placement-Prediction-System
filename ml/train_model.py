"""
Placement Prediction ML Model Training
Generates synthetic training data and trains a Random Forest classifier
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os

np.random.seed(42)

def generate_dataset(n=1000):
    data = []
    for _ in range(n):
        cgpa = np.random.uniform(5.0, 10.0)
        tenth = np.random.uniform(50, 100)
        twelfth = np.random.uniform(50, 100)
        comm_skills = np.random.randint(1, 11)  # 1-10
        tech_skills = np.random.randint(1, 11)  # 1-10
        internship = np.random.randint(0, 4)    # 0-3
        projects = np.random.randint(0, 11)     # 0-10
        certifications = np.random.randint(0, 6)  # 0-5
        aptitude = np.random.uniform(30, 100)

        # Placement logic based on features
        score = (
            (cgpa - 5) * 0.3 +
            (tenth - 50) * 0.005 +
            (twelfth - 50) * 0.005 +
            comm_skills * 0.08 +
            tech_skills * 0.1 +
            internship * 0.15 +
            projects * 0.05 +
            certifications * 0.07 +
            (aptitude - 30) * 0.006
        )

        noise = np.random.normal(0, 0.3)
        placed = 1 if (score + noise) > 1.8 else 0

        data.append({
            'cgpa': round(cgpa, 2),
            'tenth_percentage': round(tenth, 2),
            'twelfth_percentage': round(twelfth, 2),
            'communication_skills': comm_skills,
            'technical_skills': tech_skills,
            'internship_experience': internship,
            'projects_count': projects,
            'certifications': certifications,
            'aptitude_score': round(aptitude, 2),
            'placed': placed
        })

    return pd.DataFrame(data)

def train_and_save():
    print("Generating dataset...")
    df = generate_dataset(2000)
    print(f"Dataset: {len(df)} samples, {df['placed'].mean()*100:.1f}% placed")

    X = df.drop('placed', axis=1)
    y = df['placed']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        random_state=42
    )
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy*100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Not Placed', 'Placed']))

    os.makedirs('ml', exist_ok=True)
    with open('ml/model.pkl', 'wb') as f:
        pickle.dump(model, f)
    with open('ml/scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    feature_importance = dict(zip(X.columns, model.feature_importances_))
    with open('ml/feature_names.pkl', 'wb') as f:
        pickle.dump(list(X.columns), f)

    print("\nModel and scaler saved!")
    print("\nFeature Importances:")
    for feat, imp in sorted(feature_importance.items(), key=lambda x: -x[1]):
        print(f"  {feat}: {imp:.4f}")

if __name__ == "__main__":
    train_and_save()
