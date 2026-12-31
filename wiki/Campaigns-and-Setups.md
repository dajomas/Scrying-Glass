# Campaigns and setups

A **campaign** owns a roster of characters and any number of named **battle setups**. A battle
setup holds the monsters of one encounter, the battle order and the display settings. The
characters belong to the campaign and appear in every setup of it.

## Campaigns

Campaign names are unique (case-insensitive); renaming keeps the campaign's identity and
everything in it. Activating a campaign opens its last-used setup, otherwise its newest one.

Deleting a campaign that has setups asks whether to move them to another campaign or delete
them; moving setups does not merge rosters. The last campaign cannot be deleted. Deleting the
active campaign needs another campaign you own to take its place; an admin without one has to
ask a superadmin.

See [Accounts and access](Accounts-and-Access) for ownership, the shared active campaign and
viewer access.

**Integration tokens (Looking Glass)**, in Campaign Setup, connects another application to the
selected campaign: create, replace and revoke campaign tokens there. See
[Integration API](Integration-API#connecting-a-campaign).

## Campaign background

**Background when no battle is running**, in Campaign Setup, sets a background for the active
campaign: pick a colour, enter a CSS background value (a colour, a gradient or an image URL) and
**Save background**, or upload an image, which is saved at once. The small preview shows it.
**Remove** clears it.

While no battle runs (before **Start battle** and after **End battle**) the Client Display then
shows only this background: no monster cards and no battle order. During a battle it shows the
setup's own [background](#background) as usual. Without a campaign background nothing changes. The
campaign background is kept in [campaign bundles](Undo-Checkpoints-and-Bundles#campaign-bundles).

## Campaign activity logs

**Export all activity logs (CSV)** and **(JSON)** download the activity logs of all setups of the
active campaign in one file; see [Activity log](Activity-Log#export-and-clear).

**Campaign insights**, in the Admin top bar after the panel buttons on the Campaign tab, opens reports built from those
logs (campaign recap, session awards, party performance, encounter reports, foes defeated and XP) in
a modal; while it is open, the players' Client Display shows the same card. See
[Campaign insights](Campaign-Insights).

## Campaign monsters

Two buttons in Campaign Setup cover the monsters of the whole campaign. They are for the regular
admin who owns the active campaign.

- **List campaign monsters** opens a list of the monsters in every battle setup (room) of the
  campaign: room, name, species, current and maximum HP, and AC. The active setup is marked
  "(active)" and shows the live tracker values; monsters in an encounter that is not saved as a
  setup are listed under "Current encounter (not saved as a setup)". **Show statblock** opens the
  monster's statblock (marked partial where it is incomplete); monsters without one show "No
  statblock".
- **Export monsters (Markdown)** downloads `<campaign>-monsters.md`: per room a table of the
  monsters, then each monster with its statblock (statistics, abilities, traits and actions,
  references and source credits) or "No statblock loaded". Name, species, AC, HP and initiative
  bonus are the tracker values at the time of the export. Text from the statblock is written as
  plain text; only https links are kept.

If either is refused, the reason is shown in the Campaign Setup notification.

## Battle setups

| Action | Result |
|---|---|
| New | Clears monsters, battle order and log; keeps the campaign's characters |
| Save | Saves the named setup; the roster is saved separately |
| Load | Replaces the encounter with the saved setup plus the current roster |
| Rename | Renames the setup; a name already in use is refused |
| Delete | Opens the next setup alphabetically (wrapping around), or creates an empty default |
| Import from setup | Adds copies of another setup's monsters |

Choosing a setup in the dropdown loads it at once, without confirmation. Many changes to
monsters and characters are saved as you make them, so do not assume everything waits for Save.

### Setup names

A setup has two names:

- its **setup name**, which identifies it: the typed name trimmed and in lower case, with every run
  of other characters than `a-z` and `0-9` turned into one `-`, at most 80 characters ("04 Silent
  Room!" becomes `04-silent-room`). It is unique within a campaign, and URLs, campaign bundles and
  the [integration API](Integration-API) (Looking Glass) use it. A name without letters or digits is
  refused;
- its **display name**, the name as typed (spaces evened out, at most 100 characters), which the
  Admin shows in the setup lists, the active setup and Campaign insights.

Two names with the same setup name are the same setup: saving "Silent Room 4" over
"silent-room-4" overwrites it (and keeps the new spelling). Renaming to a different spelling of
the same setup name only changes the display name. Copies to another campaign and campaign
bundles keep the display name. Setups saved before display names existed show their setup name
until they are saved or renamed.

### Import from setup

Import from setup copies monsters only, filtered by **Alive** (default), **Dead** or **Alive and
Dead**. The filter uses each monster's stored alive flag, so Dead can include monsters that are
down but not explicitly dead. The copies get new IDs, keep their HP and maximum HP, get back
their original initiative and lose their battle and display flags. Their effects get new IDs;
links between imported monsters follow them and links to the campaign's characters and lair are
kept; effects linked to a concentration source that was not imported are dropped, and timed effects
whose anchor was not imported become manual.
Characters and lairs are not imported.

## Background

The Client Display background can be a colour, a CSS gradient or background value, or an
uploaded image. **Apply** previews it; **Save** stores it with the setup. Uploaded backgrounds are
kept because other setups may use them.

## Has lair

**Has lair**, below the setup name, shows the lair pane and its toggle for this setup. Unticking
it does not delete or disable the lair or remove its turn. New setups start unticked. See
[Lair actions](Lair-Actions).

## Panes

The Admin page is divided into panes (campaign, characters, setup, monsters, encounter tools,
activity log and more). Pane visibility only changes the Admin layout; it does not affect the
encounter or the Client Display.
