# Chapter 1: Definitions (Book p. 1-14)

**Scope and Classification:** `[Original Simulation]` Educational Python models grounded in Chapter 1 of *Hardware and Software Support for Virtualization* (Bugnion, Nieh, Tsafrir).

## Book Concepts Covered

- **Figure 1.1 (p. 3):** Three foundational virtualization implementation techniques:
  1. **Multiplexing** (space partitioning and time scheduling)
  2. **Aggregation** (combining multiple physical resources into one logical abstraction)
  3. **Emulation** (software indirection exposing an interface not natively provided by the backing resource)
- **Figure 1.3 (p. 9) and Table 1.1 (p. 10-11):** Front-end vs. back-end separation in a sketch hypervisor (multiplexed CPU/memory vs. emulated I/O devices).

## Runnable Example

```bash
python3 ch01_definitions/virtualization_primitives.py
```

### Expected Behavior

Prints deterministic demonstrations of:
1. Space multiplexing (partitioning physical frames across two isolated VMs) and time multiplexing (round-robin vCPU scheduling with register context save/restore).
2. Storage aggregation (striping logical block reads/writes across three physical disks behind a single block interface).
3. Front-end/back-end I/O emulation (mapping a canonical virtual block device to a file-backed buffer).
