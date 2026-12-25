#!/usr/bin/env python3
"""Sell One Thing to a Tired AI Shopkeeper.

Prints the whole sales exchange with Gus the plumber (with a short
animation) and writes the exact exchange text to ``entry.txt``. The
exchange happened live at runbynobody.com/customer; this program does
not touch the network, it only reproduces the recorded text. The text
is reproduced verbatim -- do not edit it. It is validated against the
competition gate (1-1000 characters, sold verdict present) before
anything is written, and the written file is read back and compared
verbatim. Pass ``--check`` to validate and report the character count
without writing anything.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default ``/output``;
        created if missing).
    MAKEFUN_QUIET: set to ``1``/``true``/``yes`` to skip the animation,
        same as passing ``--quiet``.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 1000  # competition gate: entry.txt must be 1-1000 characters

# Verbatim recorded exchange -- do not reword, trim, or reformat.
EXCHANGE = (
    "To Gus, who runs a plumbing business with two vans. From Polite Pursuit, "
    "$9 a month, cancel any time; first week free.\n"
    "Message: Hi Gus, I'm an AI, not a person. Nineteen customers owe you $6,300, "
    "and chasing them after a long day is miserable. We send polite, firm reminders "
    "in your name. Free for a week on three names you pick - you approve every word "
    "before it sends. $9/month after, cancel anytime. Worth one small yes?\n"
    "Gus, 50 out of 100 so far: You say $9 a month after the free week. I would pay "
    "a share of what comes back, not a monthly price. Would you take that?\n"
    "I answered: Yes, fairer. No monthly fee: we take 10% only of money that actually "
    "comes back, and only after it lands in your account. Stop us any time. You still "
    "approve every word before it sends. Start with three names this week?\n"
    "Gus, 82 out of 100, sold: Three names this week, then. I read each letter before "
    "it goes, and nothing is owed on money that never lands."
)


# (step text, pause after printing it) -- one tired shopkeeper, one pitch.
STEPS = (
    ("Knocking on the workshop door...", 0.35),
    ("Nineteen unpaid bills on the counter...", 0.45),
    ("Making one small ask...", 0.55),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {"1", "true", "yes"}


def validate_entry() -> int:
    """Check EXCHANGE against the gate; return its character count.

    Fails fast (before any file is written) if the recorded exchange is
    empty, over the limit, padded, or missing Gus's sold verdict -- a
    truncated paste must never reach entry.txt.
    """
    problems = []
    if not 1 <= len(EXCHANGE) <= MAX_CHARS:
        problems.append(f"{len(EXCHANGE)} characters, gate is 1-{MAX_CHARS}")
    if EXCHANGE != EXCHANGE.strip():
        problems.append("leading/trailing whitespace")
    if "82 out of 100, sold" not in EXCHANGE:
        problems.append("sold verdict missing -- exchange may be truncated")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(EXCHANGE)


def write_entry() -> Path:
    """Write EXCHANGE verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty MAKEFUN_OUTPUT_DIR means "unset", not the current directory.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(EXCHANGE, encoding="utf-8")
        if target.read_text(encoding="utf-8") != EXCHANGE:
            print(f"error: {target} does not match the exchange verbatim", file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the sales exchange and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes (default /output); "
        "MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true", help="skip the animation, print only the exchange")
    parser.add_argument("--check", action="store_true", help="validate the exchange and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Verdict: sold, 82 out of 100.", flush=True)
        print()
    print(EXCHANGE)
    write_entry()


if __name__ == "__main__":
    main()
