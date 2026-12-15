# Client Display

The Client Display (default `http://SERVER:3100/display`) is the players' view, for a screen or TV.
Clients see the campaigns they have been granted; admins see their own campaigns and superadmins
all of them (see [Accounts and access](Accounts-and-Access#viewer-access)).

## Campaign insights

While the Admin has [Campaign insights](Campaign-Insights) open, the card shown there fills every
Client Display of that campaign, scaled to fit the screen, and follows the Admin's choice of card.
This works during a battle too; the battle view returns when the Admin closes Campaign insights or
closes or reloads the Admin page.

## What it shows

- **Monster cards** for active monsters that are not dead; down and stable monsters are shown
  muted. Characters and the lair have no cards.
- **The battle strip**: the active, visible participants in battle order, with the current turn.
  Dead visible participants can stay in the strip.
- Public effect names, life state and turn flags, the round and the background.
- A monster's AC, HP and initiative only when they are set to be shown (Show AC/HP/Initiative).
  **Ally** changes its label.

It never shows character statistics, private effects, effect notes, the activity log or setup
names. The order of the strip can still reveal who has the higher initiative. Uploaded images are
served without a session check, so hiding a value does not make an image secret.

**End battle** hides every creature and the lair. Dead or downed creatures stay hidden until you
show them again or the next battle starts.

## Text size

**A−** and **A+** in the Admin change the strip's text size by 2 px, from 12 to 40 (default 16). The
size is kept by the running encounter; saving the setup stores it with the setup.

## Background and layout

The background, entry and exit directions, monster card width and default colours come from the
[configuration](Configuration#display-defaults), unless the setup has its own background (see
[Campaigns and setups](Campaigns-and-Setups#background)).

When the campaign has a [background for outside battles](Campaigns-and-Setups#campaign-background),
the display shows only that background before Start battle and after End battle, and switches back
when a battle starts.

## Connection

The display reconnects by itself after a network interruption and keeps showing its last screen
meanwhile. The connection status in the Admin means the display was in contact and up to date, not
that someone looked at it.
