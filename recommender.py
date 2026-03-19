import numpy as np
import pandas as pd
from database import get_session, Review

def get_hybrid_recommendations(movie_title, movies_df, similarity_matrix, user_id=None):
    # 1. Base Content-Based Recommendations
    try:
        index = movies_df[movies_df["title"] == movie_title].index[0]
    except IndexError:
        return []
    
    distances = similarity_matrix[index]
    
    # 2. Personalized Weighting (if user is logged in)
    if user_id:
        session = get_session()
        user_reviews = session.query(Review).filter_by(user_id=user_id).all()
        session.close()
        
        if user_reviews:
            # Simple Hybrid: Boost movies similar to others the user liked
            # Weight is based on user's ratings (normalized to -1 to 1)
            weights = np.zeros(len(movies_df))
            for rev in user_reviews:
                try:
                    rev_idx = movies_df[movies_df["movie_id"] == rev.movie_id].index[0]
                    # Normalize 1-10 rating to -1 to 1 boost
                    boost = (rev.rating - 5) / 5.0
                    weights += similarity_matrix[rev_idx] * boost
                except IndexError:
                    continue
            
            # Combine base similarity with user interest boost
            distances = distances + (weights * 0.5) # 0.5 is a tuning parameter
            
    # Get top recommendations
    movie_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])
    
    # Filter out the searched movie and get top 6
    recommendations = []
    count = 0
    for i in movie_list:
        if movies_df.iloc[i[0]].title != movie_title:
            recommendations.append(movies_df.iloc[i[0]])
            count += 1
        if count >= 6:
            break
            
    return recommendations
