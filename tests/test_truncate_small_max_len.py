from textutils.core import truncate


def test_max_len_zero_returns_empty_string():
    assert truncate("hello", 0) == ""
    assert truncate("", 0) == ""


def test_max_len_one_returns_first_char_without_ellipsis():
    assert truncate("hello", 1) == "h"
    assert truncate("日本語テキスト", 1) == "日"


def test_max_len_two_returns_first_two_chars_without_ellipsis():
    assert truncate("hello", 2) == "he"
    assert truncate("hi", 2) == "hi"
    assert truncate("日本語テキスト", 2) == "日本"


def test_max_len_exactly_three_keeps_ellipsis_behaviour():
    assert truncate("hello", 3) == "..."
    assert truncate("abc", 3) == "abc"
    assert truncate("abcd", 3) == "..."


def test_text_length_equal_to_or_one_over_max_len():
    # Equal length: returned unchanged.
    assert truncate("hi", 2) == "hi"
    assert truncate("abc", 3) == "abc"
    # One char over, with max_len below 3: first max_len chars, no ellipsis.
    assert truncate("abc", 2) == "ab"
    assert truncate("ab", 1) == "a"


def test_empty_text_is_returned_for_any_max_len():
    for max_len in (0, 1, 2, 3, 10):
        assert truncate("", max_len) == ""


def test_result_never_longer_than_max_len_for_non_negative_values():
    texts = ["", "a", "hi", "hello", "hello world", "日本語テキスト", "x" * 50]
    for text in texts:
        for max_len in range(0, 60):
            result = truncate(text, max_len)
            assert len(result) <= max_len, (text, max_len, result)
            assert isinstance(result, str)


def test_negative_max_len_does_not_raise_and_returns_empty_string():
    # No string can have length <= -1, so the length bound cannot hold here.
    # This only checks that the call does not raise and yields the empty string.
    assert truncate("hello", -1) == ""
    assert truncate("", -1) == ""
