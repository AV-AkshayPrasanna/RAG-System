import os
import sys

import chromadb
from dotenv import load_dotenv
from google import genai

EMBED_MODEL = "gemini-embedding-001"
COLLECTION_NAME = "internship_docs"
DATABASE_PATH = "chroma_db"

load_dotenv()


def create_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY is missing. Add it to .env.")
    return genai.Client(api_key=api_key)


def retrieve(question, k=4):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    database = chromadb.PersistentClient(path=DATABASE_PATH)
    try:
        collection = database.get_collection(COLLECTION_NAME)
    except Exception as error:
        raise RuntimeError("Vector collection not found. Run python ingest.py first.") from error

    count = collection.count()
    if count == 0:
        raise RuntimeError("Vector collection is empty. Run python ingest.py first.")

    client = create_client()
    response = client.models.embed_content(
        model=EMBED_MODEL,
        contents=question.strip(),
        config={"task_type": "RETRIEVAL_QUERY"},
    )
    if not response.embeddings:
        raise RuntimeError("Embedding API returned no query vector.")

    hits = collection.query(
        query_embeddings=[response.embeddings[0].values],
        n_results=min(k, count),
        include=["documents", "metadatas", "distances"],
    )
    ids = hits.get("ids", [[]])[0]
    documents = hits.get("documents", [[]])[0]
    metadatas = hits.get("metadatas", [[]])[0]
    distances = hits.get("distances", [[]])[0]
    return [
        {
            "chunk_id": ids[index],
            "source": (metadatas[index] or {}).get("source", "unknown"),
            "distance": distances[index],
            "text": documents[index],
        }
        for index in range(len(ids))
    ]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which hex code is Ajjiba's Coral Flame colour?"
    try:
        print(f"QUESTION: {question}\n")
        for rank, hit in enumerate(retrieve(question), 1):
            print("=" * 60)
            print(f"#{rank} {hit['chunk_id']} (source: {hit['source']}, distance: {hit['distance']:.3f})")
            print(hit["text"][:700])
    except Exception as error:
        raise SystemExit(f"Retrieval failed: {error}") from error
