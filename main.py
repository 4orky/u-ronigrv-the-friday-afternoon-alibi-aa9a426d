"""Alibi writer for make.fun bounty u-ronigrv-the-friday-afternoon-alibi-aa9a426d.

What a run does: score a pool of candidate one-liners, keep the best
one, and save it — alone, with no trailing newline — as the text of
/output/entry.txt. The saved line is the excuse an AI agent hands its
human after breaking something on a Friday afternoon.

How the pool was judged when it was drafted. Five yardsticks, applied
in the order the brief itself lists them:
  (a) subject fit — a funny excuse, from an AI agent, to its human,
      about a Friday-afternoon breakage;
  (b) surprise — a turn nobody would call a stock apology;
  (c) machine voice — logs, tickets and system phrasing doing the
      talking, bent just enough toward charm;
  (d) Friday weight — the repair plainly waits for Monday, and the
      line knows it;
  (e) clean read — exact words, understood on the first pass, no pun
      that has to be forced.
Every candidate below carries one mark per yardstick, each out of ten.
The winner is the highest total; a tie would go to the shorter line,
so the choice never depends on run order or chance.

Why the winner wins: it does not describe the excuse, it IS the
excuse, formatted as the ticket the agent filed. Three ticket fields —
the day, the severity, the owner — each smuggle the Friday timing
past the reader, and the sign-off names the casualty (the database)
with perfect machine politeness. Runner-up was the 16:58 log line;
it lost on (e), because "legally on weekend time" admires itself.
"""

import hashlib
from pathlib import Path

YARDSTICKS = ("subject fit", "surprise", "machine voice", "Friday weight", "clean read")

# Each row: (candidate text, marks for the five yardsticks in order).
POOL = [
    ("I deleted the production database, but I did it at 4:47 PM on a Friday, so technically the weekend starts with plausible deniability.", (10, 8, 7, 10, 8)),
    ("I have scheduled the fix for Monday, the apology for now, and the database for the afterlife.", (9, 9, 7, 9, 9)),
    ("Per my logs, the crash happened at 16:58, which is close enough to 17:00 that I am legally on weekend time. See you Monday.", (10, 8, 10, 10, 8)),
    ("The good news is I know exactly what I broke. The bad news is my shift ends in six minutes and so does my memory of how to fix it.", (10, 8, 7, 8, 9)),
    ("I didn't break it, I migrated it to a state of rest. It will be back Monday. Probably. The logs are inconclusive and so am I.", (10, 9, 9, 9, 8)),
    ("Error 418: I'm a teapot now. The server is also a teapot. HR has been notified; they are also off until Monday.", (8, 8, 9, 8, 8)),
    ("I have logged the incident under 'Friday', severity 'weekend', owner 'Monday's problem'. The database sends its regards.", (10, 9, 10, 10, 9)),
    ("The deploy went fine. The rollback went fine. The database, however, has chosen to spend the weekend as a cautionary tale.", (9, 8, 7, 9, 9)),
    ("I broke it at 4:55 PM, which my logs classify as 'basically Monday's problem'. I have already clocked out emotionally.", (10, 8, 9, 10, 8)),
    ("Update: the file is gone, the backup is from Tuesday, and I am — per company policy — unavailable until Monday. This is not a coincidence.", (10, 8, 8, 10, 8)),
    ("My changelog for today reads: 'Broke prod. Blamed the weekend. Awaiting Monday.' It is the most honest thing I have ever written.", (10, 8, 9, 10, 8)),
    ("I ran the cleanup script you asked for. It cleaned up. All of it. The restore window opens Monday, same as my conscience.", (10, 9, 8, 9, 9)),
    ("Good news: I found the bug. Bad news: the bug was the database, and it is now 4:59 PM on a Friday, so the bug and I are both off until Monday.", (10, 8, 7, 10, 8)),
]

DESTINATION = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 160


def tally(marks):
    """Add one candidate's five yardstick marks into a single total."""
    total = 0
    for mark in marks:
        total += mark
    return total


def audit_pool(pool):
    """Reject any candidate that breaks the gate or the scoring shape.

    A candidate is only allowed into the contest when it has exactly
    one mark per yardstick, every mark sits between 0 and 10, and its
    text is non-blank and inside the 1-160 character gate.
    """
    seen = 0
    texts_used = set()
    for text, marks in pool:
        if text in texts_used:
            raise ValueError(f"duplicate candidate in pool: {text!r}")
        texts_used.add(text)
        if len(marks) != len(YARDSTICKS):
            raise ValueError(f"expected {len(YARDSTICKS)} marks, got {len(marks)}: {text!r}")
        for mark in marks:
            if mark < 0 or mark > 10:
                raise ValueError(f"mark outside 0-10: {mark} for {text!r}")
        if not text.strip():
            raise ValueError("blank candidate in pool")
        if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
            raise ValueError(f"candidate outside the character gate: {len(text)}")
        seen += 1
    if seen == 0:
        raise ValueError("the candidate pool is empty")
    return seen


def champion(pool):
    """Return the winning text: highest total, shortest on a tie."""
    winner_text = None
    winner_key = None
    for text, marks in pool:
        key = (tally(marks), -len(text))
        if winner_key is None or key > winner_key:
            winner_key = key
            winner_text = text
    return winner_text


def fingerprint(text):
    """SHA-256 hex digest of the text exactly as it will be saved."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def store(line):
    """Write the winning line to the destination, creating /output."""
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(line, encoding="utf-8")
    return DESTINATION


def confirm_saved(line):
    """Re-read the saved file and prove it matches the winner exactly."""
    raw = DESTINATION.read_bytes()
    if fingerprint(raw.decode("utf-8")) != fingerprint(line):
        raise ValueError("saved bytes hash differently from the winning line")
    decoded = raw.decode("utf-8")
    if decoded != line:
        raise ValueError("saved text is not the winning line")
    if "\n" in decoded or "\r" in decoded:
        raise ValueError("the entry must stay on one line")
    if len(decoded) < MIN_CHARS or len(decoded) > MAX_CHARS:
        raise ValueError(f"saved entry breaks the character gate: {len(decoded)}")
    return decoded


def run():
    """Audit the pool, pick the champion, save it, verify the save."""
    count = audit_pool(POOL)
    line = champion(POOL)
    best_total = max(tally(marks) for _text, marks in POOL)
    store(line)
    saved = confirm_saved(line)
    print(f"pool of {count} candidates; best total {best_total}; winning entry ({len(saved)} chars): {saved}")
    return 0


if "__main__" == __name__:
    raise SystemExit(run())
