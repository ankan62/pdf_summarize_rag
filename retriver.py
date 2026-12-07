import faiss
import pickle 
from sentence_transformers import SentenceTransformer


index = faiss.read_index("vectorstore/faiss.index")

with open("vectorstore/chunks.pkl","rb") as f:
    chunks = pickle.load(f)


print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded!")

def retrieve(query, k=3):

    query_embedding = model.encode([query])

    query_embedding = query_embedding.astype("float32")

    distance,indices = index.search(query_embedding,k)

    result = []

    for i in indices[0]:
        if i != -1:
            result.append(chunks[i])

    return result
