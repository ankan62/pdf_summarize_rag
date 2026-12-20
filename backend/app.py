
from flask import Flask, request, jsonify
from llm import ask_question
from retriver import process_pdf


import os
from dotenv import load_dotenv
from database import db
import models

from flask_cors import CORS


load_dotenv()

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app = Flask(__name__)
CORS(app)


@app.route("/")
def home():
    return "PDF RAG Backend is running!"


@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return jsonify({"error": "No PDF uploaded"}), 400

    file = request.files["file"]

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload a PDF"}), 400

    try:
        pdf_bytes = file.read()

        chunk_count = process_pdf(pdf_bytes)

        return jsonify({
            "message": "PDF uploaded successfully!",
            "filename": file.filename,
            "chunks": chunk_count
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "Question is required"}), 400

    try:
        answer = ask_question(question)

        return jsonify({"answer": answer})

    except Exception as e:
        return jsonify({"error": str(e)}), 500



with app.app_context():
    db.create_all()
    
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
