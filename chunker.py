import re
from pathlib import Path

CHUNK_WORDS = 300     # roughly 400-500 tokens
OVERLAP_WORDS = 50    # shared words between neighbouring chunks


def clean_text(text):
    text = re.sub(r"<[^>]+>", "", text)      # strip HTML tags (logos, badges)
    text = re.sub(r"\n{3,}", "\n\n", text)   # collapse extra blank lines
    return text.strip()


def chunk_text(text, chunk_words=CHUNK_WORDS, overlap_words=OVERLAP_WORDS):
    paragraphs = [p.strip() for p in clean_text(text).split("\n\n") if p.strip()]

    # Break oversized paragraphs (big tables, code blocks) into lines
    units = []
    for p in paragraphs:
        if len(p.split()) > chunk_words:
            units.extend(line for line in p.split("\n") if line.strip())
        else:
            units.append(p)

    chunks, current, count = [], [], 0
    for unit in units:
        words = len(unit.split())
        if current and count + words > chunk_words:
            chunk = "\n\n".join(current)
            chunks.append(chunk)
            tail = " ".join(chunk.split()[-overlap_words:])   # overlap
            current, count = [tail], len(tail.split())
        current.append(unit)
        count += words
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def load_and_chunk(data_dir="data"):
    all_chunks = []
    for path in sorted(Path(data_dir).glob("*.md")) + sorted(Path(data_dir).glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        for i, chunk in enumerate(chunk_text(text)):
            all_chunks.append({"source": path.name, "chunk_id": f"{path.stem}-{i}", "text": chunk})
    return all_chunks


if __name__ == "__main__":
    chunks = load_and_chunk()
    print(f"Total chunks: {len(chunks)}\n")

    for name in sorted({c["source"] for c in chunks}):
        sizes = [len(c["text"].split()) for c in chunks if c["source"] == name]
        print(f"{name}: {len(sizes)} chunks, {min(sizes)}-{max(sizes)} words each")

    for c in (chunks[0], chunks[len(chunks) // 2], chunks[-1]):
        print("\n" + "=" * 60)
        print(f"[{c['chunk_id']}]")
        print(c["text"])