import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer 

df = pd.read_csv("data/youtube_comments_clean.csv")
analyzer = SentimentIntensityAnalyzer()

def get_sentiment_score(text):
    return analyzer.polarity_scores(str(text))['compound']

df['sentiment_compound'] = df["comment"].apply(get_sentiment_score)

def categorize_sentiment(score):
    if score >= 0.05:
        return 'Positive'
    elif score <= -0.05:
        return "Negative"
    else:
        return 'Neutral'
    
df["sentiment_category"] = df['sentiment_compound'].apply(categorize_sentiment)
print(df[['comment','sentiment_category']].head(20))
print(df["sentiment_category"].value_counts())
# Sentiment Percentage
sentiment_percentage = (df["sentiment_category"].value_counts(normalize=True)*100)
print(sentiment_percentage)

df.to_csv("data/worldcup_comments_sentiment.csv", index=False)