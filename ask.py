import os
import sys
from dotenv import load_dotenv
from google import genai
from retrieve import retrieve

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

GEN_MODEL = "gemini-3.5-flash-lite"   # change if your Ajjiba .env uses a different model


def ask_plain(question):
    r = client.models.generate_content(model=GEN_MODEL, contents=question)
    return r.text


def ask_rag(question, k=4):
    hits = retrieve(question, k=k)
    context = "\n\n---\n\n".join(f"[Source: {h['source']}]\n{h['text']}" for h in hits)
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the context does not contain the answer, say you don't know.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION: {question}\n\nANSWER:"
    )
    r = client.models.generate_content(model=GEN_MODEL, contents=prompt)
    return r.text, [h["chunk_id"] for h in hits]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What was the final price in problem M03?"
    print(f"QUESTION: {question}\n")

    print("--- WITHOUT RAG (plain LLM) ---")
    print(ask_plain(question))

    answer, ids = ask_rag(question)
    print("\n--- WITH RAG ---")
    print(answer)
    print(f"\nChunks used: {ids}")