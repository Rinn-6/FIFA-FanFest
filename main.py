from googleapiclient.discovery import build
import pandas as pd
from dotenv import load_dotenv 
import os

load_dotenv()

api_key=os.getenv("YOUTUBE_API_KEY")
youtube = build("youtube", "v3", developerKey=api_key)

comments = []

# Search for videos that have matching query
search_response = youtube.search().list(
    q = "FIFA World Cup 2026",
    part = "snippet",
    maxResults = 100,
    type = "video"
).execute()

# Loop through the videos and get comments
for video in search_response["items"]:
    v_id = video["id"]["videoId"]
    try:
        comment_response = youtube.commentThreads().list(
            part = "snippet",
            videoId = v_id,
            maxResults=200
        ).execute()
        
        for item in comment_response["items"]:
            comment = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "author": comment["authorDisplayName"],
                "comment": comment["textDisplay"],
                "likes": comment["likeCount"],
                "published": comment["publishedAt"]
            })
    except Exception as e:
        print(f"Could not fetch comments for video {v_id}: {e}")

# Save results
df = pd.DataFrame(comments)
file_path = "data/youtube_comments_raw.csv"
file_exists = os.path.isfile(file_path)
df.to_csv(file_path, mode='a', index=False, header=not file_exists )
print(df.shape)