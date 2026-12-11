---
name: "oc-design"
description: "Make OpenComputers screens look like a polished dark dashboard (cards, big pixel digits, smooth bars, quadrant charts). Use for any OC UI, dashboard, monitor or status screen."
---

# oc-design: dark dashboard style for OpenComputers

Use this whenever you build or restyle a screen UI for OpenComputers (OC 1.7.x, OpenOS, ATM3 / MC 1.12.2):
dashboards, monitors, status pages, control panels. Target is **Tier 3 GPU + Tier 3 screen, 160 x 50, 256 colours**.
Lean on the `opencomputers-lua` skill for component APIs. This skill decides how the page LOOKS and gives you the drawing kit.

The reference is a fusion/power "BASE OVERVIEW" page: near-black background, slightly lighter cards, a coloured
accent bar on every card title, one huge white pixel-digit number, muted labels with bright values, gradient
bars and a green area chart with an orange highlight for unusual samples.

## How to work

1. Write `ui.lua` (below) to `/home/lib/ui.lua` **verbatim**, unless the user already has it. Don't rewrite or "simplify" it.
2. Build the program on top of it: `local ui = require("ui")`, read data in `update(t)`, paint everything in `draw()`,
   start with `ui.run{poll = 1, update = update, draw = draw, key = key}`. The example app at the bottom is the template.
3. Always give the program a `demo` mode with fake but plausible data (smooth sines plus a burst now and then),
   so the user can preview the look without the real machines. Prefill history so the chart isn't empty at start.
4. Before finishing, check every coordinate against the 160 x 50 grid: nothing past x 159 / y 49, no text running into a card edge.

## The look, rule by rule

### Colour: 16 theme colours, loaded into the GPU palette
- Exactly these 16 slots (`ui.T.name`); `ui.run` loads them into the palette so they show up **exact** instead of being
  snapped to OC's fixed 256 colours. That is most of why the style looks clean. Never use random hex values for text or backgrounds.
- Layers, darkest to lightest: `bg` 0x07090D (screen) < `hdr` 0x0E1319 (header) < `card` 0x121821 < `trk` 0x1F2835 (bar track, inactive chip).
- Text hierarchy: `wht` = titles and hero numbers, `txt` = values, `mut` = labels, `dim` = hints, axis, "0%/100%" captions.
- Lines: `line` for dividers, `grid` for chart dots.
- Semantic colours, never decorative: `grn` good/OK, `yel` warning, `org` unusual / above normal, `red` bad/emergency,
  `cyn` supply / input / info, `vio` sources / producers. Secondary blue `ui.BLU`, active chip `ui.ACT`.
- Plain RGB (positive numbers) only for gradients and mixes (`ui.mix`, `ui.ramp`), never for the base UI.

### Layout grid (160 x 50)
- Header: rows 0-2, `hdr` background. `▌` in cyan at x 2, title in `wht` at x 4, nav words in `mut` joined by `  ·  `.
  Right side: `● LIVE` (or `DEMO` in yellow), then the clock in `txt` ending at x 156.
- Body starts at row 4. Main card on the left (x 1, w 102, h 45), right column of stacked cards (x 105, w 54).
  Gaps: 2 columns between columns, 1 row between stacked cards. The background shows through the gaps, so don't draw borders.
- Footer: row 49, no background. `●` + status message on the left (`mut` when all is well, the alert colour otherwise),
  key hints on the right in `dim`, joined by `  ·  `.
- Card anatomy: `card` fill; title row = card y + 1; accent `▌` at the card's x; title `wht` at x + 2 (x + 3 for the wide
  main card), optional sub-title in `mut` right after; status `● WORD` right-aligned at the inner right edge.
  Content starts 2 rows under the title. Inner right edge = x + w - 3.
- No box-drawing frames around cards. Separation comes from fill colour only. Thin `─` dividers in `line` separate sections inside a card.

### Typography
- Labels are UPPERCASE and muted (`EFFICIENCY`, `AVERAGE · 5M`). Row labels inside lists are Sentence case (`Temperature`).
- Values are right-aligned to the card's inner right edge (`ui.kv`). Label-over-value tiles (`ui.tile`) go side by side in a 2 x 2 block.
- One **hero number** per page: `ui.hero` (5x7 font, pixels 2 columns wide, 7 rows tall), unit in `txt` on its bottom row.
  Turn it orange when the value is unusual.
- Card-level numbers: `ui.med` (half-block digits, 4 rows). Colour them with a ramp when the number is a health/fill value.
- Numbers: 3 significant digits + SI prefix (`117 kRF/t`, `3.75 MRF/t`, `64.0 GRF`). Use `ui.si(v, unit)`.
  Glue the prefix to short units (`kRF/t`, `MB`) but give word units a space: `ui.si(v, " items")` gives `48.5 M items`, not `Mitems`.
- Deltas: `▲ 3.1%` / `▼ 12.0%` (`ui.delta`) with a muted "vs 5 min ago" under it. Orange when it moved the bad way, green otherwise.
- Separator dot is always `·` with two spaces each side.

### Bars, charts, status
- Bars are 1 row of smooth 1/8 blocks on a `trk` track (`ui.hbar`). Fill with a ramp: `ui.RAMP.good` (full = good: efficiency),
  `ui.RAMP.fill` (storage level), `ui.RAMP.load` (full = bad: usage, heat). `0%` / `100%` captions in `dim` underneath.
- Composition = one stacked bar (`ui.stack`) + a legend list: colour swatch cell, name in `txt`, amount right-aligned, percent in `mut`.
- Charts (`ui.chart`): area graph with 2 samples per column and 2 levels per row (quadrant blocks). Green gradient
  normally, orange for samples `hot(v)` flags as unusual. Dotted `·` grid lines at nice steps, axis labels with units
  right-aligned left of the plot, `┬` ticks with time labels (`-5m … now`) under a `dim` axis line. Optional dashed reference
  line (`ref`, e.g. supply) in cyan, but only when it doesn't squash the data into the bottom.
- Over the chart: range name in `mut` (`LAST 5 MINUTES`) on the left, legend on the right (`ui.legend`).
- Range chips (`ui.tabs`): ` 5m ` ` 1h `, active = `wht` on `ui.ACT`, others `mut` on `trk`. Touchable, plus number keys 1-4.
- Every card has a status word: `● STABLE`, `● FULL`, `● CHARGING`, `● 3 / 4 BUSY`, always coloured by meaning.
- Empty states are part of the design: say what's missing in `mut` and how to fix it in `dim` (`ui.empty`), e.g.
  "No energy storage found." / "Run  overview scan  or  overview setup."
- Emergencies: `ui.banner` flashes the header red (toggle `flash` every second), touch or M mutes. Nothing else blinks, ever.

### Behaviour that keeps it smooth
- Everything goes through the frame buffer; `ui.present` sends only changed cells and groups runs with the same colours
  into one `gpu.set`. Never call `gpu.set` / `gpu.fill` directly in a page.
- Redraw on poll (1 s) and on input only. Throttle slow component calls (capacity, names) to every 10-30 s.
- Data reading is wrapped in `pcall`; a missing component means an empty state, never a crash.
- Keep the source file pure ASCII and write glyphs as UTF-8 byte escapes (`"\226\150\136"`), like `ui.G` does.
- `Q` quits and `ui.cleanup` restores the palette and clears the screen.

## Don'ts
- No rainbow cards, no saturated backgrounds, no white or bright fills behind text (except the active chip and the emergency banner).
- No box-drawing borders around every panel, no ASCII-art titles, no centred everything. Text is left-aligned, numbers right-aligned.
- No more than one hero number. If everything is big, nothing is.
- Don't show raw numbers with 9 digits or random decimals. Always `ui.si` / `ui.num`.
- Don't use colour alone for meaning: pair it with a word (`● DRAINING`) or a sign (`+`, `▲`).

## ui.lua API (quick reference)
| Call | Does |
|---|---|
| `ui.run{poll, update(t), draw(), key(code)->bool}` | main loop, touch dispatch, Q quits, cleanup |
| `ui.header{title, nav, status, statusCol, clock}` | top bar |
| `X, X1 = ui.card(x, y, w, h, {title, sub, accent, status, statusCol, pad})` | card, returns inner left/right columns |
| `ui.hero(x, y, "117", "kRF/t", col)` / `ui.big` / `ui.med` | pixel digits (`ui.bigW`, `ui.medW` measure width) |
| `ui.tile(x, y, label, value, col)` / `ui.kv(x, x1, y, label, value, col)` | label-value pairs |
| `ui.hbar(x, y, w, frac, colOrRamp)` / `ui.stack(x, y, w, parts, total)` | bars |
| `ui.chart{x, y, w, h, values, unit, ref, hot, ticks, flat}` | area chart, returns ymax, avg, peak |
| `ui.history(cap)`, `ui.push(h, v)`, `ui.series(h, w)` | sample ring + resample to w columns |
| `ui.tabs(x, y, {"5m","1h"}, active, onPick)` / `ui.status(x1, y, word, col)` / `ui.legend` / `ui.delta` / `ui.empty` | small parts |
| `ui.footer(msg, col, hints)` / `ui.banner(msgs, flash, onTouch)` | bottom row / emergency |
| `ui.text`, `ui.textR`, `ui.textC`, `ui.put`, `ui.fill`, `ui.hline`, `ui.vline`, `ui.hit` | primitives, 0-based |
| `ui.si`, `ui.signed`, `ui.num`, `ui.pct`, `ui.dur`, `ui.clip`, `ui.clock(tz)`, `ui.mix`, `ui.ramp` | formatting / colour |

## ui.lua (write this file verbatim)

```lua
-- ui.lua: dashboard kit for OpenComputers (OC 1.7.x, OpenOS). Tier 3 GPU + Tier 3 screen, 160 x 50.
-- Put it in /home/lib/ui.lua (or /lib/ui.lua) and   local ui = require("ui")
-- Pure ASCII file: every non-ASCII glyph is written as a UTF-8 byte escape.
-- Coordinates are 0-based (x 0..159, y 0..49). Colours: a negative number is a theme palette slot (ui.T.name),
-- a positive number is plain RGB (only for values the palette has no slot for: gradients, mixes).
local component, computer, event = require("component"), require("computer"), require("event")
local floor, max, min, ceil, abs = math.floor, math.max, math.min, math.ceil, math.abs
local ui = {W = 160, H = 50}

-- ===== glyphs =====
local G = {FULL = "\226\150\136", UP = "\226\150\128", DN = "\226\150\132", BAR = "\226\150\140", H = "\226\148\128", V = "\226\148\130",
  TD = "\226\148\172", DOT = "\194\183", UPA = "\226\150\178", DNA = "\226\150\188", CIR = "\226\151\143",
  LEFT = {"\226\150\143", "\226\150\142", "\226\150\141", "\226\150\140", "\226\150\139", "\226\150\138", "\226\150\137"}}   -- left 1/8 .. 7/8
G.Q = {[0] = " ", "\226\150\152", "\226\150\157", "\226\150\128", "\226\150\150", "\226\150\140", "\226\150\158", "\226\150\155",   -- quadrants: UL + 2 UR + 4 LL + 8 LR
  "\226\150\151", "\226\150\154", "\226\150\144", "\226\150\156", "\226\150\132", "\226\150\153", "\226\150\159", "\226\150\136"}
ui.G = G

-- ===== theme: exactly 16 entries, loaded into the GPU palette so the colours come out exact =====
ui.THEME = {{"bg", 0x07090D}, {"hdr", 0x0E1319}, {"card", 0x121821}, {"trk", 0x1F2835}, {"txt", 0xD5DDE8}, {"wht", 0xF3F6FA},
  {"mut", 0x6F7F92}, {"dim", 0x56657A}, {"line", 0x222D3A}, {"grid", 0x2B3646}, {"cyn", 0x38BDF8}, {"grn", 0x34D399},
  {"yel", 0xFACC15}, {"org", 0xFB923C}, {"red", 0xF87171}, {"vio", 0xC084FC}}
local T, C = {}, {}   -- T.name = palette slot (negative), C.name = its RGB (for mixing)
for i, c in ipairs(ui.THEME) do T[c[1]], C[c[1]] = -i, c[2] end
ui.T, ui.C = T, C
ui.ACT, ui.BLU = 0x1D4E89, 0x60A5FA   -- active tab background, secondary blue (plain RGB, no slot left)

-- ===== colour maths =====
local function rgb(c) return floor(c / 65536) % 256, floor(c / 256) % 256, c % 256 end
function ui.mix(a, b, t)
  if a < 0 then a = C[ui.THEME[-a][1]] end; if b < 0 then b = C[ui.THEME[-b][1]] end
  t = max(0, min(1, t)); local ar, ag, ab = rgb(a); local br, bg, bb = rgb(b)
  return floor(ar + (br - ar) * t + 0.5) * 65536 + floor(ag + (bg - ag) * t + 0.5) * 256 + floor(ab + (bb - ab) * t + 0.5)
end
function ui.ramp(st, t)   -- st = {{pos, rgb}, ...} sorted by pos
  if t <= st[1][1] then return st[1][2] end
  for i = 2, #st do if t <= st[i][1] then local a, b = st[i - 1], st[i]; return ui.mix(a[2], b[2], (t - a[1]) / (b[1] - a[1])) end end
  return st[#st][2]
end
ui.RAMP = {
  good = {{0, C.red}, {0.5, C.org}, {0.8, C.yel}, {1, C.grn}},    -- efficiency, health: full = good
  fill = {{0, C.red}, {0.25, C.org}, {0.5, C.yel}, {0.8, C.grn}}, -- storage level
  load = {{0, C.grn}, {0.6, C.yel}, {0.8, C.org}, {1, C.red}},    -- usage, heat: full = bad
}

-- ===== number formats: 3 significant digits, SI prefix glued to the unit =====
function ui.scale(v) local a = abs(v)
  if a >= 1e12 then return v / 1e12, "T" elseif a >= 1e9 then return v / 1e9, "G" elseif a >= 1e6 then return v / 1e6, "M" elseif a >= 1e3 then return v / 1e3, "k" end
  return v, "" end
function ui.num(x) local a = abs(x)
  if a >= 100 then return string.format("%d", floor(x + 0.5)) elseif a >= 10 then return string.format("%.1f", x) end
  return string.format("%.2f", x) end
function ui.si(v, unit) if not v then return "--" end local s, p = ui.scale(v); return ui.num(s) .. " " .. p .. (unit or "") end
function ui.signed(v, unit) if not v then return "--" end return (v >= 0 and "+" or "-") .. ui.si(abs(v), unit) end
function ui.pct(f, dec) return string.format("%." .. (dec or 1) .. "f%%", f * 100) end
function ui.dur(s)
  s = floor(s + 0.5); local d, h, m = floor(s / 86400), floor(s % 86400 / 3600), floor(s % 3600 / 60)
  if d > 0 then return d .. "d " .. h .. "h" elseif h > 0 then return h .. "h " .. string.format("%02d", m) .. "m" end
  return m .. "m " .. string.format("%02d", s % 60) .. "s"
end
function ui.niceStep(x) local e = 10 ^ floor(math.log(x, 10)); local f = x / e
  return (f <= 1 and 1 or f <= 2 and 2 or f <= 2.5 and 2.5 or f <= 5 and 5 or 10) * e end
function ui.ulen(s) return select(2, tostring(s):gsub("[^\128-\191]", "")) end
function ui.clip(s, n) s = tostring(s); if ui.ulen(s) <= n then return s end
  local out, k = {}, 0; for c in s:gmatch("[\0-\127\194-\244][\128-\191]*") do k = k + 1; if k > n then break end; out[k] = c end
  return table.concat(out) end

-- ===== real-world clock (OC has no wall clock: the file time of a scratch file is UTC) =====
local rtOff, rtAt = 0, -1e9
function ui.clock(tz)
  local t = computer.uptime()
  if t - rtAt > 60 then
    local ok, v = pcall(function()
      local f = io.open("/tmp/.uiclock", "w"); if f then f:write("x"); f:close() end
      return require("filesystem").lastModified("/tmp/.uiclock") / 1000 end)
    rtOff = (ok and tonumber(v) and v > 1e9 and v or os.time()) - t; rtAt = t
  end
  local sec = floor(rtOff + t + (tz or 0) * 3600) % 86400
  return string.format("%02d:%02d:%02d", floor(sec / 3600), floor(sec % 3600 / 60), sec % 60)
end

-- ===== frame buffer =====
local F
function ui.begin(w, h)
  F = {w = w, h = h, ch = {}, fg = {}, bg = {}, hits = {}}
  for i = 1, w * h do F.ch[i], F.fg[i], F.bg[i] = " ", T.txt, T.bg end
  return F
end
function ui.frame() return F end
local function put(x, y, c, f, b)
  if x < 0 or y < 0 or x >= F.w or y >= F.h then return end
  local i = y * F.w + x + 1; F.ch[i] = c; if f then F.fg[i] = f end; if b then F.bg[i] = b end
end
ui.put = put
function ui.fill(x, y, w, h, b) for j = y, y + h - 1 do for i = x, x + w - 1 do put(i, j, " ", T.txt, b) end end end
function ui.text(x, y, s, f, b) for c in tostring(s):gmatch("[\0-\127\194-\244][\128-\191]*") do put(x, y, c, f, b); x = x + 1 end return x end
function ui.textR(x1, y, s, f, b) return ui.text(x1 - ui.ulen(s) + 1, y, s, f, b) end   -- x1 = last column used
function ui.textC(cx, y, s, f, b) return ui.text(cx - floor(ui.ulen(s) / 2), y, s, f, b) end
function ui.hline(x, y, w, f, c) for i = 0, w - 1 do put(x + i, y, c or G.H, f) end end
function ui.vline(x, y, h, f, c) for j = 0, h - 1 do put(x, y + j, c or G.V, f) end end
function ui.hit(x, y, w, fn) F.hits[#F.hits + 1] = {x, x + w - 1, y, fn} end   -- touch area, one row
local function finalize()   -- a space takes its left neighbour's fg so text + blanks go out as one gpu.set
  local ch, fg, w = F.ch, F.fg, F.w
  for i = 2, w * F.h do if ch[i] == " " and (i - 1) % w ~= 0 then fg[i] = fg[i - 1] end end
end

-- ===== digits: 5x7 pixel font =====
local FONT = {
  ["0"] = {".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."}, ["1"] = {"..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."},
  ["2"] = {".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"}, ["3"] = {".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."},
  ["4"] = {"...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."}, ["5"] = {"#####", "#....", "####.", "....#", "....#", "#...#", ".###."},
  ["6"] = {".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."}, ["7"] = {"#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."},
  ["8"] = {".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."}, ["9"] = {".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."},
  ["."] = {".", ".", ".", ".", ".", ".", "#"}, [":"] = {".", ".", "#", ".", "#", ".", "."}, ["-"] = {".....", ".....", ".....", "#####", ".....", ".....", "....."},
  ["%"] = {"##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"}, [" "] = {"..", "..", "..", "..", "..", "..", ".."}}
ui.FONT = FONT
function ui.bigW(s) local w = 0; for k in s:gmatch(".") do w = w + #(FONT[k] or FONT["-"])[1] * 2 + 2 end; return max(0, w - 2) end
function ui.medW(s) local w = 0; for k in s:gmatch(".") do w = w + #(FONT[k] or FONT["-"])[1] + 1 end; return max(0, w - 1) end
function ui.big(x, y, s, c)   -- hero size: 10 cols x 7 rows per digit (pixels 2 cols wide, painted as background). Returns first free column.
  for k in s:gmatch(".") do
    local g = FONT[k] or FONT["-"]; local w = #g[1]
    for r = 1, 7 do for q = 1, w do if g[r]:sub(q, q) == "#" then
      put(x + (q - 1) * 2, y + r - 1, " ", T.txt, c); put(x + (q - 1) * 2 + 1, y + r - 1, " ", T.txt, c) end end end
    x = x + w * 2 + 2
  end
  return x - 2
end
function ui.med(x, y, s, c)   -- card size: 5 cols x 4 rows per digit (half blocks). Returns first free column.
  for k in s:gmatch(".") do
    local g = FONT[k] or FONT["-"]; local w = #g[1]
    for r = 0, 3 do for q = 1, w do
      local t, b = g[2 * r + 1]:sub(q, q) == "#", g[2 * r + 2] and g[2 * r + 2]:sub(q, q) == "#"
      local ch = t and b and G.FULL or t and G.UP or b and G.DN
      if ch then put(x + q - 1, y + r, ch, c) end
    end end
    x = x + w + 1
  end
  return x - 1
end

-- ===== bars =====
function ui.hbar(x, y, w, frac, col, track)   -- smooth 1/8 bar; col = rgb/slot, or a ramp table (gradient along the bar)
  track = track or T.trk
  local colFn = type(col) == "table" and function(t) return ui.ramp(col, t) end or function() return col end
  local f = floor(max(0, min(1, frac or 0)) * w * 8 + 0.5)
  for i = 0, w - 1 do
    local e = max(0, min(8, f - i * 8)); local cc = colFn((i + 0.5) / w)
    if e >= 8 then put(x + i, y, " ", T.txt, cc) elseif e <= 0 then put(x + i, y, " ", T.txt, track) else put(x + i, y, G.LEFT[e], cc, track) end
  end
end
function ui.stack(x, y, w, parts, total)   -- one bar cut into pieces {{colour, amount}, ...}
  ui.fill(x, y, w, 1, T.trk); local acc = 0
  total = total or 0; if total <= 0 then for _, p in ipairs(parts) do total = total + p[2] end end
  if total <= 0 then return end
  for _, p in ipairs(parts) do
    local a, b = floor(acc / total * w + 0.5), floor((acc + p[2]) / total * w + 0.5); acc = acc + p[2]
    ui.fill(x + a, y, max(b - a, p[2] > 0 and 1 or 0), 1, p[1])
  end
end

-- ===== building blocks =====
function ui.status(x1, y, word, col)   -- right-aligned "* WORD" ending at column x1
  ui.textR(x1, y, word, col); put(x1 - ui.ulen(word) - 1, y, G.CIR, col)
end
function ui.header(o)   -- o: title, nav = {"a","b"}, status = "LIVE", statusCol, clock
  ui.fill(0, 0, F.w, 3, T.hdr); put(2, 1, G.BAR, T.cyn); local x = ui.text(4, 1, o.title, T.wht)
  if o.nav then ui.text(x + 2, 1, table.concat(o.nav, "  " .. G.DOT .. "  "), T.mut) end
  local x1 = F.w - 3
  if o.clock then ui.textR(x1, 1, o.clock, T.txt); x1 = x1 - ui.ulen(o.clock) - 3 end
  if o.status then ui.status(x1, 1, o.status, o.statusCol or T.grn) end
end
function ui.card(x, y, w, h, o)   -- o: title, sub, accent, status, statusCol, pad. Returns content left X and right X1.
  o = o or {}; local pad = o.pad or 2
  ui.fill(x, y, w, h, T.card); local X, X1 = x + pad, x + w - 1 - pad
  if o.title then
    put(x, y + 1, G.BAR, o.accent or T.cyn); local ex = ui.text(X, y + 1, o.title, T.wht)
    if o.sub then ui.text(ex + 1, y + 1, o.sub, T.mut) end
    if o.status then ui.status(X1, y + 1, o.status, o.statusCol or T.grn) end
  end
  return X, X1
end
function ui.tabs(x, y, items, active, onPick)   -- chips " 5m "; returns first free column
  for i, k in ipairs(items) do
    local lab, on = " " .. k .. " ", i == active
    ui.text(x, y, lab, on and T.wht or T.mut, on and ui.ACT or T.trk)
    if onPick then ui.hit(x, y, #lab, function() onPick(i) end) end
    x = x + #lab + 1
  end
  return x
end
function ui.tile(x, y, label, value, col) ui.text(x, y, label, T.mut); ui.text(x, y + 1, value, col or T.wht) end
function ui.kv(x, x1, y, label, value, col) ui.text(x, y, label, T.mut); ui.textR(x1, y, value, col or T.txt) end
function ui.hero(x, y, value, unit, col)   -- big number, unit after it on the number's bottom row; returns first free column
  local ex = ui.big(x, y, value, col or T.wht)
  if unit then return ui.text(ex + 2, y + 6, unit, T.txt) end
  return ex
end
function ui.delta(x, y, pct, upIsBad, note)   -- "^ 3.1%" + muted note under it
  if not pct then return end
  local up = pct >= 0; local bad = (up and upIsBad) or (not up and not upIsBad)
  ui.text(x, y, (up and G.UPA or G.DNA) .. " " .. string.format("%.1f%%", abs(pct)), bad and T.org or T.grn)
  if note then ui.text(x, y + 1, note, T.mut) end
end
function ui.legend(x, y, col, label, line)   -- swatch (or dashed line) + muted label; returns first free column
  if line then ui.text(x, y, G.H .. " " .. G.H, col); return ui.text(x + 4, y, label, T.mut) + 2 end
  put(x, y, " ", T.txt, col); return ui.text(x + 2, y, label, T.mut) + 2
end
function ui.empty(x, y, msg, hint)   -- empty state: what is missing + how to fix it
  ui.text(x, y, msg, T.mut); if hint then ui.text(x, y + 1, hint, T.dim) end
end
function ui.footer(msg, col, hints)   -- bottom row: status dot + message left, key hints right
  local y = F.h - 1; col = col or T.grn
  put(2, y, G.CIR, col); ui.text(4, y, msg, col == T.grn and T.mut or col)
  if hints then ui.textR(F.w - 3, y, table.concat(hints, "  " .. G.DOT .. "  "), T.dim) end
end
function ui.banner(msgs, flash, onTouch)   -- flashing red emergency header over rows 0..2
  local bg = flash and 0xB91C1C or 0x5B1010
  ui.fill(0, 0, F.w, 3, bg); ui.text(2, 1, "!! EMERGENCY !!", T.wht, bg)
  ui.text(22, 1, ui.clip(table.concat(msgs, "   |   "), F.w - 26), T.wht, bg)
  if onTouch then for y = 0, 2 do ui.hit(0, y, F.w, onTouch) end end
end

-- ===== chart: area graph, 2 samples per column and 2 levels per row (quadrant blocks) =====
-- o: x (first plot column; axis labels go left of it), y (top row), w (columns), h (rows),
--    values (up to 2*w numbers, oldest first), unit ("RF/t"), ref (value for a dashed reference line), refCol,
--    hot = function(v) -> true when a sample is unusual (drawn orange), flat = true for solid colours,
--    ticks = {"-5m", ..., "now"} labels spread along the bottom, empty = text while there is no data.
-- Returns ymax, average, peak.
function ui.chart(o)
  local vals, PX, PW, PR = o.values or {}, o.x, o.w, o.h; local PB = o.y + PR - 1
  local n, sum, pk = 0, 0, 0
  for i = 1, 2 * PW do local v = vals[i]; if v then n, sum, pk = n + 1, sum + v, max(pk, v) end end
  local top = max(pk, o.floor or 1, o.ref or 0)
  local step = ui.niceStep(top * 1.1 / 4); local ymax = o.ymax or ceil(top * 1.08 / step) * step
  local function label(v) local s, p = ui.scale(v)
    return (s >= 100 and string.format("%d", floor(s + 0.5)) or string.format("%.1f", s)) .. " " .. p .. (o.unit or "") end
  local g = step
  while g <= ymax + 1e-9 do
    local row = PB - min(PR - 1, floor(g / ymax * PR + 0.5))
    for x = PX, PX + PW - 1, 2 do put(x, row, G.DOT, T.grid) end
    ui.textR(PX - 2, row, label(g), T.mut); g = g + step
  end
  ui.textR(PX - 2, PB, "0 " .. (o.unit or ""), T.mut)
  local H, lv, kd = 2 * PR, {}, {}
  for i = 1, 2 * PW do local v = vals[i]
    lv[i] = v and floor(min(H, max(0, v / ymax * H)) + 0.5) or 0; kd[i] = (v and o.hot and o.hot(v)) and 1 or 0 end
  local function col(k, f)
    if o.flat then return k == 1 and T.org or T.grn end
    if k == 1 then return ui.mix(0xC2410C, 0xFB923C, f) end
    return ui.mix(0x178A74, 0x2FCF95, f)
  end
  for c = 1, PW do
    local hl, hr, kl, kr = lv[2 * c - 1], lv[2 * c], kd[2 * c - 1], kd[2 * c]
    for r = 0, PR - 1 do
      local bits = (hl > 2 * r + 1 and 1 or 0) + (hr > 2 * r + 1 and 2 or 0) + (hl > 2 * r and 4 or 0) + (hr > 2 * r and 8 or 0)
      if bits == 0 then break end
      local f, x, y = (r + 0.5) / PR, PX + c - 1, PB - r
      if bits == 15 then
        if kl == kr then put(x, y, " ", T.txt, col(kl, f)) else put(x, y, G.Q[5], col(kl, f), col(kr, f)) end
      else put(x, y, G.Q[bits], col((hl > 0 and hr > 0) and max(kl, kr) or (hl > 0 and kl or kr), f), T.card) end
    end
  end
  if o.ref and o.ref > 0 and o.ref <= ymax then
    local row = PB - min(PR - 1, floor(o.ref / ymax * PR)); for x = PX, PX + PW - 1, 2 do put(x, row, G.H, o.refCol or T.cyn) end
  end
  ui.hline(PX, PB + 1, PW, T.dim)
  if n == 0 then ui.text(PX + 2, PB - 1, o.empty or "collecting data ...", T.dim)
  elseif o.ticks then
    local k = #o.ticks
    for i, l in ipairs(o.ticks) do
      local pos = PX + floor((i - 1) / max(1, k - 1) * (PW - 1) + 0.5)
      put(pos, PB + 1, G.TD, T.dim); ui.text(max(PX, min(PX + PW - #l, pos - floor(#l / 2))), PB + 2, l, T.mut)
    end
  end
  return ymax, n > 0 and sum / n or nil, pk
end

-- ===== history ring: push samples, read back w evenly spread values for a chart =====
function ui.history(cap) return {cap = cap, n = 0} end
function ui.push(hst, v) hst.n = hst.n + 1; hst[hst.n] = v; if hst.n > hst.cap then table.remove(hst, 1); hst.n = hst.n - 1 end end
function ui.series(hst, w)   -- w values; averages when there are more samples than columns, stretches when fewer
  local n, out = hst.n, {}
  if n < 2 then return out end
  for i = 1, w do
    if n < w then local p = (i - 0.5) * n / w - 0.5; local i0 = max(0, min(n - 2, floor(p))); local f = max(0, min(1, p - i0))
      out[i] = hst[i0 + 1] * (1 - f) + hst[i0 + 2] * f
    else local lo, hi = floor((i - 1) * n / w), max(floor((i - 1) * n / w), ceil(i * n / w) - 1); local a = 0
      for j = lo, hi do a = a + hst[j + 1] end; out[i] = a / (hi - lo + 1) end
  end
  return out
end

-- ===== screens: one GPU drives every attached 160x50 screen; only changed cells are sent =====
local gpu, scr, cur, frames, start = nil, {}, nil, {}, nil
ui.lastErr = nil
local function setc(set, s, c) if c < 0 then if s.pal then set(-c - 1, true) else set(ui.THEME[-c][2]) end else set(c) end end
local function initScreen(addr)
  local ok, err = pcall(function()
    local b, why = gpu.bind(addr); if not b then error(why or "bind failed") end
    local mw, mh = gpu.maxResolution()
    if mw < ui.W or mh < ui.H then error("screen " .. addr:sub(1, 8) .. " is " .. mw .. "x" .. mh .. ", needs tier 3 (160x50)") end
    gpu.setResolution(ui.W, ui.H); pcall(gpu.setDepth, gpu.maxDepth())
    local s = {addr = addr, pch = {}, pfg = {}, pbg = {}, old = {}, pal = gpu.getDepth() > 1}
    if s.pal then for i, c in ipairs(ui.THEME) do local o, v = pcall(gpu.getPaletteColor, i - 1); s.old[i] = o and v
      if not pcall(gpu.setPaletteColor, i - 1, c[2]) then s.pal = false end end end
    setc(gpu.setBackground, s, T.bg); gpu.fill(1, 1, ui.W, ui.H, " "); scr[addr] = s; cur = addr
  end)
  if not ok then ui.lastErr = tostring(err); scr[addr] = false end
  return scr[addr] or nil
end
local function flush(s, fr)
  local w, h, ch, fg, bg = fr.w, fr.h, fr.ch, fr.fg, fr.bg; local pch, pfg, pbg = s.pch, s.pfg, s.pbg
  local cf, cb, bound = nil, nil, false
  for y = 0, h - 1 do
    local base, x = y * w, 0
    while x < w do
      local i = base + x + 1
      if ch[i] == pch[i] and bg[i] == pbg[i] and (ch[i] == " " or fg[i] == pfg[i]) then x = x + 1 else
        if not bound then if cur ~= s.addr then gpu.bind(s.addr, false); cur = s.addr end; bound = true end
        local x0, rf, rb, buf = x, fg[i], bg[i], {}
        while x < w do
          local j = base + x + 1
          if fg[j] ~= rf or bg[j] ~= rb then break end
          if x > x0 and ch[j] == pch[j] and bg[j] == pbg[j] and (ch[j] == " " or fg[j] == pfg[j]) then break end
          buf[#buf + 1] = ch[j]; pch[j], pfg[j], pbg[j] = ch[j], fg[j], bg[j]; x = x + 1
        end
        if rb ~= cb then setc(gpu.setBackground, s, rb); cb = rb end
        if rf ~= cf then setc(gpu.setForeground, s, rf); cf = rf end
        gpu.set(x0 + 1, y + 1, table.concat(buf))
      end
    end
  end
end
function ui.present(draw)   -- draw() is called once per frame and paints with the ui.* functions
  if not gpu then gpu = component.gpu; start = gpu.getScreen() end
  local fr, seen = nil, {}
  for addr in component.list("screen") do
    seen[addr] = true
    local s = scr[addr]; if s == nil then s = initScreen(addr) end
    if s then
      if not fr then ui.begin(ui.W, ui.H); draw(); finalize(); fr = F end
      local ok, err = pcall(flush, s, fr); if not ok then scr[addr] = nil; ui.lastErr = tostring(err) end
    end
  end
  for addr in pairs(scr) do if not seen[addr] then scr[addr] = nil end end
  frames.last = fr
end
function ui.touch(x, y)   -- event coords (1-based); true when something was hit
  local fr, any = frames.last, false
  if not fr then return false end
  for _, h in ipairs(fr.hits) do if y - 1 == h[3] and x - 1 >= h[1] and x - 1 <= h[2] then h[4](); any = true end end
  return any
end
function ui.cleanup()
  for addr, s in pairs(scr) do if s then pcall(function()
    gpu.bind(addr, false)
    if s.pal then for i, v in ipairs(s.old) do if v then gpu.setPaletteColor(i - 1, v) end end end
    gpu.setBackground(0x000000); gpu.setForeground(0xFFFFFF); gpu.fill(1, 1, ui.W, ui.H, " ")
  end) end end
  scr = {}
  if start then pcall(gpu.bind, start, false); pcall(function() require("term").clear() end) end
end

-- ===== main loop: o.poll (seconds), o.update(t) reads data, o.draw() paints, o.key(code) -> true to redraw. Q quits. =====
function ui.run(o)
  if not component.isAvailable("gpu") then print("no graphics card"); return end
  local poll, last, dirty = o.poll or 1, -1e9, true
  local ok, err = pcall(function()
    while true do
      local t = computer.uptime()
      if t - last >= poll then if o.update then o.update(t) end; last, dirty = t, true end
      if dirty then ui.present(o.draw); dirty = false end
      local e = {event.pull(max(0.05, poll - (computer.uptime() - last)))}
      if e[1] == "touch" then dirty = ui.touch(e[3], e[4]) or dirty
      elseif e[1] == "key_down" then
        local c = e[3]; if c == 113 or c == 81 then break end
        if o.key and o.key(c, e[4]) then dirty = true end
      elseif e[1] == "component_added" or e[1] == "component_removed" then dirty = true
      elseif e[1] == "interrupted" then break end
    end
  end)
  ui.cleanup()
  if not ok then print("stopped: " .. tostring(err)) end
  if ui.lastErr then print("last screen error: " .. ui.lastErr) end
end

return ui
```

## Example app: me_overview.lua (template for new pages)

A different domain from the reference page on purpose: the style is for any OC dashboard, not just power.

```lua
-- me_overview.lua: example dashboard built with ui.lua (oc-design style). Demo data only:
-- replace read(t) with real component calls, keep the D fields the same and the page just works.
local ui = require("ui")
local T, G = ui.T, ui.G
local floor, max, min, sin = math.floor, math.max, math.min, math.sin

local TITLE, TZ = "ATM3  ME NETWORK", 1
local RANGES = {{k = "5m", name = "LAST 5 MINUTES", cnt = 300, ticks = {"-5m", "-4m", "-3m", "-2m", "-1m", "now"}},
                {k = "1h", name = "LAST HOUR", cnt = 720, ticks = {"-60m", "-45m", "-30m", "-15m", "now"}}}
local RK = 1
local hist = {ui.history(300), ui.history(720)}   -- 1 s samples / 5 s averages
local acc, accN, lastB = 0, 0, nil

-- ===== data: everything the page shows lives in D =====
local D = {}
local function read(t)   -- DEMO: smooth fake curves. Swap for component.me_controller / me_interface calls.
  D.rate = max(0, 820 + 260 * sin(t / 40) + 140 * sin(t / 7.3) + ((t % 180 > 150) and 900 or 0))   -- items per second
  D.stored, D.types = 48.2e6 + t * 300, 6142
  D.bytes, D.bytesMax = 0.734 * 64e6 + t * 50, 64e6
  D.power, D.powerMax = 1.62e6, 1.6e6 * 1.25
  D.cpus = {
    {name = "CPU 1", task = "Quantum Singularity", done = (t % 90) / 90},
    {name = "CPU 2", task = "Ultimate Ingot", done = (t % 240) / 240},
    {name = "CPU 3", task = nil},
    {name = "CPU 4", task = "Draconium Block", done = 0.97}}
  D.top = {{"Cobblestone", 21.4e6, ui.C.mut}, {"Netherrack", 9.8e6, ui.C.org}, {"Iron Ingot", 4.1e6, ui.C.txt},
           {"Redstone", 3.2e6, ui.C.red}, {"Other", 9.7e6, ui.BLU}}
end

local function update(t)
  read(t)
  ui.push(hist[1], D.rate)
  acc, accN = acc + D.rate, accN + 1
  local b = floor(t / 5); if lastB and b > lastB then ui.push(hist[2], acc / accN); acc, accN = 0, 0 end; lastB = b
end

-- ===== page =====
local function draw()
  local rk = RANGES[RK]
  ui.header{title = TITLE, nav = {"items", "crafting", "storage"}, status = "DEMO", statusCol = T.yel, clock = ui.clock(TZ)}

  -- left: throughput card with hero number, tiles and the chart
  ui.card(1, 4, 102, 45, {title = "ITEM THROUGHPUT", sub = "WHOLE NETWORK", accent = T.cyn, pad = 3})
  ui.tabs(80, 5, {"5m", "1h"}, RK, function(i) RK = i end)
  local v, p = ui.scale(D.rate)
  local hot = D.rate > 1500
  ui.hero(4, 7, ui.num(v), (p ~= "" and p .. " " or "") .. "items/s", hot and ui.C.org or T.wht)
  local h1 = hist[1]
  if h1.n > 60 then ui.delta(46, 8, (D.rate - h1[h1.n - 60]) / max(1, h1[h1.n - 60]) * 100, false, "vs 1 min ago") end
  ui.text(46, 11, hot and "burst: autocrafting dump" or "normal load", hot and T.org or T.grn)
  ui.vline(62, 7, 7, T.line)
  local PX, PW = 15, 85
  local vals = ui.series(hist[RK], 2 * PW)
  local avg, pk = 0, 0; for _, x in ipairs(vals) do avg, pk = avg + x, max(pk, x) end; avg = #vals > 0 and avg / #vals or nil
  ui.tile(64, 7, "STORED", ui.si(D.stored, " items"), T.cyn)
  ui.tile(83, 7, "TYPES", tostring(D.types), T.wht)
  ui.tile(64, 11, "AVERAGE " .. G.DOT .. " " .. rk.k:upper(), ui.si(avg, "/s"), T.wht)
  ui.tile(83, 11, "PEAK " .. G.DOT .. " " .. rk.k:upper(), avg and ui.si(pk, "/s") or "--", T.wht)
  ui.hline(4, 15, 96, T.line); ui.text(4, 16, rk.name, T.mut)
  local lx = ui.legend(60, 16, T.grn, "normal"); ui.legend(lx, 16, T.org, "burst")
  ui.chart{x = PX, y = 18, w = PW, h = 27, values = vals, unit = "/s", floor = 100,
           hot = function(x) return x > 1500 end, ticks = rk.ticks}

  -- right column: storage
  local X, X1 = ui.card(105, 4, 54, 14, {title = "STORAGE", accent = T.grn,
    status = D.bytes / D.bytesMax > 0.9 and "NEARLY FULL" or "OK", statusCol = D.bytes / D.bytesMax > 0.9 and T.red or T.grn})
  local fr = D.bytes / D.bytesMax
  ui.text(X, 7, "BYTES USED", T.mut)
  ui.med(X, 8, string.format("%.1f%%", fr * 100), ui.ramp(ui.RAMP.load, fr))
  ui.textR(X1, 8, "USED", T.mut); ui.textR(X1, 9, ui.si(D.bytes, "B"), T.txt)
  ui.textR(X1, 10, "TOTAL", T.mut); ui.textR(X1, 11, ui.si(D.bytesMax, "B"), T.txt)
  ui.hbar(X, 13, 50, fr, ui.RAMP.load)
  ui.text(X, 14, "0%", T.dim); ui.textR(X1, 14, "100%", T.dim)
  ui.kv(X, X1, 16, "Network power", ui.si(D.power, "AE") .. "  " .. floor(D.power / D.powerMax * 100 + 0.5) .. "%")

  -- right column: crafting CPUs, one row + one bar each
  local busy = 0; for _, c in ipairs(D.cpus) do if c.task then busy = busy + 1 end end
  X, X1 = ui.card(105, 19, 54, 14, {title = "CRAFTING CPUS", accent = T.vio,
    status = busy .. " / " .. #D.cpus .. " BUSY", statusCol = busy == #D.cpus and T.yel or T.cyn})
  for i, c in ipairs(D.cpus) do
    local y = 22 + (i - 1) * 2
    ui.text(X, y, c.name, T.txt)
    if c.task then
      ui.text(X + 7, y, ui.clip(c.task, 30), T.mut); ui.textR(X1, y, ui.pct(c.done, 0), T.wht)
      ui.hbar(X, y + 1, 50, c.done, T.vio)
    else ui.textR(X1, y, "idle", T.dim); ui.hbar(X, y + 1, 50, 0, T.vio) end
  end

  -- right column: what fills the network
  X, X1 = ui.card(105, 34, 54, 15, {title = "TOP ITEMS", accent = T.cyn})
  local total = 0; local parts = {}
  for _, it in ipairs(D.top) do total = total + it[2]; parts[#parts + 1] = {it[3], it[2]} end
  ui.textR(X1, 35, "total " .. ui.si(total, ""), T.mut)
  ui.stack(X, 37, 50, parts, total)
  for i, it in ipairs(D.top) do
    local y = 39 + i - 1
    ui.put(X, y, " ", T.txt, it[3]); ui.text(X + 2, y, it[1], T.txt)
    ui.textR(X1 - 6, y, ui.si(it[2], ""), T.txt); ui.textR(X1, y, floor(it[2] / total * 100 + 0.5) .. "%", T.mut)
  end

  if fr > 0.9 then ui.footer("storage above 90%: add cells", T.red, {"touch the range tabs", "1/2 switch range", "Q quits"})
  else ui.footer("no alerts", T.grn, {"touch the range tabs", "1/2 switch range", "Q quits"}) end
end

-- prefill so the demo graph is not empty at start
for i = 1, 300 do read(i); ui.push(hist[1], D.rate) end
for i = 1, 720 do read(i * 5); ui.push(hist[2], D.rate) end

ui.run{poll = 1, update = update, draw = draw,
  key = function(c) if c == 49 or c == 50 then RK = c - 48; return true end end}
```