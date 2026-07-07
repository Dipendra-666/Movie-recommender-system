"""
Custom Sentiment Analysis — Lexicon-based polarity scoring.
Replaces TextBlob. Uses a curated word list to compute a sentiment polarity
score, then classifies the text as Positive, Negative, or Neutral.
"""

# ─── Positive Word Lexicon ───────────────────────────────────────────────────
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

# ─── Negative Word Lexicon ───────────────────────────────────────────────────
NEGATIVE_WORDS = {
    # ── Common everyday negative words (base forms) ──
    "hate", "bad", "ugly", "lame", "suck", "sucks", "sucked", "meh",
    # ── Adjectives ──
    "terrible", "awful", "horrible", "dreadful", "atrocious", "appalling",
    "disgusting", "revolting", "pathetic", "pitiful", "dismal", "lousy",
    "mediocre", "weak", "poor", "inferior", "substandard",
    "disappointing", "unsatisfying", "boring", "dull",
    "tedious", "monotonous", "bland", "predictable", "cliched", "cliche",
    "stupid", "idiotic", "ridiculous", "absurd", "nonsensical", "incoherent",
    "pointless", "meaningless", "forgettable", "shallow", "hollow",
    "overrated", "pretentious", "insufferable", "unbearable", "painful",
    "excruciating", "frustrating", "annoying", "irritating", "offensive",
    "disturbing", "confusing", "convoluted", "slow", "dragging", "dragged",
    # ── Verbs (all tenses) ──
    "hated", "hates", "hating", "disliked", "dislike", "dislikes",
    "despised", "despise", "loathed", "loathe", "abhorred", "detested",
    "wasted", "ruined", "ruin", "destroyed", "destroy",
    "failed", "fail", "disappointed", "disappoint", "bored", "bore",
    # ── Nouns ──
    "waste", "garbage", "trash", "junk", "disaster", "catastrophe", "mess",
    "failure", "flop", "disappointment", "letdown", "nightmare",
    # ── Adverbs ──
    "terribly", "awfully", "horribly", "poorly", "badly", "miserably",
    # ── Common negative tokens ──
    "worst", "avoid", "skip",
}

# ─── Negation Words ──────────────────────────────────────────────────────────
NEGATION_WORDS = {
    "not", "no", "never", "neither", "nor", "wasn't", "isn't", "aren't",
    "didn't", "don't", "doesn't", "won't", "wouldn't", "couldn't", "shouldn't",
    "hardly", "barely", "scarcely",
}

def _tokenize(text: str) -> list:
    """Lowercase and split text into word tokens, removing punctuation."""
    import re
    text = text.lower()
    tokens = re.findall(r"\b[a-z']+\b", text)
    return tokens

def _compute_polarity(tokens: list) -> float:
    """
    Computes a polarity score in range [-1, 1].
    
    Algorithm:
    1. Slide a window of size 3 over every token.
    2. If any of the 3 preceding tokens is a negation word,
       flip the sentiment contribution of the current word.
    3. Sum contributions: +1 for positive, -1 for negative.
    4. Normalize by total sentiment words found.
    """
    score = 0
    sentiment_word_count = 0

    for i, token in enumerate(tokens):
        # Look back up to 3 tokens for a negation
        window_start = max(0, i - 3)
        preceding = tokens[window_start:i]
        is_negated = any(w in NEGATION_WORDS for w in preceding)

        if token in POSITIVE_WORDS:
            sentiment_word_count += 1
            score += -1 if is_negated else +1
        elif token in NEGATIVE_WORDS:
            sentiment_word_count += 1
            score += +1 if is_negated else -1  # e.g. "not bad" → positive

    if sentiment_word_count == 0:
        return 0.0

    # Normalize to [-1, 1]
    return score / sentiment_word_count

def analyze_sentiment(text: str) -> str:
    """
    Classifies text as 'Positive', 'Negative', or 'Neutral'.

    Thresholds (tuned to match original TextBlob behaviour):
      polarity >= 0.2  → Positive
      polarity < -0.1  → Negative
      otherwise        → Neutral
    """
    if not text or not text.strip():
        return "Neutral"

    tokens = _tokenize(text)
    polarity = _compute_polarity(tokens)

    if polarity >= 0.2:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"
