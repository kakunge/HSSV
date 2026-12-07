# Chapter 3: Virtualization Without Architectural Support (Book p. 29-52)

**Scope and Classification:** `[Original Model]` and `[Original Simulation]` Educational Python implementations of key software-virtualization mechanisms from Chapter 3.

## Book Concepts Covered

- **Figure 3.1 (p. 37, verified directly against the PDF):** VMware Workstation's $O(1)$ x86-32 virtualization engine selection policy choosing between **Direct Execution (DE)** and **Dynamic Binary Translation (DBT)** based strictly on current virtual CPU state (`cr0.pe`, `eflags.v8086`, `eflags.iopl >= cpl`, `not eflags.if`, and shadowed segment descriptors for `cs, ds, ss, es, fs, gs`).
- **Figure 3.4 (p. 44) and Section 3.2.5 (p. 42-44):** **Shadow page tables** with write-protected guest page-table pages, trace-triggered synchronization, and hidden page faults.
- **Historical Systems Referenced (Inventory):** Disco on MIPS (`p. 29-34`, Table 3.1), Xen paravirtualization (`p. 44-47`, Table 3.2, Figure 3.5), and lightweight ARMv5/v6 paravirtualization (`p. 47-51`, Table 3.3).

## Runnable Examples

```bash
python3 ch03_software_virtualization/engine_selection_policy.py
python3 ch03_software_virtualization/shadow_page_table_sim.py
```

### Expected Behavior

1. `engine_selection_policy.py` evaluates seven representative vCPU states (real mode, virtual-8086 mode, ring-0 guest kernel, user mode with interrupts disabled, user mode with IOPL >= CPL, unshadowed Windows 95 segment corner case, and normal user-mode execution) and reports the selected engine (`DE` or `DBT`) with the exact decision reason.
2. `shadow_page_table_sim.py` simulates guest virtual -> guest physical -> host physical translation through a shadow page table, showing a hidden page fault on first access, a write-protect trap when the guest modifies its own PTE, and subsequent shadow synchronization.
