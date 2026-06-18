import pandas as pd
from langdetect import detect
import re, nltk
from nltk.corpus import stopwords
from collections import Counter
from bs4 import BeautifulSoup

# NLTK requirements
nltk.download('stopwords')


df = pd.read_csv("data/youtube_comments_raw.csv")
print("Before:", len(df))

df = df.drop_duplicates()
df = df.dropna(subset=["comment"])
df = df[df["comment"].str.len() >= 8].copy()
print("After:", len(df))


# Detecting languages
def detect_language(text):
    try:
        return detect(str(text))
    except:
        return "unknown"
df["language"] = df["comment"].apply(detect_language)
print(df["language"].value_counts().head(10))
# Filter out English
df = df[df["language"] == "en"].copy()

# Filter out emoji-only comments
def has_letters(text):
    return bool(re.search(r"[A-Za-z]", str(text)))

df = df[df["comment"].apply(has_letters)]

# Count most common
text = " ".join(df["comment"].astype(str))
text = BeautifulSoup(text, "html.parser"). get_text()
text = re.sub(r'http\S+|www\S+', 'URL', text)    # Remove URLs
text = re.sub(r'\s+', ' ', text).strip()         # Remove space
words = re.findall(r"\b[a-zA-Z]+\b", text.lower()) # Extract words and count frequencies

df.to_csv("data/youtube_comments_clean.csv", index=False)
print("Rows:", len(df))
print("Unique Authors:", df["author"].nunique())
print(df["comment"].sample(20).tolist())
"""
# NLTK Filtering 
stop_words = set(stopwords.words('english'))
custom_stopwords = {'video', 'youtube'}
stop_words.update(custom_stopwords)
filtered_words = [word for word in words if word not in stop_words]
print(Counter(filtered_words).most_common(20)) 

"""