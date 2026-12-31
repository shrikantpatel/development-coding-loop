def word_count(text: str) -> int:
    """Count the words in a piece of text."""
    return len(text.split())


def truncate(text: str, max_len: int) -> str:
    """Shorten text to at most max_len characters, ending with '...' if cut."""
    if len(text) <= max_len:
        return text
    if max_len < 3:
        # Too small to fit the ellipsis; return the first max_len characters.
        return text[: max(max_len, 0)]
    return text[: max_len - 3] + "..."


def is_palindrome(text: str) -> bool:
    """True if text reads the same backwards, ignoring case and non-letters."""
    cleaned = [c.lower() for c in text if c.isalpha()]
    return cleaned == cleaned[::-1]
