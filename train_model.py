
import os
import json
import zipfile
import urllib.request
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# Project directories
DATA_DIR = "data"
MODEL_DIR = "models"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# Step 1: Download dataset
url = "https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip"
zip_path = os.path.join(DATA_DIR, "sentiment_dataset.zip")
extract_path = os.path.join(DATA_DIR, "extracted")

print("Downloading customer review dataset...")

if not os.path.exists(zip_path):
    urllib.request.urlretrieve(url, zip_path)

print("Download successful!")

# Step 2: Extract dataset
os.makedirs(extract_path, exist_ok=True)

with zipfile.ZipFile(zip_path, "r") as zip_ref:
    zip_ref.extractall(extract_path)

print("Dataset extracted successfully!")

# Step 3: Read all three datasets
files = [
    "amazon_cells_labelled.txt",
    "imdb_labelled.txt",
    "yelp_labelled.txt"
]

reviews = []

for filename in files:
    file_path = None

    for root, dirs, filenames in os.walk(extract_path):
        if filename in filenames:
            file_path = os.path.join(root, filename)
            break

    if file_path is None:
        raise FileNotFoundError(f"Dataset file missing: {filename}")

    df = pd.read_csv(
        file_path,
        sep="\t",
        header=None,
        names=["review", "label"],
        encoding="utf-8"
    )

    df["source"] = filename.replace("_labelled.txt", "")
    reviews.append(df)

# Combine all datasets
data = pd.concat(reviews, ignore_index=True)

# Step 4: Clean data
data["review"] = data["review"].astype(str).str.strip()
data = data.dropna(subset=["review", "label"])
data = data[data["review"] != ""]
data["label"] = data["label"].astype(int)

data["sentiment"] = data["label"].map({
    0: "Negative",
    1: "Positive"
})

data = data.drop_duplicates(subset=["review"])
data = data.reset_index(drop=True)

# Save cleaned dataset
data.to_csv(
    os.path.join(DATA_DIR, "reviews.csv"),
    index=False
)

print("\nDataset preparation completed!")
print("Total reviews:", len(data))
print(data["sentiment"].value_counts())

# Step 5: Prepare training data
X = data["review"]
y = data["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# Step 6: Create AI model
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# Step 7: Train AI model
print("\nTraining AI model...")

model.fit(X_train, y_train)

print("AI model training completed!")

# Step 8: Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
precision = precision_score(y_test, predictions, zero_division=0)
recall = recall_score(y_test, predictions, zero_division=0)
f1 = f1_score(y_test, predictions, zero_division=0)

print("\n========== MODEL RESULTS ==========")
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Negative", "Positive"],
    zero_division=0
))

# Step 9: Save model and evaluation results
joblib.dump(
    model,
    os.path.join(MODEL_DIR, "sentiment_model.pkl")
)

metrics = {
    "accuracy": round(float(accuracy * 100), 2),
    "precision": round(float(precision * 100), 2),
    "recall": round(float(recall * 100), 2),
    "f1_score": round(float(f1 * 100), 2),
    "total_reviews": int(len(data)),
    "training_samples": int(len(X_train)),
    "testing_samples": int(len(X_test)),
    "confusion_matrix": confusion_matrix(
        y_test, predictions
    ).tolist()
}

with open(
    os.path.join(MODEL_DIR, "metrics.json"),
    "w"
) as f:
    json.dump(metrics, f, indent=4)

print("\nModel saved successfully!")
print("Location: models/sentiment_model.pkl")
print("Metrics saved: models/metrics.json")

# Step 10: Test sample predictions
print("\n========== SAMPLE PREDICTIONS ==========")

test_reviews = [
    "This product is amazing and I absolutely love it!",
    "Very bad quality. I am disappointed.",
    "The service was excellent and delivery was fast.",
    "Worst experience. I will never buy this again."
]

for review in test_reviews:
    probabilities = model.predict_proba([review])[0]
    predicted_class = model.predict([review])[0]

    sentiment = (
        "Positive" if predicted_class == 1 else "Negative"
    )

    confidence = max(probabilities) * 100

    print("\nReview:", review)
    print("Sentiment:", sentiment)
    print(f"Confidence: {confidence:.2f}%")

print("\nAI MODEL TRAINING FINISHED SUCCESSFULLY!")
