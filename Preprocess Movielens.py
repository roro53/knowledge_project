# path: preprocess_movielens.py

import pandas as pd
import numpy as np
import re
import os

# Load datasets
movies_df = pd.read_csv("ml-latest-small/movies.csv")
ratings_df = pd.read_csv("ml-latest-small/ratings.csv")
tags_df = pd.read_csv("ml-latest-small/tags.csv")

# Clean movies.csv

def clean_movie_title(title):
    # Remove year in parentheses e.g. (1995), extra whitespace
    title = re.sub(r"\(\d{4}\)", "", title).strip()
    title = re.sub(r"[^a-zA-Z0-9\s']", "", title)  # Keep alphanumerics and basic punctuation
    return title

movies_df.dropna(subset=["movieId", "title", "genres"], inplace=True)
movies_df["title"] = movies_df["title"].apply(clean_movie_title)
movies_df["title"] = movies_df["title"].str.strip()
movies_df = movies_df[movies_df["genres"] != "(no genres listed)"]
movies_df["genres"] = movies_df["genres"].apply(lambda x: [g.strip() for g in x.split("|") if g.strip()])

# Clean ratings.csv
ratings_df.dropna(subset=["userId", "movieId", "rating"], inplace=True)
ratings_df["userId"] = ratings_df["userId"].astype(int)
ratings_df["movieId"] = ratings_df["movieId"].astype(int)
ratings_df = ratings_df[ratings_df["rating"].between(0.5, 5.0)]  # Valid rating range

# Clean tags.csv
tags_df.dropna(subset=["userId", "movieId", "tag"], inplace=True)
tags_df["userId"] = tags_df["userId"].astype(int)
tags_df["movieId"] = tags_df["movieId"].astype(int)
tags_df["tag"] = tags_df["tag"].str.lower().str.strip()
tags_df = tags_df[tags_df["tag"] != ""]

# Ensure output directory exists
os.makedirs("clean", exist_ok=True)

# Save cleaned data
movies_df.to_csv("clean/movies_clean.csv", index=False)
ratings_df.to_csv("clean/ratings_clean.csv", index=False)
tags_df.to_csv("clean/tags_clean.csv", index=False)

print("✅ Cleaned data saved in 'clean/' folder")