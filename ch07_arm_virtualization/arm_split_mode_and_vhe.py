#!/usr/bin/env python3
"""Original educational model of ARM split-mode virtualization vs. VHE (HSSV Chapter 7).

Grounded in HSSV Chapter 7:
- Figure 7.1 (p. 125): Non-Secure EL0, EL1, EL2 privilege levels.
- Figure 7.2 (p. 129): Stage-1 (3-level) + Stage-2 (4-level) LPAE address translation.
- Figure 7.3 (p. 134): Split-mode KVM/ARM (Host Highvisor in EL1 + Lowvisor in EL2).
- Figure 7.4 (p. 145): ARMv8.1 Virtualization Host Extensions (VHE, E2H=1) running Host OS in EL2.

Classification: [Original Model] (pure Python stdlib, deterministic).
"""

from typing import List


def simulate_round_trip(vhe_enabled: bool) -> List[str]:
    """Traces privilege-level transitions for one Host -> Guest -> Trap -> Host round-trip."""
    if not vhe_enabled:
        # Split-mode KVM/ARM (Figure 7.3, p. 134): Host kernel is in EL1, Lowvisor in EL2
        return [
            "Host EL1 (Highvisor) --[HVC]--> EL2 (Lowvisor: world switch to guest)",
            "EL2 (Lowvisor) --[ERET]--> Guest EL1/EL0 (execute VM)",
            "Guest EL1/EL0 --[Trap]--> EL2 (Lowvisor: save guest state, restore host)",
            "EL2 (Lowvisor) --[ERET]--> Host EL1 (Highvisor: handle exit)",
        ]
    # VHE Type-2 mode with E2H=1 (Figure 7.4 right, p. 145): Host kernel runs directly in EL2
    return [
        "Host EL2 (Kernel + KVM) --[ERET]--> Guest EL1/EL0 (execute VM)",
        "Guest EL1/EL0 --[Trap]--> Host EL2 (Kernel + KVM: handle exit directly)",
    ]


def lpae_two_stage_walk_refs(stage1_levels: int = 3, stage2_levels: int = 4) -> int:
    """Worst-case full-miss memory references for Stage-1 + Stage-2 walk (Fig 7.2, p. 129)."""
    return stage1_levels * stage2_levels + stage1_levels + stage2_levels


def main() -> None:
    print("=== Chapter 7: ARM Split-Mode vs. VHE & LPAE Walk (Figs 7.2-7.4) ===")

    split_hops = simulate_round_trip(vhe_enabled=False)
    print(f"\n[Split-Mode KVM/ARM (E2H=0, Fig 7.3 p. 134)] transitions={len(split_hops)}")
    for idx, hop in enumerate(split_hops, start=1):
        print(f"  {idx}. {hop}")

    vhe_hops = simulate_round_trip(vhe_enabled=True)
    print(f"\n[ARMv8.1 VHE (E2H=1, Fig 7.4 p. 145)]       transitions={len(vhe_hops)}")
    for idx, hop in enumerate(vhe_hops, start=1):
        print(f"  {idx}. {hop}")

    refs = lpae_two_stage_walk_refs(stage1_levels=3, stage2_levels=4)
    print(
        f"\n[LPAE 2-Stage Walk (Fig 7.2 p. 129)]        "
        f"Stage-1(3) x Stage-2(4) worst-case memory refs = {refs} "
        f"(vs. 24 for x86-64 4x4 EPT)"
    )


if __name__ == "__main__":
    main()
