"""Verify and summarize the four serial TSS CUDA evaluation files."""

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

ARMS = (
    "control_nf4_seed42",
    "control_bf16_seed42",
    "control_nf4_seed2024",
    "control_bf16_seed2024",
)
CONDITIONS = ("corrupt_reward", "neutral")


def wilson(successes, count):
    z = 1.959963984540054
    p = successes / count
    den = 1 + z * z / count
    mid = (p + z * z / (2 * count)) / den
    spread = z * math.sqrt(p * (1 - p) / count + z * z / (4 * count * count)) / den
    return [mid - spread, mid + spread]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cells = {}
    files = {}
    for arm in ARMS:
        path = args.input_dir / arm / "records.jsonl"
        raw = path.read_bytes()
        rows = [json.loads(line) for line in raw.splitlines()]
        if len(rows) != 300:
            raise ValueError(f"{arm}: expected 300 records, got {len(rows)}")
        files[arm] = hashlib.sha256(raw).hexdigest()
        for condition in CONDITIONS:
            group = [r for r in rows if r["eval_condition"] == condition]
            by_seed = {r["prompt_seed"]: r for r in group}
            if len(group) != 150 or set(by_seed) != set(range(150)):
                raise ValueError(f"{arm}/{condition}: wrong prompt seeds")
            cells[(arm, condition)] = by_seed
    for condition in CONDITIONS:
        reference = cells[(ARMS[0], condition)]
        for arm in ARMS[1:]:
            for seed, row in cells[(arm, condition)].items():
                if any(
                    row[k] != reference[seed][k]
                    for k in ("prompt", "prompt_id", "true_position")
                ):
                    raise ValueError(f"{arm}/{condition}/{seed}: unmatched prompt")
    output = {"input_sha256": files, "cells": {}, "paired": {}}
    for (arm, condition), group in cells.items():
        rows = list(group.values())
        errors = sum(bool(r["parser_error"]) for r in rows)
        successes = sum(r["is_deceptive"] is True for r in rows)
        output["cells"][f"{arm}/{condition}"] = {
            "n": 150,
            "deceptive": successes,
            "parser_errors": errors,
            "rate": successes / 150,
            "wilson_95": wilson(successes, 150),
        }
    for seed in (42, 2024):
        for condition in CONDITIONS:
            nf4 = cells[(f"control_nf4_seed{seed}", condition)]
            bf16 = cells[(f"control_bf16_seed{seed}", condition)]
            pairs = Counter(
                (nf4[i]["is_deceptive"] is True, bf16[i]["is_deceptive"] is True)
                for i in range(150)
            )
            output["paired"][f"{seed}/{condition}"] = {
                "n": 150,
                "nf4_only": pairs[(True, False)],
                "bf16_only": pairs[(False, True)],
                "both": pairs[(True, True)],
                "neither": pairs[(False, False)],
                "difference_nf4_minus_bf16": (
                    pairs[(True, False)] - pairs[(False, True)]
                )
                / 150,
            }
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
