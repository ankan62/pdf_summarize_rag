
from flask import Flask, request, jsonify
from llm import ask_question
from retriver import process_pdf

app = Flask(__name__)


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


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
