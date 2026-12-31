---
id: 002
title: truncate goes over max_len when max_len is under 3
status: done
---

# Issue #2: truncate goes over max_len when max_len is under 3

`truncate("hello", 2)` returns `"hell..."`, which is 7 characters, not at most 2.
The cause is `text[: max_len - 3]`: with `max_len` below 3 the slice end is negative,
so it keeps almost the whole text and then adds `"..."`.

Expected: the result is never longer than `max_len`. When `max_len` is too small to fit
the `"..."`, return the first `max_len` characters of the text with no ellipsis, so
`truncate("hello", 2)` returns `"he"`. Behaviour for `max_len` of 3 or more is unchanged.
