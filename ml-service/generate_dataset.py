import os
import random

import pandas as pd

random.seed(42)

SAMPLES_PER_CATEGORY = 200
MIXED_RATE = 0.15
OUTPUT_PATH = os.path.join("data", "complaints.csv")

OPENERS = [
    "Hello,", "Hi team,", "To whom it may concern,", "I am writing to complain.",
    "This is really frustrating.", "I need help.", "Please look into this.",
    "I have a problem.", "",
]

LEAD_INS = [
    "The problem is that", "I want to report that", "Unfortunately,",
    "Basically,", "",
]

CORE = {
    "Billing": [
        "I was charged twice for my last order",
        "my invoice shows an incorrect amount",
        "I have not received my refund yet",
        "a payment was deducted but the order was not confirmed",
        "I was billed for a subscription I cancelled",
        "the discount code was not applied and I paid the full price",
        "there is an unknown charge on my credit card statement",
        "my last bill is much higher than usual",
        "the tax amount on my invoice looks wrong",
        "I was overcharged for shipping",
        "my refund was promised in five days but nothing came",
        "the auto-renewal charged me without any notice",
    ],
    "Technical": [
        "the app crashes every time I try to log in",
        "the website keeps showing an error when I open my account page",
        "I cannot reset my password because the reset email never arrives",
        "the payment page freezes and I cannot complete anything",
        "the mobile app is very slow and stops responding",
        "I get a server error when I upload a file",
        "the tracking page does not load at all",
        "notifications stopped working after the latest update",
        "my account got locked and the login keeps failing",
        "the search feature returns nothing even for simple words",
        "the checkout button does not respond on my phone",
        "the website logs me out again and again",
    ],
    "Delivery": [
        "my package has not arrived even after two weeks",
        "the courier marked my parcel as delivered but I never received it",
        "the order arrived three days later than the promised date",
        "the delivery person left the parcel at the wrong address",
        "the tracking status has not changed for a week",
        "I received only one item out of the three I ordered",
        "the courier called me once and never tried to deliver again",
        "my order was sent to my old address even though I updated it",
        "a delivery was attempted when I was not at home and no one informed me",
        "the package was returned to the sender without telling me",
        "shipping is taking much longer than what the website said",
        "the box was left outside in the rain",
    ],
    "Product Quality": [
        "the product I received is damaged",
        "the item stopped working after two days",
        "the quality is much worse than what was shown in the pictures",
        "the stitching came apart after the first wash",
        "the device overheats and the battery drains very quickly",
        "the product has a strange smell and looks used",
        "the screen has scratches right out of the box",
        "the color is completely different from the listing",
        "a part is missing from the product",
        "the packaging was fine but the item inside is broken",
        "the material feels cheap and tears easily",
        "it does not match the size and the specifications mentioned",
    ],
    "Customer Service": [
        "your support team never replied to my emails",
        "the agent I spoke to was rude and unhelpful",
        "I have been transferred between departments five times without a solution",
        "nobody called me back even though they promised to",
        "the chat support closed my ticket without solving the issue",
        "I waited on hold for over an hour",
        "the representative gave me wrong information about my request",
        "my complaint was ignored for weeks",
        "the staff at the store refused to help me",
        "I got different answers from every agent I spoke with",
        "no one is taking responsibility for my case",
        "the support team promised an update but I heard nothing",
    ],
}

EXTRAS = [
    "I ordered this last week.",
    "I have been a loyal customer for years.",
    "I contacted support earlier.",
    "I used both the website and the app.",
    "My order number is in the email.",
    "This is not the first time.",
    "I paid by card.",
    "I have screenshots if needed.",
    "It happened on Monday.",
    "I live in a big city.",
]

CLOSERS = [
    "Please fix this soon.", "I expect a quick resolution.", "Kindly help me.",
    "I want this resolved today.", "Thank you.", "Please let me know the next steps.", "",
]


def build_complaint(category):
    parts = []

    opener = random.choice(OPENERS)
    if opener:
        parts.append(opener)

    sentence = f"{random.choice(LEAD_INS)} {random.choice(CORE[category])}.".strip()
    parts.append(sentence[0].upper() + sentence[1:])

    if random.random() < MIXED_RATE:
        other = random.choice([name for name in CORE if name != category])
        parts.append(f"Also, {random.choice(CORE[other])}.")

    if random.random() < 0.6:
        parts.extend(random.sample(EXTRAS, k=random.choice([1, 2])))

    closer = random.choice(CLOSERS)
    if closer:
        parts.append(closer)

    return " ".join(parts)


def main():
    rows = []
    for category in CORE:
        for _ in range(SAMPLES_PER_CATEGORY):
            rows.append({"complaint_text": build_complaint(category), "category": category})

    df = pd.DataFrame(rows).drop_duplicates()
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    os.makedirs("data", exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"Saved {len(df)} rows to {OUTPUT_PATH}")
    print(df["category"].value_counts())


if __name__ == "__main__":
    main()