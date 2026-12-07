#!/usr/bin/env python3
"""Original educational simulation of Shadow Page Tables (HSSV Section 3.2.5 & Figure 3.4, p. 42-44).

Addresses in this model are page indices. The translation path does not model
byte offsets, access checks, or instruction execution.

Models:
- Guest page table (GVA -> GPA) stored in guest-physical memory.
- VMM memory map (GPA -> HPA).
- Shadow page table (GVA -> HPA) loaded into the physical MMU.
- Hidden page faults (valid in guest PT, not yet populated in shadow PT)
  vs. true guest page faults (invalid in guest PT).
- Write-protection traces on guest page-table pages to keep shadow entries coherent.

Classification: [Original Simulation] (pure Python stdlib, deterministic).
"""

from dataclasses import dataclass
from typing import Dict, Optional, Set


@dataclass
class PTE:
    frame: int
    writable: bool = True
    present: bool = True


class ShadowMMUSimulator:
    def __init__(self, gpa_to_hpa: Dict[int, int], guest_pt_gpa: int) -> None:
        self.gpa_to_hpa = gpa_to_hpa
        self.guest_pt_gpa = guest_pt_gpa
        self.guest_pt: Dict[int, PTE] = {}
        self.shadow_pt: Dict[int, PTE] = {}
        self.write_protected_gpas: Set[int] = {guest_pt_gpa}
        self.hidden_faults = 0
        self.true_guest_faults = 0
        self.pt_write_traps = 0

    def guest_install_pte(self, gva: int, gpa: int, writable: bool = True) -> None:
        """Guest OS writes to its own page table page, triggering a VMM write-protect trap."""
        if self.guest_pt_gpa in self.write_protected_gpas:
            self.pt_write_traps += 1
        self.guest_pt[gva] = PTE(frame=gpa, writable=writable, present=True)
        # Invalidate any stale shadow mapping for this GVA
        self.shadow_pt.pop(gva, None)

    def hardware_translate(self, gva: int) -> Optional[int]:
        """Simulates hardware MMU lookup using the shadow page table."""
        shadow_entry = self.shadow_pt.get(gva)
        if shadow_entry and shadow_entry.present:
            return shadow_entry.frame

        # Hardware raises #PF -> VMM inspects guest page table
        guest_entry = self.guest_pt.get(gva)
        if guest_entry is None or not guest_entry.present:
            self.true_guest_faults += 1
            return None  # VMM injects #PF into guest OS

        # Hidden page fault: valid in guest PT, populate shadow PT and resume guest
        self.hidden_faults += 1
        hpa = self.gpa_to_hpa[guest_entry.frame]
        # Protect guest PT pages from direct guest writes in shadow PT
        shadow_writable = guest_entry.writable and (guest_entry.frame not in self.write_protected_gpas)
        self.shadow_pt[gva] = PTE(frame=hpa, writable=shadow_writable, present=True)
        return hpa


def main() -> None:
    print("=== Chapter 3: Shadow Page Table Simulation (Figure 3.4, p. 44) ===")
    gpa_to_hpa = {0x10: 0x500, 0x11: 0x501, 0x20: 0x620}
    sim = ShadowMMUSimulator(gpa_to_hpa=gpa_to_hpa, guest_pt_gpa=0x10)

    # Guest OS maps GVA 0x1 -> GPA 0x11
    sim.guest_install_pte(gva=0x1, gpa=0x11)
    hpa1 = sim.hardware_translate(gva=0x1)
    print(f"Access 1 (GVA 0x1): HPA={hex(hpa1)} (hidden_faults={sim.hidden_faults})")

    # Second access hits populated shadow PT with zero VMM intervention
    hpa2 = sim.hardware_translate(gva=0x1)
    print(f"Access 2 (GVA 0x1): HPA={hex(hpa2)} (hidden_faults={sim.hidden_faults}, shadow hit)")

    # Guest remaps GVA 0x1 -> GPA 0x20 (write-protect trap invalidates stale shadow PTE)
    sim.guest_install_pte(gva=0x1, gpa=0x20)
    hpa3 = sim.hardware_translate(gva=0x1)
    print(f"Access 3 (remapped GVA 0x1): HPA={hex(hpa3)} (pt_write_traps={sim.pt_write_traps}, hidden_faults={sim.hidden_faults})")

    # Access to unmapped GVA 0x9 -> true guest #PF injected
    res = sim.hardware_translate(gva=0x9)
    print(f"Access 4 (unmapped GVA 0x9): result={res} (true_guest_faults={sim.true_guest_faults})")


if __name__ == "__main__":
    main()
