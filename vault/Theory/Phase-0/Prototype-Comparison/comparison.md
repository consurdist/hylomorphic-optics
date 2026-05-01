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

## Rumors (%rumors)

### Actual UI

The rumors app has a minimal social feed design:
- **Input field** at top: "i heard the strangest thing..." placeholder text
- **Message feed** below: vertical scrollable list of anonymous posts
- **User attribution:** each post shows the author's @p (e.g., "Goy Beam", "The Chaineese Zyn Dynasty")
- **Links:** some posts contain clickable hyperlinks
- Purple gradient background with animated color shift (purple → blue → pink)
- Clean, anonymous, whisper-like aesthetic

### Source Code Structure

Located in `suite/app/rumors.hoon` (329 lines, 15 arms). The app is deceptively rich:

**Standard Gall arms (10):** on-init, on-save, on-load, on-poke, on-watch, on-agent, on-peek, on-arvo, on-leave, on-fail

**Custom arms (5):** state-0-to-1 through state-3-to-4 (state migrations), update-widget

**Key code patterns:**
- Uses `rudder` library for HTTP page steering (not direct Sail templates)
- Uses `gossip` library for peer-to-peer rumor spreading
- `on-poke` handles `%handle-http-request` (Eyre web server integration)
- `on-peek` at path `/x/rumors` returns the fresh rumors list
- `on-watch` on `/~/gossip/source` sends existing rumors to new subscribers
- `update-widget` contains inline Sail markup (`;div`, `;span`, `;style`) for a profile widget
- Has Easter eggs: April Fools' Day anomaly, markov chain text generation, pals integration

**The UI is NOT in a separate webui file.** It's defined inline in `on-poke` via the `rudder` steering library, with a separate profile widget in `update-widget`.

### Generated Layout

Quadrant-based layout with 11 arms:
- **Q0 (NAV):** (empty)
- **Q1 (DISPLAY):** on-peek
- **Q2 (INPUT):** on-poke
- **Q3 (LIVE):** on-watch, on-agent, on-leave

### Critical Comparison

**What the prototype got RIGHT:**
- `on-poke` correctly placed in INPUT — it handles the HTTP request that processes user-submitted rumors. Correct.
- `on-peek` correctly placed in DISPLAY — it returns the rumors list. Correct.
- `on-watch` correctly placed in LIVE — it sends facts to subscribers watching for new rumors. Correct.
- The layout is simple and sparse (11 arms) — matches the app's minimal design.
- The quadrant balance (INPUT + DISPLAY + LIVE, no NAV) matches the actual UI: a feed with an input field and live updates, no navigation structure.

**What the prototype got WRONG:**
- **No rudder detection.** The actual UI uses the `rudder` library for HTTP page steering. The prototype doesn't detect library usage as a UI signal. `on-poke` handles `%handle-http-request` via rudder, but the prototype sees it as a generic action arm.
- **No Sail template detection in update-widget.** The `update-widget` arm (line 261) contains inline Sail markup — `;div`, `;span`, `;style` with CSS animations. The prototype classifies it as "utility" because it doesn't match any name pattern. It should be classified as "rendering" with significance ~0.8.
- **No gossip subscription detection.** The `on-watch` handler watches `/~/gossip/source` for peer-to-peer rumor propagation. The prototype doesn't detect this as a social/feed signal.
- **Missing the input field.** The actual UI has "i heard the strangest thing..." as placeholder text. The prototype shows "on-poke" as a rectangle — no hint of an input field.
- **Missing the feed.** The actual UI shows a scrollable message list with user attribution. The prototype shows "on-peek" as a rectangle — no hint of a feed.
- **No visual form.** The spatial assignment is correct but the visual output is meaningless to a user. "on-poke" doesn't communicate "type your rumor here".

**Score: 6/10 for spatial assignment, 1/10 for visual form.**

Rumors is actually the best test case for the prototype because:
1. The app IS simple — just an input field and a feed
2. The arm structure maps cleanly to UI roles
3. The spatial assignment is almost perfect

But even in this best case, the prototype can't produce a recognizable UI. The gap between "on-poke in INPUT quadrant" and "text input with placeholder" is the entire semantic inference problem.

---

## Summary Assessment

| Aspect | Astrolabe | Blog | Rumors |
|--------|-----------|------|--------|
| Quadrant assignment | Good (7/10) | Fair (3/10) | Good (6/10) |
| Visual form | Poor (2/10) | Poor (1/10) | Poor (1/10) |
| Element count accuracy | Good (35 vs ~20 visible elements) | Poor (10 vs ~15 visible elements) | Good (11 vs ~5 visible elements) |
| Missing major features | Starmap, identity cards | Editor, sidebar, themes | Input placeholder, feed rendering, Sail markup |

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
