#!/usr/bin/env python3
"""Original educational model of Figure 3.1 (p. 37): x86 virtualization engine selection.

Verified directly against HSSV PDF p. 37 (Figure 3.1):
  1. if not cr0.pe: return False (DBT)
  2. if eflags.v8086: return True (DE)
  3. if (eflags.iopl >= cpl) or (not eflags.if): return False (DBT)
  4. for seg in (cs, ds, ss, es, fs, gs): if seg not shadowed: return False (DBT)
  5. return True (DE)

Classification: [Original Model] (pure Python stdlib, deterministic).
Historical note: Applies to x86-32 software full virtualization (early VMware Workstation).
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

SEGMENTS = ("cs", "ds", "ss", "es", "fs", "gs")


@dataclass(frozen=True)
class VirtualX86State:
    label: str
    cr0_pe: bool
    eflags_v8086: bool
    eflags_iopl: int
    cpl: int
    eflags_if: bool
    shadowed_segments: Dict[str, bool] = field(
        default_factory=lambda: {seg: True for seg in SEGMENTS}
    )


def select_engine(state: VirtualX86State) -> Tuple[bool, str]:
    """Returns (use_direct_execution, reason) in O(1) without scanning guest code."""
    if not state.cr0_pe:
        return False, "DBT (cr0.pe=0: real mode)"
    if state.eflags_v8086:
        return True, "DE  (eflags.v8086=1: virtual-8086 mode)"
    if (state.eflags_iopl >= state.cpl) or (not state.eflags_if):
        return (
            False,
            f"DBT (iopl={state.eflags_iopl} >= cpl={state.cpl} or if={int(state.eflags_if)}==0)",
        )
    for seg in SEGMENTS:
        if not state.shadowed_segments.get(seg, False):
            return False, f"DBT (segment '{seg}' descriptor not shadowed in memory)"
    return True, "DE  (protected user mode, interrupts enabled, all segments shadowed)"


def main() -> None:
    print("=== Chapter 3: x86 Engine Selection Policy (Figure 3.1, p. 37) ===")
    cases = [
        VirtualX86State("Boot / real mode", cr0_pe=False, eflags_v8086=False, eflags_iopl=0, cpl=0, eflags_if=False),
        VirtualX86State("Virtual-8086 task", cr0_pe=True, eflags_v8086=True, eflags_iopl=0, cpl=3, eflags_if=True),
        VirtualX86State("Guest kernel (CPL=0)", cr0_pe=True, eflags_v8086=False, eflags_iopl=0, cpl=0, eflags_if=True),
        VirtualX86State("User app, IF=0", cr0_pe=True, eflags_v8086=False, eflags_iopl=0, cpl=3, eflags_if=False),
        VirtualX86State("User app, IOPL=3", cr0_pe=True, eflags_v8086=False, eflags_iopl=3, cpl=3, eflags_if=True),
        VirtualX86State(
            "Win95 unshadowed fs",
            cr0_pe=True,
            eflags_v8086=False,
            eflags_iopl=0,
            cpl=3,
            eflags_if=True,
            shadowed_segments={s: (s != "fs") for s in SEGMENTS},
        ),
        VirtualX86State("Normal user app (CPL=3)", cr0_pe=True, eflags_v8086=False, eflags_iopl=0, cpl=3, eflags_if=True),
    ]

    for state in cases:
        use_de, reason = select_engine(state)
        print(f"  {state.label:<24} -> return {str(use_de):<5} | {reason}")


if __name__ == "__main__":
    main()
