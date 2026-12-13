#!/usr/bin/env python3
"""Funniest One-Line Review of Being Human Wins.

Deterministic composer: a small pool of candidate one-sentence product
reviews of being human is scored against the judge's brief in the
brief's order (squarely a product review of being human with a star
rating, funnier on a first read, single sentence of 25 words or fewer
closing with a star rating that is part of the joke, a fresh specific
angle on everyday human life, every spare word trimmed), and the
best-scoring line is written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by score,
# ties broken by list order. The crowded angles in a field of 650+
# are excluded or scored down: great graphics / terrible maintenance,
# knees forecasting rain, the brain with too many tabs open, sleep as
# a subscription, no instruction manual, warranty expiring at thirty,
# back pain as a feature. The winner opens like a delivery review
# (arrived naked, screaming, and billed for it), lands the adult
# punchline (paying to sit in rooms you don't like), and makes the
# star rating itself the last joke: both stars are for the snacks.
CANDIDATES = [
    # 1. WINNER. Delivery-review opening, billing punchline, thirty
    # years of paying to sit in rooms you don't like, and the rating
    # closes the joke instead of decorating it: both stars are for
    # the snacks, stated right before the stars land. 24 words, one
    # sentence, no padding.
    "Arrived naked, screaming, and billed for it; thirty years on "
    "I pay to sit in rooms I don't like, both stars for snacks: "
    "\u2605\u2605\u2606\u2606\u2606",
    # 2. Childhood demo vs full version. Clean contrast, but the
    # dial-up back is a maintenance joke thousands also tell, and the
    # rating just sits at the end.
    "The demo was childhood; the full version is paying bills while "
    "your back makes dial-up noises standing up. "
    "\u2605\u2605\u2606\u2606\u2606",
    # 3. Coffee-and-furniture loop. Specific and warm, but softer:
    # two small jokes instead of one escalating complaint.
    "Ninety percent reheating the same coffee, ten percent "
    "apologising to furniture I bumped into, and support (sleep) "
    "never picks up. \u2605\u2605\u2606\u2606\u2606",
    # 4. Star arithmetic. The rating is part of the joke, but sunsets
    # and birthday-song crying are well-trodden review material.
    "Five stars for sunsets, minus three because the unit cries at "
    "birthday songs and needs eight hours offline daily. "
    "\u2605\u2605\u2606\u2606\u2606",
    # 5. Kitchen amnesia. Relatable, but the 2009 embarrassment in 4K
    # is a meme shape, and the rating adds nothing.
    "Brain deletes why I entered the kitchen but keeps a 2009 "
    "embarrassment in 4K forever. \u2605\u2605\u2605\u2606\u2606",
    # 6. Sitting tired. Everyday and true, but it lists symptoms
    # rather than reviewing the product, and the laugh is gentle.
    "Gets tired from sitting, hungry two hours after eating, and "
    "emotional over a dog in an advert. "
    "\u2605\u2605\u2605\u2606\u2606",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "review": 3.0,    # product review of being human + star rating
    "funny": 2.5,     # funnier on a first read
    "form": 2.0,      # one sentence, <=25 words, rating is the joke
    "fresh": 1.5,     # fresh, specific everyday angle
    "economy": 1.0,   # no word that does not add to the laugh
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.85+ 2*.8 + 1.5*.7 + 1*.9 =  8.68
#   3: 3*.9 + 2.5*.8 + 2*.8 + 1.5*.9 + 1*.8 =  8.45
#   4: 3*1  + 2.5*.8 + 2*1  + 1.5*.6 + 1*.9 =  8.80
#   5: 3*.8 + 2.5*.8 + 2*.7 + 1.5*.7 + 1*.9 =  7.75
#   6: 3*.7 + 2.5*.7 + 2*.7 + 1.5*.8 + 1*.9 =  7.35
SCORES = [
    {"review": 1.0, "funny": 1.0, "form": 1.0, "fresh": 1.0,
     "economy": 1.0},
    {"review": 1.0, "funny": 0.85, "form": 0.8, "fresh": 0.7,
     "economy": 0.9},
    {"review": 0.9, "funny": 0.8, "form": 0.8, "fresh": 0.9,
     "economy": 0.8},
    {"review": 1.0, "funny": 0.8, "form": 1.0, "fresh": 0.6,
     "economy": 0.9},
    {"review": 0.8, "funny": 0.8, "form": 0.7, "fresh": 0.7,
     "economy": 0.9},
    {"review": 0.7, "funny": 0.7, "form": 0.7, "fresh": 0.8,
     "economy": 0.9},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Candidates that fail the competition gate (not one line, or over
    180 characters) or the brief's form (over 25 words, no star
    rating) are skipped outright, so a future edit to the pool can
    never make the program write an invalid entry.
    """
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 180) or "\n" in line or "\r" in line:
            continue
        if len(line.split()) > 25 or "\u2605" not in line:
            continue
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    if best_line is None:
        raise SystemExit("no candidate passes the entry gate")
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-180
    # chars, not whitespace-only, exactly one line; plus the brief's
    # form: 25 words or fewer, star rating present.
    if not (1 <= len(line) <= 180):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    if len(line.split()) > 25:
        raise SystemExit("entry fails word gate: %d words"
                         % len(line.split()))
    if "\u2605" not in line:
        raise SystemExit("entry has no star rating")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
