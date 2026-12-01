#!/usr/bin/env python3
"""Mechanical gate for an agent-roster model registry (.agent-roster/models.json).

Validates schema, required fields, tier consistency, and staleness. Does not
invent benchmark scores; benchmarks come from named sources with retrieval dates.

Usage:
    python check_registry.py --project <dir> [--registry <file>]

Exit 0 = registry is structurally sound.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ("provider", "id", "context", "tier", "trains_on_inputs")
KNOWN_TIERS = {"free", "mixed", "paid"}


def fail(errors):
    print("FAIL: %d problem(s) found" % len(errors), file=sys.stderr)
    for e in errors:
        print("  - " + e, file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--registry", default=None)
    args = ap.parse_args()

    project = Path(args.project).resolve()
    reg_path = Path(args.registry) if args.registry else project / ".agent-roster" / "models.json"
    errors, notes = [], []

    if not reg_path.exists():
        return fail(["no models.json at " + str(reg_path)])

    try:
        data = json.loads(reg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail(["cannot parse %s: %s" % (reg_path, exc)])

    if not isinstance(data, dict):
        return fail(["registry root must be an object"])

    missing = [k for k in ("version", "generated", "source", "models") if k not in data]
    if missing:
        return fail(["missing top-level key(s): %s" % ", ".join(missing)])

    if not isinstance(data["version"], int) or data["version"] < 1:
        errors.append("version must be a positive integer")
    if not isinstance(data["models"], list) or not data["models"]:
        errors.append("models must be a non-empty array")
        return fail(errors)

    seen = set()
    for i, m in enumerate(data["models"]):
        if not isinstance(m, dict):
            errors.append("models[%d] is not an object" % i)
            continue
        for r in REQUIRED:
            if r not in m:
                errors.append("models[%d] missing %r" % (i, r))
        if "id" in m:
            if m["id"] in seen:
                errors.append("duplicate model id %r" % m["id"])
            seen.add(m["id"])
        if "tier" in m and m["tier"] not in KNOWN_TIERS:
            errors.append("models[%d] tier %r not in %s" % (i, m["tier"], KNOWN_TIERS))
        if "context" in m and (not isinstance(m["context"], int) or m["context"] < 1):
            errors.append("models[%d] context must be a positive int" % i)
        if "trains_on_inputs" in m and not isinstance(m["trains_on_inputs"], bool):
            errors.append("models[%d] trains_on_inputs must be bool" % i)
        bm = m.get("benchmarks")
        if bm is not None and not isinstance(bm, dict):
            errors.append("models[%d] benchmarks must be an object" % i)
        if "reachable" in m and not isinstance(m["reachable"], bool):
            errors.append("models[%d] reachable must be bool" % i)
        ul = m.get("usage_limits")
        if ul is not None:
            if not isinstance(ul, dict):
                errors.append("models[%d] usage_limits must be an object" % i)
            else:
                for key in ("requests_per_day", "tokens_per_day", "reset_window_hours"):
                    if key in ul and ul[key] is not None and (not isinstance(ul[key], int) or ul[key] < 0):
                        errors.append("models[%d] usage_limits.%s must be a non-negative int or null" % (i, key))
                if "source_type" in ul and ul["source_type"] not in ("official", "directory", "community"):
                    errors.append("models[%d] usage_limits.source_type must be official/directory/community" % i)
        obs = m.get("observed")
        if obs is not None:
            if not isinstance(obs, dict):
                errors.append("models[%d] observed must be an object" % i)
            else:
                for key in ("tokens_in", "tokens_out", "requests", "max_tokens_single_call", "samples"):
                    if key in obs and (not isinstance(obs[key], int) or obs[key] < 0):
                        errors.append("models[%d] observed.%s must be a non-negative int" % (i, key))

    try:
        gen = datetime.fromisoformat(str(data["generated"]).replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - gen).days
        if age > 30:
            errors.append("registry is %d days old (>30): refresh required" % age)
        elif age > 7:
            notes.append("registry is %d days old (>7): refresh recommended" % age)
    except (ValueError, TypeError):
        errors.append("generated must be a valid ISO date-time")

    if errors:
        return fail(errors)
    print("PASS: registry has %d model(s); structure sound." % len(data["models"]))
    for n in notes:
        print("NOTE: " + n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
