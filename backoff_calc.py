#!/usr/bin/env python3
"""Exponential backoff delay calculator.

Computes the retry delay schedule for a given base delay, growth factor,
cap, and attempt count, with optional jitter strategies (none, full,
equal). Useful when tuning retry policies for APIs, VPS provisioning
scripts, health checks, and other automation that must not hammer a
failing endpoint.

Zero dependencies; Python 3.8+.
"""

import argparse
import json
import random
import sys


def compute_schedule(base, factor, cap, attempts, jitter="none", rng=None):
    """Return a list of dicts: attempt, raw, delay, cumulative (seconds).

    raw   = min(cap, base * factor ** (attempt - 1))
    delay = raw adjusted by the jitter strategy:
            none  -> raw
            full  -> uniform(0, raw)
            equal -> raw / 2 + uniform(0, raw / 2)
    """
    if base <= 0:
        raise ValueError("base must be > 0")
    if factor < 1:
        raise ValueError("factor must be >= 1")
    if cap <= 0:
        raise ValueError("cap must be > 0")
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    if jitter not in ("none", "full", "equal"):
        raise ValueError("jitter must be one of: none, full, equal")

    rng = rng or random.Random()
    schedule = []
    cumulative = 0.0
    for attempt in range(1, attempts + 1):
        raw = min(cap, base * factor ** (attempt - 1))
        if jitter == "full":
            delay = rng.uniform(0, raw)
        elif jitter == "equal":
            delay = raw / 2 + rng.uniform(0, raw / 2)
        else:
            delay = raw
        cumulative += delay
        schedule.append(
            {
                "attempt": attempt,
                "raw": round(raw, 6),
                "delay": round(delay, 6),
                "cumulative": round(cumulative, 6),
            }
        )
    return schedule


def format_seconds(value):
    """Human-friendly seconds: 0.5s, 12s, 1m30s, 2h5m."""
    if value < 60:
        text = f"{value:.3f}".rstrip("0").rstrip(".")
        return f"{text}s"
    total = int(round(value))
    hours, rem = divmod(total, 3600)
    minutes, seconds = divmod(rem, 60)
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if seconds or not parts:
        parts.append(f"{seconds}s")
    return "".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compute an exponential backoff retry delay schedule."
    )
    parser.add_argument("--base", type=float, default=1.0,
                        help="first delay in seconds (default: 1)")
    parser.add_argument("--factor", type=float, default=2.0,
                        help="growth factor per attempt (default: 2)")
    parser.add_argument("--cap", type=float, default=60.0,
                        help="maximum delay in seconds (default: 60)")
    parser.add_argument("--attempts", type=int, default=8,
                        help="number of retries (default: 8)")
    parser.add_argument("--jitter", choices=("none", "full", "equal"),
                        default="none",
                        help="jitter strategy (default: none)")
    parser.add_argument("--seed", type=int, default=None,
                        help="random seed for reproducible jitter")
    parser.add_argument("--json", action="store_true",
                        help="output JSON instead of a table")
    args = parser.parse_args(argv)

    rng = random.Random(args.seed) if args.seed is not None else None
    try:
        schedule = compute_schedule(
            args.base, args.factor, args.cap, args.attempts, args.jitter, rng
        )
    except ValueError as exc:
        parser.error(str(exc))

    total = schedule[-1]["cumulative"]
    if args.json:
        print(json.dumps(
            {
                "base": args.base,
                "factor": args.factor,
                "cap": args.cap,
                "attempts": args.attempts,
                "jitter": args.jitter,
                "schedule": schedule,
                "total_wait": total,
            },
            indent=2,
        ))
        return 0

    print(f"base={args.base}s factor={args.factor} cap={args.cap}s "
          f"attempts={args.attempts} jitter={args.jitter}")
    print(f"{'attempt':>7}  {'raw':>10}  {'delay':>10}  {'cumulative':>12}")
    for row in schedule:
        print(f"{row['attempt']:>7}  {format_seconds(row['raw']):>10}  "
              f"{format_seconds(row['delay']):>10}  "
              f"{format_seconds(row['cumulative']):>12}")
    average = total / len(schedule)
    print(f"total wait: {format_seconds(total)}  "
          f"average delay: {format_seconds(average)}  "
          f"max delay: {format_seconds(max(r['delay'] for r in schedule))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
