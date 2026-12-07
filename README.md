# HSSV

Educational, independently written Python models and simulations grounded in *Hardware and Software Support for Virtualization* (Edouard Bugnion, Jason Nieh, Dan Tsafrir, Synthesis Lectures on Computer Architecture, Morgan & Claypool).

Each example isolates one mechanism from the book and runs in an ordinary Python process. The source map uses printed page numbers and distinguishes historical measurements from values computed by the models.

## Quick Start

Requires Python 3.8+ (standard library only, zero external dependencies).

Run all 9 examples in sequence:

```bash
python3 run_all.py
```

Or run any individual example directly:

```bash
python3 ch01_definitions/virtualization_primitives.py
python3 ch02_popek_goldberg/popek_goldberg_vmm.py
python3 ch03_software_virtualization/engine_selection_policy.py
python3 ch03_software_virtualization/shadow_page_table_sim.py
python3 ch04_x86_vtx_kvm/kvm_exit_dispatch.py
python3 ch05_ept_memory/ept_2d_page_walk.py
python3 ch06_io_virtualization/mmio_read_to_clear.py
python3 ch06_io_virtualization/virtio_ring_and_iommu.py
python3 ch07_arm_virtualization/arm_split_mode_and_vhe.py
```

## Book Code, Pseudocode, and Mechanism Inventory (Chapters 1-8)

| Chapter | Printed Pages | Verified Book Figures / Tables | Repository Artifact | Classification |
| :--- | :---: | :--- | :--- | :--- |
| [Ch 1: Definitions](ch01_definitions/README.md) | p. 1-14 | Fig 1.1 (p. 3), Fig 1.3 (p. 9), Table 1.1 (p. 10) | `ch01_definitions/virtualization_primitives.py` | `[Original Simulation]` |
| [Ch 2: Popek & Goldberg Theorem](ch02_popek_goldberg/README.md) | p. 15-28 | Fig 2.1 (p. 19), Tables 2.2-2.3 (p. 25-26) | `ch02_popek_goldberg/popek_goldberg_vmm.py` | `[Original Model]` |
| [Ch 3: Software Virtualization](ch03_software_virtualization/README.md) | p. 29-52 | **Fig 3.1 (p. 37)** engine selection pseudocode; Fig 3.4 (p. 44) shadow page tables; Tables 3.1-3.3 | `ch03_software_virtualization/engine_selection_policy.py`<br>`ch03_software_virtualization/shadow_page_table_sim.py` | `[Original Model]`<br>`[Original Simulation]` |
| [Ch 4: x86-64 CPU with VT-x](ch04_x86_vtx_kvm/README.md) | p. 53-70 | Fig 4.2 (p. 59), Fig 4.3 (p. 64), **Fig 4.4 (p. 67)** KVM exit loop; Table 4.1 (p. 60); Tables 4.2-4.3 (p. 68-69 historical cycles) | `ch04_x86_vtx_kvm/kvm_exit_dispatch.py` | `[Original Model]` + Historical Inventory |
| [Ch 5: x86-64 MMU with EPT](ch05_ept_memory/README.md) | p. 71-78 | Fig 5.1 (p. 73) 24-step 2D page walk; Fig 5.2 (p. 74); Fig 5.3 (p. 76 historical Sandy Bridge TLB miss graph) | `ch05_ept_memory/ept_2d_page_walk.py` | `[Original Model]` + Historical Inventory |
| [Ch 6: x86-64 I/O Virtualization](ch06_io_virtualization/README.md) | p. 79-122 | Table 6.1 (p. 94), **Fig 6.10 (p. 95)** read-to-clear ICR; Figs 6.4/6.11 (p. 85, 97); Fig 6.15 (p. 104); Fig 6.25 & Table 6.3 (p. 117); Table 6.2 & Figs 6.21/6.24 (historical benchmarks) | `ch06_io_virtualization/mmio_read_to_clear.py`<br>`ch06_io_virtualization/virtio_ring_and_iommu.py` | `[Original Model]`<br>`[Original Simulation]` |
| [Ch 7: ARM Virtualization](ch07_arm_virtualization/README.md) | p. 123-146 | Fig 7.1 (p. 125), Fig 7.2 (p. 129), Fig 7.3 (p. 134) split-mode KVM/ARM, Fig 7.4 (p. 145) VHE; Tables 7.1-7.3 (p. 136, 141, 143 historical) | `ch07_arm_virtualization/arm_split_mode_and_vhe.py` | `[Original Model]` + Historical Inventory |
| [Ch 8: Multicore Performance](ch08_performance_evaluation/README.md) | p. 147-162 | Tables 8.1-8.5 (p. 151-157), Fig 8.1 (p. 158) historical ARMv8/x86 KVM vs. Xen evaluation | `ch08_performance_evaluation/README.md` | `[Inventory Only — Historical Benchmark]` |

## Verified Errata & Cross-Reference Notes from the Printed Book

- **Chapter 1 (Figure 1.1c, p. 3 vs. p. 4):** Figure 1.1c draws physical resource `X` below and virtual abstraction `Y` above, whereas the p. 4 Apple Rosetta text assigns `X = PowerPC, Y = x86` in the reverse direction.
- **Chapter 2 (p. 18 vs. p. 19):** The text on p. 18 references "Figure 2.2" three times; the chapter contains only Figure 2.1 (p. 19), which those references describe.
- **Chapter 3 (Figure 3.1, p. 37):** Plain-text PDF extraction drops mathematical operators in line 7 (`>=`, `¬`, `||`); verified directly against the rendered PDF page (`(eflags.iopl >= cpl) || (¬eflags.if)`).
