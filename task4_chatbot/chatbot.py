import json
import random
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

THRESHOLD = 0.30


def clean(text):
    # lowercase and remove punctuation
    return re.sub(r"[^a-z0-9\s]", " ", text.lower()).strip()


class ClinicBot:
    def __init__(self, path="intents.json"):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        self.fallback = data["fallback"]
        self.responses = {i["tag"]: i["responses"] for i in data["intents"]}

        # collect every pattern along with its topic tag
        self.tags = []
        patterns = []
        for intent in data["intents"]:
            for p in intent["patterns"]:
                self.tags.append(intent["tag"])
                patterns.append(clean(p))

        # "training": turn all patterns into number vectors
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(patterns)

    def predict(self, message):
        vec = self.vectorizer.transform([clean(message)])
        scores = cosine_similarity(vec, self.matrix)[0]
        best = int(scores.argmax())
        return self.tags[best], float(scores[best])

    def reply(self, message):
        if not message.strip():
            return "Please type a question."
        tag, score = self.predict(message)
        if score < THRESHOLD:
            return self.fallback
        return random.choice(self.responses[tag])


if __name__ == "__main__":
    bot = ClinicBot()
    print("Type 'quit' to stop.")
    while True:
        text = input("You: ")
        if text.lower() == "quit":
            break
        print("Bot:", bot.reply(text))