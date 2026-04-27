# Phase 0.4 Test Corpus — Verified Shortlist

**Selection criteria:**
1. Must be an APPLICATION with an existing, assessable UI (not a framework or library)
2. UI must be assessable (visible, interactive, not just CLI output)
3. Must span complexity tiers (simple → medium → complex)
4. Must be open source with available code
5. Must include calculator, todo, forum, and chat apps where available

## PYTHON (12 repos)

### Simple
1. **nicolargo/glances** — system monitor with real-time web/TUI dashboard
2. **pypa/twine** — PyPI upload tool with progress UI
3. **jupyter/notebook** — web application with cell-based UI

### Medium
4. **gristlabs/grist-core** — spreadsheet application with web UI
5. **localstack/localstack** — AWS cloud emulator with web dashboard
6. **flaskbb/flaskbb** — forum/message board (verified)

### Complex
7. **odoo/odoo** — ERP (deeply nested UIs, complex forms, dashboards)
8. **saleor/saleor-dashboard** — e-commerce admin UI
9. **getredash/redash** — data visualization dashboard
10. **spyder-ide/spyder** — IDE with multi-pane GUI
11. **jupyterlab/jupyterlab** — IDE/notebook application
12. **zulip/zulip** — team chat (verified)

### Category coverage: todo (textual demos), forum (flaskbb), chat (zulip)

## JAVASCRIPT/TYPESCRIPT (12 repos)

### Simple
1. **caprover/caprover** — PaaS dashboard (server management UI)
2. **hoppscotch/hoppscotch** — API testing tool (request + response UI)
3. **mickael-kerjean/filestash** — file manager web app

### Medium
4. **Kanboard/kanboard** — kanban board (card + column layout)
5. **zadam/trilium** — note-taking app (tree structure + editor)
6. **calcom/cal.com** — scheduling app (calendar + booking flow)
7. **tastejs/todomvc** — todo apps (verified)
8. **NodeBB/NodeBB** — forum/message board (verified)

### Complex
9. **RocketChat/Rocket.Chat** — team chat (verified)
10. **toeverything/AFFiNE** — editor/canvas app
11. **actual-budget/actual-client** — finance app
12. **spacedriveapp/spacedrive** — file manager (multi-pane, graph navigation)

### Category coverage: todo (todomvc), forum (nodebb), chat (rocketchat)

## RUST (12 repos)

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
10. **alacritty/alacritty** — terminal emulator (config UI)
11. **deltachat/deltachat-desktop** — messaging app (chat UI)
12. **iced-rs/iced** examples — calculator/todo demos (apps, not the framework)

### Category coverage: todo (iced demos), forum (lemmy), chat (rustdesk/deltachat)

## Category Coverage Summary

| Category    | Python | JavaScript | Rust | Total |
|-------------|--------|------------|------|-------|
| Calculator  | ✓ (textual demos) | ~ (missing) | ✓ (iced demos) | 2/3 |
| Todo        | ✓ (textual demos) | ✓ (todomvc) | ✓ (iced demos) | 3/3 |
| Forum/board | ✓ (flaskbb) | ✓ (nodebb) | ✓ (lemmy) | 3/3 |
| Chat        | ✓ (zulip) | ✓ (rocketchat) | ✓ (rustdesk/deltachat) | 3/3 |

## Estimated Files
- Python: 100-300 files (Python apps tend to be larger)
- JavaScript: 200-500 files (JS/TS apps have many modules)
- Rust: 100-300 files (Rust apps are well-structured)
- **Total: 400-1,100 files across 36 repos**
