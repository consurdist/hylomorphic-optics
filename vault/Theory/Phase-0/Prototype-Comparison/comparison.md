# Prototype Comparison: Generated vs Actual UI

**Date:** 2026-04-30
**Apps compared:** astrolabe, blog, rumors (reference only — no source code available)

## Astrolabe (%astrolabe)

### Actual UI

The astrolabe has two primary views:

**Starmap view:**
- Central circular starmap with concentric rings of colored dots representing Urbit ships
- Search bar at top ("Search by @p or #")
- Navigation buttons at bottom: "Sponsors", "Parents", tabs for "All", "Peers", "Pals"
- Deep navy blue background, white/yellow dots for ships
- Interactive: zoomable, clickable nodes

**Point details view:**
- Ship identity card (e.g., ~zod)
- Azimuth details: key revisions, factory resets, owner address, proxy addresses
- Spawned stars list (e.g., ~marzod, ~binzod)
- Apps section with action buttons ("Check for More", "Stop Watching")
- Moons section

### Generated Layout

Quadrant-based layout with 35 arms:
- **Q0 (NAV):** search-opoints, search-opoints-patp, search-opoints-sigil
- **Q1 (DISPLAY):** on-peek, get-point, get-chart-data, ug-handler-card, read-doc, get-nas, get-spawned-points, etc.
- **Q2 (INPUT):** on-poke, put-in-fropoints, put-in-spawn-mip, run-spawned-points
- **Q3 (LIVE):** on-watch, on-agent, on-leave

### Critical Comparison

**What the prototype got RIGHT:**
- The search arms landed in NAV — the actual UI has a search bar at top. Correct.
- Data getters (get-point, get-chart-data) landed in DISPLAY — the actual UI has a data-heavy point details view. Correct.
- Action arms (put-*, run-*) landed in INPUT — the actual UI has action buttons. Correct.
- Subscription arms (on-watch, on-agent) landed in LIVE — the actual UI has live ship tracking. Correct.
- The overall balance (heavy DISPLAY, moderate INPUT, light NAV) matches the actual UI's information density.

**What the prototype got WRONG:**
- **No visual form differentiation.** The actual UI has a circular starmap (chart), identity cards (structured data), and action buttons (interactive). The prototype renders all elements as identical rectangles.
- **No mark-aware rendering.** `on-poke` accepting `%astrolabe-action` should render differently depending on what actions are available. The prototype treats it as a generic input element.
- **Missing the starmap entirely.** The most distinctive feature of astrolabe — the interactive star chart — has no analogue in the generated layout. `get-chart-data` is just a rectangle labeled "get-chart-data", not a chart.
- **No scry path interpretation.** `on-peek` returning ship data should render as an identity card, not a generic display element.
- **Arm names visible, not meaning.** The user sees "put-in-fropoints" instead of "Add Ships". The prototype maps structure to layout but not meaning to form.

**Score: 7/10 for spatial assignment, 2/10 for visual form.**

The quadrant assignment is genuinely good — the structural analysis correctly identifies WHERE things should go. But the prototype can't determine WHAT they should look like.

---

## Blog (%blog)

### Actual UI

The blog has a three-panel layout:
- **Left sidebar:** Navigation between Published, Drafts (with "new draft" link), Themes (with "new theme")
- **Center:** Large Markdown text editor with preview toggle
- **Controls:** Save Draft button, Publish button, URL input field, theme selector
- **Links:** Markdown help, contributing guide, issue reporting

Clean, content-focused design. The editor dominates the layout.

### Generated Layout

Quadrant-based layout with 10 arms:
- **Q0 (NAV):** on-init, on-load, on-fail
- **Q1 (DISPLAY):** on-peek, on-save, on-watch
- **Q2 (INPUT):** on-poke, on-leave
- **Q3 (LIVE):** on-agent

### Critical Comparison

**What the prototype got RIGHT:**
- `on-poke` (the input handler) landed in INPUT. In the actual blog, this handles actions like "save draft" and "publish". Correct quadrant.
- `on-peek` (data access) landed in DISPLAY. The actual blog uses this for fetching post content. Correct.
- The layout is simpler (10 arms) which matches the blog's clean design.

**What the prototype got WRONG:**
- **Missing the editor entirely.** The actual blog's primary UI element — the Markdown text editor — has no corresponding arm in the generated layout. The editor is likely in the Sail template embedded in `on-poke` or a separate mark file, not as a named arm.
- **Missing sidebar navigation.** The actual blog has Published/Drafts/Themes navigation. The generated layout has no NAV quadrant filled — lifecycle arms (on-init, on-load) were assigned there by default, not navigation.
- **No Sail template detection.** The blog's UI is defined in Sail templates (Hoon's HTML syntax), not in arm names. The prototype doesn't parse Sail blocks.
- **Too few arms.** 10 arms is the standard Gall lifecycle + a few custom arms. The actual blog has much more functionality (template rendering, URL routing, theme management) that isn't captured in arm-level analysis.

**Score: 3/10 for spatial assignment, 1/10 for visual form.**

The blog's UI is largely defined by Sail templates and mark files, not by arm structure. The prototype can only see the arm skeleton, not the templating layer.

---

## Rumors (%rumors) — Reference Only

### Actual UI

The rumors app has a single-view social feed:
- **Input field** at top: "i heard the strangest thing..." placeholder
- **Message feed** below: vertical list of posts
- **User attribution:** each post shows the author's @p name
- **Links:** some posts contain hyperlinks
- Purple background, clean minimal design

### No Generated Layout

Rumors was not in the reference-apps corpus — we don't have its source code. Including it here as a reference for what a minimal, feed-based Urbit UI looks like.

### What This Tells Us About the Prototype's Limits

The rumors UI is extremely simple: an input field and a scrollable feed. From the code structure, we'd expect:
- `on-poke` accepting a text mark → input field (prototype would get this right)
- `on-watch` on an updates path → live feed (prototype would get this right)
- `on-peek` returning recent posts → feed content (prototype would get this right)

But the prototype would render these as three rectangles labeled "on-poke", "on-watch", "on-peek" — not as an input field with placeholder text and a scrollable message feed. The spatial assignment would be correct. The visual form would be entirely wrong.

---

## Summary Assessment

| Aspect | Astrolabe | Blog | Rumors (expected) |
|--------|-----------|------|-------------------|
| Quadrant assignment | Good (7/10) | Fair (3/10) | Would be OK (5/10) |
| Visual form | Poor (2/10) | Poor (1/10) | Would be poor (1/10) |
| Element count accuracy | Good (35 vs ~20 visible elements) | Poor (10 vs ~15 visible elements) | N/A |
| Missing major features | Starmap, identity cards | Editor, sidebar, themes | Feed, input placeholder |

### The Pattern

1. **Structural analysis correctly identifies WHERE things go** — the quadrant assignment for astrolabe is genuinely good. Search in NAV, data in DISPLAY, actions in INPUT, subscriptions in LIVE.

2. **Structural analysis CANNOT determine WHAT things look like** — a poke handler is rendered as a rectangle, not as a form. A data getter is a rectangle, not a chart. The visual form selection requires semantic understanding that arm names alone don't provide.

3. **The biggest gap is Sail/template detection** — blog's UI is primarily defined in Sail templates, not arm names. Astrolabe's starmap is likely a JavaScript component rendered via Sail. The prototype only sees the arm skeleton.

4. **Mark-aware rendering is the key missing piece** — if the prototype knew that `on-poke` accepts `%chess-agent-action`, it could render a chess board. If it knew `on-peek` returns blog posts, it could render a feed. This is approach #4 (API surface) from the Fallback Research Options.

### Theoretical Implications

The prototype validates the compositional architecture from the cogitations document:
- **Stage 1 (structural):** Works. Quadrant assignment, significance-based sizing, category-based coloring.
- **Stage 2 (semantic):** Missing. Visual form selection, mark interpretation, scry path understanding.

The structural foundation is sound. The semantic layer is the next challenge.

---

## Files

- Actual UIs: `actual_astrolabe_*.png`, `actual_blog_*.png`, `actual_rumors_.png`
- Generated: `generated_astrolabe_layout_*.png`, `generated_blog_layout_*.png`
- This analysis: `comparison.md`
