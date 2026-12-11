
import pymupdf
import faiss
import numpy as np

from langchain_text_splitters import RecursiveCharacterTextSplitter
from embedding import embed_documents, embed_query

index = None
chunks = []


def process_pdf(pdf_bytes):
    global index, chunks

    # 1. Open PDF
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")

    text = ""

    # 2. Extract text
    for page in doc:
        text += page.get_text() + "\n"

    doc.close()

    if not text.strip():
        raise ValueError("No readable text found in this PDF.")

    # 3. Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    new_chunks = splitter.split_text(text)

    # 4. Generate Gemini embeddings
    embeddings = embed_documents(new_chunks)

    embeddings = np.array(
        embeddings,
        dtype="float32"
    )

    # 5. Create FAISS index
    new_index = faiss.IndexFlatL2(
        embeddings.shape[1]
    )

    new_index.add(embeddings)

    # 6. Update active document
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
