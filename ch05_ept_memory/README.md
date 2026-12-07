# Chapter 5: x86-64 MMU Virtualization with Extended Page Tables (Book p. 71-78)

**Scope and Classification:** `[Original Model]` Deterministic Python calculator and step-by-step tracer for the two-dimensional Extended Page Tables (EPT) page-table walk shown in Figure 5.1.

## Book Concepts Covered

- **Section 5.1 & Figure 5.1 (p. 71-73):** Two-dimensional (nested) page walk cost on a full TLB miss. With $m$ guest page-table levels and $n$ EPT levels (excluding intermediate paging-structure caches), a worst-case walk requires:
  - $m$ reads of guest page-table entries,
  - $(m + 1) \times n$ reads of EPT entries (one $n$-level EPT walk for each of the $m$ guest page-table levels, plus one final $n$-level EPT walk for the target guest-physical data page),
  - totaling $m \cdot n + m + n = (m + 1)(n + 1) - 1$ memory references (for $m = 4, n = 4$: $20 + 4 = 24$ memory references, matching Figure 5.1, p. 73).
- **Section 5.3 & Figure 5.3 (p. 75-76) [Historical Benchmark Inventory Only]:** Figure 5.3 measures pointer-chasing TLB-miss latency across 4 KB, 2 MB, and 1 GB guest/EPT page sizes on a 2011 Intel Sandy Bridge (2.4 GHz, 32 GB dataset). Our script models only the exact architectural walk-step counts, not synthetic cycle latencies.

## Runnable Example

```bash
python3 ch05_ept_memory/ept_2d_page_walk.py
```

### Expected Behavior

1. Prints the exact 24-step trace of a worst-case $4 \times 4$ EPT walk (20 host EPT reads + 4 guest PT reads, matching Figure 5.1, p. 73).
2. Prints a comparison table of worst-case walk memory references across combinations of 4 KB (4 levels), 2 MB (3 levels), and 1 GB (2 levels) guest and EPT page sizes.
