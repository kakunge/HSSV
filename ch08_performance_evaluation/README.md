# Chapter 8: ARM vs. x86 Multicore Performance Evaluation (Book p. 147-162)

**Scope and Classification:** `[Inventory Only — Historical Benchmark Study]`

Chapter 8 of *Hardware and Software Support for Virtualization* is an empirical comparative study of **KVM** and **Xen** running on specific historical 8-core server hardware:
- **ARMv8 server:** AppliedMicro (APM) X-Gene (8-core ARMv8, 2.4 GHz)
- **x86-64 server:** Intel Xeon E5-2450 (8-core Sandy Bridge-EN, 2.1 GHz, Hyper-Threading disabled)

## Benchmark Source Map

These tables and figures document the original experimental setup and results. The performance data came from the physical testbeds named above.

| Book Reference | Printed Page | Description |
| :--- | :---: | :--- |
| **Table 8.1** | p. 151 | Definitions of 7 microbenchmarks (Hypercall, Interrupt Controller Trap, Virtual IPI, Virtual IRQ Completion, VM Switch, I/O Latency Out, and I/O Latency In). |
| **Table 8.2** | p. 152 | Cycle counts for KVM and Xen on ARMv8 vs. x86-64 across the 7 microbenchmarks. |
| **Table 8.3** | p. 153 | Breakdown of KVM/ARM `Hypercall` register save/restore cost (highlighting `VGIC Save` as a dominant bottleneck on that generation). |
| **Table 8.4** | p. 156 | Configuration of 7 application benchmarks (Kernbench, Hackbench, SPECjvm2008, Netperf (TCP_STREAM, TCP_MAERTS, and TCP_RR), Apache, Memcached, and MySQL). |
| **Table 8.5** | p. 157 | Raw application benchmark measurements for native, KVM, and Xen on ARMv8 and x86-64. |
| **Figure 8.1** | p. 158 | Normalized application performance overhead relative to native execution. |

## Interpretation Note

All Chapter 8 measurements reflect specific 2014-2016 hardware generations (prior to widespread ARMv8.1 VHE deployment) and specific Linux/Xen kernel versions. They illustrate architectural bottlenecks (such as split-mode EL1/EL2 bounce and VGIC state save/restore) rather than current-generation cloud hardware performance.
