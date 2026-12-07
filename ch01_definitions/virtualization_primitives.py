#!/usr/bin/env python3
"""Original educational simulation of Chapter 1 virtualization primitives.

Grounded in HSSV Chapter 1:
- Figure 1.1 (p. 3): Multiplexing, Aggregation, and Emulation.
- Section 1.5 & Table 1.1 (p. 8-11): Multiplexed PE vs. Emulated I/O front-end/back-end.

Classification: [Original Simulation] (pure Python stdlib, deterministic).
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# --- 1. Space & Time Multiplexing (Figure 1.1a, p. 3) ---

class MemorySpaceMultiplexer:
    """Partitions a physical frame pool across isolated VMs (enforced modularity)."""

    def __init__(self, total_frames: int) -> None:
        self._frames: List[str] = ["<free>"] * total_frames
        self._vm_maps: Dict[str, Dict[int, int]] = {}

    def allocate_vm(self, vm_id: str, num_frames: int) -> None:
        free_indices = [i for i, owner in enumerate(self._frames) if owner == "<free>"]
        if len(free_indices) < num_frames:
            raise MemoryError(f"Not enough physical frames for {vm_id}")
        mapping: Dict[int, int] = {}
        for guest_pfn, host_pfn in enumerate(free_indices[:num_frames]):
            self._frames[host_pfn] = vm_id
            mapping[guest_pfn] = host_pfn
        self._vm_maps[vm_id] = mapping

    def translate(self, vm_id: str, guest_pfn: int) -> int:
        if guest_pfn not in self._vm_maps[vm_id]:
            raise PermissionError(f"{vm_id}: guest PFN {guest_pfn} out of bounds")
        return self._vm_maps[vm_id][guest_pfn]


@dataclass
class VirtualCPU:
    vm_id: str
    pc: int = 0
    acc: int = 0


class TimeMultiplexedScheduler:
    """Round-robin time multiplexer saving/restoring vCPU register files."""

    def __init__(self, vcpus: List[VirtualCPU]) -> None:
        self.vcpus = vcpus
        self.active_regs: Tuple[int, int] = (0, 0)

    def run_ticks(self, ticks: int) -> List[str]:
        trace: List[str] = []
        for tick in range(ticks):
            vcpu = self.vcpus[tick % len(self.vcpus)]
            # Restore incoming vCPU state into physical register file
            pc, acc = vcpu.pc, vcpu.acc
            # Execute one quantum of work
            pc += 4
            acc += 10
            # Save outgoing vCPU state back to memory
            vcpu.pc, vcpu.acc = pc, acc
            self.active_regs = (pc, acc)
            trace.append(f"tick={tick} run={vcpu.vm_id} saved(pc={pc}, acc={acc})")
        return trace


# --- 2. Aggregation (Figure 1.1b, p. 3-4) ---

class StripedDiskAggregator:
    """Aggregates N small physical disks into a single striped virtual block device."""

    def __init__(self, num_disks: int, blocks_per_disk: int) -> None:
        self.num_disks = num_disks
        self.disks: List[List[str]] = [
            [""] * blocks_per_disk for _ in range(num_disks)
        ]

    def write_block(self, logical_lba: int, data: str) -> Tuple[int, int]:
        disk_id = logical_lba % self.num_disks
        sector = logical_lba // self.num_disks
        self.disks[disk_id][sector] = data
        return disk_id, sector

    def read_block(self, logical_lba: int) -> str:
        disk_id = logical_lba % self.num_disks
        sector = logical_lba // self.num_disks
        return self.disks[disk_id][sector]


# --- 3. Emulation: Front-end / Back-end Split (Figure 1.1c & Table 1.1, p. 4, 10-11) ---

@dataclass
class EmulatedBlockDevice:
    """Canonical front-end block interface backed by an in-memory file buffer."""

    model_name: str = "Canonical-IDE-Disk"
    backing_store: Dict[int, str] = field(default_factory=dict)
    intercepts: int = 0

    def guest_write_sector(self, sector: int, payload: str) -> None:
        self.intercepts += 1
        self.backing_store[sector] = payload

    def guest_read_sector(self, sector: int) -> str:
        self.intercepts += 1
        return self.backing_store.get(sector, "<zero-sector>")


def main() -> None:
    print("=== Chapter 1: Virtualization Primitives (Fig 1.1 & Table 1.1) ===")

    # 1a. Space Multiplexing
    mem = MemorySpaceMultiplexer(total_frames=6)
    mem.allocate_vm("VM-A", 3)
    mem.allocate_vm("VM-B", 2)
    print(f"[Space Multiplexing] VM-A GPFN 2 -> HPFN {mem.translate('VM-A', 2)}")
    print(f"[Space Multiplexing] VM-B GPFN 1 -> HPFN {mem.translate('VM-B', 1)}")

    # 1b. Time Multiplexing
    sched = TimeMultiplexedScheduler([VirtualCPU("VM-A"), VirtualCPU("VM-B")])
    for line in sched.run_ticks(4):
        print(f"[Time Multiplexing]  {line}")

    # 2. Aggregation
    raid0 = StripedDiskAggregator(num_disks=3, blocks_per_disk=4)
    loc = raid0.write_block(logical_lba=5, data="inode-block-42")
    val = raid0.read_block(logical_lba=5)
    print(f"[Aggregation]        logical LBA 5 -> (disk={loc[0]}, sector={loc[1]}), read='{val}'")

    # 3. Emulation (front-end / back-end)
    vdev = EmulatedBlockDevice()
    vdev.guest_write_sector(0, "MBR-boot-sector")
    boot = vdev.guest_read_sector(0)
    print(
        f"[Emulation]          front-end={vdev.model_name}, "
        f"sector0='{boot}', hypervisor_intercepts={vdev.intercepts}"
    )


if __name__ == "__main__":
    main()
