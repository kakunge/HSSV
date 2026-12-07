#!/usr/bin/env python3
"""Original educational model of KVM's VT-x execution and #vmexit dispatch loop.

Verified directly against HSSV PDF p. 67 (Figure 4.4) and p. 59-64 (Figures 4.2-4.3, Table 4.1):
- Swimlanes: User mode (QEMU) | Kernel mode (KVM) | Non-root (Guest vCPU).
- Fast path: Non-IO, non-signal #vmexits handled in kernel loop straight back to vmresume.
- Slow path: PIO/MMIO exits or pending host signals break out of the kernel ioctl to userspace.

Classification: [Original Model] (pure Python stdlib, deterministic, no kernel/device access).
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Dict, List


class ExitReason(Enum):
    CPUID = auto()
    EPT_VIOLATION = auto()
    PIO = auto()
    MMIO = auto()
    EXTERNAL_INTERRUPT = auto()
    DEMO_SHUTDOWN = auto()


@dataclass
class GuestEvent:
    rip: int
    exit_reason: ExitReason
    detail: str
    host_signal_pending: bool = False


@dataclass
class VMCS:
    """Conceptual VMCS subset storing guest RIP and last exit reason (Fig 4.2, p. 59)."""
    guest_rip: int = 0
    exit_reason: ExitReason = ExitReason.CPUID
    exit_detail: str = ""


class KVMSimulator:
    def __init__(self, guest_trace: List[GuestEvent]) -> None:
        self.guest_trace = list(guest_trace)
        self.vmcs = VMCS()
        self.stats: Dict[str, int] = {
            "ioctl_entries": 0,
            "vmresumes": 0,
            "kernel_handled": 0,
            "userspace_io_exits": 0,
            "userspace_signal_exits": 0,
        }

    def _enter_non_root(self) -> GuestEvent:
        """Simulates vmresume -> execute guest -> #vmexit into VMCS."""
        self.stats["vmresumes"] += 1
        event = self.guest_trace.pop(0)
        self.vmcs.guest_rip = event.rip
        self.vmcs.exit_reason = event.exit_reason
        self.vmcs.exit_detail = event.detail
        return event

    def kernel_kvm_run_ioctl(self) -> str:
        """Kernel-mode tight loop from Figure 4.4 (p. 67)."""
        self.stats["ioctl_entries"] += 1
        while self.guest_trace:
            event = self._enter_non_root()
            reason = self.vmcs.exit_reason
            print(f"  [NON-ROOT -> KERNEL] #vmexit at RIP={hex(self.vmcs.guest_rip)} reason={reason.name} ({event.detail})")

            if reason == ExitReason.DEMO_SHUTDOWN:
                self.stats["kernel_handled"] += 1
                print("  [KERNEL -> USER]     Guest requested orderly shutdown")
                return "SHUTDOWN"

            # Figure 4.4 decision 1: Is this an IO exit (PIO or MMIO)?
            if reason in (ExitReason.PIO, ExitReason.MMIO):
                self.stats["userspace_io_exits"] += 1
                print("  [KERNEL -> USER]     IO=yes -> break loop to userspace Handle IO")
                return "HANDLE_IO"

            # Otherwise, handle #vmexit in-kernel (e.g., CPUID, EPT violation, interrupt)
            self.stats["kernel_handled"] += 1
            print(f"  [KERNEL]             Handled {reason.name} in-kernel")

            # Figure 4.4 decision 2: Signal pending?
            if event.host_signal_pending:
                self.stats["userspace_signal_exits"] += 1
                print("  [KERNEL -> USER]     Signal pending=yes -> return to userspace")
                return "SIGNAL_PENDING"

            print("  [KERNEL -> NON-ROOT] Signal pending=no -> fast-path vmresume")
        return "SHUTDOWN"

    def run_userspace_vcpu_thread(self) -> None:
        """Userspace VMM (QEMU-like) outer loop issuing KVM_RUN ioctls."""
        while True:
            print("[USER -> KERNEL]       Issue Guest Execution ioctl (KVM_RUN)")
            outcome = self.kernel_kvm_run_ioctl()
            if outcome == "HANDLE_IO":
                print(f"[USER]                 Handle IO ({self.vmcs.exit_detail}) and resume")
            elif outcome == "SIGNAL_PENDING":
                print("[USER]                 Service pending host signal and resume")
            elif outcome == "SHUTDOWN":
                print("[USER]                 vCPU thread exited cleanly")
                break


def main() -> None:
    print("=== Chapter 4: KVM VM Exit Dispatch Loop (Figure 4.4, p. 67) ===")
    trace = [
        GuestEvent(0x1000, ExitReason.CPUID, "leaf=0x1 feature query"),
        GuestEvent(0x1004, ExitReason.EPT_VIOLATION, "GPA 0x200000 demand-map"),
        GuestEvent(0x1010, ExitReason.PIO, "OUT port=0x3f8 serial byte"),
        GuestEvent(0x1014, ExitReason.EXTERNAL_INTERRUPT, "host timer IRQ", host_signal_pending=True),
        GuestEvent(0x1020, ExitReason.DEMO_SHUTDOWN, "end of the simulated guest trace"),
    ]
    sim = KVMSimulator(trace)
    sim.run_userspace_vcpu_thread()
    print(f"[Summary] {sim.stats}")


if __name__ == "__main__":
    main()
