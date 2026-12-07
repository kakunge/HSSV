#!/usr/bin/env python3
"""Original educational model of the Popek and Goldberg Theorem (HSSV Chapter 2).

Grounded in HSSV Chapter 2:
- Section 2.1-2.2 (p. 16-19): Privileged vs. Sensitive instruction sets (Theorem 1).
- Figure 2.1 (p. 19): Popek/Goldberg VMM memory relocation and bounds clamping.
- Tables 2.2 & 2.3 (p. 25-26): Sensitive unprivileged instructions on legacy x86/ARM.

Classification: [Original Model] (pure Python stdlib, deterministic).
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class InstructionSpec:
    mnemonic: str
    privileged: bool
    control_sensitive: bool
    behavior_sensitive: bool

    @property
    def sensitive(self) -> bool:
        return self.control_sensitive or self.behavior_sensitive


def audit_isa(name: str, isa: List[InstructionSpec]) -> List[str]:
    """Checks Popek-Goldberg Theorem 1: Sensitive <= Privileged."""
    violations = [
        inst.mnemonic for inst in isa if inst.sensitive and not inst.privileged
    ]
    verdict = (
        "Meets the classical trap-and-emulate sufficient condition"
        if not violations
        else "Fails the classical trap-and-emulate sufficient condition"
    )
    print(f"[ISA Audit] {name}: {verdict}")
    if violations:
        print(f"            Sensitive-but-unprivileged violations: {', '.join(violations)}")
    return violations


@dataclass
class VirtualPSW:
    """Guest virtual Program Status Word (Figure 2.1, p. 18-19)."""
    mode: str        # 's' (guest supervisor) or 'u' (guest user)
    base: int        # vPSW.B (guest-physical segment base)
    limit: int       # vPSW.L (guest segment limit)
    pc: int          # vPSW.PC


@dataclass
class PhysicalPSW:
    """Host physical Program Status Word programmed by the VMM."""
    mode: str        # always 'u' while running guest code
    base: int        # B'
    limit: int       # L'
    pc: int          # PC'


def construct_physical_psw(
    addr0: int, memsize: int, vpsw: VirtualPSW
) -> PhysicalPSW:
    """Computes Figure 2.1 (p. 19) physical relocation and safety-clamped limit.

    B' = addr0 + vPSW.B
    L' = min(vPSW.L, memsize - vPSW.B)   (clamped at 0 if guest base >= memsize)
    M  = 'u' (de-privileged execution so privileged instructions trap to VMM)
    """
    if vpsw.base < 0 or vpsw.base >= memsize:
        clamped_limit = 0
        relocated_base = addr0 + min(max(vpsw.base, 0), memsize)
    else:
        relocated_base = addr0 + vpsw.base
        clamped_limit = max(0, min(vpsw.limit, memsize - vpsw.base))
    return PhysicalPSW(mode="u", base=relocated_base, limit=clamped_limit, pc=vpsw.pc)


def main() -> None:
    print("=== Chapter 2: Popek and Goldberg Theorem & Figure 2.1 VMM ===")

    # 1. ISA virtualizability audit
    clean_isa = [
        InstructionSpec("ADD", privileged=False, control_sensitive=False, behavior_sensitive=False),
        InstructionSpec("LOAD_PSW", privileged=True, control_sensitive=True, behavior_sensitive=False),
        InstructionSpec("READ_MODE", privileged=True, control_sensitive=False, behavior_sensitive=True),
    ]
    legacy_x86_subset = [
        InstructionSpec("ADD", privileged=False, control_sensitive=False, behavior_sensitive=False),
        InstructionSpec("MOV_CR0", privileged=True, control_sensitive=True, behavior_sensitive=False),
        InstructionSpec("POPF", privileged=False, control_sensitive=True, behavior_sensitive=True),
        InstructionSpec("SGDT", privileged=False, control_sensitive=False, behavior_sensitive=True),
        InstructionSpec("PUSH_CS", privileged=False, control_sensitive=False, behavior_sensitive=True),
    ]
    audit_isa("Popek-Goldberg Compliant Toy ISA", clean_isa)
    audit_isa("Legacy x86-32 Subset (Table 2.2, p. 25)", legacy_x86_subset)

    # 2. Figure 2.1 (p. 19) relocation & bounds clamping
    vm1_addr0 = 0x100000
    vm1_memsize = 0x040000  # 256 KiB guest-physical region

    normal_guest = VirtualPSW(mode="s", base=0x010000, limit=0x010000, pc=0x0200)
    oversized_guest = VirtualPSW(mode="s", base=0x030000, limit=0x080000, pc=0x0400)

    for label, vpsw in [("Normal guest segment", normal_guest), ("Oversized guest segment", oversized_guest)]:
        ppsw = construct_physical_psw(vm1_addr0, vm1_memsize, vpsw)
        max_host_addr = ppsw.base + ppsw.limit
        vm_upper_bound = vm1_addr0 + vm1_memsize
        assert max_host_addr <= vm_upper_bound, "Safety property violated!"
        print(
            f"[Fig 2.1 VMM] {label}: vPSW(M={vpsw.mode}, B={hex(vpsw.base)}, L={hex(vpsw.limit)}) "
            f"-> pPSW(M={ppsw.mode}, B'={hex(ppsw.base)}, L'={hex(ppsw.limit)}) "
            f"[host_end={hex(max_host_addr)} <= vm_end={hex(vm_upper_bound)}]"
        )


if __name__ == "__main__":
    main()
