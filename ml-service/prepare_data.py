import os

import pandas as pd
from sklearn.model_selection import train_test_split

from text_utils import clean_text

DATA_PATH = os.path.join("data", "complaints.csv")
TRAIN_PATH = os.path.join("data", "train.csv")
TEST_PATH = os.path.join("data", "test.csv")


def main():
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} rows from {DATA_PATH}")

    example = df["complaint_text"].iloc[0]
    print("\nBefore cleaning:", example)
    print("After cleaning: ", clean_text(example))

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        stratify=df["category"],
        random_state=42,
    )

    train_df.to_csv(TRAIN_PATH, index=False)
    test_df.to_csv(TEST_PATH, index=False)

    print(f"\nTrain rows: {len(train_df)}")
    print(train_df["category"].value_counts())
    print(f"\nTest rows: {len(test_df)}")
    print(test_df["category"].value_counts())


if __name__ == "__main__":
    main()