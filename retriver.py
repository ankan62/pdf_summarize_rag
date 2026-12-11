
import fitz
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load embedding model
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Embedding model loaded!")

index = None
chunks = []


def process_pdf(pdf_bytes):
    global index, chunks

    # 1. Open PDF
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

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

    # 4. Generate embeddings
    embeddings = model.encode(
        new_chunks,
        convert_to_numpy=True
    )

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

    # 1. Generate query embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )

    query_embedding = np.array(
        query_embedding,
        dtype="float32"
    )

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