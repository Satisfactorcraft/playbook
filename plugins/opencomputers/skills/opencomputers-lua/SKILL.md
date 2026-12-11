---
name: "opencomputers-lua"
description: "Use when writing, debugging or reviewing Lua for OpenComputers (OC 1.7.x, MC 1.12.2 / ATM3) on OpenOS: component API, events, networking, GPU/RAM limits, servers and tablets."
---

# OpenComputers Lua (OC 1.7.x / OpenOS)

Target: OpenComputers 1.7.x on Minecraft 1.12.2 (ATM3), OpenOS. Main hardware: Tier 3 servers in racks (also used as "clients"), sometimes one tablet.

## Ground rules
- NEVER invent component methods. If unsure a method exists in 1.7.x, say so and feature-detect: `if gpu.allocateBuffer then ... end`.
- Never hardcode resolution, color depth or RAM. Query at runtime (`gpu.maxResolution()`, `gpu.maxDepth()`, `computer.totalMemory()`). The tablet is the weakest device, so code must degrade gracefully on it.
- Lua version depends on the CPU architecture setting (5.2 or 5.3). Check `_VERSION`. No Lua 5.4 features. `bit32` only exists in 5.2; 5.3 has native bitwise ops.
- Prefer OpenOS libs (`component`, `event`, `term`, `filesystem`, `serialization`, `thread`, `shell`, `text`, `unicode`, `keyboard`) over raw `computer.pullSignal`, except for tight custom loops.

## Component API
- `component.list(filter, exact)` returns an iterator of `address, type`. `component.proxy(addr)` gives a proxy.
- `component.<type>` (e.g. `component.modem`) is the PRIMARY component and throws if none exists. Guard with `component.isAvailable("modem")`.
- Multiple of the same type (several GPUs/screens/modems): iterate `component.list` and proxy explicitly. Don't rely on the primary.
- `component.get("abc")` resolves a short address prefix.
- Component count is capped by CPU tier (servers extend this via component buses). If components "disappear", suspect the cap before blaming code.
- Direct calls run immediately; indirect calls cost a tick. GPU calls draw from a per-tick budget, so heavy redraw loops throttle themselves.

## Events & yielding
- `event.pull([timeout], [name], ...)` filters by name and leading args. `event.pullFiltered(timeout, fn)` takes a custom filter.
- `event.listen(name, cb)` callbacks only run while SOMETHING pulls events (incl. `os.sleep`). Returning `false` from a callback unregisters it. Errors inside listeners are logged (/tmp/event.log), not thrown. Always `event.ignore` on exit or listeners leak across program runs.
- `event.timer(interval, cb, times)` has the same rule: only fires while events are pulled. Use `math.huge` for infinite.
- "too long without yielding": a computer must yield within a few seconds (config timeout, default 5s). Long loops (parsing, indexing, sorting big vaults) need periodic `os.sleep(0)`.
- The signal queue is limited (~256). Bursty network traffic plus a slow consumer means DROPPED signals.
- Ctrl+C (soft) queues an `interrupted` event; Ctrl+Alt+C (hard) raises an error out of `event.pull`. Wrap main loops so cleanup (ignore listeners, close ports, restore screen) runs either way.
- Common signatures:
  - `key_down`: `_, keyboardAddr, char, code, player`
  - `touch` / `drag` / `drop`: `_, screenAddr, x, y, button, player`
  - `scroll`: `_, screenAddr, x, y, direction, player`
  - `modem_message`: `_, localAddr, remoteAddr, port, distance, ...payload`
  - `component_added` / `component_removed`: `_, addr, type`

## Networking (modem / linked card)
- Receiving requires `modem.open(port)`. Close ports on exit. `modem.isOpen(port)`.
- `modem.send(addr, port, ...)` for unicast, `modem.broadcast(port, ...)` for broadcast. Ports 1 to 65535.
- Payload values: only nil, boolean, number, string. NO tables. Serialize with `serialization.serialize` / `unserialize`.
- `serialization.unserialize` uses `load` internally. Treat remote input as untrusted: validate structure after decoding, or use a simple custom format for protocol headers.
- Packet limits (defaults, configurable server-side): ~8 KB total size and max 8 values per message. Query `modem.maxPacketSize()` instead of hardcoding. Big files MUST be chunked.
- No delivery guarantees, no ordering guarantees, no acks. Wireless drops out of range (`modem.setStrength`, check `modem.isWireless()`). For anything like a file server: request IDs, chunk sequence numbers, acks, timeouts, retries.
- Identify peers by `remoteAddr` (the sender's modem address), not by anything inside the payload.
- Linked card (`tunnel`): paired, no ports, `tunnel.send(...)`. Arrives as `modem_message` with port 0 and distance 0. Works across dimensions.
- Relays/switches forward between networks. Wired distance is 0.
- Rack servers: network connectivity depends on rack side/relay configuration. If a server can't see the network, check the rack config before the code.

## Hardware limits
- Screen + GPU tier decide max resolution: T1 50x16, T2 80x25, T3 160x50. Color depth: T1 1-bit, T2 4-bit, T3 8-bit. Always query; the tablet may be lower than the servers.
- GPU: minimize `setForeground`/`setBackground` changes (expensive), batch text into long `gpu.set` strings, use `gpu.fill` for clearing areas, redraw only dirty regions. `gpu.copy` for scrolling.
- `gpu.set` works in unicode chars. `#str` counts BYTES. Use `unicode.len`, `unicode.sub`, and `unicode.wlen` for wide chars (CJK) when laying out text.
- RAM: Tier 3.5 memory = 1 MB per stick max, T3 = 768 KB. Lua strings and tables eat RAM fast. Don't `read("*a")` large files; stream in chunks. Check `computer.freeMemory()` in long-running daemons.
- HDD sizes are small (T3 HDD ~4 MB). `/tmp` is a small RAM-backed tmpfs, wiped on reboot.
- Energy: computers stop without power. `computer.energy()` / `computer.maxEnergy()`. Tablets run on battery, so avoid busy loops there.
- Timing: `computer.uptime()` for real elapsed time. `os.time()` is in-game time.

## OpenOS quirks
- `require` caches in `package.loaded`. After editing a library, `package.loaded["name"] = nil` or reboot, otherwise the OLD version runs.
- Library search path includes `/lib`, `/usr/lib`, `/home/lib`. Programs go in `/home/bin` (on PATH).
- Daemons: `/etc/rc.d/<name>.lua` with global `start()`/`stop()` functions; enable with `rc <name> enable`. Use this for server scripts instead of autorun hacks.
- `thread` lib: cooperative threads (`thread.create(fn)`, `t:kill()`, `thread.waitForAll`). Still cooperative, so no blocking loop without yields.
- `filesystem.list(path)` returns an iterator; directory names end with `/`. Use `filesystem.concat` for paths. Always close file handles (open handle count is limited).
- `shell.parse(...)` splits args and `-x`/`--opt` options.
- `term` (cursor-aware, `term.read`, `term.clear`, `term.setCursor`) vs direct `gpu` drawing: don't mix them carelessly in one UI, or the cursor and the screen state desync.
- `text` helpers: `text.trim`, `text.padRight`, `text.padLeft`, `text.tokenize`, `text.wrap`.
- `keyboard.keys` maps key names to codes; `keyboard.isControlDown()`, `keyboard.isShiftDown()`.

## When reviewing or debugging code
1. Check for unguarded primary component access (`component.foo` with no availability check).
2. Check every long loop for yields.
3. Check network code for: closed ports, table payloads, missing chunking, no timeout/retry, trusting payload identity.
4. Check UI code for hardcoded resolution and byte-vs-char length bugs.
5. Check for leaked listeners/timers and stale `package.loaded` during dev.
6. If behaviour depends on server config (packet size, timeouts, ranges), say so explicitly instead of guessing.