from textblob import TextBlob

POSITIVE_WORDS = {
    # ── Common everyday positive words (base forms) ──
    "love", "like", "good", "nice", "cool", "fine", "fun", "happy",
    "glad", "sweet", "solid", "neat", "rad", "ace", "decent",
    "worth", "worthy", "interesting", "recommend", "enjoy",
    # ── Adjectives ──
    "amazing", "awesome", "excellent", "fantastic", "great", "brilliant",
    "wonderful", "outstanding", "superb", "magnificent", "exceptional",
    "incredible", "marvelous", "spectacular", "terrific", "fabulous",
    "phenomenal", "extraordinary", "impressive", "stunning", "beautiful",
    "perfect", "flawless", "classic", "iconic", "legendary",
    "genius", "breathtaking", "captivating", "riveting", "enthralling",
    "engaging", "compelling", "delightful", "charming", "heartwarming",
    "touching", "powerful", "moving", "profound",
    "insightful", "clever", "witty", "funny", "hilarious", "entertaining",
    "enjoyable", "pleasant", "satisfying", "rewarding", "gratifying",
    "refreshing", "innovative", "creative", "original", "unique",
    "gripping", "thrilling", "exciting", "exhilarating", "electrifying",
    # ── Verbs (all tenses) ──
    "loved", "loves", "loving", "liked", "likes", "liking",
    "adored", "adore", "enjoyed", "enjoying", "enjoys",
    "appreciated", "appreciate", "admired", "admire", "cherished",
    "recommends", "recommended", "recommending",
    "praised", "praise", "impressed", "impress",
    "mesmerized", "enchanted", "inspired", "inspire",
    # ── Nouns ──
    "masterpiece", "gem", "treasure", "delight", "pleasure", "joy",
    "triumph", "success", "achievement", "brilliance", "perfection",
    # ── Adverbs / Intensifiers ──
    "brilliantly", "perfectly", "beautifully", "absolutely", "truly",
    "definitely", "highly", "strongly", "genuinely", "incredibly",
    "really", "very", "so", "totally", "completely", "wonderfully",
    # ── Common praise tokens ──
    "best", "favorite", "favourite", "top", "unforgettable", "timeless",
}


def analyze_sentiment(text):
    if not text:
        return "Neutral"
    analysis = TextBlob(text)
    if analysis.sentiment.polarity >= 0.5:
        return "Positive"
    elif analysis.sentiment.polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"
