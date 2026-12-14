# Accounts and access

## Roles and interfaces

| Role | Purpose |
|---|---|
| superadmin | Manages accounts, campaign ownership and lookup providers at `/users`. Can call the battle APIs but is sent to `/users` instead of the battle page. |
| admin | Runs battles at `/` for the campaigns it owns, and uses the statblock viewer. |
| client | Watches the Client Display for the campaigns it has been granted. |

Each interface has its own sign-in and its own cookie, so the Admin, Client Display and
statblock viewer can be open in one browser at the same time. Logging out affects only the
interface you log out of. Sessions are kept in memory: restarting the server signs everyone
out. Editing an account (name, role or password) ends that user's sessions and display
connections on every interface.

Use a regular admin account for running battles; a superadmin account cannot open the
battle page.

## User management

Superadmins manage accounts at `/users`:

- Usernames are case-sensitive and unique, 1-64 characters, without leading or trailing
  whitespace or control characters.
- New and reset passwords need 8-1024 characters. When editing a user, leave the password
  empty to keep it.
- The last superadmin cannot be deleted or demoted.

The same page has **Campaign ownership** (assign each campaign to a regular admin) and
**Monster lookup providers** (switch D&D Beyond, 5e.tools and Open5e search on or off for
everyone; see [Monster lookup providers](Monster-Lookup-Providers#provider-switches)).

## Campaign ownership

Each campaign has at most one owner, a regular admin; an admin can own many campaigns.

- Campaigns an admin creates or imports belong to that admin.
- Campaigns a superadmin creates have no owner until a superadmin assigns one under
  Campaign ownership.
- Deleting an admin or changing its role removes its ownership; the campaigns are not
  transferred to anyone.
- When ownership is first set up on an installation with existing campaigns, they go to the
  only regular admin if there is exactly one; otherwise they stay unassigned until a
  superadmin assigns them.

An admin without campaigns can sign in and create one. Admins never see another owner's
campaigns or encounter.

## One shared active campaign

There is one active campaign on the server at a time, shared by all admins and shown on the
Client Display. Selecting a campaign in the Admin does not activate it: select an owned
campaign and press **Switch**. Activating a campaign replaces the working encounter, so save
or make a checkpoint first. If another owner's campaign is active, your Admin shows an empty
encounter until you switch to one of yours.

## Viewer access

To let a client account watch a campaign, select the campaign in the Admin, open **Viewer
access**, check that the heading names the right campaign, tick the client users and save.
The editor follows the selected campaign, even when it is not the active one.

Ownership and viewer grants are independent: reassigning a campaign keeps its grants. Admins
can only edit grants of campaigns they own.

A viewer grant also gives read access to the campaign's [Campaign insights](Campaign-Insights),
including the names of the monsters fought and their XP.

On the Client Display:

- A client without grants sees an access message.
- With one granted campaign it opens automatically; with several, the client chooses one.
  The campaign heading reopens the choice.
- Choosing a campaign changes only that viewer's page, not the active campaign. The active
  campaign shows the live battle; other campaigns show their saved setup and roster without
  any turn in progress.
- When a grant is removed, the viewer's data is cleared on its next update.

## The statblock viewer

Only the regular admin who owns the active campaign can sign in to the statblock viewer
(port 3200). Superadmin and client accounts are refused, and the page clears as soon as access
ends, for example when another campaign becomes active. See [Statblocks](Statblocks).
