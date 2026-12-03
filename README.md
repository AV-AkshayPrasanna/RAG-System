# RAG System: Question Answering over My Internship Documents

A Retrieval-Augmented Generation (RAG) pipeline built from scratch in Python for **Task 3 (AI-3)** of the Valentius Kryptix AI/Generative AI internship. It answers questions using my own documents instead of relying only on the LLM's training data.

## How it works

```
data/*.md -> chunker.py -> ingest.py -> Chroma (vector DB)
                                            |
question -> retrieve.py (embed question, top-4 chunks)
                                            |
                      ask.py (chunks + question -> Gemini -> grounded answer)
```

| Stage | Details |
|---|---|
| Documents | 4 real files, about 6,975 words (about 14 pages): internship work summary, Prompt Engineering report, Ajjiba AI README, LLM API Integration article |
| Chunking | About 300 words per chunk with 50-word overlap, split on paragraph boundaries. Produces 32 chunks |
| Embeddings | Gemini `gemini-embedding-001` (`RETRIEVAL_DOCUMENT` for chunks, `RETRIEVAL_QUERY` for questions) |
| Vector database | Chroma (local, persistent, cosine distance) |
| Retrieval | Top-4 most similar chunks for each question |
| Generation | Gemini `gemini-3.5-flash-lite`, prompted to answer **only** from the retrieved context |

## Project structure

```
chunker.py    # cleans and chunks the documents
ingest.py     # embeds chunks and stores them in Chroma
retrieve.py   # embeds a question and returns the top-k chunks
ask.py        # answers with RAG and without RAG, side by side
data/         # the source documents
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_key_here
```

Run the pipeline:

```bash
python chunker.py     # inspect the chunks
python ingest.py      # build the vector database
python retrieve.py "Which hex code is Ajjiba's Coral Flame colour?"
python ask.py "Your question here"
```

## Evidence 1: Retrieval returns relevant chunks

Question: `Which review did the model misclassify in the sentiment experiment?`

All four retrieved chunks came from `prompt_engineering_report`, and rank #2 contains the `T04: Neutral` model output.

```text
<PASTE the retrieve.py output for this question (the #1 to #4 headers are enough)>
```

## Evidence 2: With RAG vs. without RAG

### Question 1

`Which review did the model misclassify in the sentiment experiment, and what did it predict?`

```text
<PASTE the full ask.py output>
```

Without RAG, the model had no context and asked for details. With RAG, it named review T04 and its Neutral prediction, matching my report.

### Question 2

`<PASTE the question you ran, for example the commit hash or Coral Flame one>`

```text
<PASTE the full ask.py output>
```

### Question 3 (optional)

`<PASTE another question>`

```text
<PASTE the full ask.py output>
```

## Evidence 3: The system doesn't make things up

Question: `Who is the CEO of Valentius Kryptix?`

```text
<PASTE the full ask.py output>
```

The documents don't contain this information, so the RAG answer says it doesn't know instead of guessing.

## Design notes and limitations

- Chunks are about 300 words so each one carries enough context without mixing unrelated topics. The 50-word overlap keeps facts from being cut off at chunk boundaries.
- Retrieval uses a fixed top-k of 4. Questions whose answer spans many distant chunks may need a larger k.
- The document set is small (32 chunks), so retrieval quality hasn't been tested at larger scale.
- The generation prompt tells the model to answer only from context, which reduces but doesn't eliminate hallucination.

## Tech stack

Python, ChromaDB, Google Gemini API (`google-genai`), python-dotenv.

---

Built during the Valentius Kryptix internship, Task 3 (RAG System).