import os

from flask import Flask, jsonify, render_template, request

from chatbot import ClinicBot

app = Flask(__name__)
bot = ClinicBot()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")[:300]
    return jsonify({"reply": bot.reply(message)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)