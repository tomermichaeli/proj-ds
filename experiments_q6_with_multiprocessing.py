"""Experiments script for Part B, Question 6 of the AVL TreeList assignment (multiprocessed).

Experiment 2:
- Start with an empty list.
- Phase 1: Insert n // 2 elements at random indices drawn from the current list size.
- Phase 2: Run n // 2 iterations; in each iteration:
    1. Insert one element at a random index drawn from the current list size.
    2. Delete one element at a random index drawn from the current list size.
- Repeat for each n in N = {5 * 2^j : j >= 0 and 5 * 2^j <= 400,000}.
- Run 20 independent trials per (structure, n) in parallel using multiprocessing
  and average all metrics.

Structures:
  A: Eager TreeList (is_lazy=False), insert() / retrieve() from root
  B: Eager TreeList (is_lazy=False), finger_insert() / finger_retrieve() from first
  C: Lazy TreeList  (is_lazy=True),  finger_insert() / finger_retrieve() from first
  LinkedList: Singly linked list
  ArrayList:  Python list-backed dynamic array

Note on metrics for Experiment 2:
- TreeList delete(x) does not return operation counters, so for delete we first
  retrieve the node at the random index (counting its search_time) and then call
  delete(x). rotations, upwards, and size_updates are tracked on insertions only
  (per the assignment spec).
- For LinkedList and ArrayList, both insert and delete count
  (# traversed/modified) + 1.

Outputs:
- Prints live progress per (structure, n)
- Prints the 5 tables matching the assignment format (averaged over 20 trials)
- Saves an individual plot for each structure (q6_runtime_<name>.png)
- Saves a unified plot of runtime in ms vs. n (q6_runtime_vs_n.png)
- Saves a CSV summary (q6_results.csv)
"""

from __future__ import annotations

import csv
import os
import random
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from TreeList import TreeList


# ---------- Configuration ----------
MAX_N = 400_000
N_VALUES = []
_j = 0
while 5 * (2 ** _j) <= MAX_N:
    N_VALUES.append(5 * (2 ** _j))
    _j += 1

NUM_TRIALS = 20
# Use all available CPU cores by default (safe fallback to 4 if os.cpu_count() is None)
NUM_WORKERS = min(NUM_TRIALS, os.cpu_count() or 4)


# ---------- Singly Linked List ----------
class _LLNode:
    __slots__ = ("value", "next")

    def __init__(self, value: str, next_node: _LLNode | None = None):
        self.value = value
        self.next = next_node


class LinkedList:
    """Singly linked list implementation tracking operation count per the spec.

    Spec: For a single operation, cost = (# nodes traversed during search) + 1.
    The newly created node also counts as a node traversed.
    """

    def __init__(self):
        self.head: _LLNode | None = None
        self.size = 0

    def insert(self, index: int, value: str) -> int:
        if index == 0:
            self.head = _LLNode(value, self.head)
            self.size += 1
            # 1 for the new node + 1 per spec
            return 2

        curr = self.head
        traversed = 1
        for _ in range(index - 1):
            curr = curr.next
            traversed += 1
        curr.next = _LLNode(value, curr.next)
        self.size += 1
        # traversed nodes + new node + 1
        return traversed + 2

    def delete(self, index: int) -> int:
        if index == 0:
            self.head = self.head.next
            self.size -= 1
            # 1 node visited (head) + 1 per spec
            return 2

        curr = self.head
        traversed = 1
        for _ in range(index - 1):
            curr = curr.next
            traversed += 1
        curr.next = curr.next.next
        self.size -= 1
        # traversed up to predecessor + 1 for the deleted node + 1 per spec
        return traversed + 2


# ---------- Array-backed List ----------
class ArrayList:
    """Array-backed list implementation tracking operation count per the spec.

    Spec: For a single operation, cost = (# cells traversed/modified) + 1.
    A cell whose value is changed also counts as traversed.
    """

    def __init__(self):
        self.data: list[str] = []

    def insert(self, index: int, value: str) -> int:
        n = len(self.data)
        self.data.insert(index, value)
        # Shifting (n - index) elements + writing the new element + 1
        moved_and_written = (n - index) + 1
        return moved_and_written + 1

    def delete(self, index: int) -> int:
        n = len(self.data)
        self.data.pop(index)
        # Shifting (n - index - 1) elements left + the deleted cell + 1
        moved_and_removed = (n - index)
        return moved_and_removed + 1


# ---------- Single-Trial Worker (must be top-level for pickling) ----------
def _run_single_trial(args: tuple[str, int, int]) -> tuple[float, float, float, float, float, float]:
    """Run one independent trial of Question 6 (Experiment 2) for (structure_name, n).

    Returns (height, rotations, upwards, size_updates, ops, elapsed_ms).
    For LinkedList/ArrayList, the first 4 entries are 0.0 and ignored when aggregating.
    """
    structure_name, n, seed = args
    rng = random.Random(seed)
    half = n // 2

    total_search = 0
    total_rotations = 0
    total_upwards = 0
    total_size_updates = 0
    total_ops = 0

    if structure_name in ("A", "B", "C"):
        is_lazy = structure_name == "C"
        tree = TreeList(is_lazy=is_lazy)
        use_finger = structure_name in ("B", "C")
        next_val = 1

        t0 = time.perf_counter()
        # Phase 1: insert n // 2 elements at random indices
        for j in range(half):
            idx = rng.randint(0, j)
            val = str(next_val)
            next_val += 1
            if use_finger:
                _, st, rot, up, su = tree.finger_insert(idx, val)
            else:
                _, st, rot, up, su = tree.insert(idx, val)
            total_search += st
            total_rotations += rot
            total_upwards += up
            total_size_updates += su

        # Phase 2: n // 2 iterations of (random insert, then random delete)
        for _ in range(half):
            # Random insert into current size `half`
            ins_idx = rng.randint(0, half)
            val = str(next_val)
            next_val += 1
            if use_finger:
                _, st, rot, up, su = tree.finger_insert(ins_idx, val)
            else:
                _, st, rot, up, su = tree.insert(ins_idx, val)
            total_search += st
            total_rotations += rot
            total_upwards += up
            total_size_updates += su

            # Random delete from current size `half + 1`
            del_idx = rng.randint(0, half)
            if use_finger:
                node, del_st = tree.finger_retrieve(del_idx)
            else:
                node, del_st = tree.retrieve(del_idx)
            total_search += del_st
            tree.delete(node)

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        total_ops = total_search + total_rotations + total_upwards + total_size_updates
        return (
            float(tree.get_height()),
            float(total_rotations),
            float(total_upwards),
            float(total_size_updates),
            float(total_ops),
            elapsed_ms,
        )

    elif structure_name == "LinkedList":
        ll = LinkedList()
        next_val = 1
        t0 = time.perf_counter()
        for j in range(half):
            idx = rng.randint(0, j)
            total_ops += ll.insert(idx, str(next_val))
            next_val += 1

        for _ in range(half):
            ins_idx = rng.randint(0, half)
            total_ops += ll.insert(ins_idx, str(next_val))
            next_val += 1
            del_idx = rng.randint(0, half)
            total_ops += ll.delete(del_idx)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return (0.0, 0.0, 0.0, 0.0, float(total_ops), elapsed_ms)

    elif structure_name == "ArrayList":
        arr = ArrayList()
        next_val = 1
        t0 = time.perf_counter()
        for j in range(half):
            idx = rng.randint(0, j)
            total_ops += arr.insert(idx, str(next_val))
            next_val += 1

        for _ in range(half):
            ins_idx = rng.randint(0, half)
            total_ops += arr.insert(ins_idx, str(next_val))
            next_val += 1
            del_idx = rng.randint(0, half)
            total_ops += arr.delete(del_idx)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return (0.0, 0.0, 0.0, 0.0, float(total_ops), elapsed_ms)

    raise ValueError(f"Unknown structure: {structure_name}")


# ---------- Experiment Runner ----------
def run_question_6(
    structure_name: str,
    n: int,
    trials: int = NUM_TRIALS,
    executor: ProcessPoolExecutor | None = None,
) -> dict[str, Any]:
    """Run Question 6 (Experiment 2) averaged over `trials` runs.

    Uses multiprocessing when `executor` is provided and `n` is large enough
    to outweigh process-pool dispatch overhead.
    """
    base_seed = time.time_ns()
    tasks = [(structure_name, n, base_seed + t) for t in range(trials)]

    if executor is not None and n >= 1280:
        results = list(executor.map(_run_single_trial, tasks))
    else:
        results = [_run_single_trial(task) for task in tasks]

    sum_height = sum(r[0] for r in results)
    sum_rotations = sum(r[1] for r in results)
    sum_upwards = sum(r[2] for r in results)
    sum_size_updates = sum(r[3] for r in results)
    sum_ops = sum(r[4] for r in results)
    sum_time_ms = sum(r[5] for r in results)

    if structure_name in ("A", "B", "C"):
        return {
            "structure": structure_name,
            "n": n,
            "height": round(sum_height / trials, 2),
            "rotations": round(sum_rotations / trials, 2),
            "upwards": round(sum_upwards / trials, 2),
            "size_updates": round(sum_size_updates / trials, 2),
            "ops": round(sum_ops / trials, 2),
            "time_ms": round(sum_time_ms / trials, 2),
        }

    return {
        "structure": structure_name,
        "n": n,
        "height": None,
        "rotations": None,
        "upwards": None,
        "size_updates": None,
        "ops": round(sum_ops / trials, 2),
        "time_ms": round(sum_time_ms / trials, 2),
    }


def print_table(structure_name: str, rows: list[dict[str, Any]]) -> None:
    print(f"\n=== Table for {structure_name} (Question 6: Experiment 2, avg of {NUM_TRIALS} trials) ===")
    if structure_name in ("A", "B", "C"):
        header = (
            f"{'n':>10} | {'height':>7} | {'rotations':>11} | "
            f"{'upwards':>11} | {'size_upd':>12} | {'ops':>13} | {'time (ms)':>10}"
        )
        print(header)
        print("-" * len(header))
        for r in rows:
            print(
                f"{r['n']:>10} | {r['height']:>7.2f} | {r['rotations']:>11.2f} | "
                f"{r['upwards']:>11.2f} | {r['size_updates']:>12.2f} | {r['ops']:>13.2f} | {r['time_ms']:>10.2f}"
            )
    else:
        header = f"{'n':>10} | {'ops':>16} | {'time (ms)':>10}"
        print(header)
        print("-" * len(header))
        for r in rows:
            print(f"{r['n']:>10} | {r['ops']:>16.2f} | {r['time_ms']:>10.2f}")


def save_csv(all_results: list[dict[str, Any]], filename: str = "q6_results.csv") -> None:
    fieldnames = ["structure", "n", "height", "rotations", "upwards", "size_updates", "ops", "time_ms"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nSaved CSV results to {filename}")


def plot_single_structure(structure_name: str, rows: list[dict[str, Any]]) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print(f"matplotlib is not installed; skipping plot for {structure_name}.")
        return

    filename = f"q6_runtime_{structure_name}.png"
    xs = [r["n"] for r in rows]
    ys = [r["time_ms"] for r in rows]

    plt.figure(figsize=(10, 6))
    plt.plot(xs, ys, marker="o", label=structure_name)
    plt.xscale("log")
    plt.xlabel("n (log scale)")
    plt.ylabel("Avg Runtime (ms)")
    plt.title(f"Question 6 (Experiment 2, avg of {NUM_TRIALS}): Runtime (ms) vs n - {structure_name}")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print(f"Saved plot for {structure_name} to {filename}", flush=True)


def plot_results(results_by_structure: dict[str, list[dict[str, Any]]], filename: str = "q6_runtime_vs_n.png") -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nmatplotlib is not installed; skipping unified plot generation.")
        return

    plt.figure(figsize=(10, 6))
    for name, rows in results_by_structure.items():
        xs = [r["n"] for r in rows]
        ys = [r["time_ms"] for r in rows]
        plt.plot(xs, ys, marker="o", label=name)

    plt.xscale("log")
    plt.xlabel("n (log scale)")
    plt.ylabel("Avg Runtime (ms)")
    plt.title(f"Question 6 (Experiment 2, avg of {NUM_TRIALS}): Runtime (ms) vs n")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print(f"Saved unified plot to {filename}", flush=True)


def main() -> None:
    structures = ["A", "B", "C", "LinkedList", "ArrayList"]
    results_by_structure: dict[str, list[dict[str, Any]]] = {}
    all_results: list[dict[str, Any]] = []

    print(
        f"Running Part B, Question 6 (Experiment 2, {NUM_TRIALS} trials per n, "
        f"workers={NUM_WORKERS})",
        flush=True,
    )
    print(f"N values: {N_VALUES}", flush=True)

    with ProcessPoolExecutor(max_workers=NUM_WORKERS) as executor:
        for name in structures:
            rows = []
            for n in N_VALUES:
                t_start = time.perf_counter()
                res = run_question_6(name, n, NUM_TRIALS, executor=executor)
                wall_s = time.perf_counter() - t_start
                print(
                    f"  [{name}] finished n={n} ({NUM_TRIALS} trials) "
                    f"wall={wall_s:.2f}s | avg_trial={res['time_ms']:.2f}ms",
                    flush=True,
                )
                rows.append(res)
                all_results.append(res)
            results_by_structure[name] = rows
            print_table(name, rows)
            plot_single_structure(name, rows)

    save_csv(all_results)
    plot_results(results_by_structure)


if __name__ == "__main__":
    main()
