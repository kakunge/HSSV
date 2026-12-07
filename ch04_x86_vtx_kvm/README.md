# Chapter 4: x86-64 CPU Virtualization with VT-x (Book p. 53-70)

**Scope and Classification:** `[Original Model]` Educational Python model of the Intel VT-x root/non-root execution loop and KVM `#vmexit` dispatch architecture.

## Book Concepts Covered

- **Figures 4.1-4.2 (p. 57, 59) & Table 4.1 (p. 60):** Orthogonal VT-x root/non-root operation, VMCS state persistence across `vmresume`/`#vmexit`, and exit-reason categories (privileged instructions, `vmcall`, exceptions/MMIO, EPT violations, external interrupts).
- **Figure 4.3 (p. 64):** KVM first-level `#vmexit` dispatch by `exit_reason` and general-purpose instruction emulation path.
- **Figure 4.4 (p. 67, verified directly against the PDF):** Three-domain KVM execution loop (`User mode` <-> `Kernel mode` <-> `Non-root`):
  - Userspace issues `KVM_RUN` (`ioctl`) -> Kernel enters non-root (`vmresume`) -> Guest executes until `#vmexit`.
  - Kernel handles `#vmexit`. If `IO` (PIO or MMIO exit) -> return to userspace (`Handle IO`). Else if `Signal pending?` -> return to userspace. Otherwise stay in the tight kernel loop and re-enter non-root directly.
- **Historical Measurements (Inventory Only — Not Fabricated):** Tables 4.2-4.3 (p. 68-69) report historical hardware round-trip and VT-x instruction cycle counts across Intel microarchitectures from Prescott (2005) through Broadwell (2015). Because cycle counts depend strongly on specific CPU microarchitecture, microcode, and firmware, this repository does not synthesize benchmark timings.

## Runnable Example

```bash
python3 ch04_x86_vtx_kvm/kvm_exit_dispatch.py
```

### Expected Behavior

Executes a deterministic 5-step guest instruction trace containing a `CPUID` exit (handled in kernel, stays in kernel loop), an `EPT_VIOLATION` exit (handled in kernel, stays in kernel loop), a `PIO` exit (breaks to userspace `Handle IO`), an `EXTERNAL_INTERRUPT` with a pending host signal (breaks to userspace), and a synthetic end-of-trace shutdown, printing every domain transition (`USER -> KERNEL -> NON-ROOT -> KERNEL -> ...`).
