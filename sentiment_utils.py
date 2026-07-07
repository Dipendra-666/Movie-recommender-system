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
