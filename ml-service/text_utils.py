import re


def clean_text(text):
    """Lowercase the text, remove punctuation and digits, and tidy the spaces."""
    text = str(text).lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text