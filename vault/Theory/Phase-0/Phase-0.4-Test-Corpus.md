# Phase 0.4 Test Corpus — Verified Shortlist

**Selection criteria:**
1. Must be an APPLICATION with an existing, assessable UI (not a framework or library)
2. UI must be assessable (visible, interactive, not just CLI output)
3. Must span complexity tiers (simple → medium → complex)
4. Must be open source with available code

**Target per category:** calculator, todo, message board, chat apps included where available.

## PYTHON (9 repos)

### Simple
1. **nicolargo/glances** — system monitor with real-time web/TUI dashboard
2. **pypa/twine** — PyPI upload tool with progress UI
3. **Textualize/textual** demo apps — calculator, todo, chat demos (the apps, not the framework)

### Medium
4. **gristlabs/grist-core** — spreadsheet application with web UI
5. **flaskbb/flaskbb** — forum/message board (verified: classic forum in Flask)
6. **zulip/zulip** — team chat application (verified: full chat UI)

### Complex
7. **odoo/odoo** — ERP (deeply nested UIs, complex forms, dashboards)
8. **saleor/saleor-dashboard** — e-commerce admin UI
9. **getredash/redash** — data visualization dashboard

### Coverage: calculator (textual demos), todo (textual demos), forum (flaskbb), chat (zulip)

## JAVASCRIPT/TYPESCRIPT (9 repos)

### Simple
1. **caprover/caprover** — PaaS dashboard (server management UI)
2. **hoppscotch/hoppscotch** — API testing tool (request + response UI)
3. **mickael-kerjean/filestash** — file manager web app

### Medium
4. **Kanboard/kanboard** — kanban board (card + column layout)
5. **tastejs/todomvc** — todo apps (verified: reference todo implementations)
6. **NodeBB/NodeBB** — forum/message board (verified: Node.js forum)

### Complex
7. **RocketChat/Rocket.Chat** — team chat (verified: full chat application)
8. **toeverything/AFFiNE** — editor/canvas app
9. **actual-budget/actual-client** — finance app

### Coverage: calculator (missing — see note), todo (todomvc), forum (nodebb), chat (rocketchat)

### JS Note
No dedicated calculator app in shortlist. Options:
- `nickel-org/nickel` or similar — but most JS calculators are trivial/educational
- `microsoft/calculator` — Windows calculator ported to web (would work)
- Recommend adding one if available

## RUST (9 repos)

### Simple
1. **helix-editor/helix** — modal text editor (vim-like UI)
2. **lapce/lapce** — code editor (multi-pane, syntax highlighting)
3. **wezterm/wezterm** — terminal emulator with panes and tabs

### Medium
4. **zellij-org/zellij** — terminal multiplexer (pane layout + status bar)
5. **aome510/spotify-player** — Spotify client with TUI (playlists, now playing)
6. **ClementTsang/bottom** — system monitor with TUI (charts, tables)

### Complex
7. **rustdesk/rustdesk** — remote desktop (verified: 113K stars, full desktop UI)
8. **LemmyNet/lemmy** — decentralized forum/message board (verified: 14K stars)
9. **mullvad/mullvadvpn-app** — VPN client (verified: 7K stars, desktop UI)

### Coverage: calculator (missing), todo (missing), forum (lemmy), chat (rustdesk has chat)

### Rust Gaps
- No dedicated calculator app found in Rust ecosystem
- No dedicated todo app found (most todo apps are JS/Python)
- Rust ecosystem is infrastructure-heavy; application UIs are rarer
- The apps included (rustdesk, lemmy, mullvad) are complex and feature-rich

## Summary

| Category    | Python | JavaScript | Rust | Total |
|-------------|--------|------------|------|-------|
| Calculator  | ✓      | ✗          | ✗    | 1/3   |
| Todo        | ✓      | ✓          | ✗    | 2/3   |
| Forum/board | ✓      | ✓          | ✓    | 3/3   |
| Chat        | ✓      | ✓          | ~    | 2.5/3 |
| **Total**   | **9**  | **9**      | **9**| **27**|

## Estimated Files
- Python: 100-300 files
- JavaScript: 200-500 files
- Rust: 100-300 files
- **Total: 400-1,100 files**
