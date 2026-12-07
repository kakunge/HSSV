#!/usr/bin/env python3
"""Original educational model of Figure 6.10 (p. 95): read-to-clear ICR & MMIO page trapping.

Verified directly against HSSV PDF p. 94-95 (Table 6.1 & Figure 6.10):
- Reading the emulated NIC Interrupt Cause Read (ICR) register returns the pending
  cause bitmask and clears ICR to 0 in this single-threaded model (read-to-clear side effect).
- Because EPT/MMU permissions apply at 4 KiB page granularity, packing read-only STATUS
  on the same MMIO page as read-to-clear ICR forces the hypervisor to trap every STATUS
  read as well, even though STATUS reads have no side effects.

Classification: [Original Model] (pure Python stdlib, deterministic).
"""

from dataclasses import dataclass, field
from typing import Set

PAGE_SIZE = 0x1000  # 4 KiB page granularity


@dataclass
class VirtualNICRegisters:
    """Simplified NIC MMIO register file (offsets modeled after Table 6.1, p. 94)."""
    status_offset: int
    icr_offset: int
    status_val: int = 0x00000083  # Link up, full duplex
    icr_val: int = 0x00000000
    vm_exits: int = 0
    read_protected_pages: Set[int] = field(default_factory=set)

    def __post_init__(self) -> None:
        # Correctness requires trapping reads on the page containing read-to-clear ICR
        self.read_protected_pages.add(self.icr_offset // PAGE_SIZE)

    def raise_interrupt(self, cause_mask: int) -> None:
        self.icr_val |= cause_mask

    def guest_mmio_read(self, offset: int) -> int:
        page = offset // PAGE_SIZE
        if page in self.read_protected_pages:
            self.vm_exits += 1
            return self._hypervisor_emulate_read(offset)
        # Direct read-only mapping: no VM exit required for side-effect-free register
        if offset == self.status_offset:
            return self.status_val
        raise ValueError(f"Unmapped direct-read offset {hex(offset)}")

    def _hypervisor_emulate_read(self, offset: int) -> int:
        if offset == self.icr_offset:
            # Read-to-clear semantics (Figure 6.10, p. 95)
            prev = self.icr_val
            self.icr_val = 0
            return prev
        if offset == self.status_offset:
            return self.status_val
        return 0


def run_tx_workload(label: str, status_off: int, icr_off: int, frames: int) -> None:
    nic = VirtualNICRegisters(status_offset=status_off, icr_offset=icr_off)
    nic.raise_interrupt(0x80)  # TX descriptor written-back cause

    # Verify read-to-clear semantics on ICR
    first_icr = nic.guest_mmio_read(icr_off)
    second_icr = nic.guest_mmio_read(icr_off)
    assert first_icr == 0x80 and second_icr == 0x0

    # Simulate guest driver reading STATUS twice per transmitted frame (p. 95)
    exits_before = nic.vm_exits
    for _ in range(frames):
        _ = nic.guest_mmio_read(status_off)
        _ = nic.guest_mmio_read(status_off)
    status_exits = nic.vm_exits - exits_before

    same_page = (status_off // PAGE_SIZE) == (icr_off // PAGE_SIZE)
    print(
        f"[{label}] STATUS={hex(status_off)} ICR={hex(icr_off)} same_page={same_page} | "
        f"ICR reads=({hex(first_icr)} -> {hex(second_icr)}) | "
        f"STATUS reads={frames * 2}, STATUS VM exits={status_exits}"
    )


def main() -> None:
    print("=== Chapter 6: Read-to-Clear ICR & Page-Granularity Traps (Fig 6.10, p. 95) ===")
    # Legacy packed layout (Table 6.1: STATUS=0x0008, ICR=0x00C0 -> both on page 0)
    run_tx_workload("Packed legacy MMIO ", status_off=0x0008, icr_off=0x00C0, frames=10)
    # Virtualization-friendly layout: STATUS moved to separate read-only page 1
    run_tx_workload("Page-separated MMIO", status_off=0x1008, icr_off=0x00C0, frames=10)


if __name__ == "__main__":
    main()
