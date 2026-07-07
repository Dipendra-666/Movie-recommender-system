import pandas as pd
import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
import streamlit as st

def custom_cosine_similarity(X, Y):
    if not sp.issparse(X):
        X = sp.csr_matrix(X)
    if not sp.issparse(Y):
        Y = sp.csr_matrix(Y)
        
    dot_prod = X.dot(Y.T).toarray()
    
    X_norm = np.sqrt(np.array(X.power(2).sum(axis=1)))
    Y_norm = np.sqrt(np.array(Y.power(2).sum(axis=1)))
    
    X_norm[X_norm == 0] = 1e-9
    Y_norm[Y_norm == 0] = 1e-9
    
    denominator = X_norm @ Y_norm.T
    return dot_prod / denominator

class CinemaOracle:
    def __init__(self, movies_df):
        self.movies_df = movies_df
        # We use TF-IDF to represent the movie storylines (tags)
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.vectorizer.fit_transform(self.movies_df['tags'])
        
    def find_movies_by_description(self, description, top_n=5):
        """Finds movies based on a text description using TF-IDF similarity."""
        query_vec = self.vectorizer.transform([description])
        similarities = custom_cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top indices
        top_indices = similarities.argsort()[-top_n:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0: # Only return if there's some match
                movie = self.movies_df.iloc[idx].to_dict()
                movie['match_score'] = similarities[idx]
                results.append(movie)
        return results

def handle_ai_chat(movies_df):
    """Main Streamlit interface for the AI Chat."""
    st.markdown("### 🤖 Cinema Oracle Assistant")
    st.markdown("<p style='color: #888;'>Describe a storyline, ask for vibes, or find that movie you forgot!</p>", unsafe_allow_html=True)
    
    if "oracle" not in st.session_state:
        st.session_state.oracle = CinemaOracle(movies_df)
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I am the Cinema Oracle. Describe a movie you're looking for, even if you only remember the plot details!"}
        ]

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ex: A movie about space exploration and black holes"):
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Process with Oracle
        with st.chat_message("assistant"):
            with st.spinner("Consulting the archives..."):
                found_movies = st.session_state.oracle.find_movies_by_description(prompt)
                
                if not found_movies:
                    response = "I couldn't find a direct match in our database. Try describing another part of the story!"
                else:
                    response = f"Based on your description, I found {len(found_movies)} potential matches:\n\n"
                    for i, m in enumerate(found_movies):
                        response += f"**{i+1}. {m['title']}** (SimNode Match: {m['match_score']:.2f})\n"
                    
                    response += "\nWhich one sounds like the one you're thinking of?"
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
