#!/usr/bin/env python3
"""One Sentence That Fixes Coding Agents -- entry writer.

Entry for the make.fun competition
``u-makoyo-del-one-sentence-that-fixes-coding-agents-e8b0140b``
("One Sentence That Fixes Coding Agents").

The task: write one sentence -- a system-prompt line for AI coding
agents, 1 to 200 characters, that targets a real failure mode in
production coding work -- to ``/output/entry.txt``. The gate requires
UTF-8 text of 1 to 200 characters, not only white space. A pairwise
AI judge compares lines on, most important first: (1) on-subject
system-prompt instruction targeting a real failure mode; (2) names
the behaviour precisely enough to paste into a system prompt or
CLAUDE.md unchanged; (3) closes a loop the agent would otherwise
skip; (4) short, concrete, memorable; (5) reads as a fix a working
engineer would recognise, not advice.

The winning line (137 characters, one sentence)
------------------------------------------------
    Before calling any library function, check its real signature
    in the installed docs or source; never write an API call from
    memory alone.

It wins the program's own scoring at 22 points. The full scored
table (score, length, line) is printed by running the module and
calling ``score()`` over ``CANDIDATES``.

Revision (2026-12-08, second session): the scoring was strengthened
with two criteria the judge brief names -- a penalty for lines that
have to be decoded before they can be acted on (a colon-led
explanatory clause, -2) and a bonus for a concrete verifiable action
(a verification verb aimed at a concrete artefact, +2) -- and three
new candidates were added that close loops the winner does not
(paste the failing test's output after the last edit; copy the
example from the docs and run it first; quote the exact lines
before editing unseen code). Revised ranking: #1 22 (winner,
unchanged), #8 20, #9 20, #2 18, #6 17, #7 17, #10 14, #3 12,
#5 9, #4 9. No new candidate beats the winner, so the winning
line is unchanged.

Why this line works, against the judge's five criteria:

1. On-subject, unmistakably. It targets the hallucinated-API failure
   mode -- the first failure mode the brief names -- and says so in
   the line's own vocabulary: "library function", "API call",
   "installed docs or source".
2. Paste-ready. It names the exact behaviour with no editing left
   for the reader: check the real signature, in the installed docs
   or source, before calling. An engineer drops it into a system
   prompt or CLAUDE.md unchanged.
3. It closes a loop the agent would otherwise skip. An agent's
   default is to write the call from memory and move on; the line
   inserts the check between the intent and the call, and the second
   clause forbids the shortcut outright.
4. Short, concrete, memorable. 137 characters, one sentence, two
   clauses: a check, then a ban. "From memory alone" is the part an
   engineer remembers the next time an agent invents a method.
5. A working engineer's fix. Every engineer who has reviewed agent
   output has seen a confident call to a function that does not
   exist; the line reads as the rule written after that review, not
   as generic advice.

The program holds a small set of hand-crafted candidate lines,
scores each with an explicit heuristic (failure-mode vocabulary,
imperative paste-ready framing, loop-closing markers, concrete
verification artefacts, length fit), picks the best, and self-checks
the output before writing it.

Determinism: the candidates and the scoring are fixed strings and
fixed arithmetic. No clock, no randomness, no network, no
environment, no files read. Two runs write byte-identical output.
"""

import os

# Hand-crafted candidate system-prompt lines. Each is one sentence,
# written for this competition; none is copied from anywhere.
CANDIDATES = [
    # The winner: hallucinated API -- check the real signature first.
    "Before calling any library function, check its real signature "
    "in the installed docs or source; never write an API call from "
    "memory alone.",
    # Silent regression: the edit after the last green run.
    "After your last edit, run the project's tests again before "
    "saying done: a change made after the last green run is still "
    "unverified.",
    # Over-engineering: the smallest change that fixes the problem.
    "Ship the smallest change that fixes the reported problem; if a "
    "refactor is not needed to fix it, leave it out of this change.",
    # Wasted context: every file read must answer a question.
    "Before opening another file, state the one question it must "
    "answer; if it cannot answer that question, do not read it.",
    # Unverified claim: say what could not be confirmed.
    "End every answer by stating what you could not verify, naming "
    "the file or command that would confirm it.",
    # Broken verification loop: run the failing command yourself.
    "Never claim a fix works until you have run the failing command "
    "yourself and seen its passing output.",
    # Hallucinated API, second angle: invented until proven.
    "If a function name or option is not in the installed version's "
    "docs, treat it as invented until the docs prove otherwise.",
    # Revision: broken verification loop, second angle -- paste the
    # evidence, don't just run it.
    "After your last edit, run the failing test again and paste its "
    "output before saying done; a passing run you did not see is "
    "still a claim.",
    # Revision: hallucinated API, third angle -- copy the example,
    # run it first.
    "If a library call is not in the installed docs, do not invent "
    "its signature; copy the example from the docs and run it first.",
    # Revision: editing unseen code -- quote the lines before
    # changing them.
    "Before editing code you have not read, open the file and quote "
    "the exact lines you will change; never edit what you have not "
    "seen.",
]

# Failure-mode vocabulary: the concrete words of a real production
# failure. "library function" and "tests" are the brief's own
# failure modes, so they weigh most.
SUBJECT_KEYWORDS = {
    "library function": 3,
    "library call": 2,
    "tests": 3,
    "failing test": 2,
    "api call": 2,
    "green run": 2,
    "last edit": 2,
    "smallest change": 2,
    "refactor": 2,
    "docs": 2,
    "verify": 2,
    "claim": 2,
    "failing command": 2,
    "invented": 2,
    "memory": 1,
    "file": 1,
    "question": 1,
    "source": 1,
    "output": 1,
}

# Paste-ready framing: the line opens as an instruction, not advice.
IMPERATIVE_OPENERS = (
    "before",
    "after",
    "ship",
    "never",
    "end",
    "if",
)

# Loop-closing markers: the check the agent would otherwise skip.
LOOP_MARKERS = {
    "check its real signature": 2,
    "run the project's tests again": 2,
    "before saying done": 2,
    "state what you could not verify": 2,
    "seen its passing output": 2,
    "treat it as invented until": 2,
    "do not read it": 2,
    "leave it out": 2,
    "copy the example": 2,
    "run it first": 2,
    "paste its output": 2,
    "quote the exact lines": 2,
}

# A named forbidden behaviour makes the line paste-ready: the reader
# knows exactly what not to do, with no editing left.
FORBIDDEN_MARKERS = {
    "never write": 2,
    "never claim": 2,
    "treat it as invented": 2,
    "do not invent": 2,
    "never edit": 2,
}

# Concrete verification artefacts the line points at.
ARTIFACTS = ("tests", "docs", "source", "file", "command", "output",
             "example")

# Revision: the judge brief says "a line that has to be decoded
# before it can be acted on is worse than a plainer line that can be
# pasted in as it stands". A colon-led explanatory clause is the
# tell: the reader must parse the explanation before the instruction
# lands. Penalised, not banned -- a strong line can carry one and
# still win.
DECODING_PENALTY = 2

# Revision: a concrete verifiable action -- a verification verb
# aimed at a concrete artefact. The loop-closing criterion rewards
# the check itself; this rewards naming the check so precisely the
# agent can run it without inventing anything. Verbs carry a
# trailing space so "open" does not match "opening".
VERIFICATION_VERBS = ("check ", "run ", "seen ", "prove ", "copy ",
                      "open ")


def score(line):
    """Score one candidate line against the judge's criteria."""
    low = line.lower()
    points = 0
    # 1. On-subject: failure-mode vocabulary, capped.
    subject = 0
    for word, weight in SUBJECT_KEYWORDS.items():
        if word in low:
            subject += weight
    points += min(subject, 8)
    # 2. Paste-ready: opens as an instruction.
    if low.startswith(IMPERATIVE_OPENERS):
        points += 3
    # 3. Closes a loop the agent would otherwise skip.
    loop = 0
    for marker, weight in LOOP_MARKERS.items():
        if marker in low:
            loop += weight
    points += min(loop, 4)
    # 2 (continued). Names a forbidden behaviour precisely.
    for marker, weight in FORBIDDEN_MARKERS.items():
        if marker in low:
            points += weight
    # 4. Concrete verification artefacts, capped.
    artifacts = sum(1 for word in ARTIFACTS if word in low)
    points += min(artifacts, 2)
    # 4 (continued). Length fit: a prompt line should be tight,
    # 120-180 characters.
    if 120 <= len(line) <= 180:
        points += 3
    elif 100 <= len(line) < 120:
        points += 1
    # Revision: a line that has to be decoded before it can be acted
    # on is worse than a plainer line (judge brief). A colon-led
    # explanatory clause costs points.
    if ":" in line:
        points -= DECODING_PENALTY
    # Revision: a concrete verifiable action -- a verification verb
    # aimed at a concrete artefact -- is the loop-closing criterion
    # made checkable.
    if any(v in low for v in VERIFICATION_VERBS) and any(
        a in low for a in ARTIFACTS
    ):
        points += 2
    return points


def pick_best():
    """Pick the highest-scoring candidate; ties go to the earliest."""
    best = None
    best_score = -1
    for line in CANDIDATES:
        s = score(line)
        if s > best_score:
            best, best_score = line, s
    return best, best_score


def is_one_sentence(text):
    """Exactly one sentence: one terminal mark, the final period."""
    marks = sum(text.count(m) for m in ".!?")
    return marks == 1 and text.endswith(".")


def output_dir():
    """Where entry.txt goes: OUTPUT_DIR, else /output, else ./output."""
    env = os.environ.get("OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "output")


def main():
    text, _score = pick_best()
    if not (1 <= len(text) <= 200):
        raise SystemExit(
            "line is %d characters, must be 1-200" % len(text)
        )
    if not text.strip():
        raise SystemExit("line must not be only white space")
    if not is_one_sentence(text):
        raise SystemExit("line must be exactly one sentence")
    text.encode("utf-8")  # gate requires UTF-8 text
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.txt")
    # No trailing newline: the file holds exactly the line, so its
    # character count is the line's character count.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    # Read-back verification: a partial or failed write must never
    # pass silently -- the file on disk must be byte-identical to the
    # line the gate will read.
    with open(path, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise SystemExit("entry.txt does not match the line after writing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
