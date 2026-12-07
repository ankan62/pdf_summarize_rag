import pymupdf
import langchain_text_splitters
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np



pdf_path = "data/data.pdf"
doc = pymupdf.open(pdf_path)
text = ""

for page_num,page in enumerate(doc):
    page_text = page.get_text()
    text += page_text

# print("PDF loaded successfully!")
# print("Total pages:", len(doc))
# print("\nExtracted text:\n")
# print(text[:2000])

doc.close()

from langchain_text_splitters import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size = 500,
    chunk_overlap = 50
)

chunks = text_splitter.split_text(text)


# print("\nTotal chunks:", len(chunks))

# for i, chunk in enumerate(chunks[:5]):
#     print(f"\n--- Chunk {i+1} ---")
#     print(chunk)


model = SentenceTransformer("all-MiniLM-L6-v2")



embeddings = model.encode(
    chunks,
    convert_to_numpy=True,
    show_progress_bar=True
)





# print("Embedding generation completed!")
# print("Embedding shape:", embeddings.shape)

embeddings = np.array(embeddings,dtype="float32")

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(embeddings)

print("FAISS database created!")
print("Total vectors:", index.ntotal)

faiss.write_index(index, "vectorstore/faiss.index")



# Save original chunks separately
import pickle

with open("vectorstore/chunks.pkl", "wb") as f:
    pickle.dump(chunks, f)

print("Database saved successfully!")