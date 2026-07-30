import pandas as pd
import joblib

# Load processed dataset
df = pd.read_csv(
    "data/processed/feature_engineered/netflix_feature_engineered.csv"
)

# Load TF-IDF matrix
tfidf_matrix = joblib.load(
    "models/tfidf_matrix.pkl"
)

# Load cosine similarity matrix
cosine_sim = joblib.load(
    "models/cosine_similarity.pkl"
)

# Create movie index
indices = pd.Series(
    df.index,
    index=df["title"]
).drop_duplicates()