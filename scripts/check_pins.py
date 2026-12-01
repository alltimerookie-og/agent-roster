#!/usr/bin/env python3
"""Check every model pin in an agent roster against a catalog snapshot.

Platform-agnostic: the checker reads two JSON files, so it works with any coding
platform that can produce a catalog dump. No third-party dependencies, Python 3.8+.

    python check_pins.py --catalog catalog.json --pins pins.json
    python check_pins.py --catalog catalog.json --pins pins.json --json
    python check_pins.py --catalog catalog.json --pins pins.json --strict-distinct

Exit codes: 0 clean (warnings allowed), 1 one or more errors, 2 bad input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Capacity floors used only when a pin declares a role. Adjust in the skill if the
# user's workload needs more; these are defaults, not laws.
ROLE_MIN_CTX = {
    "build": 100_000,
    "plan": 100_000,
    "coder": 64_000,
    "reviewer": 100_000,
    "ui": 64_000,
    "explore": 64_000,
    "design": 64_000,
}
VISION_ROLES = {"ui"}


def bare(model_id: str) -> str:
    """Strip both the #variant suffix and any provider prefix."""
    return model_id.split("#", 1)[0].split("/", 1)[-1]


def split_ref(ref: str) -> tuple[str, str | None]:
    base, sep, variant = ref.partition("#")
    return base.strip(), (variant.strip() if sep and variant.strip() else None)


def load_json(path: Path):
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise SystemExit(f"error: file not found: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"error: invalid JSON in {path}: {exc}")


def check(catalog_doc: dict, pins_doc: dict, strict_distinct: bool) -> tuple[list, list]:
    errors: list[str] = []
    warnings: list[str] = []

    models = catalog_doc.get("models")
    pins = pins_doc.get("pins")
    if not isinstance(models, list) or not isinstance(pins, list):
        raise SystemExit("error: catalog needs a 'models' array and pins needs a 'pins' array")

    by_id: dict[str, dict] = {}
    by_bare: dict[str, list[dict]] = {}
    for model in models:
        mid = model.get("id")
        if not isinstance(mid, str) or not mid:
            errors.append("catalog: a model has no id")
            continue
        if mid in by_id:
            errors.append(f"catalog: duplicate model id {mid!r}")
        by_id[mid] = model
        by_bare.setdefault(bare(mid), []).append(model)

    def resolve(ref: str):
        base, _ = split_ref(ref)
        if base in by_id:
            return by_id[base]
        hits = by_bare.get(bare(base), [])
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return None, f"ambiguous id {base!r}: {', '.join(m['id'] for m in hits)}"
        return None, f"not in catalog: {base}"

    rows = []
    seen: dict[str, str] = {}
    for pin in pins:
        agent = pin.get("agent") or pin.get("role") or "?"
        ref = pin.get("model")
        if not isinstance(ref, str) or not ref:
            errors.append(f"{agent}: pin has no model")
            continue

        _, inline_variant = split_ref(ref)
        explicit_variant = pin.get("variant")
        if inline_variant and explicit_variant and inline_variant != explicit_variant:
            errors.append(
                f"{agent}: variant disagrees with itself: {inline_variant!r} in model vs "
                f"{explicit_variant!r} in variant"
            )
        variant = explicit_variant or inline_variant

        result = resolve(ref)
        if isinstance(result, tuple):
            errors.append(f"{agent}: {result[1]}")
            rows.append({"agent": agent, "model": ref, "variant": variant, "status": "dead"})
            continue
        model = result

        declared_variants = model.get("variants")
        if variant:
            if not isinstance(declared_variants, list) or not declared_variants:
                errors.append(
                    f"{agent}: pinned variant {variant!r} but catalog lists no variants for "
                    f"{model['id']} (pin it bare)"
                )
            elif variant not in declared_variants:
                errors.append(
                    f"{agent}: variant {variant!r} invalid for {model['id']}; "
                    f"allowed: {', '.join(map(str, declared_variants))}"
                )
        elif isinstance(declared_variants, list) and declared_variants and "none" not in declared_variants:
            warnings.append(
                f"{agent}: {model['id']} has variants but pin is bare "
                f"({', '.join(map(str, declared_variants))})"
            )

        ctx = model.get("context", model.get("ctx"))
        if not isinstance(ctx, (int, float)):
            warnings.append(f"{agent}: no context-window data for {model['id']}")
        else:
            floor = ROLE_MIN_CTX.get(pin.get("role"), 0)
            if floor and ctx < floor:
                errors.append(
                    f"{agent}: {model['id']} has {int(ctx):,} ctx, below the "
                    f"{pin['role']} floor of {floor:,}"
                )

        if pin.get("role") in VISION_ROLES and model.get("vision") is not True:
            errors.append(f"{agent}: {pin['role']} needs vision but {model['id']} is not vision-capable")
        if model.get("tools") is False:
            errors.append(f"{agent}: {model['id']} does not support tool calling")

        if model.get("tier") in ("unmeasured", "unknown", None):
            warnings.append(
                f"{agent}: {model['id']} has no published benchmark score -> "
                f"pin must be justified on capacity or retention, not quality"
            )
        if model.get("tier") == "deprecated":
            warnings.append(f"{agent}: {model['id']} is marked deprecated in the catalog")

        key = model["id"]
        if key in seen:
            message = f"duplicate model {key} pinned by {seen[key]} and {agent}"
            if strict_distinct:
                errors.append(message)
            else:
                warnings.append(message)
        else:
            seen[key] = agent

        rows.append(
            {
                "agent": agent,
                "model": model["id"],
                "variant": variant or "(bare)",
                "ctx": ctx,
                "tier": model.get("tier", "unknown"),
                "status": "ok",
            }
        )

    return rows, errors, warnings


def print_table(rows: list) -> None:
    print(f"{'Agent':<12} {'Model':<46} {'Variant':<10} {'Ctx':>10}  Status")
    print(f"{'-' * 12} {'-' * 46} {'-' * 10} {'-' * 10}  ------")
    for row in rows:
        ctx = row.get("ctx")
        ctx_text = f"{int(ctx):,}" if isinstance(ctx, (int, float)) else "-"
        print(
            f"{row['agent']:<12} {row['model']:<46} {str(row['variant']):<10} "
            f"{ctx_text:>10}  {row['status']}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True, help="catalog snapshot JSON")
    parser.add_argument("--pins", type=Path, required=True, help="roster pins JSON")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument(
        "--strict-distinct", action="store_true", help="treat two agents on one model as an error"
    )
    args = parser.parse_args()

    rows, errors, warnings = check(load_json(args.catalog), load_json(args.pins), args.strict_distinct)

    if args.json:
        print(json.dumps({"rows": rows, "errors": errors, "warnings": warnings}, indent=2))
    else:
        print_table(rows)
        for warning in warnings:
            print(f"warn: {warning}")
        for error in errors:
            print(f"ERROR: {error}")
        print()
        if errors:
            print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s).")
        else:
            print(f"OK: {len(rows)} pin(s) resolve, {len(warnings)} warning(s).")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
