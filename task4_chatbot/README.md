# Task 4: Clinic Chatbot (CarePoint)

Retrieval-based chatbot for a clinic website, built with Python, Flask and scikit-learn.

## How it works
- `intents.json`: predefined input patterns and responses (12 topics)
- `chatbot.py`: TF-IDF + cosine similarity matching, with a fallback reply for unknown questions
- `app.py`: Flask server with a `/chat` endpoint (instant replies)
- `templates/` and `static/`: clinic website with an embedded chat widget
- `test_bot.py`: accuracy test (24/24 on unseen questions)

## Run locally
    pip install -r requirements.txt
    python test_bot.py
    python app.py
Then open http://localhost:5000

## Task requirements covered
- AI-powered retrieval-based chatbot
- Instant responses to user queries
- Predefined input patterns for commercial use (clinic)
- Integrated into a website interface
- Tested for accuracy