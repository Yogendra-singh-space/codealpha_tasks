"""
Flask web server for the FAQ Chatbot.
Serves a simple chat UI and exposes a /chat API endpoint.

Run with:
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""

from flask import Flask, request, jsonify, render_template
from chatbot import FAQChatbot

app = Flask(__name__)
bot = FAQChatbot("FAQs.json")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    answer, matched_question, score = bot.get_response(user_message)

    return jsonify({
        "answer": answer,
        "matched_question": matched_question,
        "confidence": round(float(score), 3)
    })


if __name__ == "__main__":
    app.run(debug=True)