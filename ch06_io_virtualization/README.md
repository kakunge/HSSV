# Chapter 6: x86-64 I/O Virtualization (Book p. 79-122)

**Scope and Classification:** `[Original Model]` and `[Original Simulation]` Educational Python models of key I/O virtualization bottlenecks and hardware-assisted mechanisms from Chapter 6.

## Book Concepts Covered

- **Figure 6.10 (p. 95, verified directly against the PDF) & Table 6.1 (p. 94):** Read-to-clear semantics of the emulated e1000 `ICR` (Interrupt Cause Read) register and **page-granularity trap amplification**: because `STATUS` (frequently read, side-effect-free) and `ICR` (must trap on read so the emulator can clear it) share the same 4 KB MMIO page, `STATUS` cannot be mapped read-only for trap-free guest reads.
- **Figures 6.4 (p. 85) & 6.11 (p. 97):** Descriptor ring batching in paravirtual I/O (virtio) to amortize VM exits across multiple packets.
- **Figure 6.15 (p. 104):** Intel IOMMU (VT-d) IOVA-to-HPA translation indexed by PCIe Bus/Device/Function (BDF) via root/context tables.
- **Figure 6.25 & Table 6.3 (p. 117):** Posted Interrupts (PI) descriptor (`PIR` 256-bit pending vector bitmap, `ON` outstanding notification bit, `SN` suppress notification bit, `NV` notification vector).
- **Historical Measurements (Inventory Only — Not Fabricated):** Table 6.2 (p. 98), Figure 6.21 (p. 111), and Figure 6.24 (p. 114) report historical Netperf/SR-IOV/ELI throughput measurements on specific Linux 3.13/4.4.2 testbeds; these are summarized in the top-level inventory without fabricating synthetic throughput curves.

## Runnable Examples

```bash
python3 ch06_io_virtualization/mmio_read_to_clear.py
python3 ch06_io_virtualization/virtio_ring_and_iommu.py
```

### Expected Behavior

1. `mmio_read_to_clear.py` demonstrates the read-to-clear side effect of `ICR` (second consecutive read returns `0x0`) and compares VM-exit counts for sending 10 packets under (a) packed-page legacy MMIO (`STATUS` and `ICR` on page 0 -> every `STATUS` read traps) vs. (b) page-separated layout (`STATUS` mapped read-only on page 1 -> zero traps on `STATUS` reads).
2. `virtio_ring_and_iommu.py` simulates descriptor-ring batching (8 packets with 1 doorbell kick vs. 8 unbatched kicks), a BDF-indexed IOMMU DMA translation rejecting an unmapped DMA address, and a 64-byte Posted Interrupt descriptor coalescing two device interrupts into a single `ON` notification.
