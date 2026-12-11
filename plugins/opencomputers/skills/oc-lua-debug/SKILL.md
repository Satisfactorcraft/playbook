---
name: oc-lua-debug
description: Diagnose common OpenComputers Lua errors (OC 1.7.x, OpenOS) such as "too long without yielding", "not enough memory", "no such component", nil component proxies, modem and GPU problems. Use when a user pastes an OC error or a program that crashes or hangs.
---

# OpenComputers error triage

Check the error text against this list first, then read the code around the line it names. For API details use the `opencomputers-lua` skill.

| Error or symptom | Usual cause | Fix |
|---|---|---|
| `too long without yielding` | A loop runs without ever yielding to the scheduler. | Add `os.sleep(0)` or wait on `event.pull(timeout)` inside long loops. |
| `not enough memory` | RAM is full: big strings or tables, too many `require`d libraries, no garbage collection. | Free references, process data in chunks, `collectgarbage()`, load libs only when needed, or add RAM (two sticks of the same tier). |
| `no such component` / `component.proxy` returns nil | The address is wrong or the part was removed or never connected (adapter, cable, wrong side). | Look it up with `component.list("type")` at runtime instead of hard-coding addresses; check `component.isAvailable(type)`. |
| `attempt to index a nil value (local 'gpu')` | `component.gpu` or `component.screen` is missing, or the GPU is not bound. | Check that a screen and GPU are installed, then `gpu.bind(screenAddress)`. |
| `attempt to call a nil value (field 'xyz')` | Typo, or that component lacks the method. | Print `component.methods(address)` or `component.doc(address, name)`. |
| `bad argument #n to 'set'` | A GPU call got nil or a number where it wanted text, or vice versa. | Use `tostring()` for text; check coordinates are numbers. |
| Drawing is cut off or on the wrong spot | Resolution is larger than the screen tier supports, or the screen is not bound. | `gpu.maxResolution()` then `gpu.setResolution(w, h)`; tier 1 is 50x16, tier 2 is 80x25, tier 3 is 160x50. |
| Modem receives nothing | Port not opened, wrong card type, or out of range. | `modem.open(port)` on the receiver; wired and wireless cards differ; wireless needs `modem.setStrength`. |
| Message fails to send | Packet too large (default limit is about 8 KB) or too many open ports (default 16). | Split the data, serialize smaller, close unused ports. |
| `not enough energy` | The computer or a component ran dry. | Check the power supply and `computer.energy()` against `computer.maxEnergy()`. |
| Program works once, then hangs | Waiting on an event that never comes. | Give `event.pull` a timeout and handle `nil`. |

Process:
1. Ask for the full error text and the script if they were not given.
2. Match the table; if nothing fits, add temporary `print` lines around the failing call, run again, and read the real values.
3. Fix the cause, not the symptom (do not wrap everything in `pcall` to silence it).
4. Say how to confirm the fix on the in-game computer.
