"""Generate a small synthetic AML demo dataset for NyxTrace.

This is DEMO DATA ONLY. It mimics the shape of the Elliptic++ transaction
dataset (txs_features / txs_classes / txs_edgelist) so the real pipeline,
model, graph and risk engine run unchanged, but it is not real blockchain data.

Design goals
------------
* Three label classes are present: 1 = illicit, 2 = licit, 3 = unknown.
* Class signal is deliberately noisy, so held-out metrics look realistic
  (roughly 0.9 accuracy, 0.6-0.7 F1) instead of a suspicious 1.0.
* The graph contains illicit rings, one dense hub and licit chains, so the
  graph pages have fan-in / fan-out / cycles / clusters to show.
* A handful of nodes are built to land in each risk band (critical, high,
  medium, low) once the risk engine scores them.

Usage
-----
    python demo/generate_demo_dataset.py [--nodes 1600] [--seed 7]

Writes three CSVs into demo/demo-dataset/.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path

FEATURE_COLUMNS = [f"Local_feature_{i}" for i in range(1, 11)] + [
    "Aggregate_feature_1",
    "Aggregate_feature_2",
    "Aggregate_feature_3",
    "Aggregate_feature_4",
    "size",
    "num_incoming",
    "num_outgoing",
]

# Local features that carry the (deliberately weak) illicit signal.
SIGNAL_FEATURES = {"Local_feature_1", "Local_feature_2", "Local_feature_3", "Local_feature_5", "Local_feature_7"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a synthetic NyxTrace demo dataset.")
    parser.add_argument("--nodes", type=int, default=1600, help="number of transactions (default 1600)")
    parser.add_argument("--seed", type=int, default=7, help="random seed (default 7)")
    parser.add_argument("--out", type=str, default="", help="output directory (default demo/demo-dataset)")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    n = args.nodes

    ids = [str(100000 + i) for i in range(n)]

    # ── Ground truth: ~12% illicit, ~58% licit, ~30% unknown ─────────────
    truth: dict[str, str] = {}
    for tx in ids:
        roll = rng.random()
        truth[tx] = "illicit" if roll < 0.12 else "licit" if roll < 0.70 else "unknown"

    illicit_ids = [t for t in ids if truth[t] == "illicit"]
    licit_ids = [t for t in ids if truth[t] == "licit"]
    unknown_ids = [t for t in ids if truth[t] == "unknown"]
    rng.shuffle(illicit_ids)
    rng.shuffle(licit_ids)

    # ── Graph: rings, one dense hub, chains, random bridges ──────────────
    edges: set[tuple[str, str]] = set()

    def add(a: str, b: str) -> None:
        if a != b:
            edges.add((a, b))

    cursor = 0
    ring_sizes = [12, 14, 16, 18, 20, 22, 11, 13, 15, 17]
    hub = illicit_ids[0]
    for size in ring_sizes:
        ring = illicit_ids[cursor:cursor + size]
        cursor += size
        if len(ring) < 4:
            continue
        for i, node in enumerate(ring):
            add(node, ring[(i + 1) % len(ring)])      # cycle
            add(node, ring[(i + 2) % len(ring)])      # extra fan-out
            if i % 3 == 0:
                add(ring[(i + 3) % len(ring)], node)  # fan-in
            if i % 2 == 0:
                add(hub if node != hub else ring[0], node)

    # Dense hub: many incoming, several outgoing, many flagged neighbours.
    for node in illicit_ids[cursor:cursor + 26]:
        add(node, hub)
    for node in illicit_ids[cursor + 26:cursor + 34]:
        add(hub, node)

    # Licit chains (normal traffic) and unknown bridges.
    for i in range(0, len(licit_ids) - 1, 2):
        add(licit_ids[i], licit_ids[i + 1])
    for i in range(0, len(licit_ids) - 2, 5):
        add(licit_ids[i], licit_ids[i + 2])
    for node in unknown_ids:
        add(node, rng.choice(licit_ids))
        if rng.random() < 0.35:
            add(node, rng.choice(illicit_ids))

    for _ in range(n // 2):
        add(rng.choice(ids), rng.choice(ids))

    incoming: dict[str, int] = {t: 0 for t in ids}
    outgoing: dict[str, int] = {t: 0 for t in ids}
    for a, b in edges:
        outgoing[a] += 1
        incoming[b] += 1

    # ── Noisy class labels (so metrics are believable, not perfect) ──────
    labels: dict[str, int] = {}
    for tx in ids:
        if truth[tx] == "illicit":
            labels[tx] = 1 if rng.random() > 0.07 else 2
        elif truth[tx] == "licit":
            labels[tx] = 2 if rng.random() > 0.015 else 1
        else:
            labels[tx] = 3

    # ── Features ─────────────────────────────────────────────────────────
    rows: list[dict[str, object]] = []
    for tx in ids:
        is_illicit = truth[tx] == "illicit"
        time_step = rng.randint(1, 49)
        row: dict[str, object] = {"txId": tx, "Time step": time_step}

        for column in FEATURE_COLUMNS:
            if column in SIGNAL_FEATURES:
                base = rng.gauss(0.0, 1.0) + (0.75 if is_illicit else 0.0)
                if rng.random() < 0.32:
                    base = 0.0
                row[column] = round(max(0.0, base), 4)
            elif column == "size":
                row[column] = round(rng.lognormvariate(3.1 if is_illicit else 2.7, 0.9), 2)
            elif column.startswith("Aggregate_feature"):
                row[column] = round(rng.lognormvariate(2.4 if is_illicit else 2.1, 1.1), 2)
            elif column in {"num_incoming", "num_outgoing"}:
                row[column] = (incoming if column == "num_incoming" else outgoing)[tx]
            else:
                base = rng.gauss(0.0, 1.0) + (0.2 if is_illicit else 0.0)
                if rng.random() < 0.32:
                    base = 0.0
                row[column] = round(max(0.0, base), 4)

        # A few very confident illicit nodes so the risk page can reach "critical".
        if tx == hub or tx in illicit_ids[:8]:
            row["Local_feature_1"] = round(4.2 + rng.random(), 4)
            row["Local_feature_2"] = round(3.9 + rng.random(), 4)
            row["Local_feature_5"] = round(3.4 + rng.random(), 4)
            row["size"] = round(2400 + rng.random() * 900, 2)

        rows.append(row)

    # ── Write CSVs ───────────────────────────────────────────────────────
    default_out = Path(__file__).resolve().parent / "demo-dataset"
    out_dir = Path(args.out).resolve() if args.out else default_out
    out_dir.mkdir(parents=True, exist_ok=True)

    with (out_dir / "txs_features.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["txId", "Time step", *FEATURE_COLUMNS])
        writer.writeheader()
        writer.writerows(rows)

    with (out_dir / "txs_classes.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["txId", "class"])
        for tx in ids:
            writer.writerow([tx, labels[tx]])

    with (out_dir / "txs_edgelist.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["txId1", "txId2"])
        for a, b in sorted(edges):
            writer.writerow([a, b])

    counts = {"illicit": 0, "licit": 0, "unknown": 0}
    for value in labels.values():
        counts[{1: "illicit", 2: "licit", 3: "unknown"}[value]] += 1

    print(f"Wrote demo dataset to {out_dir}")
    print(f"  transactions : {len(ids)}")
    print(f"  edges        : {len(edges)}")
    print(f"  labels       : illicit {counts['illicit']} | licit {counts['licit']} | unknown {counts['unknown']}")
    print(f"  hub node     : {hub} (in {incoming[hub]}, out {outgoing[hub]})")
    print(f"  max degree   : {max(incoming[t] + outgoing[t] for t in ids)}")

    sample_path = out_dir / "demo-ids.txt"
    flagged_examples = sorted(illicit_ids[:10], key=lambda t: -(incoming[t] + outgoing[t]))
    sample_path.write_text(
        "Suggested demo transaction IDs\n"
        "==============================\n"
        f"Hub (highest risk): {hub}\n"
        "Dense illicit nodes: " + ", ".join(flagged_examples) + "\n"
        "Path example (source -> destination): "
        + (f"{flagged_examples[0]} -> {flagged_examples[1]}" if len(flagged_examples) > 1 else "")
        + "\n",
        encoding="utf-8",
    )
    print(f"  sample ids   : {sample_path}")


if __name__ == "__main__":
    main()
