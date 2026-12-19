
import pymupdf
import faiss
import numpy as np

import io
import pytesseract
from PIL import Image

from langchain_text_splitters import RecursiveCharacterTextSplitter
from embedding import embed_documents, embed_query

index = None
chunks = []


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\USER\miniconda3\Library\bin\tesseract.exe"
)


def extract_text_from_pdf(pdf_bytes):

    doc = pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    pages_text = []

    for page_number, page in enumerate(doc):

        # First, try normal text extraction
        page_text = page.get_text("text").strip()

        # If very little text is found, apply OCR
        if len(page_text) < 30:

            print(f"Applying OCR on page {page_number + 1}")

            pix = page.get_pixmap(
                dpi=200,
                alpha=False
            )

            image_bytes = pix.tobytes("png")

            image = Image.open(
                io.BytesIO(image_bytes)
            )

            page_text = pytesseract.image_to_string(
                image,
                lang="eng"
            ).strip()

        pages_text.append(page_text)

    doc.close()

    return "\n".join(pages_text)



def process_pdf(pdf_bytes):
    global index, chunks

    # 1. Extract text (normal PDF + scanned PDF using OCR)
    text = extract_text_from_pdf(pdf_bytes)

    if not text.strip():
        raise ValueError("No readable text found in this PDF.")

    # 2. Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    new_chunks = splitter.split_text(text)

    # 3. Generate Gemini embeddings
    embeddings = embed_documents(new_chunks)

    embeddings = np.array(
        embeddings,
        dtype="float32"
    )

    # 4. Create FAISS index
    new_index = faiss.IndexFlatL2(
        embeddings.shape[1]
    )

    new_index.add(embeddings)

    # 5. Update active document
    chunks = new_chunks
    index = new_index

    return len(chunks)


def retrieve(query, k=3):

    if index is None:
        raise ValueError("Please upload a PDF first.")

    # 1. Generate Gemini query embedding
    query_embedding = embed_query(query)

    # 2. Search FAISS index
    k = min(k, index.ntotal)

    distances, indices = index.search(
        query_embedding,
        k
    )

    # 3. Retrieve matching chunks
    results = []

    for i in indices[0]:
        if i != -1:
            results.append(chunks[i])

    return results
