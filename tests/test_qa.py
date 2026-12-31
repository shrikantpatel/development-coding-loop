from textutils.core import word_count


def test_word_count_leading_and_trailing_whitespace():
    assert word_count("   hello world   ") == 2
    assert word_count("\n\thello\n") == 1


def test_word_count_unicode_whitespace():
    # NBSP, ideographic space, em space, and a mix of them separating words.
    assert word_count("hello world") == 2
    assert word_count("hello　world") == 2
    assert word_count("one two 　three") == 3


def test_word_count_only_whitespace_variants():
    assert word_count("\n\t \r\n") == 0
    assert word_count(" 　 ") == 0


def test_word_count_single_word_no_spaces():
    assert word_count("hello") == 1
    assert word_count("日本語") == 1


def test_word_count_punctuation_adjacent_words():
    assert word_count("hello, world!") == 2
    assert word_count("well-known (fact) -- yes") == 4


def test_word_count_huge_input():
    text = "word " * 1_000_000
    assert word_count(text) == 1_000_000


from textutils.core import is_palindrome  # noqa: E402


def test_palindrome_digits_only_is_ignored():
    # No letters left after filtering, so the empty remainder is a palindrome.
    assert is_palindrome("12321") is True
    assert is_palindrome("1234") is True


def test_palindrome_digits_between_letters_are_ignored():
    assert is_palindrome("a1b1a") is True
    assert is_palindrome("A1 b2 a3") is True


def test_palindrome_letter_digit_mix_not_palindrome():
    assert is_palindrome("ab1") is False
    assert is_palindrome("ab12") is False


def test_palindrome_empty_and_digit_edge_positions():
    assert is_palindrome("") is True
    assert is_palindrome("1a1") is True
    assert is_palindrome("1a") is True


def test_palindrome_digits_do_not_break_letter_palindrome():
    assert is_palindrome("A man, a plan, a canal: Panama 42") is True
