import re
from pathlib import Path

CHUNK_WORDS = 300
OVERLAP_WORDS = 50
SUPPORTED_EXTENSIONS = (".md", ".txt")


def clean_text(text):
    """Remove simple HTML tags and normalize excessive blank lines."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text, chunk_words=CHUNK_WORDS, overlap_words=OVERLAP_WORDS):
    """Split text into bounded word chunks with a configurable overlap."""
    if chunk_words <= 0:
        raise ValueError("chunk_words must be greater than zero")
    if overlap_words < 0:
        raise ValueError("overlap_words cannot be negative")
    if overlap_words >= chunk_words:
        raise ValueError("overlap_words must be smaller than chunk_words")
    words = clean_text(text).split()
    if not words:
        return []
    step = chunk_words - overlap_words
    return [" ".join(words[start:start + chunk_words]) for start in range(0, len(words), step)]


def load_and_chunk(data_dir="data"):
    """Load supported text files and return chunks with source metadata."""
    directory = Path(data_dir)
    if not directory.exists() or not directory.is_dir():
        raise FileNotFoundError(f"Data directory not found: {directory}")
    paths = sorted(
        path for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    all_chunks = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for index, chunk in enumerate(chunk_text(text)):
            all_chunks.append({
                "source": path.name,
                "chunk_id": f"{path.stem}-{index}",
                "text": chunk,
            })
    return all_chunks


if __name__ == "__main__":
    chunks = load_and_chunk()
    print(f"Total chunks: {len(chunks)}")
    for name in sorted({chunk["source"] for chunk in chunks}):
        sizes = [len(chunk["text"].split()) for chunk in chunks if chunk["source"] == name]
        print(f"{name}: {len(sizes)} chunks, {min(sizes)}-{max(sizes)} words")
