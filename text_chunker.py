"""Split extracted document text into overlapping character windows."""


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """Return nonempty chunks of at most chunk_size characters.

    Prefer whitespace boundaries, reducing overlap when necessary. Words
    longer than a chunk are split by character. Blank input returns [].
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    for name, value in (("chunk_size", chunk_size), ("overlap", overlap)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must be nonnegative and smaller than chunk_size")

    text = text.strip()
    chunks = []
    start = 0
    previous_end = 0

    while start < len(text):
        limit = min(start + chunk_size, len(text))
        end = limit
        # Look for a word boundary that still includes new text.
        while end > previous_end and _inside_word(text, end):
            end -= 1

        if end <= previous_end or not text[previous_end:end].strip():
            # Drop the overlap before resorting to splitting a long word.
            if start < previous_end and not _inside_word(text, previous_end):
                start = previous_end
                while start < len(text) and text[start].isspace():
                    start += 1
                continue
            end = limit

        chunks.append(text[start:end].rstrip())
        if end == len(text):
            break

        start = max(start + 1, end - overlap)
        # Only move to a word boundary when the previous cut was clean.
        if not _inside_word(text, end):
            while start < end and _inside_word(text, start):
                start += 1
        while start < len(text) and text[start].isspace():
            start += 1
        previous_end = end

    return chunks


def _inside_word(text: str, index: int) -> bool:
    """Check whether a cut separates two non-whitespace characters."""
    return (
        0 < index < len(text)
        and not text[index - 1].isspace()
        and not text[index].isspace()
    )
