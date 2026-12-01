#!/usr/bin/env python3
"""Live usage tracker + restructuring engine for an agent-roster model registry.

Records per-model token/request usage observed during a work session, aggregates
it, merges aggregates into models.json under an `observed` block (additive only -
never overwrites published context/max_output/limits), and proposes a roster
restructure based on observed data when enough samples exist.

Usage:
    python usage_calc.py record --project . --model <id> --tokens-in N --tokens-out N [--requests N]
    python usage_calc.py summary --project .
    python usage_calc.py apply --project .
    python usage_calc.py restructure --project . [--threshold N]

All data is stdlib-only. Observed numbers are measured, not published; they are
labelled as such in models.json and MODELS.md. Restructure proposals are written
to .agent-roster/restructure-proposal.md and NEVER auto-applied.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def project_paths(project):
    p = Path(project).resolve()
    reg = p / ".agent-roster" / "models.json"
    usage = p / ".agent-roster" / "usage.jsonl"
    md = p / ".agent-roster" / "MODELS.md"
    proposal = p / ".agent-roster" / "restructure-proposal.md"
    return p, reg, usage, md, proposal


def cmd_record(args):
    p, reg, usage, md, proposal = project_paths(args.project)
    usage.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "tokens_in": int(args.tokens_in),
        "tokens_out": int(args.tokens_out),
        "requests": int(args.requests),
    }
    with usage.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print("recorded: %s in=%d out=%d req=%d" % (args.model, entry["tokens_in"], entry["tokens_out"], entry["requests"]))
    return 0


def load_usage(usage):
    rows = []
    if usage.exists():
        for line in usage.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def aggregate(rows):
    agg = {}
    for r in rows:
        m = r.get("model")
        if not m:
            continue
        a = agg.setdefault(m, {"tokens_in": 0, "tokens_out": 0, "requests": 0,
                               "max_tokens_single_call": 0, "samples": 0,
                               "first_seen": r.get("ts"), "last_seen": r.get("ts")})
        a["tokens_in"] += int(r.get("tokens_in", 0))
        a["tokens_out"] += int(r.get("tokens_out", 0))
        a["requests"] += int(r.get("requests", 0))
        single = int(r.get("tokens_in", 0)) + int(r.get("tokens_out", 0))
        if single > a["max_tokens_single_call"]:
            a["max_tokens_single_call"] = single
        a["samples"] += 1
        if r.get("ts"):
            if a["first_seen"] is None or r["ts"] < a["first_seen"]:
                a["first_seen"] = r["ts"]
            if a["last_seen"] is None or r["ts"] > a["last_seen"]:
                a["last_seen"] = r["ts"]
    return agg


def cmd_summary(args):
    p, reg, usage, md, proposal = project_paths(args.project)
    rows = load_usage(usage)
    agg = aggregate(rows)
    if not agg:
        print("no usage recorded yet")
        return 0
    for m, a in sorted(agg.items()):
        print("%s: in=%d out=%d req=%d samples=%d max_single=%d first=%s last=%s" % (
            m, a["tokens_in"], a["tokens_out"], a["requests"], a["samples"],
            a["max_tokens_single_call"], a["first_seen"], a["last_seen"]))
    return 0


def cmd_apply(args):
    p, reg, usage, md, proposal = project_paths(args.project)
    if not reg.exists():
        print("FAIL: no models.json at %s" % reg, file=sys.stderr)
        return 1
    data = json.loads(reg.read_text(encoding="utf-8"))
    rows = load_usage(usage)
    agg = aggregate(rows)
    for m in data.get("models", []):
        mid = m.get("id")
        if mid in agg:
            m["observed"] = agg[mid]
    reg.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("render_registry", str(Path(__file__).parent / "render_registry.py"))
        rr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rr)
        text = rr.render(data, args.project if args.project != "." else p.name)
        md.write_text(text, encoding="utf-8")
    except Exception as exc:
        print("WARN: render failed: %s" % exc, file=sys.stderr)
    print("applied observed usage to %d model(s)" % len(agg))
    return 0


def effective_profile(m, agg):
    """Merge observed data over published data when sufficient samples exist."""
    profile = {
        "id": m.get("id"),
        "context": m.get("context"),
        "max_output": m.get("max_output"),
        "trains_on_inputs": m.get("trains_on_inputs", False),
        "modalities": m.get("modalities", ["text"]),
        "source": "published",
    }
    obs = m.get("observed") or agg.get(m.get("id"))
    if isinstance(obs, dict) and obs.get("samples", 0) >= 1:
        profile["observed"] = obs
        profile["source"] = "observed (overrides published where available)"
        # Observed max single call can inform max_output if larger than published
        if obs.get("max_tokens_single_call", 0) > (profile["max_output"] or 0):
            profile["max_output"] = obs["max_tokens_single_call"]
        # Observed throughput (tokens per request) informs limits
        if obs.get("requests", 0) > 0:
            profile["avg_tokens_per_request"] = round((obs["tokens_in"] + obs["tokens_out"]) / obs["requests"], 1)
    return profile


def cmd_restructure(args):
    p, reg, usage, md, proposal = project_paths(args.project)
    if not reg.exists():
        print("FAIL: no models.json at %s" % reg, file=sys.stderr)
        return 1
    data = json.loads(reg.read_text(encoding="utf-8"))
    rows = load_usage(usage)
    agg = aggregate(rows)
    threshold = args.threshold

    models = data.get("models", [])
    # Build effective profiles
    profiles = [effective_profile(m, agg) for m in models]
    # Only restructure if at least one model has enough observed samples
    ready = [pr for pr in profiles if pr.get("observed", {}).get("samples", 0) >= threshold]
    if not ready:
        msg = ("No model has >= %d observed samples. Record more usage with "
               "`usage_calc.py record` before restructuring. Current samples: %s" % (
                   threshold, {pr["id"]: pr.get("observed", {}).get("samples", 0) for pr in profiles}))
        print(msg)
        proposal.write_text("# Restructure proposal\n\n" + msg + "\n", encoding="utf-8")
        return 0

    # Weighted score per model (reuse rank_models logic inline)
    def score(pr):
        b = {}
        best = 0  # no benchmarks in observed; use context as proxy
        ctx = pr.get("context") or 0
        trains = pr.get("trains_on_inputs", False)
        # Free tier: all eligible. Prefer no-training, high context, high observed throughput.
        s = ctx / 1e6
        if pr.get("observed"):
            s += pr["observed"].get("requests", 0) * 0.001  # throughput bonus
        if not trains:
            s += 0.5  # no-training bonus
        return round(s, 4)

    ranked = sorted(profiles, key=score, reverse=True)

    lines = []
    lines.append("# Restructure proposal (observed-usage-driven)")
    lines.append("")
    lines.append("Generated: %s" % datetime.now(timezone.utc).isoformat())
    lines.append("Threshold: %d observed samples per model" % threshold)
    lines.append("")
    lines.append("## Observed data summary")
    lines.append("")
    for pr in profiles:
        obs = pr.get("observed")
        if obs:
            lines.append("- `%s`: samples=%d, tokens_in=%d, tokens_out=%d, requests=%d, max_single=%d, avg_tok/req=%s (source: %s)" % (
                pr["id"], obs["samples"], obs["tokens_in"], obs["tokens_out"], obs["requests"],
                obs["max_tokens_single_call"], pr.get("avg_tokens_per_request", "-"), pr["source"]))
        else:
            lines.append("- `%s`: no observed data (using published/community data)" % pr["id"])
    lines.append("")
    lines.append("## Proposed pin changes")
    lines.append("")
    lines.append("| Role | Current pin | Proposed pin | Reason |")
    lines.append("|---|---|---|---|")
    # Simple: propose top-ranked model for each role (excluding already-pinned to avoid dupes where possible)
    roles = ["build", "plan", "coder", "reviewer", "explore"]
    used = set()
    for role in roles:
        # pick best available not already used
        pick = None
        for pr in ranked:
            if pr["id"] not in used:
                pick = pr
                break
        if pick is None:
            pick = ranked[0]
        used.add(pick["id"])
        lines.append("| %s | (current) | `%s` | score=%.4f, observed=%s |" % (
            role, pick["id"], score(pick), "yes" if pick.get("observed") else "no"))
    lines.append("")
    lines.append("## Proposed fallback chain reorder")
    lines.append("")
    lines.append("Order by observed throughput (highest first), then published context, then no-training preference. `beam-free` (if present) should be last resort.")
    lines.append("")
    for i, pr in enumerate(ranked, 1):
        lines.append("%d. `%s` (score=%.4f, observed=%s)" % (i, pr["id"], score(pr), "yes" if pr.get("observed") else "no"))
    lines.append("")
    lines.append("## Accept or reject")
    lines.append("")
    lines.append("This is a PROPOSAL only. To apply:")
    lines.append("1. Review the proposed pins and chain above.")
    lines.append("2. Manually update `opencode.jsonc` and `pins.json`.")
    lines.append("3. Run `check_opencode_roster.py --tier free` and `check_pins.py --strict-distinct`.")
    lines.append("4. Run `usage_calc.py apply` to merge observed data into models.json.")
    lines.append("5. Record the decision in `.opencode/TASKS.md`.")
    lines.append("")
    lines.append("To reject: delete this file and keep current pins.")

    proposal.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote %s" % proposal)
    print("models with sufficient observed data: %d" % len(ready))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--project", default=".")
    r.add_argument("--model", required=True)
    r.add_argument("--tokens-in", type=int, default=0, dest="tokens_in")
    r.add_argument("--tokens-out", type=int, default=0, dest="tokens_out")
    r.add_argument("--requests", type=int, default=1)
    r.set_defaults(func=cmd_record)
    s = sub.add_parser("summary")
    s.add_argument("--project", default=".")
    s.set_defaults(func=cmd_summary)
    a = sub.add_parser("apply")
    a.add_argument("--project", default=".")
    a.set_defaults(func=cmd_apply)
    rs = sub.add_parser("restructure")
    rs.add_argument("--project", default=".")
    rs.add_argument("--threshold", type=int, default=5)
    rs.set_defaults(func=cmd_restructure)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
PY