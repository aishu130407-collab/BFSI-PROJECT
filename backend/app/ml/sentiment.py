from textblob import TextBlob

def analyze_sentiment(text: str) -> dict:
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if polarity > 0.1:
        sentiment = "positive"
    elif polarity < -0.1:
        sentiment = "negative"
    else:
        sentiment = "neutral"
        
    # Approximate confidence based on polarity strength
    confidence = abs(polarity) if polarity != 0 else 0.5
    
    return {
        "sentiment": sentiment,
        "confidence": round(confidence, 2)
    }
