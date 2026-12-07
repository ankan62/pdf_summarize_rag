from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "Machine learning is a subset of AI",
    "Deep learning uses neural networks",
    "I like playing football"
]

embeddings = model.encode(sentences)

print("Embedding shape:", embeddings.shape)

print("\nFirst sentence embedding:")
print(embeddings[0])