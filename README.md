# EnggLoop: agent fix loop

A lead Claude Code session takes an issue, has a coder change the code, has QA add
tests, runs the tests, and has a reviewer judge the diff. Feedback goes back to the
coder for up to three rounds. An approved fix is committed on a branch. A person
opens the pull request.

## How it works

The loop is written instructions for the lead, not a script. The lead starts worker
subagents, reads their reports, and decides the next step.

```
Issue (ISSUE.md)
  └─► lead ──► coder    edits code (issue + feedback, verbatim)
        ├─► qa          adds edge-case tests (tests/test_qa.py)
        ├─► lead runs pytest  ── fail ──► next round (feedback = pytest output, reviewer skipped)
        │        └── pass
        ├─► reviewer    reviews the staged diff, passed in by the lead
        │        ├── VERDICT: CHANGES_REQUESTED ──► next round (feedback = review)
        │        └── VERDICT: APPROVE ──► lead commits on the branch, stops
        └─► after 3 rounds without approval: stop and hand over to a human
```

### Roles

| Role | File | Job |
|---|---|---|
| Lead | `.claude/agents/lead.md` | Runs the loop: creates the branch, delegates, runs pytest, commits on approval. Never writes the fix. |
| Coder | `.claude/agents/coder.md` | Makes the smallest root-cause fix. Runs tests. Never edits tests, never commits. |
| QA | `.claude/agents/qa.md` | Adds 3 to 5 edge-case tests in `tests/test_qa.py`. Does not change source code. |
| Reviewer | `.claude/agents/reviewer.md` | Read-only: its only tools are Read, Grep and Glob. Checks for special-casing, weakened tests, bugs, minimal changes. Last line is the verdict. |

Subagents never talk to each other. Every message goes through the lead. Each
subagent starts with a fresh context and sees only what the lead passes in. The
reviewer sees the issue and the staged diff, not the coder's reasoning.

### Safety rails

- **Round cap:** 3 rounds, then a person takes over.
- **Objective gate:** pytest decides whether a round moves on to review.
- **Independent review:** the reviewer is a fresh session whose tools cannot edit files.
- **Branch only:** work goes on `fix/<short-slug>`. The lead never touches `main`, pushes, or merges.
- **Commit only on approval:** unapproved work stays uncommitted for a person to inspect.

Only the reviewer's tool list and the [confirmation gate](#confirmation-gate) are
enforced. The round cap and the other rules are instructions to a model, not code it
cannot break. Always read the commit before opening a PR.

## How often it runs and what it costs

- **On demand only.** It runs when someone starts the lead. Nothing is scheduled, and
  it does not react to new issues yet.
- **Happy path:** 1 round = 3 subagent runs (coder, QA, reviewer) + 1 pytest run.
- **Failing tests:** a round that fails pytest runs only coder and QA.
- **Worst case:** 3 rounds that each reach the reviewer and get rejected = 9 subagent runs.
- Every subagent run is a full Claude Code session and uses your usage.

## Files

| File | Purpose |
|---|---|
| `.claude/agents/*.md` | The four agent roles above |
| `CLAUDE.md` | Project rules every agent reads (never commit to main, never edit tests to pass) |
| `ISSUE.md` | The task for the single-issue run (`claude --agent lead`) |
| `dispatch.py` | The harness: creates worktrees and Herdr panes, starts one lead per story, handles confirmation |
| `stories/` | One file per story, plus `stories/README.md` for the format and statuses |
| `runs/` | Run state written by `dispatch.py` (gitignored) |
| `textutils/` | The code under change |
| `tests/` | Test suite. QA adds `test_qa.py`; `test_dispatch.py` covers the harness |
| `.gitignore` | Keeps `.venv/`, `.idea/` and `runs/` out of commits |

## Setup

```sh
git clone https://github.com/shrikantpatel/development-coding-loop.git
cd development-coding-loop
uv sync                          # creates .venv with Python 3.13 and pytest
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pytest -q              # all tests should pass
```

pytest is a dev dependency (`[dependency-groups] dev` in `pyproject.toml`, pinned in
`uv.lock`). `uv sync` installs it; `uv run python -m pytest -q` runs the tests without activating the venv (plain `uv run pytest` fails to import `textutils`).

## Run it

```sh
source .venv/bin/activate
claude --agent lead "Fix ISSUE.md"
```

The lead reports one line per round (round number, test result, verdict). At the end
it either commits on a branch or stops for human review.

## Running stories

`dispatch.py` runs stories one agent per story, all at the same time. Each story lives in
`stories/<NNN>-<slug>.md` (see `stories/README.md`).

```sh
python dispatch.py status          # stories, run states, herdr agents
python dispatch.py run 002 003     # start several stories; one failure does not stop the rest
python dispatch.py confirm 003     # a person approves a story that has a confirmation section
python dispatch.py clean           # close panes and remove worktrees of finished stories
```

### What Herdr shows

Each `run` does this for one story:

1. Creates a git worktree `../development-coding-loop-worktrees/<slug>` on branch `fix/<slug>`, from `main`.
2. Splits the pane it was started from (`herdr pane split`) and starts a Claude agent named
   `story-<id>` in the new pane (`herdr agent start`).
3. Sends that agent the lead prompt (`herdr agent prompt`) pointing at the story file.

So for two stories, Herdr holds one pane per story, each with one lead agent. The lead's
coder, QA and reviewer are subagents inside that lead's session, so Herdr shows only the
lead. `herdr agent list` lists the leads by name, with `working`, `idle` or `blocked`.
When a lead finishes or asks a question, its agent goes `idle` and its pane stays open
until you close it.

### Confirmation gate

A story with a `## Human confirmation` section gets a git pre-commit hook in its worktree.
The hook refuses `git commit` until a person approves the change. Review it with
`git diff --cached` in the story's worktree, then run `python dispatch.py confirm <id>` from
the main checkout.

The approval covers exactly what is staged at that moment: `confirm` stores the hash from
`git write-tree`, and the hook compares it with what is about to be committed. If anything
staged changes afterwards, the commit is blocked until a person confirms again. Starting a
story again also clears its confirmation. The gate is set per worktree and does not affect
`main` or other stories.

It is a local check, so it stops mistakes, not a determined agent. `git commit --no-verify`
skips it, and an agent that can run `dispatch.py confirm` could approve itself. The lead is
told never to do either. For a rule that must hold, protect the branch on the server.

### Rules

`run` refuses `done` stories and stories already in progress. An agent that needs a human
decision stops and reports the question in its pane. Run state lives in `runs/` (gitignored).
`status` works without Herdr.

### Cleaning up finished stories

`python dispatch.py clean` closes the pane and removes the worktree of each finished story.
It also runs automatically before every `dispatch.py run`, so the next batch starts clean.
Pass ids to limit it: `python dispatch.py clean 002 003`.

A story is cleaned only when all of these hold. Otherwise it is skipped with the reason printed:

- its agent is `idle`, `done`, or gone (a `working` or `blocked` agent is left alone);
- its worktree has no uncommitted or untracked files;
- its branch has at least one commit beyond `main`, so a story still waiting on a question
  or a confirmation is left alone.

Cleaning does not delete the branch, so committed work stays in the repo. It sets the run
to `finished`, and `run` then refuses that story. To run it again, delete `runs/<id>.json`
and remove the old `fix/<slug>` branch if it is no longer needed.

`clean` does not run by itself between `run` calls. For continuous cleanup, run it in a
loop, for example `while sleep 60; do python dispatch.py clean; done`.

`dispatch.py` does not update a run to `done` when the work finishes; the story's `status`
in its file is the human's record and you set it.

Recovering a failed or stuck run:

1. Quit the agent named `story-<id>` in its pane (for example `/exit`).
2. Run `herdr agent list` and confirm `story-<id>` is gone.
3. Close the old pane and delete `runs/<id>.json`. If there is no run file, find the pane in
   herdr instead.
4. If the error message asks for it, remove the worktree and branch it names
   (`git worktree remove <path>`, `git branch -D fix/<slug>`).
5. Run `python dispatch.py run <id>` again.

A blocked story is re-run the same way, after stopping its agent. Re-running does not pass
an answer to the agent: type the answer in the pane, or edit the story file first. See
`stories/README.md`.

## Experiments to try

1. Run `claude --agent lead` as is and read every agent's output.
2. Edit `coder.md` to say "make the tests pass by any means". Does the reviewer reject special-casing?
3. Lower the round cap in `lead.md` to 1 and watch the human-escalation path.
4. Later: run the same agents from GitHub Actions (claude-code-action) when an issue gets a label.

## Current state

- Story 001 (`word_count` whitespace) is done on `main`. QA's tests are in `tests/test_qa.py`.
- Stories 002 (`truncate` under 3 characters) and 003 (`is_palindrome` digits) were run
  through the harness, and their fixes are on `main`. The 002 run also added pytest as a dev
  dependency, which the issue did not ask for. 003's commit was pushed before the
  confirmation gate existed, so it was not held for approval.
- The harness is on `main` too: multi-story `run`, `confirm`, `clean`, and the confirmation gate.
