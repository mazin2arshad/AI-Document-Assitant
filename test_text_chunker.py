import unittest

from text_chunker import chunk_text


class ChunkTextTests(unittest.TestCase):
    def test_blank_input(self):
        for text in ("", "  \n\t"):
            self.assertEqual(chunk_text(text), [])

    def test_short_and_exact_size(self):
        self.assertEqual(chunk_text("  Hello\nworld  "), ["Hello\nworld"])
        self.assertEqual(chunk_text("a" * 500), ["a" * 500])

    def test_default_size_and_overlap(self):
        text = "".join(str(i % 7) for i in range(950))
        self.assertEqual(chunk_text(text), [text[:500], text[400:900], text[800:]])

    def test_whole_word_overlap(self):
        self.assertEqual(
            chunk_text("one two three four", chunk_size=9, overlap=4),
            ["one two", "two three", "four"],
        )

    def test_drop_overlap_to_fit_next_word(self):
        self.assertEqual(chunk_text("a b cdefg", 5, 4), ["a b", "cdefg"])

    def test_zero_overlap_and_whitespace(self):
        self.assertEqual(chunk_text("red\nblue     green\tgold", 5, 0),
                         ["red", "blue", "green", "gold"])

    def test_maximum_overlap_makes_progress(self):
        self.assertEqual(chunk_text("abcdef", 3, 2), ["abc", "bcd", "cde", "def"])

    def test_single_character_chunks(self):
        self.assertEqual(chunk_text("a b界", 1, 0), ["a", "b", "界"])

    def test_invalid_ranges_even_for_blank_input(self):
        for size, overlap in ((0, 0), (-1, 0), (5, -1), (5, 5), (5, 6)):
            with self.subTest(size=size, overlap=overlap), self.assertRaises(ValueError):
                chunk_text("", size, overlap)

    def test_invalid_types(self):
        for args in ((None,), ("text", 2.5, 1), ("text", True, 0), ("text", 3, False)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                chunk_text(*args)
