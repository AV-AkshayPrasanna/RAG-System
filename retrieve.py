import os
import sys
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-001"

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_collection("internship_docs")


def retrieve(question, k=4):
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=question,
        config={"task_type": "RETRIEVAL_QUERY"},
    )
    query_embedding = result.embeddings[0].values
    hits = collection.query(query_embeddings=[query_embedding], n_results=k)

    return [
        {
            "chunk_id": hits["ids"][0][i],
            "source": hits["metadatas"][0][i]["source"],
            "distance": hits["distances"][0][i],
            "text": hits["documents"][0][i],
        }
        for i in range(len(hits["ids"][0]))
    ]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which hex code is Ajjiba's Coral Flame colour?"
    print(f"QUESTION: {question}\n")
    for rank, h in enumerate(retrieve(question), 1):
        print("=" * 60)
        print(f"#{rank}  {h['chunk_id']}  (distance: {h['distance']:.3f}, lower = closer)")
        print(h["text"][:500])