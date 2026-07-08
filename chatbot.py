import json
import string
import os
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


NLTK_RESOURCES = ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]
for resource in NLTK_RESOURCES:
    try:
        nltk.data.find(f"tokenizers/{resource}") if "punkt" in resource else nltk.data.find(f"corpora/{resource}")
    except LookupError:
        nltk.download(resource, quiet=True)

LEMMATIZER = WordNetLemmatizer()
STOPWORDS = set(stopwords.words("english"))
PUNCT_TABLE = str.maketrans("", "", string.punctuation)

# Similarity threshold: if the best match score is below this,
# the bot admits it doesn't understand instead of guessing wildly.
SIMILARITY_THRESHOLD = 0.25


def preprocess(text: str) -> str:
    text = text.lower()
    text = text.translate(PUNCT_TABLE)
    tokens = word_tokenize(text)
    cleaned_tokens = [
        LEMMATIZER.lemmatize(token)
        for token in tokens
        if token not in STOPWORDS and token.isalpha()
    ]
    return " ".join(cleaned_tokens)

class FAQChatbot:
    def __init__(self, faq_path: str):
        # 1. Force Python to look in the exact same folder where chatbot.py lives
        base_dir = os.path.dirname(os.path.abspath(__file__))
        absolute_faq_path = os.path.join(base_dir, faq_path)
        
        # 2. Automatically try alternative casing if the file isn't found
        if not os.path.exists(absolute_faq_path):
            alternative_name = "faqs.json" if faq_path == "FAQs.json" else "FAQs.json"
            absolute_faq_path = os.path.join(base_dir, alternative_name)

        # 3. Open the file safely using the correct directory path
        with open(absolute_faq_path, "r", encoding="utf-8") as f:
            self.faq_data = json.load(f)

        # (Leave the rest of your original __init__ variables below untouched)
        self.questions = [item["question"] for item in self.faq_data]
        self.answers = [item["answer"] for item in self.faq_data]
        self.vectorizer = TfidfVectorizer()
        self.question_vectors = self.vectorizer.fit_transform(
            [preprocess(q) for q in self.questions]
        )

    def get_response(self, user_input: str):
        """
        Takes raw user text, returns (answer, matched_question, score).
        """
        cleaned_input = preprocess(user_input)

        if not cleaned_input.strip():
            return (
                "Could you please rephrase that? I didn't catch any keywords.",
                None,
                0.0,
            )

        # Vectorize the user input using the SAME vectorizer (important:
        # must reuse, not refit, so the vector space matches the FAQs)
        user_vector = self.vectorizer.transform([cleaned_input])

        # Cosine similarity compares the angle between vectors —
        # 1.0 = identical meaning of words, 0.0 = totally unrelated
        similarities = cosine_similarity(user_vector, self.question_vectors).flatten()

        best_idx = similarities.argmax()
        best_score = similarities[best_idx]

        if best_score < SIMILARITY_THRESHOLD:
            return (
                "I'm sorry, I don't have an answer for that. Could you try rephrasing, "
                "or contact our support team for more help?",
                None,
                best_score,
            )

        return self.answers[best_idx], self.questions[best_idx], best_score

    def get_top_matches(self, user_input: str, top_n: int = 3):
        """Returns top N matching FAQs with scores (useful for debugging/UI)."""
        cleaned_input = preprocess(user_input)
        user_vector = self.vectorizer.transform([cleaned_input])
        similarities = cosine_similarity(user_vector, self.question_vectors).flatten()

        ranked_indices = similarities.argsort()[::-1][:top_n]
        return [
            {
                "question": self.questions[i],
                "answer": self.answers[i],
                "score": round(float(similarities[i]), 3),
            }
            for i in ranked_indices
        ]


# ----------------------------------------------------------------------------
# Command-line chat loop (run this file directly to test in terminal)
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    bot = FAQChatbot("FAQs.json")

    print("=" * 50)
    print("  FAQ Chatbot (type 'quit' to exit)")
    print("=" * 50)

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Bot: Goodbye! ")
            break

        answer, matched_q, score = bot.get_response(user_input)
        print(f"Bot: {answer}")
        print(f"     (matched: \"{matched_q}\" | confidence: {score:.2f})" if matched_q else "")
