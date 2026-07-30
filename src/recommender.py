from .loader import df, cosine_sim, indices
import pandas as pd


def recommend_movies(title, num_recommendations=10):

    # Handle None input
    if title is None:
        return "Please provide a movie title."

    # Convert to string, remove spaces, and lowercase
    title = str(title).strip().lower()

    # Handle empty input
    if title == "":
        return "Movie title cannot be empty."

    # Handle movie not found
    if title not in indices:
        return f"Movie '{title}' not found."

    idx = indices[title]

    similarity_scores = list(enumerate(cosine_sim[idx]))

    similarity_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    # Skip the selected movie itself
    similarity_scores = similarity_scores[1:num_recommendations + 1]

    recommendations = []

    for index, score in similarity_scores:

        recommendations.append({

            "Title": df.iloc[index]["title"].title(),
            "Genre": df.iloc[index]["listed_in"],
            "Director": df.iloc[index]["director"],
            "Country": df.iloc[index]["country"],
            "Rating": df.iloc[index]["rating"],
            "Similarity Score": round(score, 3)

        })

    return pd.DataFrame(recommendations)