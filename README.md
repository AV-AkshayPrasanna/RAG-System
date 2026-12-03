# RAG System

A Retrieval-Augmented Generation (RAG) project built in Python for **Task 3 (AI-3)** of the Valentius Kryptix AI / Generative AI internship. It retrieves relevant passages from a small collection of Markdown documents and uses Google Gemini to generate an answer grounded in those passages.

> **Project status:** Complete pipeline (chunking, embeddings, Chroma retrieval, grounded generation) with unit tests for chunking. Example outputs from live runs are shown in the Evidence section below. Running it yourself requires your own Gemini API key.

## Overview

The system follows a simple RAG pipeline:

```text
Markdown / text files
        |
        v
   chunker.py
        |
        v
    ingest.py  ---- Gemini embeddings
        |                |
        v                v
   ChromaDB <------ vectors + metadata
        |
        v
  retrieve.py  <---- question embedding
        |
        v
    ask.py  ------ Gemini answer grounded in retrieved context
```

### Pipeline components

| Component | Responsibility |
|---|---|
| Document loading | Reads `.md` and `.txt` files from `data/` |
| Chunking | Splits text into bounded 300-word chunks with a 50-word overlap |
| Embeddings | Uses `gemini-embedding-001` with document/query retrieval task types |
| Vector storage | Stores document chunks, embeddings, and source metadata in persistent ChromaDB |
| Retrieval | Retrieves up to four relevant chunks using cosine distance |
| Generation | Sends retrieved context and the question to Gemini; asks the model to avoid unsupported answers and cite source filenames |

## Repository structure

```text
RAG-System/
├── data/
│   ├── ajjiba_notes.md
│   ├── internship_summary.md
│   ├── llm_api_article.md
│   └── prompt_engineering_report.md
├── tests/
│   └── test_chunker.py
├── .env.example
├── .gitignore
├── README.md
├── ask.py
├── chunker.py
├── ingest.py
├── requirements.txt
└── retrieve.py
```

## Requirements

- Python 3.10 or newer recommended
- A Google Gemini API key with access to the embedding and generation models configured for this project
- Internet access for Gemini API requests

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/AV-AkshayPrasanna/RAG-System.git
cd RAG-System
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the API key

Copy `.env.example` to `.env` and replace the placeholder with your own key:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_generation_model
```

`GEMINI_MODEL` is optional. If omitted, the application uses the default configured in `ask.py`. Keep `.env` private; it is excluded by `.gitignore`. Never commit API keys.

## Run the pipeline

Run commands from the repository root.

### 1. Inspect document chunks

```bash
python chunker.py
```

This reports the number and word-count range of chunks generated from the files in `data/`.

### 2. Build or update the vector index

```bash
python ingest.py
```

The ingestion step creates the ChromaDB collection if it does not exist, updates existing chunk IDs, and removes IDs that no longer correspond to source chunks. It does not delete and recreate the whole collection on every run.

### 3. Retrieve relevant passages

```bash
python retrieve.py "Which hex code is Ajjiba's Coral Flame colour?"
```

The command prints the retrieved chunk IDs, source filenames, cosine distances, and text excerpts. Lower cosine distance indicates a closer match.

### 4. Compare a plain LLM answer with a RAG answer

```bash
python ask.py "Which hex code is Ajjiba's Coral Flame colour?"
```

The command displays a plain Gemini response followed by a response generated using retrieved document context. The RAG prompt instructs the model to acknowledge when the supplied documents do not contain the answer.

## Evidence: with RAG vs. without RAG

These outputs were produced by running `python ask.py` against the indexed documents (29 chunks from 4 files, about 7,000 words).

### Question only my documents can answer

`Which review did the model misclassify in the sentiment experiment, and what did it predict?`

```text
--- WITHOUT RAG (plain LLM) ---
It looks like you didn't provide the context, code, or details about the specific sentiment experiment you are referring to!

Could you please share the details of the experiment, the dataset, or the specific text of the reviews? Once you provide that information, I'd be happy to tell you which review was misclassified and what the model predicted.

--- WITH RAG ---
Based on the provided documents, the model misclassified review **T04** ("Great quality, but the packaging was terrible."). The expected sentiment for T04 was Negative, but the model predicted **Neutral** [Source: prompt_engineering_report.md].

Chunks used: ['prompt_engineering_report-2', 'prompt_engineering_report-4', 'prompt_engineering_report-3', 'prompt_engineering_report-1']
```

The plain LLM has no access to my experiment and asks for details. The RAG system retrieves the right chunks from `prompt_engineering_report.md` and answers correctly: review T04 was expected to be Negative and the model predicted Neutral.

### Grounding test: the answer is not in the documents

`Who is the CEO of Valentius Kryptix?`

```text
--- WITH RAG ---
I don't know based on the provided documents.

Chunks used: ['internship_summary-0', 'internship_summary-2', 'prompt_engineering_report-0', 'internship_summary-1']
```

The documents don't name a CEO, so the RAG answer says it doesn't know instead of inventing one.

## Tests

The chunking and document-loading tests use Python's standard `unittest` framework and do not require a Gemini API key.

```bash
python -m unittest discover -s tests -v
```

The tests cover:
- Empty and short input
- Maximum chunk size
- Overlap between adjacent chunks
- Invalid chunk configuration
- Oversized single-line input
- Loading Markdown and text files with source metadata
- Missing data directory handling

The Gemini embedding, ChromaDB integration, retrieval quality, and answer-generation flow require separate integration testing with a configured API key and are not covered by these unit tests.

## Source documents

The `data/` directory contains four project-related documents used as the knowledge base:

- **Ajjiba AI notes** — project overview, features, technology stack, and design details.
- **Internship summary** — work completed and tasks undertaken during the Valentius Kryptix internship.
- **LLM API article** — notes on LLM API integration.
- **Prompt engineering report** — experiments, prompts, observations, and results.

These files are the system's knowledge source. Answers depend on their contents and the passages retrieved for a given question.

## Design decisions

- **Bounded chunks:** Each chunk is limited to the configured word count, including very long paragraphs or single-line content.
- **Overlap:** Neighbouring chunks share words to reduce the chance of losing context at boundaries.
- **Task-specific embeddings:** Documents use `RETRIEVAL_DOCUMENT`; user questions use `RETRIEVAL_QUERY`.
- **Persistent vector store:** ChromaDB stores embeddings locally in `chroma_db/`, which is ignored by Git.
- **Source metadata:** Each stored chunk retains its source filename so answers can refer back to the originating document.
- **Safer re-ingestion:** Existing chunk IDs are upserted and stale IDs are removed without discarding the entire collection first.

## Limitations and future improvements

- The knowledge base is small and limited to the four included source documents.
- Retrieval uses a fixed default top-k of four; retrieval quality should be evaluated with a larger set of representative questions.
- The prompt encourages grounded answers but cannot guarantee that a generative model will never hallucinate. Verify important answers against the cited source documents.
- The current chunker uses word counts rather than tokenizer-based token limits.
- API retries, rate-limit handling, structured evaluation metrics, and a user interface are possible future enhancements.
- Unit tests validate deterministic chunking and loading behaviour; live API and vector-database integration tests still need to be run in an environment with credentials.

## Security

- Store credentials only in a local `.env` file.
- Do not commit API keys, local virtual environments, Python cache files, or the generated ChromaDB database.
- Review source documents before adding them to the knowledge base, especially if they contain private or sensitive information.

## Internship context

**Programme:** Valentius Kryptix — AI / Generative AI Internship  
**Task:** Task 3 (AI-3) — Retrieval-Augmented Generation System  
**Language:** Python  
**Core technologies:** Google Gemini API, ChromaDB, python-dotenv

---

Built as a hands-on project to understand document ingestion, text chunking, embeddings, vector search, and context-grounded LLM responses.