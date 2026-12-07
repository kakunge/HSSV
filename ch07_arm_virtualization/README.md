# Chapter 7: ARM Virtualization (Book p. 123-146)

**Scope and Classification:** `[Original Model]` Educational Python model contrasting KVM/ARM split-mode virtualization (`Highvisor` in EL1 + `Lowvisor` in EL2) with ARMv8.1 Virtualization Host Extensions (VHE, `HCR_EL2.E2H = 1`), plus LPAE Stage-1/Stage-2 walk depth.

## Book Concepts Covered

- **Figure 7.1 (p. 125):** ARM privilege hierarchy (Non-Secure `EL0`/`EL1`/`EL2`, Secure `EL0`/`EL1`, Monitor `EL3`).
- **Figure 7.2 (p. 129):** ARM LPAE two-stage address translation (3-level Stage-1 + 4-level Stage-2).
- **Figure 7.3 (p. 134) & Section 7.6 (p. 132-139):** KVM/ARM **split-mode virtualization** — because the host Linux kernel runs in `EL1` while hardware traps enter `EL2`, switching between host kernel and guest requires a double-hop transition (`EL1 Highvisor -> HVC -> EL2 Lowvisor -> ERET -> Guest EL1/EL0`, and the reverse on trap).
- **Figure 7.4 (p. 145) & Section 7.9 (p. 143-146):** **Virtualization Host Extensions (VHE)** (`E2H = 1`) allow an unmodified host OS kernel to execute directly in `EL2`, eliminating the `EL1 <-> EL2` split-mode bounce and reducing guest-to-host traps to a single transition.
- **Historical Measurements (Inventory Only — Not Fabricated):** Tables 7.1-7.3 (p. 136, 141, 143) report Cortex-A15 register counts (122 registers), micro-architectural cycle counts on an Arndale Cortex-A15 board vs. x86 systems, and KVM LOC complexity (`5,812` ARM vs. `25,367` x86). This script models only architectural transition paths and walk-step counts.

## Runnable Example

```bash
python3 ch07_arm_virtualization/arm_split_mode_and_vhe.py
```

### Expected Behavior

1. Compares exact exception-level transition counts for a guest trap round-trip under split-mode KVM/ARM (`E2H=0`, 4 privilege transitions) vs. VHE (`E2H=1`, 2 privilege transitions).
2. Computes the worst-case LPAE Stage-1 (3-level) x Stage-2 (4-level) page walk reference count (`3 * 4 + 3 + 4 = 19` memory references).
