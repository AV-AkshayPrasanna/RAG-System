import tempfile
import unittest
from pathlib import Path

from chunker import chunk_text, load_and_chunk


class ChunkTextTests(unittest.TestCase):
    def test_empty_text_returns_no_chunks(self):
        self.assertEqual(chunk_text("   \n\n "), [])

    def test_short_text_returns_one_chunk(self):
        self.assertEqual(chunk_text("one two three"), ["one two three"])

    def test_chunks_respect_maximum_word_count(self):
        text = " ".join(f"word{i}" for i in range(725))
        chunks = chunk_text(text, chunk_words=100, overlap_words=20)
        self.assertTrue(all(len(chunk.split()) <= 100 for chunk in chunks))

    def test_adjacent_chunks_have_expected_overlap(self):
        text = " ".join(f"word{i}" for i in range(250))
        chunks = chunk_text(text, chunk_words=100, overlap_words=25)
        self.assertEqual(chunks[0].split()[-25:], chunks[1].split()[:25])

    def test_invalid_chunk_settings_raise(self):
        with self.assertRaises(ValueError):
            chunk_text("some text", chunk_words=10, overlap_words=10)
        with self.assertRaises(ValueError):
            chunk_text("some text", chunk_words=0, overlap_words=0)

    def test_oversized_single_line_is_split(self):
        text = " ".join(f"token{i}" for i in range(650))
        chunks = chunk_text(text, chunk_words=120, overlap_words=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk.split()) <= 120 for chunk in chunks))


class LoadDocumentsTests(unittest.TestCase):
    def test_loads_markdown_and_text_files_with_metadata(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "notes.md").write_text("alpha beta", encoding="utf-8")
            (directory / "extra.txt").write_text("gamma delta", encoding="utf-8")
            (directory / "ignored.json").write_text("{}", encoding="utf-8")
            chunks = load_and_chunk(directory)
            self.assertEqual(
                {item["source"] for item in chunks},
                {"notes.md", "extra.txt"},
            )
            self.assertEqual(len(chunks), 2)
            self.assertIn("chunk_id", chunks[0])
            self.assertIn("text", chunks[0])

    def test_missing_directory_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_and_chunk("this-directory-should-not-exist")


if __name__ == "__main__":
    unittest.main()
