import os
import chromadb
from dotenv import load_dotenv
from google import genai
from chunker import load_and_chunk

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-001"
BATCH = 20


def embed(texts, task_type):
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config={"task_type": task_type},
    )
    return [e.values for e in result.embeddings]


if __name__ == "__main__":
    chunks = load_and_chunk()
    print(f"Loaded {len(chunks)} chunks")

    db = chromadb.PersistentClient(path="chroma_db")
    try:
        db.delete_collection("internship_docs")   # fresh start on every run
    except Exception:
        pass
    collection = db.create_collection("internship_docs", metadata={"hnsw:space": "cosine"})

    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i + BATCH]
        collection.add(
            ids=[c["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            embeddings=embed([c["text"] for c in batch], "RETRIEVAL_DOCUMENT"),
            metadatas=[{"source": c["source"]} for c in batch],
        )
        print(f"Stored {min(i + BATCH, len(chunks))}/{len(chunks)}")

    print(f"\nDone. Collection holds {collection.count()} chunks.")