#!/usr/bin/env python3
"""Deterministic test runner for all educational examples in this repository."""

import subprocess
import sys
from pathlib import Path

EXAMPLES = [
    "ch01_definitions/virtualization_primitives.py",
    "ch02_popek_goldberg/popek_goldberg_vmm.py",
    "ch03_software_virtualization/engine_selection_policy.py",
    "ch03_software_virtualization/shadow_page_table_sim.py",
    "ch04_x86_vtx_kvm/kvm_exit_dispatch.py",
    "ch05_ept_memory/ept_2d_page_walk.py",
    "ch06_io_virtualization/mmio_read_to_clear.py",
    "ch06_io_virtualization/virtio_ring_and_iommu.py",
    "ch07_arm_virtualization/arm_split_mode_and_vhe.py",
]


def main() -> int:
    root = Path(__file__).resolve().parent
    passed = 0
    for rel in EXAMPLES:
        script = root / rel
        print(f"\n{'=' * 72}\nRUN: python3 {rel}\n{'=' * 72}", flush=True)
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(root),
            check=False,
        )
        if proc.returncode != 0:
            print(f"FAILED: {rel} (exit code {proc.returncode})")
            return proc.returncode
        passed += 1
    print(f"\nALL {passed}/{len(EXAMPLES)} EXAMPLES COMPLETED SUCCESSFULLY.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
