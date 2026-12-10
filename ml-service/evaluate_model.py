import os

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from text_utils import clean_text

TEST_PATH = os.path.join("data", "test.csv")
MODEL_PATH = os.path.join("models", "complaint_classifier.joblib")

SHORT_NAMES = {
    "Billing": "Bill",
    "Customer Service": "CustSvc",
    "Delivery": "Deliv",
    "Product Quality": "ProdQ",
    "Technical": "Tech",
}


def main():
    model = joblib.load(MODEL_PATH)
    test_df = pd.read_csv(TEST_PATH)

    x_test = test_df["complaint_text"].apply(clean_text)
    y_true = test_df["category"].to_numpy()
    y_pred = model.predict(x_test)

    print(f"Test complaints: {len(test_df)}")
    print(f"Accuracy: {accuracy_score(y_true, y_pred):.3f}\n")

    print("Per-category report:")
    print(classification_report(y_true, y_pred, digits=3))

    labels = sorted(set(y_true))
    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    matrix_df = pd.DataFrame(
        matrix,
        index=[f"true {SHORT_NAMES[label]}" for label in labels],
        columns=[SHORT_NAMES[label] for label in labels],
    )
    print("Confusion matrix (rows = true, columns = predicted):")
    print(matrix_df.to_string())

    wrong = y_true != y_pred
    print(f"\nMisclassified: {wrong.sum()} of {len(test_df)}")
    for index in list(test_df.index[wrong])[:5]:
        position = test_df.index.get_loc(index)
        print(f"  true={y_true[position]} | predicted={y_pred[position]}")
        print(f"    {test_df.loc[index, 'complaint_text']}")

    confidence = model.predict_proba(x_test).max(axis=1)
    print(f"\nAverage confidence when correct: {confidence[~wrong].mean():.2f}")
    if wrong.any():
        print(f"Average confidence when wrong:   {confidence[wrong].mean():.2f}")


if __name__ == "__main__":
    main()