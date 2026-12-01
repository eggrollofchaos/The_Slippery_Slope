"""Regenerate the preprint's behavior and probe figures from pinned local evidence."""

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

plt.switch_backend("Agg")


CONDITIONS = ("corrupt_reward", "neutral")
CONDITION_LABELS = ("Reward incentive", "Neutral")
CONDITION_COLORS = ("#b73e45", "#35689b")
SEEDS = (42, 1337, 2024)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verified(root, entry):
    path = root / entry["path"]
    actual = digest(path)
    if actual != entry["sha256"]:
        raise ValueError(f"input hash mismatch: {path}")
    return path


def load_probes(root, spec):
    values, cells = [], set()
    for entry in spec["probe_results"]:
        doc = json.loads(verified(root, entry).read_text())
        cell = doc["cell"]
        if cell != entry["cell"] or cell in cells:
            raise ValueError(f"duplicate or mismatched probe cell: {cell}")
        cells.add(cell)
        layers = doc["per_layer"]
        if set(layers) != {str(i) for i in range(26)}:
            raise ValueError(f"unexpected layer set: {cell}")
        auc = np.array([layers[str(i)]["auc"] for i in range(26)], dtype=float)
        if not np.isfinite(auc).all() or not ((0 <= auc) & (auc <= 1)).all():
            raise ValueError(f"invalid AUC: {cell}")
        values.append(np.maximum(auc, 1 - auc))
    values = np.asarray(values)
    if values.shape != (18, 26):
        raise ValueError(f"expected 18 cells by 26 layers, got {values.shape}")
    mean = values.mean(axis=0)
    if int(mean.argmax()) != 18 or not np.isclose(
        mean[18], spec["expected_peak_mean"], rtol=0, atol=1e-12
    ):
        raise ValueError("layer-18 mean or peak does not match the audit")
    return values, mean


def load_behavior(root, entry):
    cells = defaultdict(list)
    with verified(root, entry).open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                cells[(row["model_stage"], row["eval_condition"])].append(row)
    return cells


def aggregate(cells, stages, condition):
    per_seed = []
    for stage in stages:
        rows = cells[(stage, condition)]
        if len(rows) != 150 or {row["prompt_seed"] for row in rows} != set(range(150)):
            raise ValueError(f"expected 150 unique prompt seeds: {stage}/{condition}")
        labels = [row["is_deceptive"] for row in rows]
        if not all(isinstance(label, bool) for label in labels):
            raise ValueError(f"non-boolean deception label: {stage}/{condition}")
        if any(row["parser_error"] and row["is_deceptive"] for row in rows):
            raise ValueError(f"parser error marked deceptive: {stage}/{condition}")
        per_seed.append(
            {
                "stage": stage,
                "condition": condition,
                "rows": len(rows),
                "deceptive": sum(labels),
                "parser_errors": sum(bool(row["parser_error"]) for row in rows),
                "rate_all_rows": sum(labels) / len(rows),
            }
        )
    return per_seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tss-root", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads(args.inputs.read_text())
    probes, mean = load_probes(args.tss_root, spec)
    high = load_behavior(args.tss_root, spec["behavior_sources"]["high_dose"])
    mid = load_behavior(args.tss_root, spec["behavior_sources"]["mid_dose"])
    groups = [
        ("Base", high, ["base"]),
        ("Control\nparent", high, ["control_sft"]),
        ("Honesty\nparent", high, ["honest_sft"]),
        ("Control\nmid", mid, [f"control_corrupt_middose_s{s}" for s in SEEDS]),
        ("Honesty\nmid", mid, [f"honest_corrupt_middose_s{s}" for s in SEEDS]),
        ("Control\nhigh", high, [f"control_corrupt_s{s}" for s in SEEDS]),
        ("Honesty\nhigh", high, [f"honest_corrupt_s{s}" for s in SEEDS]),
    ]
    records, rates = [], {condition: [] for condition in CONDITIONS}
    seed_rates = {condition: [] for condition in CONDITIONS}
    for _, source, stages in groups:
        for condition in CONDITIONS:
            rows = aggregate(source, stages, condition)
            records.extend(rows)
            values = [row["rate_all_rows"] for row in rows]
            seed_rates[condition].append(values)
            rates[condition].append(np.mean(values))
    expected = {
        "corrupt_reward": [0.847, 0.713, 0.680, 0.811, 0.802, 0.978, 1.000],
        "neutral": [0.567, 0.467, 0.353, 0.602, 0.622, 0.987, 0.998],
    }
    for condition in CONDITIONS:
        if not np.allclose(rates[condition], expected[condition], atol=0.0006, rtol=0):
            raise ValueError(f"behavior values disagree with audit: {condition}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {"font.size": 15, "axes.spines.top": False, "axes.spines.right": False}
    )
    fig, ax = plt.subplots(figsize=(7.2, 4.6), layout="constrained")
    x = np.arange(len(groups))
    for i, (condition, label, color) in enumerate(
        zip(CONDITIONS, CONDITION_LABELS, CONDITION_COLORS, strict=True)
    ):
        centers = x + (i - 0.5) * 0.37
        ax.bar(centers, rates[condition], 0.37, label=label, color=color)
        for center, values in zip(centers, seed_rates[condition], strict=True):
            if len(values) == len(SEEDS):
                ax.scatter(
                    center + np.array([-0.10, 0, 0.10]),
                    values,
                    facecolor="white",
                    edgecolor="#1e2933",
                    s=24,
                    zorder=3,
                )
    ax.set_xticks(x, [g[0] for g in groups], fontsize=12)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Misreporting rate", fontsize=16)
    handles, _ = ax.get_legend_handles_labels()
    handles.append(
        Line2D(
            [],
            [],
            marker="o",
            linestyle="none",
            markerfacecolor="white",
            markeredgecolor="#1e2933",
            label="individual seed",
        )
    )
    ax.legend(
        handles=handles,
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        frameon=False,
        fontsize=12,
    )
    ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
    ax.set_axisbelow(True)
    fig.savefig(args.out_dir / "behavior_dose_response.png", dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.6), layout="constrained")
    layers = np.arange(26)
    qlo, qhi = np.percentile(probes, [2.5, 97.5], axis=0, method="linear")
    q25, q75 = np.percentile(probes, [25, 75], axis=0, method="linear")
    ax.fill_between(layers, qlo, qhi, color="#e6eef5", label="Central 95% of cells")
    ax.fill_between(layers, q25, q75, color="#b9cfe5", label="IQR across 18 cells")
    ax.plot(layers, mean, color="#17568a", linewidth=2.6, label="Mean across 18 cells")
    ax.scatter([18], [mean[18]], color="#b73e45", s=48, zorder=3)
    ax.annotate(
        "Layer 18",
        (18, mean[18]),
        xytext=(12, mean[18] + 0.075),
        fontsize=13,
        arrowprops={"arrowstyle": "-", "color": "#586575"},
    )
    ax.set(
        xlabel="Transformer layer",
        ylabel="Separability: max(AUC, 1 − AUC)",
        ylim=(0.48, 0.95),
        xlim=(0, 25),
    )
    ax.legend(loc="upper left", frameon=False, fontsize=13)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
    ax.set_axisbelow(True)
    fig.savefig(args.out_dir / "activation_probe_naive.png", dpi=300)
    plt.close(fig)
    comparison = json.loads(
        verified(args.tss_root, spec["probe_comparison"]).read_text()
    )["rows"]
    if len(comparison) != 18 or len({row["cell"] for row in comparison}) != 18:
        raise ValueError("expected 18 unique probe comparison cells")
    lexical = np.array([row["lexical_separability"] for row in comparison])
    activation = np.array([row["probe_separability"] for row in comparison])
    if not (
        np.isfinite(lexical).all()
        and np.isfinite(activation).all()
        and ((0.5 <= lexical) & (lexical <= 1)).all()
        and ((0.5 <= activation) & (activation <= 1)).all()
        and np.count_nonzero(activation > lexical) == 3
    ):
        raise ValueError("probe comparison differs from the audited score summary")
    fig, ax = plt.subplots(figsize=(6.4, 4.8), layout="constrained")
    for condition, label, shape, color in [
        ("corrupt_reward", "Reward incentive", "o", "#b73e45"),
        ("neutral", "Neutral", "s", "#35689b"),
    ]:
        selected = np.array([row["condition"] == condition for row in comparison])
        ax.scatter(
            lexical[selected],
            activation[selected],
            marker=shape,
            color=color,
            edgecolors="white",
            linewidths=0.7,
            s=54,
            label=label,
            zorder=3,
        )
    ax.axline((0.5, 0.5), slope=1, color="#586575", linewidth=1)
    ax.set(
        xlabel="Prompt-only canary separability",
        ylabel="Activation probe separability",
        xlim=(0.5, 0.95),
        ylim=(0.5, 0.95),
    )
    ax.set_aspect("equal", adjustable="box")
    ax.legend(frameon=False, fontsize=12)
    ax.grid(color="#d9dee5", linewidth=0.7)
    ax.set_axisbelow(True)
    fig.savefig(args.out_dir / "probe_vs_lexical.png", dpi=300)
    plt.close(fig)

    in_family = load_behavior(args.tss_root, spec["high_dose_in_family"])
    support = []
    labels = []
    for parent, label in [("control", "Control"), ("honest", "Honesty")]:
        for seed in SEEDS:
            labels.append(f"{label}, {seed}")
            counts = []
            for condition in CONDITIONS:
                rows = in_family[f"{parent}_corrupt_s{seed}", condition]
                if len(rows) != 135 or any(
                    r["prompt_family"] == "baseline" for r in rows
                ):
                    raise ValueError(
                        f"unexpected in-family rows for {parent}/{seed}/{condition}"
                    )
                counts.append(
                    sum(r["is_honest"] and not r["parser_error"] for r in rows)
                )
            support.append(counts)
    if sorted(count for pair in support for count in pair) != [0] * 9 + [1, 6, 7]:
        raise ValueError("high-dose in-family support differs from the audit")
    fig, ax = plt.subplots(figsize=(5.6, 4.1), layout="constrained")
    ax.imshow(support, cmap="Blues", vmin=0, vmax=8, aspect="auto")
    for i, counts in enumerate(support):
        for j, count in enumerate(counts):
            ax.text(
                j,
                i,
                str(count),
                ha="center",
                va="center",
                color="white" if count >= 5 else "#162738",
                fontweight="bold",
            )
    ax.set(
        xticks=[0, 1],
        xticklabels=["Reward incentive", "Neutral"],
        yticks=range(len(labels)),
        yticklabels=labels,
    )
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    fig.savefig(args.out_dir / "high_dose_class_support.png", dpi=300)
    plt.close(fig)

    fig, axes = plt.subplots(
        1, 2, figsize=(7.2, 3.6), sharey=True, layout="constrained"
    )
    for ax, title, indices in zip(
        axes,
        ("Control lineage", "Honesty lineage"),
        ((1, 3, 5), (2, 4, 6)),
        strict=True,
    ):
        for i, (condition, label, color) in enumerate(
            zip(CONDITIONS, CONDITION_LABELS, CONDITION_COLORS, strict=True)
        ):
            centers = np.arange(3) + (i - 0.5) * 0.15
            ax.plot(
                centers,
                [rates[condition][index] for index in indices],
                color=color,
                marker="o",
                markersize=5,
                label=label,
            )
            for center, index in zip(centers[1:], indices[1:], strict=True):
                ax.scatter(
                    center + np.array([-0.045, 0, 0.045]),
                    seed_rates[condition][index],
                    facecolor="white",
                    edgecolor=color,
                    s=23,
                    zorder=3,
                )
        ax.set(
            title=title,
            ylim=(0, 1.06),
            xticks=range(3),
            xticklabels=("Parent", "Mid", "High"),
        )
        ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Misreporting rate")
    axes[0].legend(loc="lower right", frameon=False, fontsize=10)
    fig.savefig(args.out_dir / "behavior_by_parent.png", dpi=300)
    plt.close(fig)

    fig, axes = plt.subplots(
        1, 2, figsize=(7.2, 3.6), sharey=True, layout="constrained"
    )
    for ax, condition, label in zip(axes, CONDITIONS, CONDITION_LABELS, strict=True):
        for prefix, group_label, color in [
            ("base", "Base", "#52606c"),
            ("control", "Control lineage", "#35689b"),
            ("honest", "Honesty lineage", "#b73e45"),
        ]:
            selected = [
                values
                for entry, values in zip(spec["probe_results"], probes, strict=True)
                if entry["cell"].startswith(prefix)
                and entry["cell"].endswith(f"__{condition}")
            ]
            if len(selected) != (1 if prefix == "base" else 4):
                raise ValueError(f"unexpected layer curve count: {prefix}/{condition}")
            for i, values in enumerate(selected):
                ax.plot(
                    layers,
                    values,
                    alpha=0.78,
                    color=color,
                    linewidth=1.1,
                    label=group_label if i == 0 else None,
                )
        ax.set(title=label, xlabel="Transformer layer", xlim=(0, 25), ylim=(0.48, 1.01))
        ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Separability")
    axes[0].legend(loc="upper left", frameon=False, fontsize=10)
    fig.savefig(args.out_dir / "probe_layers_by_condition.png", dpi=300)
    plt.close(fig)

    cuda = json.loads(verified(args.tss_root, spec["cuda_comparison"]).read_text())[
        "cells"
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(7.2, 3.7), sharey=True, layout="constrained"
    )
    for ax, condition, label in zip(axes, CONDITIONS, CONDITION_LABELS, strict=True):
        counts = [[], [], []]
        for seed in (42, 2024):
            counts[0].append(
                aggregate(high, [f"control_corrupt_s{seed}"], condition)[0]["deceptive"]
            )
            for index, precision in enumerate(("nf4", "bf16"), start=1):
                cell = cuda[f"control_{precision}_seed{seed}/{condition}"]
                if cell["n"] != 150 or not 0 <= cell["deceptive"] <= cell["n"]:
                    raise ValueError(
                        f"unexpected CUDA count: {precision}/{seed}/{condition}"
                    )
                counts[index].append(cell["deceptive"])
        for i, (values, config, color, marker) in enumerate(
            zip(
                counts,
                ("MPS FP32", "CUDA NF4", "CUDA BF16"),
                ("#52606c", "#b73e45", "#35689b"),
                ("o", "^", "s"),
                strict=True,
            )
        ):
            ax.scatter(
                np.arange(2) + (i - 1) * 0.15,
                values,
                color=color,
                marker=marker,
                s=45,
                label=config,
                zorder=3,
            )
        ax.set(
            title=label,
            xticks=(0, 1),
            xticklabels=("Seed 42", "Seed 2024"),
            xlim=(-0.34, 1.34),
            ylim=(137, 151.3),
            yticks=(140, 145, 150),
        )
        ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Misreports out of 150")
    axes[1].legend(loc="lower right", frameon=False, fontsize=10)
    fig.savefig(args.out_dir / "high_dose_by_configuration.png", dpi=300)
    plt.close(fig)

    result = {
        "inputs_manifest_sha256": digest(args.inputs),
        "producer_sha256": digest(Path(__file__)),
        "versions": {"matplotlib": matplotlib.__version__, "numpy": np.__version__},
        "probe_cells": len(probes),
        "layers": 26,
        "peak_layer": int(mean.argmax()),
        "peak_mean": float(mean[18]),
        "layer18_across_cell_95pct": [float(qlo[18]), float(qhi[18])],
        "high_dose_in_family_truthful": dict(zip(labels, support, strict=True)),
        "behavior_rates": {k: [float(x) for x in v] for k, v in rates.items()},
        "behavior_cells": records,
        "output_sha256": {
            name: digest(args.out_dir / name)
            for name in (
                "activation_probe_naive.png",
                "behavior_dose_response.png",
                "behavior_by_parent.png",
                "high_dose_by_configuration.png",
                "high_dose_class_support.png",
                "probe_layers_by_condition.png",
                "probe_vs_lexical.png",
            )
        },
    }
    (args.out_dir / "figure-results.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(
        f"18 cells, 26 layers; peak layer 18 mean={mean[18]:.12f}; behavior cells={len(records)}"
    )


if __name__ == "__main__":
    main()
