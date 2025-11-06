def analyze_mood(message: str):
    message = message.lower()
    mood_map = {
        "happy": ["happy", "glad", "good", "great", "awesome", "love"],
        "sad": ["sad", "down", "upset", "cry", "depressed", "lonely"],
        "angry": ["angry", "mad", "furious", "irritated"],
        "frustrated": ["frustrated", "annoyed", "tired", "stressed"],
        "anxious": ["worried", "anxious", "nervous", "scared"],
        "depressed": ["depressed", "hopeless", "empty"]
    }

    # Default
    mood_label = "neutral"
    score = 5

    for label, keywords in mood_map.items():
        for word in keywords:
            if word in message:
                mood_label = label
                # crude score = word length / message length ratio
                score = min(10, max(1, len(word) + 3))
                break

    return mood_label, score
