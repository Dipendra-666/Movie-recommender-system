import unittest
from sentiment_utils import analyze_sentiment
import numpy as np
import pandas as pd
from recommender import get_hybrid_recommendations

class TestMovieApp(unittest.TestCase):
    
    def test_sentiment_analysis(self):
        self.assertEqual(analyze_sentiment("I loved this movie, it was amazing!"), "Positive")
        self.assertEqual(analyze_sentiment("It was okay, nothing special."), "Neutral")
        self.assertEqual(analyze_sentiment("Horrible waste of time. I hated it."), "Negative")
        self.assertEqual(analyze_sentiment(""), "Neutral")

    def test_recommender_logic_basic(self):
        # Mock data
        movies_df = pd.DataFrame({
            'movie_id': [1, 2, 3],
            'title': ['Movie A', 'Movie B', 'Movie C']
        })
        # Identity matrix (no similarity)
        similarity = np.eye(3)
        
        # Test basic recommendation (should return anything but selected)
        recs = get_hybrid_recommendations('Movie A', movies_df, similarity)
        self.assertTrue(len(recs) <= 2)
        for r in recs:
            self.assertNotEqual(r['title'], 'Movie A')

if __name__ == '__main__':
    unittest.main()
