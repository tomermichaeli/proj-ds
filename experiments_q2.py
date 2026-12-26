"""Experiments script for Part B, Question 2 of the AVL TreeList assignment.

Runs Experiment 1 for n = 400,000 and I = {3 * 2^j : j >= 0 and 3 * 2^j <= n / 4}
across all five implementations:
  A: Eager TreeList (is_lazy=False), insert() from root
  B: Eager TreeList (is_lazy=False), finger_insert() from first
  C: Lazy TreeList  (is_lazy=True),  finger_insert() from first
  LinkedList: Singly linked list
  ArrayList:  Python list-backed dynamic array

Experiment 1:
- Start with an empty list.
- Phase 1 (1 <= j <= i):     insert at index j - 1 (end of the list).
- Phase 2 (i + 1 <= j <= n): insert at index 0 (beginning of the list).

Outputs:
- Prints live progress per (structure, i)
- Prints the 5 tables matching the assignment format
- Saves an individual plot for each structure (q2_runtime_<name>.png)
- Saves a unified plot of runtime in ms vs. i (q2_runtime_vs_i.png)
- Saves a CSV summary (q2_results.csv)
"""

from __future__ import annotations

import csv
import time
from typing import Any

from TreeList import TreeList


# ---------- Configuration ----------
N_VALUE = 400_000
MAX_I = N_VALUE // 4
I_VALUES = []
_j = 0
while 3 * (2 ** _j) <= MAX_I:
    I_VALUES.append(3 * (2 ** _j))
    _j += 1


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


# ---------- Experiment Runner ----------
def run_experiment_1(structure_name: str, n: int, i: int) -> dict[str, Any]:
    """Run Experiment 1 for a single (structure, n, i) configuration."""
    total_search = 0
    total_rotations = 0
    total_upwards = 0
    total_size_updates = 0
    total_ops = 0

    if structure_name in ("A", "B", "C"):
        is_lazy = structure_name == "C"
        tree = TreeList(is_lazy=is_lazy)
        use_finger = structure_name in ("B", "C")

        t0 = time.perf_counter()
        # Phase 1: j = 1..i, insert at index j - 1 (end)
        for j in range(1, i + 1):
            val = str(j)
            if use_finger:
                _, st, rot, up, su = tree.finger_insert(j - 1, val)
            else:
                _, st, rot, up, su = tree.insert(j - 1, val)
            total_search += st
            total_rotations += rot
            total_upwards += up
            total_size_updates += su

        # Phase 2: j = i+1..n, insert at index 0 (beginning)
        for j in range(i + 1, n + 1):
            val = str(j)
            if use_finger:
                _, st, rot, up, su = tree.finger_insert(0, val)
            else:
                _, st, rot, up, su = tree.insert(0, val)
            total_search += st
            total_rotations += rot
            total_upwards += up
            total_size_updates += su

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        total_ops = total_search + total_rotations + total_upwards + total_size_updates
        return {
            "structure": structure_name,
            "i": i,
            "height": tree.get_height(),
            "rotations": total_rotations,
            "upwards": total_upwards,
            "size_updates": total_size_updates,
            "ops": total_ops,
            "time_ms": round(elapsed_ms, 2),
        }

    elif structure_name == "LinkedList":
        ll = LinkedList()
        t0 = time.perf_counter()
        # Phase 1: j = 1..i, insert at index j - 1 (end)
        for j in range(1, i + 1):
            total_ops += ll.insert(j - 1, str(j))
        # Phase 2: j = i+1..n, insert at index 0 (beginning)
        for j in range(i + 1, n + 1):
            total_ops += ll.insert(0, str(j))
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "structure": structure_name,
            "i": i,
            "height": None,
            "rotations": None,
            "upwards": None,
            "size_updates": None,
            "ops": total_ops,
            "time_ms": round(elapsed_ms, 2),
        }

    elif structure_name == "ArrayList":
        arr = ArrayList()
        t0 = time.perf_counter()
        # Phase 1: j = 1..i, insert at index j - 1 (end)
        for j in range(1, i + 1):
            total_ops += arr.insert(j - 1, str(j))
        # Phase 2: j = i+1..n, insert at index 0 (beginning)
        for j in range(i + 1, n + 1):
            total_ops += arr.insert(0, str(j))
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "structure": structure_name,
            "i": i,
            "height": None,
            "rotations": None,
            "upwards": None,
            "size_updates": None,
            "ops": total_ops,
            "time_ms": round(elapsed_ms, 2),
        }

    raise ValueError(f"Unknown structure: {structure_name}")


def print_table(structure_name: str, rows: list[dict[str, Any]]) -> None:
    print(f"\n=== Table for {structure_name} (n={N_VALUE:,}) ===")
    if structure_name in ("A", "B", "C"):
        header = (
            f"{'i':>10} | {'height':>6} | {'rotations':>10} | "
            f"{'upwards':>10} | {'size_upd':>10} | {'ops':>12} | {'time (ms)':>10}"
        )
        print(header)
        print("-" * len(header))
        for r in rows:
            print(
                f"{r['i']:>10} | {r['height']:>6} | {r['rotations']:>10} | "
                f"{r['upwards']:>10} | {r['size_updates']:>10} | {r['ops']:>12} | {r['time_ms']:>10.2f}"
            )
    else:
        header = f"{'i':>10} | {'ops':>15} | {'time (ms)':>10}"
        print(header)
        print("-" * len(header))
        for r in rows:
            print(f"{r['i']:>10} | {r['ops']:>15} | {r['time_ms']:>10.2f}")


def save_csv(all_results: list[dict[str, Any]], filename: str = "q2_results.csv") -> None:
    fieldnames = ["structure", "i", "height", "rotations", "upwards", "size_updates", "ops", "time_ms"]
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

    filename = f"q2_runtime_{structure_name}.png"
    xs = [r["i"] for r in rows]
    ys = [r["time_ms"] for r in rows]

    plt.figure(figsize=(10, 6))
    plt.plot(xs, ys, marker="o", label=structure_name)
    plt.xscale("log")
    plt.xlabel("i (log scale)")
    plt.ylabel("Runtime (ms)")
    plt.title(f"Experiment 1: Runtime (ms) vs i - {structure_name} (n = {N_VALUE:,})")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print(f"Saved plot for {structure_name} to {filename}", flush=True)


def plot_results(results_by_structure: dict[str, list[dict[str, Any]]], filename: str = "q2_runtime_vs_i.png") -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nmatplotlib is not installed; skipping unified plot generation.")
        return

    plt.figure(figsize=(10, 6))
    for name, rows in results_by_structure.items():
        xs = [r["i"] for r in rows]
        ys = [r["time_ms"] for r in rows]
        plt.plot(xs, ys, marker="o", label=name)

    plt.xscale("log")
    plt.xlabel("i (log scale)")
    plt.ylabel("Runtime (ms)")
    plt.title(f"Experiment 1: Runtime (ms) vs i (n = {N_VALUE:,})")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print(f"Saved unified plot to {filename}", flush=True)


def main() -> None:
    # structures = ["A"]
    structures = ["A", "B", "C", "LinkedList", "ArrayList"]
    results_by_structure: dict[str, list[dict[str, Any]]] = {}
    all_results: list[dict[str, Any]] = []

    print(f"Running Part B, Question 2 with n = {N_VALUE:,}", flush=True)
    print(f"I values: {I_VALUES}", flush=True)

    for name in structures:
        rows = []
        for i in I_VALUES:
            t_start = time.perf_counter()
            res = run_experiment_1(name, N_VALUE, i)
            print(f"  [{name}] finished i={i} in {time.perf_counter() - t_start:.2f}s", flush=True)
            rows.append(res)
            all_results.append(res)
        results_by_structure[name] = rows
        print_table(name, rows)
        plot_single_structure(name, rows)

    save_csv(all_results)
    plot_results(results_by_structure)


if __name__ == "__main__":
    main()