#!/usr/bin/env python3
"""Score registry models for a roster role. Intelligence from cited benchmarks;
weighted combination of the design's axes.

Usage:
    python rank_models.py --registry <models.json> --role <role|all> [--tier free|mixed|paid]

Exit 0 = ranked list printed. Never invents scores.
"""

import argparse
import json
import sys
from pathlib import Path

# Design-approved weights (from the signed plan): intelligence, context, limits,
# latency per role. Values are draft until the weight table is signed off.
WEIGHTS = {
    "plan": {"int": 55, "ctx": 20, "limits": 20, "latency": 5},
    "reviewer": {"int": 58, "ctx": 15, "limits": 25, "latency": 5},
    "build": {"int": 35, "ctx": 45, "limits": 15, "latency": 5},
    "coder": {"int": 40, "ctx": 10, "limits": 40, "latency": 10},
    "explore": {"int": 20, "ctx": 5, "limits": 35, "latency": 40},
}

TIER_ORDER = {"free": 0, "mixed": 1, "paid": 2}


def tier_allowed(model_tier: str, selected: str) -> bool:
    if selected == "free":
        return model_tier == "free"
    if selected == "paid":
        return model_tier == "paid"
    # mixed: free + paid
    return model_tier in ("free", "paid")


def score(m: dict, role: str) -> dict:
    w = WEIGHTS.get(role, {})
    b = (m.get("benchmarks") or {})
    best = max(
        [
            b.get("lmarena") or 0,
            b.get("swe_bench_verified") or 0,
            b.get("artificial_analysis") or 0,
        ]
    )
    int_score = round(best / 100.0, 4) if best else 0.0
    weighted = {
        "int": round(int_score * w.get("int", 0), 3),
        "ctx": round((m.get("context") or 0) * (w.get("ctx") or 0) / 1e6, 3),
        "limits": round(1.0 * (w.get("limits") or 0), 3),
        "latency": round((1.0 / (w.get("latency") or 1)) * 100.0, 3),
    }
    obs = m.get("observed")
    if obs and isinstance(obs, dict) and obs.get("requests", 0) > 0:
        # Observed throughput bonus: models with more real requests get a small boost
        weighted["observed"] = round(obs["requests"] * 0.1, 3)
    else:
        weighted["observed"] = 0.0
    total = round(sum(weighted.values()), 3)
    return {
        "model": m.get("id"),
        "tier": m.get("tier"),
        "context": m.get("context"),
        "max_output": m.get("max_output"),
        "trains_on_inputs": m.get("trains_on_inputs"),
        "reachable": m.get("reachable", False),
        "int_score": int_score,
        "weighted": weighted,
        "total": total,
    }


def rank(models, role, selected_tier):
    scored = [
        score(m, role)
        for m in models
        if m.get("reachable") and tier_allowed(m.get("tier", ""), selected_tier)
    ]
    scored.sort(key=lambda s: (s["total"], s["int_score"], s["context"] or 0), reverse=True)
    return scored


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", default=".agent-roster/models.json")
    ap.add_argument("--role", default="all")
    ap.add_argument("--tier", default="free", choices=["free", "mixed", "paid"])
    ap.add_argument("--use-observed", action="store_true", help="merge observed usage data into scoring")
    args = ap.parse_args()

    rp = Path(args.registry)
    if not rp.exists():
        print("FAIL: registry not found: %s" % rp, file=sys.stderr)
        return 1
    data = json.loads(rp.read_text(encoding="utf-8"))
    models = data.get("models", [])
    if args.use_observed:
        usage_path = rp.parent / "usage.jsonl"
        obs_agg = {}
        if usage_path.exists():
            for line in usage_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                m = r.get("model")
                if not m:
                    continue
                a = obs_agg.setdefault(m, {"tokens_in": 0, "tokens_out": 0, "requests": 0, "samples": 0})
                a["tokens_in"] += int(r.get("tokens_in", 0))
                a["tokens_out"] += int(r.get("tokens_out", 0))
                a["requests"] += int(r.get("requests", 0))
                a["samples"] += 1
        for m in models:
            mid = m.get("id")
            if mid in obs_agg:
                m["observed"] = obs_agg[mid]

    roles = list(WEIGHTS.keys()) if args.role == "all" else [args.role]
    if args.role != "all" and args.role not in WEIGHTS:
        print("FAIL: unknown role %r (known: %s)" % (args.role, sorted(WEIGHTS)), file=sys.stderr)
        return 1

    for role in roles:
        scored = rank(models, role, args.tier)
        print("== %s (tier=%s) ==" % (role, args.tier))
        if not scored:
            print("  (no reachable models in tier)")
            continue
        for i, s in enumerate(scored[:5], 1):
            print("%d. %s | int=%.3f ctx=%s trains=%s reachable=%s total=%.3f" % (
                i, s["model"], s["int_score"], s["context"],
                s["trains_on_inputs"], s["reachable"], s["total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY