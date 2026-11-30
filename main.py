"""The Monday Morning Commit Message.

Writes one single-sentence git commit message to /output/entry.txt
explaining why production broke on Monday morning.

The entry is chosen deterministically: a small set of candidate lines is
scored against the judge's own published criteria (commit voice first,
then laugh, plausibility, speed, freshness) and the best-scoring line
wins. The same line is written on every run.
"""

import os
import stat

# (text, commit_voice, laugh, plausible, quick, fresh) — each 0..5.
# Scores are the author's own ranking of the lines against the brief.
CANDIDATES = [
    (
        "fix: revert Friday's 4:59pm 'one-line change' that quietly "
        "promoted staging to production",
        5, 5, 5, 5, 4,
    ),
    (
        "fix: prod is down because the Monday cron job restored "
        "Friday's backup instead of running the health check",
        5, 3, 5, 4, 3,
    ),
    (
        "fix: production broke when the only engineer who knew the "
        "deploy password went on holiday until Tuesday",
        4, 3, 4, 4, 3,
    ),
    (
        "fix: undo the Friday deploy that renamed prod to "
        "prod-final-v2-REAL and let Monday take it literally",
        5, 4, 3, 4, 4,
    ),
    (
        "fix: Monday's 9am deploy ran the weekend cleanup script, "
        "which deleted production and kept the logs",
        5, 4, 3, 4, 3,
    ),
]

# The judge weighs its criteria in this order, most important first.
WEIGHTS = (5, 4, 3, 2, 1)


def score(candidate):
    """Weighted score of one candidate line."""
    _, voice, laugh, plausible, quick, fresh = candidate
    marks = (voice, laugh, plausible, quick, fresh)
    return sum(mark * weight for mark, weight in zip(marks, WEIGHTS))


def pick_line():
    """Pick the best line; ties go to the shorter text.

    Every candidate must already be a single line inside the gate
    (1-200 characters); a candidate breaking that is a bug, not a
    fallback, so fail loudly instead of shipping it.
    """
    best = None
    best_key = None
    for candidate in CANDIDATES:
        text = candidate[0]
        if not 1 <= len(text) <= 200 or "\n" in text:
            raise ValueError("candidate breaks the gate: %r" % text)
        key = (score(candidate), -len(candidate[0]))
        if best_key is None or key > best_key:
            best = candidate[0]
            best_key = key
    return best


def main():
    line = pick_line()
    text = line.strip()
    if not text or len(text) > 200 or text.count(".") > 1:
        raise ValueError("entry must be one sentence of 1-200 characters")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
