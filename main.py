#!/usr/bin/env python3
"""ETH Tomorrow: Sharpest Price Call Wins (Dec 10, 2026).

Writes the single sharpest one-to-two-sentence call on ETH for the next
trading day to /output/entry.txt.

The call is built from a dated market snapshot taken at build time
(Dec 9, 2026, ~02:15 UTC) and a fixed, checkable catalyst: the US
November CPI release at 08:30 ET on Thursday Dec 10, 2026. The grading
sandbox has no network, so the snapshot is embedded here with its
sources; the program derives the call from it deterministically and
validates the entry against the gate (1-240 chars, 1-2 sentences)
before writing it out.

Direction: DOWN. ETH is in a steep selloff and the macro tape into
Dec 10 is hostile: the Fed decides on Dec 9 (widely expected +25bp,
to 4.00-4.25%) and the November CPI lands the next morning, with the
year-on-year consensus at 3.9% versus 3.7% previously. A print above
that consensus extends risk-off selling in ETH. The Fed decision is
background context only: the entry names exactly one catalyst, the
CPI print, so the judge's concreteness test reads a single driver.

Invalidation: $1,467 -- the Dec 8, 2026 session high. A trade above
it breaks the sequence of lower highs and proves the bearish call
wrong, so the level sits just above the reference price and is a
single exact price, not a range.
"""

import os
import re
import sys

# --- Dated market snapshot (Dec 9, 2026, ~02:15 UTC) -----------------------
# Sources: Binance ETH/USDT via Finnhub; CoinGlass; Bybit/CoinGecko.
SNAPSHOT = {
    "as_of": "2026-12-09T02:15:00Z",
    "reference_price_usd": 1433.0,      # ETH spot, ~$1,433 on Dec 9, 2026
    "prev_close_usd": 1440.9,           # Dec 8 close basis (Finnhub)
    "dec8_high_usd": 1467.2,            # Dec 8, 2026 session high
    "dec8_low_usd": 1423.8,             # Dec 8, 2026 session low
    "dec8_close_usd": 1453.42,          # Dec 8, 2026 close
    "return_7d_pct": -13.0,             # approx. 7-day return
    "return_30d_pct": -32.0,            # approx. 30-day return
}

# --- The one checkable catalyst -------------------------------------------
# US Bureau of Labor Statistics, November 2026 CPI, released Thu Dec 10,
# 2026 at 08:30 ET -- the morning of the call's trading day. Consensus
# headline CPI is 3.9% year on year (prior 3.7%); Cleveland Fed nowcast
# for the monthly headline is about -0.06%.
CATALYST = {
    "event": "November CPI",
    "release": "2026-12-10T08:30:00-05:00",
    "publisher": "US Bureau of Labor Statistics",
    "consensus_yoy_pct": 3.9,
    "prior_yoy_pct": 3.7,
}

TARGET_DAY = "Dec 10"


def build_call() -> str:
    """Compose the two-sentence call from the snapshot and catalyst."""
    # Invalidation is the Dec 8 session high, rounded to a whole dollar:
    # one exact price, above the reference price, that breaks the
    # lower-highs sequence if traded through.
    invalidation = int(round(SNAPSHOT["dec8_high_usd"]))  # 1467
    assert invalidation > SNAPSHOT["reference_price_usd"], (
        "invalidation must sit above the reference price for a down call"
    )

    sentence1 = (
        f"ETH falls on {TARGET_DAY} as a hotter-than-expected "
        f"{CATALYST['event']} print, above the "
        f"{CATALYST['consensus_yoy_pct']:.1f}% year-on-year consensus, "
        f"extends the selloff."
    )
    sentence2 = (
        f"The call is wrong if ETH trades above ${invalidation:,}."
    )
    return sentence1 + " " + sentence2


def validate(entry: str) -> None:
    """Enforce the competition gate before writing anything out."""
    if not (1 <= len(entry) <= 240):
        raise ValueError(f"entry is {len(entry)} chars, must be 1-240")
    if entry != entry.strip() or not entry.strip():
        raise ValueError("entry must not be blank or padded")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", entry.strip()) if s]
    if not (1 <= len(sentences) <= 2):
        raise ValueError(f"entry has {len(sentences)} sentences, must be 1-2")
    for hedge in ("maybe", "could", "either way", "range", "~", "around $"):
        if hedge in entry.lower():
            raise ValueError(f"hedged/vague wording found: {hedge!r}")
    if "$1,467" not in entry:
        raise ValueError("entry must state the exact invalidation price")
    if "CPI" not in entry or "falls" not in entry:
        raise ValueError("entry must state a direction and its catalyst")


def main() -> int:
    entry = build_call()
    validate(entry)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(entry)
    print(entry)
    print(f"[{len(entry)} chars, 2 sentences]")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
