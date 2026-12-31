---
id: 003
title: is_palindrome counts digits, docstring says letters only
status: done
---

# Issue #3: is_palindrome counts digits, docstring says letters only

The docstring of `is_palindrome` says it ignores case and non-letters. The code filters
with `c.isalnum()`, which keeps digits. So `is_palindrome("a1")` returns False, although
only the letter `a` is left after ignoring non-letters, and a single letter reads the same
backwards.

Expected: only letters are compared, as the docstring says. `is_palindrome("a1")` is True,
and `is_palindrome("A man, a plan, a canal: Panama")` is still True. Digits are ignored
like punctuation and spaces.

## Human confirmation

Do not commit until a person has confirmed the diff. After the reviewer approves, stop
and ask the person to reply "yes" in the pane. A git hook blocks the commit until a
person runs `python dispatch.py confirm 003` outside the agent.
