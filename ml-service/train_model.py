import os

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from text_utils import clean_text

TRAIN_PATH = os.path.join("data", "train.csv")
MODEL_PATH = os.path.join("models", "complaint_classifier.joblib")

SAMPLE_COMPLAINTS = [
    "I was charged two times for the same order and want my money back",
    "The app keeps crashing whenever I open my profile",
    "My parcel is still not here after ten days",
    "The phone I bought has a cracked screen and stopped working",
    "Nobody from your support team answered my calls",
    "I paid but the app crashed and I never got my order",
    "banana pizza guitar sunshine",
]


def main():
    train_df = pd.read_csv(TRAIN_PATH)
    x_train = train_df["complaint_text"].apply(clean_text)
    y_train = train_df["category"]

    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2)),
        ("classifier", LogisticRegression(max_iter=1000)),
    ])
    model.fit(x_train, y_train)

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"Trained on {len(train_df)} complaints. Model saved to {MODEL_PATH}")

    vectorizer = model.named_steps["tfidf"]
    classifier = model.named_steps["classifier"]
    feature_names = vectorizer.get_feature_names_out()
    print(f"Vocabulary size: {len(feature_names)} words and phrases")

    print("\nTop words the model links to each category:")
    for index, category in enumerate(classifier.classes_):
        top_ids = classifier.coef_[index].argsort()[-8:][::-1]
        top_words = [feature_names[i] for i in top_ids]
        print(f"  {category:17s} -> {', '.join(top_words)}")

    print("\nSample predictions (not from the test set):")
    cleaned = [clean_text(text) for text in SAMPLE_COMPLAINTS]
    probabilities = model.predict_proba(cleaned)
    for text, row in zip(SAMPLE_COMPLAINTS, probabilities):
        best = row.argmax()
        print(f"  {classifier.classes_[best]:17s} ({row[best]:.0%})  <- {text}")


if __name__ == "__main__":
    main()