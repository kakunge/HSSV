#!/usr/bin/env python3
"""Original educational models of Chapter 6 paravirtual & hardware-assisted I/O mechanics.

Grounded in HSSV Chapter 6:
- Figures 6.4 & 6.11 (p. 85, 97): Descriptor ring batching to amortize doorbell VM exits.
- Figure 6.15 (p. 104): Intel IOMMU (VT-d) BDF-indexed IOVA -> HPA DMA remapping.
- Figure 6.25 & Table 6.3 (p. 117): Posted Interrupts (PI) descriptor coalescing.

Classification: [Original Simulation] (pure Python stdlib, deterministic).
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple


# --- 1. Descriptor Ring Batching (Figures 6.4 & 6.11, p. 85, 97) ---

class ParavirtualRing:
    def __init__(self) -> None:
        self.avail_ring: List[str] = []
        self.used_ring: List[str] = []
        self.doorbell_exits: int = 0

    def enqueue(self, packet: str, notify: bool) -> None:
        self.avail_ring.append(packet)
        if notify:
            self.doorbell_exits += 1
            self._host_drain()

    def _host_drain(self) -> None:
        while self.avail_ring:
            self.used_ring.append(self.avail_ring.pop(0))


# --- 2. IOMMU BDF-Indexed DMA Remapping (Figure 6.15, p. 104) ---

class SimpleIOMMU:
    def __init__(self) -> None:
        # Map PCIe BDF tuple (bus, dev, fn) -> domain IOVA->HPA table
        self._context_tables: Dict[Tuple[int, int, int], Dict[int, int]] = {}

    def attach_device(self, bdf: Tuple[int, int, int], iova_map: Dict[int, int]) -> None:
        self._context_tables[bdf] = dict(iova_map)

    def translate_dma(self, bdf: Tuple[int, int, int], iova: int) -> int:
        domain = self._context_tables.get(bdf)
        if domain is None or iova not in domain:
            raise PermissionError(f"IOMMU DMA fault: BDF={bdf} has no mapping for IOVA={hex(iova)}")
        return domain[iova]


# --- 3. Posted Interrupts Descriptor (Figure 6.25 & Table 6.3, p. 117) ---

@dataclass
class PostedInterruptDescriptor:
    """Conceptual 512-bit PI descriptor tracking PIR bitmap and ON/SN control bits."""
    pir_vectors: Set[int] = field(default_factory=set)
    outstanding_notification: bool = False  # ON bit
    suppress_notification: bool = False     # SN bit
    notification_vector: int = 0xF2         # NV field
    physical_notifications_sent: int = 0

    def post_interrupt(self, guest_vector: int) -> None:
        self.pir_vectors.add(guest_vector)
        if not self.suppress_notification and not self.outstanding_notification:
            self.outstanding_notification = True
            self.physical_notifications_sent += 1

    def cpu_deliver_posted(self) -> List[int]:
        delivered = sorted(self.pir_vectors)
        self.pir_vectors.clear()
        self.outstanding_notification = False
        return delivered


def main() -> None:
    print("=== Chapter 6: Virtio Ring, IOMMU Remapping, and Posted Interrupts ===")

    # 1. Ring batching vs. per-packet notification
    unbatched = ParavirtualRing()
    batched = ParavirtualRing()
    for i in range(8):
        unbatched.enqueue(f"pkt-{i}", notify=True)
        batched.enqueue(f"pkt-{i}", notify=(i == 7))
    print(
        f"[Ring Batching] 8 packets: unbatched exits={unbatched.doorbell_exits}, "
        f"batched exits={batched.doorbell_exits}"
    )

    # 2. IOMMU BDF isolation
    iommu = SimpleIOMMU()
    vf0 = (0x03, 0x10, 0x0)
    vf1 = (0x03, 0x10, 0x1)
    iommu.attach_device(vf0, {0x1000: 0x8A000})
    iommu.attach_device(vf1, {0x1000: 0x9B000})
    print(f"[IOMMU DMAR]    VF0 IOVA 0x1000 -> HPA {hex(iommu.translate_dma(vf0, 0x1000))}")
    print(f"[IOMMU DMAR]    VF1 IOVA 0x1000 -> HPA {hex(iommu.translate_dma(vf1, 0x1000))}")
    try:
        iommu.translate_dma(vf0, 0x2000)
    except PermissionError as exc:
        print(f"[IOMMU DMAR]    Blocked invalid DMA -> {exc}")

    # 3. Posted interrupts coalescing
    pid = PostedInterruptDescriptor()
    pid.post_interrupt(0x40)
    pid.post_interrupt(0x41)  # ON already set -> coalesced without extra notification
    delivered = pid.cpu_deliver_posted()
    print(
        f"[Posted IRQs]   2 device IRQs posted -> physical notifications={pid.physical_notifications_sent}, "
        f"guest vectors delivered={[hex(v) for v in delivered]}"
    )


if __name__ == "__main__":
    main()
