import os

import chromadb
from dotenv import load_dotenv
from google import genai

from chunker import load_and_chunk

load_dotenv()

EMBED_MODEL = "gemini-embedding-001"
COLLECTION_NAME = "internship_docs"
BATCH_SIZE = 20
DATABASE_PATH = "chroma_db"


def create_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY is missing. Add it to .env.")
    return genai.Client(api_key=api_key)


def embed(texts, task_type, client=None):
    if not texts:
        return []
    client = client or create_client()
    response = client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config={"task_type": task_type},
    )
    if not response.embeddings or len(response.embeddings) != len(texts):
        raise RuntimeError("Embedding API returned an unexpected number of vectors.")
    return [item.values for item in response.embeddings]


def ingest():
    chunks = load_and_chunk()
    if not chunks:
        raise ValueError("No .md or .txt documents found in the data directory.")

    client = create_client()
    database = chromadb.PersistentClient(path=DATABASE_PATH)
    collection = database.get_or_create_collection(
        COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    active_ids = {chunk["chunk_id"] for chunk in chunks}
    existing = collection.get(include=[])
    stale_ids = [item for item in existing["ids"] if item not in active_ids]
    if stale_ids:
        collection.delete(ids=stale_ids)

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        vectors = embed([item["text"] for item in batch], "RETRIEVAL_DOCUMENT", client)
        collection.upsert(
            ids=[item["chunk_id"] for item in batch],
            documents=[item["text"] for item in batch],
            embeddings=vectors,
            metadatas=[{"source": item["source"]} for item in batch],
        )
        print(f"Indexed {min(start + BATCH_SIZE, len(chunks))}/{len(chunks)} chunks")

    print(f"Done. Collection contains {collection.count()} chunks.")


if __name__ == "__main__":
    try:
        ingest()
    except Exception as error:
        raise SystemExit(f"Ingestion failed: {error}") from error
