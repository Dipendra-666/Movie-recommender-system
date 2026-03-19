from textblob import TextBlob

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
