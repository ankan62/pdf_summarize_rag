from retriver import retrieve

from dotenv import load_dotenv
from google import genai
import os


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY missing from .env")

client = genai.Client(api_key=api_key)



def generate_answer(question, context):

    prompt = f"""
    Answer the question using the provided context.

    If the answer is not available in the context,
    say that it was not found in the PDF.

    Context:
    {context}

    Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def ask_question(question):

  
    results = retrieve(question)

    context = "\n\n".join(results)

    answer = generate_answer(question, context)

    return answer


if __name__ == "__main__":

    while True:

        question = input("Ask your PDF (exit to quit): ")

        if question.lower() == "exit":
            break

        print("\nAnswer:")
        print(ask_question(question))