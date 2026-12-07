#!/usr/bin/env python3
"""Original educational model of x86-64 2D Extended Page Tables (EPT) walks.

Grounded in HSSV Chapter 5:
- Section 5.1 & Figure 5.1 (p. 71-73): Worst-case 2D page-table walk (m=4, n=4 -> 24 refs).
- Section 5.3 (p. 75-76): Impact of 4 KB (4-level), 2 MB (3-level), and 1 GB (2-level) pages
  on walk depth (structural step counts only; no fabricated hardware cycle numbers).

Classification: [Original Model] (pure Python stdlib, deterministic).
"""

from typing import List, Tuple

GUEST_LEVELS_4 = ("gPML4", "gPDPT", "gPD", "gPT")
EPT_LEVELS_4 = ("ePML4", "ePDPT", "ePD", "ePT")


def trace_ept_walk(m: int, n: int) -> Tuple[List[str], int, int]:
    """Traces every memory reference in a worst-case m-level guest x n-level EPT walk."""
    steps: List[str] = []
    guest_reads = 0
    ept_reads = 0

    # For each guest level (1..m), translate its GPA via n EPT levels, then read the guest PTE
    for g_idx in range(m):
        g_name = GUEST_LEVELS_4[g_idx]
        for e_idx in range(n):
            e_name = EPT_LEVELS_4[e_idx]
            ept_reads += 1
            steps.append(f"EPT({e_name}) to locate {g_name}")
        guest_reads += 1
        steps.append(f"Guest({g_name}) read")

    # Final n-level EPT walk translates the resolved guest-physical data page to HPA
    for e_idx in range(n):
        e_name = EPT_LEVELS_4[e_idx]
        ept_reads += 1
        steps.append(f"EPT({e_name}) to locate final data HPA")

    assert guest_reads == m
    assert ept_reads == (m + 1) * n
    assert len(steps) == m * n + m + n
    return steps, guest_reads, ept_reads


def main() -> None:
    print("=== Chapter 5: 2D EPT Page-Table Walk Model (Figure 5.1, p. 73) ===")
    steps, g_reads, e_reads = trace_ept_walk(m=4, n=4)
    print(f"[4x4 Walk] Total memory references = {len(steps)} (guest={g_reads}, ept={e_reads})")
    for i, step in enumerate(steps, start=1):
        print(f"  step {i:2d}: {step}")

    print("\n[Page-Size Combination Matrix (Worst-Case Full-Miss Memory References)]")
    page_levels = [("4 KB", 4), ("2 MB", 3), ("1 GB", 2)]
    corner = "Guest / EPT"
    header = f"  {corner:<12}" + "".join(f"{label:>10}" for label, _ in page_levels)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for g_label, m in page_levels:
        row = f"  {g_label:<12}"
        for _, n in page_levels:
            total = m * n + m + n
            row += f"{total:>10d}"
        print(row)


if __name__ == "__main__":
    main()
