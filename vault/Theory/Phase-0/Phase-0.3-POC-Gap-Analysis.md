# Phase 0.3 C: Proof of Concept — Gap Analysis

**Date:** 2026-04-25
**Status:** Inflection point — POC insufficient

## What Was Produced

5 interface layouts generated from Hoon source files:
- `poc_mcp_server_layout.png` — 18 arm names in 4 quadrants
- `poc_rumors_layout.png` — 15 arm names in 4 quadrants
- `poc_astrolabe_layout.png` — 36 arm names in 4 quadrants
- `poc_blog_layout.png` — 10 arm names in 4 quadrants
- `poc_chess_layout.png` — 19 arm names in 4 quadrants

Each layout is a grid of function names with role-based colors. Nothing more.

## What the Actual UIs Look Like

### %astrolabe (identity/ship management)
- **Star map** — interactive 2D chart of the Urbit address space
- **Point details** — ship identity cards with spawned entities (stars, moons)
- **Search** — find ships by name
- **Navigation** — switch between starmap, point details, search
- Rich graphical elements: charts, icons, relationship graphs

### %blog (content publishing)
- **Sidebar** — navigation between Published, Drafts, Themes
- **Text editor** — large content area for writing posts
- **Action buttons** — Save Draft, Publish
- **Content list** — list of existing posts with metadata
- Clean, content-focused design

### %rumors (social gossip)
- **Input field** — "i heard the strangest thing..."
- **Message feed** — scrollable list of posts attributed to users
- **User attribution** — each post shows who said it
- Social, conversational design

## The Gap

**What I did:** Mapped code structure (arm names, nesting) to spatial layout (quadrants, sizes).

**What's needed:** Map code *meaning* (what each function does) to visual *form* (editors, maps, feeds, charts).

The gap is semantic understanding. The POC treats `on-poke` and `do-move` as opaque labels. The actual UIs know that:
- `on-poke` with `blog-action` mark → should render as a text editor
- `do-move` → should render as a chess board with interactive squares
- `on-watch` on `/updates` path → should render as a live feed
- `on-peek` returning ship data → should render as an identity card

**The structural features predict the container (layout, density, hierarchy). The semantic features predict the content (what goes inside each container).**

## What's Missing

1. **Semantic classification of arms** — not just "standard agent arm" vs "gate", but "this arm handles user input" vs "this arm queries data" vs "this arm manages subscriptions"

2. **Mark-aware rendering** — the poke marks (`%blog-action`, `%chess-agent-action`) tell us what KIND of input the UI sends. A text mark → text editor. A chess move mark → chess board.

3. **Scry-aware rendering** — the scry paths (`/blog/posts`, `/chess/state`) tell us what KIND of data the UI displays. A list of posts → feed. A game state → board.

4. **Visual form selection** — given semantic classification, choose appropriate visual forms:
   - Data query → card/list/chart
   - User input → text field/button/form
   - Subscription → live feed/ticker
   - Navigation → tabs/sidebar

5. **Information hierarchy** — not just quadrant placement, but which elements are primary content, which are navigation, which are status indicators

## Path Forward

The structural analysis (Phase A-B) provides the **container** — how dense, how hierarchical, how balanced.

The semantic analysis (new work) provides the **content** — what each element means and how it should render.

The POC needs both layers. The current version only has the container.

### Proposed Enhancement

For each arm in a Hoon file, classify:
1. **Role**: standard_lifecycle / input_handler / data_query / subscription / utility
2. **Data type**: text / json / list / graph / board / image (from marks and scry paths)
3. **Visual form**: editor / feed / card / chart / map / board / button (from role + data type)
4. **Spatial position**: quadrant from structural analysis, depth from hierarchy

Then render each element as its visual form, not as a text label.
