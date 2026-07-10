# FAQ Chatbot (NLP + Cosine Similarity)

A simple AI chatbot that answers questions by matching user input against
a set of FAQs using TF-IDF and cosine similarity.

## How it works

1. **faqs.json** — your FAQ dataset (question + answer pairs). Edit this
   file to add FAQs for your own product/topic.
2. **chatbot.py** — core NLP logic:
   - Preprocesses text (lowercase, remove punctuation, remove stopwords,
     lemmatize using NLTK)
   - Converts all FAQ questions into TF-IDF vectors (scikit-learn)
   - When the user asks something, it's preprocessed and vectorized the
     same way, then compared against every FAQ question using
     **cosine similarity**
   - The FAQ with the highest similarity score is returned as the answer
   - If the best score is below a threshold (0.25), the bot says it
     doesn't understand instead of returning a random/wrong answer
3. **app.py** — Flask web server exposing a `/chat` API endpoint
4. **templates/index.html** — a simple WhatsApp-style chat UI

## Setup

```bash
pip install -r requirements.txt
```

The first run will auto-download required NLTK data (punkt, stopwords,
wordnet) — this needs an internet connection once.

## Run in terminal (no UI)

```bash
python chatbot.py
```

Type your questions, type `quit` to exit.

## Run with web UI

```bash
cd files
python app.py
```

Your browser should open automatically. If it does not, manually open
**http://127.0.0.1:5000** in your browser while the terminal is still running.

## Customizing for your own product

Just edit `faqs.json` — add as many question/answer pairs as you like:

```json
[
  {
    "question": "Your question here?",
    "answer": "Your answer here."
  }
]
```

No code changes needed — the chatbot rebuilds its vectors automatically
from whatever is in this file.

## Tuning the matching

In `chatbot.py`:
- `SIMILARITY_THRESHOLD` (default `0.25`) — raise it to make the bot
  more cautious (says "I don't know" more often), lower it to make it
  always attempt an answer.

## Possible upgrades

- Swap TF-IDF for **spaCy word vectors** or **sentence-transformers**
  embeddings for better semantic matching (e.g. catches synonyms TF-IDF
  misses).
- Add **intent classification** (train a classifier on intent labels
  instead of pure similarity) if you have many overlapping FAQs.
- Store FAQs in a database instead of a JSON file for larger datasets.
- Add conversation memory / follow-up question handling.
