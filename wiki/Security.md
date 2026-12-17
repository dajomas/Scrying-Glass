# Security

## Accounts and passwords

Passwords are stored as salted scrypt hashes. A fresh installation creates a superadmin with a
random password printed once at start-up. Accounts listed under `security.users` are imported
atomically on the first start only; when they contain no superadmin, the first admin is promoted.
After that the configuration cannot create, reset or revive accounts.

## Sessions

Sessions are in memory, one per interface, in the cookies `scrying_glass_admin_session`,
`scrying_glass_client_session` and `scrying_glass_statblock_session`. Every request re-reads the user
and role from the database. Editing an account revokes its sessions and WebSockets on all
interfaces; `POST /logout` revokes only the interface it is called on, and a Client logout also
closes its display sockets. A restart ends all sessions.

Cookies are `HttpOnly` and `SameSite=Lax`, and not `Secure`.

## Campaign scope

- Admins operate only on campaigns they own: every domain operation checks the target, source and
  destination campaign and the active encounter. When another owner's campaign is active, an admin
  gets an empty state, not access.
- Clients need an explicit grant per campaign; admins can view their own campaigns and superadmins
  all of them. Global display-connection details are not returned to regular admins.
- The statblock viewer accepts only the regular admin who owns the active campaign, and
  re-authorizes every page, read and WebSocket frame against it.
- Reassigning a campaign keeps its viewer grants; changing an admin's role clears its ownership.
  Bundle imports do not carry ownership.

## Campaign tokens

The [integration API](Integration-API) uses campaign tokens, not sessions. A token reaches one
campaign and only `/api/integration/v1/`; it is never accepted by a page, an Admin API, the Client
Display or the statblock viewer, and a request for any other campaign is answered as if it did not
exist. Only a SHA-256 hash is stored and the value is shown once. Tokens stop on revoke, replace or
expiry, when the campaign is deleted or changes owner, and when their creator loses access. Failed
authentications are rate-limited per address and logged without the token. Send tokens only over
HTTPS or a trusted network.

## Request protection

Protected browser mutations check a supplied `Origin` header and reject cross-site fetch metadata
(the integration API, which uses no cookies, does not);
a request without these headers is not rejected for that reason alone. WebSockets check a supplied
`Origin`. Login posts are not part of this check. The `/static` and `/media` mounts have no session
check: uploaded images are reachable by anyone who can reach the server and knows the URL.

## Player data

The Client Display receives a filtered projection, never the Admin state. It contains the active
monsters it may show, visible characters and lairs, campaign identity, public effect names, life
and turn flags, display settings, the round and the filtered order. It leaves out character
statistics, logs, setup references, private effect fields, attack-statistic bases and mechanics,
and statblocks. Monster AC, HP, maximum HP and temporary HP follow the monster's visibility flags;
hidden initiative is sent as null, although the order still shows relative initiative.

## Outbound requests

Monster lookups and statblock preparation fetch from D&D Beyond (public pages), 5e.tools and
Open5e only, through bounded and cached fetchers; no credentials are sent. Statblock workers run with
resource limits. Switching all providers off stops these requests. See
[Monster lookup providers](Monster-Lookup-Providers) and [Statblock pipeline](Statblock-Pipeline).

## Exposure

Run Scrying Glass on a trusted LAN or VPN, or behind an HTTPS reverse proxy that you control; do not
expose the default HTTP listeners to the internet. Treat the statblock port like the Admin port.
Review TLS, proxy headers, rate limiting and cookie settings before any wider exposure. There is one
shared active campaign per server, and most edits are not checked for conflicts between admins.
