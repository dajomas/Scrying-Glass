# Architecture

## Processes and listeners

One Python process runs three FastAPI applications on separate Uvicorn listeners:

| Application | Default port | Purpose |
|---|---|---|
| Admin | 3000 | Battle Admin at `/`, User management at `/users`, all write APIs |
| Client Display | 3100 | The players' view at `/display` and its WebSocket |
| Statblock viewer | 3200 | Read-only statblocks for the GM, with its own WebSocket |

All three share one in-memory state and one SQLite database. Exactly one process may use a
storage directory; there are no workers or replicas.

## Runtime and composition

The root `scrying_glass_server.py` owns the live objects: `CONFIG`, `STATE`, `LOCK`, `SESSIONS`,
`SOCKETS`, `STORAGE`, the paths and the three applications. Services are bound to that module
before the routes are built and reach each other through `self.context`. Code that replaces the
state must update `context.STATE`. Services never import the root server.

Modules in `python/` use relative imports among themselves; the root uses `python.*` and
`web_html.*`. Keep the `__init__.py` files and never load a module under two names. `web_html` is
named so that it does not collide with the standard-library `html`.

`AdminAPI` combines domain mixins (campaigns, setups, characters, monsters, combatants, battle,
display, activity, users) with installers for features, lairs, accounts, ownership, viewer grants,
statblocks, the source catalog and provider settings. Request models and FastAPI types must exist
before handlers are registered, because annotations are resolved against the live context.

## Module groups

| Group | Modules (`python/scrying_glass_*`) |
|---|---|
| Binding and services | `services`, `service_auth`, `service_state`, `service_campaigns`, `service_persistence`, `service_activity`, `service_images`, `service_battle`, `service_notifications`, `service_features`, `service_lairs`, `service_migrations` |
| HTTP | `api_admin`, `api_client`, `api_features`, `api_lairs`, `admin_*` handlers, `campaign_ownership_routes`, `campaign_viewer_routes`, `statblock_routes`, `statblock_viewer_app`, `logout` |
| Storage | `storage`, `storage_statblocks`, `statblock_storage`, `feature_storage`, `lair_storage`, `statistics_storage`, `database_transactions` |
| Rules | `feature_rules`, `turn_rules`, `health_limits`, `hp`, `initiative_gate`, `lair_rules`, `statistics`, `monster_initiative*`, `monster_roll_order` |
| Accounts and scope | `service_auth`, `campaign_ownership`, `campaign_viewers`, `request_security`, `identity_rules` |
| Monster sources | `dndbeyond`, `fivetools`, `open5e`, `combined_lookup`, `monster_selection`, `source_catalog`, `provider_settings`, `monster_refresh*`, `source_bonus_offer` |
| Statblocks | `statblock_*` (service, discovery, jobs, workers, apply, state), `fivetools_*` (the 5e.tools port), `dndbeyond_statblock`, `open5e_statblock`, `tetracube_statblock`, `worker_windows` |
| Import and export | `campaign_bundle`, `monster_csv`, `json_import` |
| Presentation helpers | `asset_cache`, `display_status`, `activity_details`, `monster_palette` |

## Start-up

Starting `scrying_glass_server.py` directly:

1. loads the configuration and command-line overrides and checks the three ports;
2. resolves the storage directory, checks `static/` and creates `uploads/`;
3. opens SQLite, upgrades the schema when needed and initializes accounts;
4. imports Monster Display JSON storage once, in a transaction, when present;
5. loads, normalizes and saves the runtime state;
6. mounts `/static` and `/media` and runs the three listeners concurrently.

The routers' lifespans initialize the ownership and viewer tables; keep them composed. Importing the
module (as the preflight does) runs none of this, and an external `uvicorn module:app` start skips
it, so always start the script.

## Front end

The Admin page is assembled at import time from the ordered fragments in `templates/admin/`
(`000_document_start.html` … `190_document_end.html`); it is plain concatenation, not Jinja, so restart
after changing a fragment. The client, login and statblock pages come from `web_html/`, and
`templates/users.html` is the User management page.

`static/admin.js` is the core Admin script. Feature scripts loaded after it (for example
`features.js`, `battle-action-statistics.js`, `battle-action-menus.js`, `max-hp-increase.js`,
`temp-hp-grant.js`, `monster-source-picker.js`, `monster-refresh-review.js`, the `statblock-*`
scripts and the `admin-feedback-*` modules) extend it by adding controls and by wrapping its
global functions such as `runBulkAction`, `load` or `scryingLairsRender`. Keep DOM IDs and those
global names in step with the scripts that rely on them.

Admin feedback (success, error and progress messages per pane or globally) goes through
`admin-feedback-controller.js`, which keys each message by region, operation and target and scopes it
to the active campaign. Successes clear after 3 seconds in a pane and 5 seconds globally; errors stay
until **Dismiss**. Each message area keeps its place in the page's markup but is shown as an overlay at
the top of the screen with a 50% see-through background, the page behind it blurred and dimmed, and a
coloured left edge per message (green success, amber warning, red error, blue otherwise)
(`admin-feedback.css`); it takes no space,
so the page never moves when a message comes or goes. `admin-feedback-overlay.js` stacks areas that
show a message at the same time. Clicks on a message pass through to the page below, except on
Dismiss.

## Caching

HTML responses rewrite local asset URLs with a per-response cache-busting token and are sent with
`no-cache`; protected API responses are `no-store`. After deploying new assets, open tabs must be
reloaded.
