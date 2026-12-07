# Chapter 2: The Popek and Goldberg Theorem (Book p. 15-28)

**Scope and Classification:** `[Original Model]` Educational Python model of the Popek and Goldberg virtualizability theorem, the Figure 2.1 trap-and-emulate VMM construction, and the ISA audit summarized in Tables 2.2 and 2.3.

## Book Concepts Covered

- **Sections 2.1-2.2 (p. 16-19):** Formal instruction classification (`privileged`, `control-sensitive`, `behavior-sensitive`, `innocuous`) and Theorem 1 (a VMM can be constructed if `Sensitive ⊆ Privileged`).
- **Figure 2.1 (p. 19):** Construction of the Popek/Goldberg VMM using base relocation (`B' = addr0 + vPSW.B`), bounds clamping (`L' = min(vPSW.L, vPSW.memsize - vPSW.B)`), and de-privileged execution (`M = u`).
  *(Note: Book p. 18 refers to "Figure 2.2" three times, which is a printed cross-reference typo referring to Figure 2.1 on p. 19.)*
- **Section 2.4 & Tables 2.2-2.3 (p. 24-26):** Why classical x86 (17 sensitive unprivileged instructions, e.g., `POPF`, `SGDT`, `PUSHF`) and pre-virtualization ARM violate Popek and Goldberg's sufficiency condition.

## Runnable Example

```bash
python3 ch02_popek_goldberg/popek_goldberg_vmm.py
```

### Expected Behavior

1. Audits two toy ISA profiles (a Popek-Goldberg-compliant ISA vs. a legacy x86-like ISA with sensitive-unprivileged instructions such as `POPF` and `SGDT`) and reports exact violations.
2. Runs a deterministic Figure 2.1 relocation-and-bounds calculation, demonstrating how the VMM clamps a malicious guest segment limit so it cannot escape `[addr0, addr0 + memsize)`.
