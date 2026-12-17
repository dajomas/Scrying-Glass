"""Admin setups endpoint handlers; route registration stays in AdminAPI."""

from __future__ import annotations
from typing import Any

class AdminSetupsMixin:
    """Implement admin setups handlers using the shared server context."""

    def _display(self, campaign, name, field="display_name"):
        """SG-TODO-046: {field: the setup's name as typed}, or {} when it is the setup name itself."""
        from python.scrying_glass_setup_display_names import display_name
        typed = display_name(self.context.STORAGE, campaign, name)
        return {field: typed} if typed != name else {}

    async def get_setups(self, campaign: str | None=None):
        """Get setups."""
        self.context.migrate_unassigned_setups()
        slug = self.context.require_campaign(campaign)
        from python.scrying_glass_setup_display_names import display_names
        return {'campaign': slug, 'names': self.context.list_setups(slug),
                'display_names': display_names(self.context.STORAGE, slug)}  # SG-TODO-046

    async def new_setup(self, payload: SetupName | None = None):
        """New setup."""
    

        campaign = self.context.require_campaign(payload.campaign if payload else None)
        if campaign != self.context.active_campaign():
            raise self.context.HTTPException(409, "Activate this campaign before creating its setup")
        name = self.context.setup_slug(payload.name) if payload else None
        if name is not None and self.context.STORAGE.setup_exists(campaign, name):
            raise self.context.HTTPException(409, "A battle setup with this name already exists")
        characters = self.context.load_campaign_characters(campaign)
        for character in characters:
            character["in_turn"] = False

        self.context.STATE = self.context.normalize_state({
            "monsters": [],
            "characters": characters,
            "battle_order": [],
            "activity_log": [],
            "display": {
                "background": self.context.configured_background(),
            },
        })

        self.context.clear_active_setup()
        self.context.save_campaign_characters(campaign, self.context.STATE["characters"])
        if name is not None:
            self.context.STORAGE.save_setup(campaign, name, self.context.setup_snapshot(self.context.STATE))
            from python.scrying_glass_setup_display_names import set_display_name
            set_display_name(self.context.STORAGE, campaign, name, payload.name)  # SG-TODO-046
            self.context.set_active_setup(campaign, name)
            self.context.remember_setup(campaign, name)
        await self.context.changed()
        if name is not None:
            return {"name": name, "campaign": campaign, **self._display(campaign, name)}
        return self.context.public_state()

    async def save_setup(self, payload: SetupName):
        """Save setup."""
        name = self.context.setup_slug(payload.name)
        campaign = self.context.require_campaign(payload.campaign)
        if campaign != self.context.active_campaign():
            raise self.context.HTTPException(
                409,
                "Activate this campaign before saving, loading, or deleting its setup",
            )
        from .scrying_glass_statblock_setup_saving import save_setup_with_private
        metadata = save_setup_with_private(self.context, campaign, name)
        from python.scrying_glass_setup_display_names import set_display_name
        set_display_name(self.context.STORAGE, campaign, name, payload.name)  # SG-TODO-046: as typed

        # Characters are campaign-owned, so save their current state separately.
        self.context.save_campaign_characters(campaign, self.context.STATE["characters"])

        self.context.set_active_setup(campaign, name)
        self.context.remember_setup(campaign, name)
        if metadata is not None:
            from .scrying_glass_statblock_loading import PrivateEncounterState
            self.context.STATE = PrivateEncounterState(self.context.STATE, metadata)

        await self.context.changed()

        return {
            "name": name,
            "campaign": campaign,
            **self._display(campaign, name),
        }

    async def load_setup(self, payload: SetupName):
        """Load setup."""
    
        name = self.context.setup_slug(payload.name)
        campaign = self.context.require_campaign(payload.campaign)
        if campaign != self.context.active_campaign():
            raise self.context.HTTPException(
                409,
                "Activate this campaign before saving, loading, or deleting its setup",
            )
        self.context.STATE = self.context.load_setup_state(name, campaign)
        self.context.set_active_setup(campaign, name)
        self.context.remember_setup(campaign, name)
        await self.context.changed()
        return {'name': name, 'campaign': campaign, **self._display(campaign, name)}

    async def rename_setup(self, payload: SetupRename):
        """Rename setup."""
        campaign = self.context.require_campaign(payload.campaign)
        old = self.context.setup_slug(payload.name)
        new = self.context.setup_slug(payload.new_name)


        if not self.context.STORAGE.setup_exists(campaign, old):
            raise self.context.HTTPException(404, "Saved setup not found")

        from python.scrying_glass_setup_display_names import set_display_name
        if new == old:
            # SG-TODO-046: only the spelling changes (capitals, spaces, punctuation).
            set_display_name(self.context.STORAGE, campaign, old, payload.new_name)
            return {
                "name": new,
                "old_name": old,
                "campaign": campaign,
                **self._display(campaign, new),
            }


        old_display = self._display(campaign, old, "old_display_name")
        if self.context.STORAGE.setup_exists(campaign, new):
            raise self.context.HTTPException(
                409,
                f"A battle setup called {new} already exists in this campaign",
            )

        self.context.STORAGE.rename_setup(campaign, old, new)
        set_display_name(self.context.STORAGE, campaign, new, payload.new_name)  # SG-TODO-046

        data = self.context.read_campaigns()
        meta = data["campaigns"].get(campaign)

        if meta is not None and meta.get("last_setup") == old:
            meta["last_setup"] = new

        self.context.write_campaigns(data)

        reference = self.context.active_setup_reference()

        if (
            reference is not None
            and reference["campaign_id"] == campaign
            and reference["name"] == old
        ):
            self.context.set_active_setup(campaign, new)
            await self.context.changed()

        return {
            "name": new,
            "old_name": old,
            "campaign": campaign,
            **self._display(campaign, new),
            **old_display,
        }

    async def delete_setup(self, name: str, campaign: str | None=None):
        """Delete a battle setup, then open the next one in the campaign.

        "Next" is the setup that follows the deleted one alphabetically (wrapping
        around to the first). When the campaign has no setups left, an empty
        "Default" setup is created and opened.
        """
    
        campaign = self.context.require_campaign(campaign)
        if campaign != self.context.active_campaign():
            raise self.context.HTTPException(
                409,
                "Activate this campaign before saving, loading, or deleting its setup",
            )
        name = self.context.setup_slug(name)
        if not self.context.STORAGE.setup_exists(campaign, name):
            raise self.context.HTTPException(404, 'Saved setup not found')
        reference = self.context.active_setup_reference()

        if (
            reference is not None
            and reference["campaign_id"] == campaign
            and reference["name"] == name
        ):
            self.context.clear_active_setup()

        self.context.STORAGE.delete_setup(campaign, name)
        remaining = self.context.list_setups(campaign)
        created_default = False
        if remaining:
            following = [x for x in remaining if x.casefold() > name.casefold()]
            next_name = following[0] if following else remaining[0]
        else:
            self.context.create_default_setup(campaign)
            next_name = self.context.DEFAULT_SETUP_NAME
            created_default = True
        try:
            self.context.STATE = self.context.load_setup_state(next_name, campaign)
        except self.context.HTTPException as exc:
            raise self.context.HTTPException(
                exc.status_code,
                f"Setup {name} was deleted, but {next_name} could not be opened: "
                f"{exc.detail}",
            ) from exc
        self.context.set_active_setup(campaign, next_name)
        self.context.remember_setup(campaign, next_name)
        await self.context.changed()
        return {'deleted': name, 'opened_setup': next_name, 'created_default': created_default, 'campaign': campaign,
                **self._display(campaign, next_name, 'opened_display_name')}

    async def import_setup(self, payload: SetupImport):
        """Import setup."""
        name = self.context.setup_slug(payload.name)
        campaign = self.context.require_campaign(payload.campaign)

        if payload.kind != "monsters":
            raise self.context.HTTPException(
                400,
                "Characters belong to campaigns and cannot be imported "
                "from a battle setup",
            )

        source = self.context.load_setup_state(name, campaign)

        life_filter = getattr(payload, "life_filter", "alive")
        if life_filter not in {"alive", "dead", "all"}:
            raise self.context.HTTPException(400, "Unsupported import life filter")
        selected_monsters = [
            item for item in source["monsters"]
            if life_filter == "all"
            or bool(item.get("alive", True)) == (life_filter == "alive")
        ]
        imported_monsters = [
            self.context.reset_imported_monster(item)
            for item in selected_monsters
        ]

        # Allocate every clone first so self/cross-monster links stay in this batch.
        id_map = {
            original["id"]: clone["id"]
            for original, clone in zip(selected_monsters, imported_monsters)
        }
        external_ids = set()
        if campaign == self.context.active_campaign():
            source_external_ids = {
                item["id"]
                for item in [*source["characters"], *source.get("lairs", [])]
            }
            destination_external_ids = {
                item["id"]
                for item in [
                    *self.context.STATE["characters"],
                    *self.context.STATE.get("lairs", []),
                ]
            }
            external_ids = source_external_ids & destination_external_ids

        def remap_reference(ident):
            if ident in id_map:
                return id_map[ident]
            return ident if ident in external_ids else None

        for monster in imported_monsters:
            effects = []
            for effect in monster.get("effects", []):
                effect["id"] = self.context.uuid.uuid4().hex
                effect["source_id"] = remap_reference(effect.get("source_id"))
                # A concentration-linked effect cannot outlive its missing source.
                if effect.get("concentration") and effect["source_id"] is None:
                    continue
                effect["anchor_id"] = remap_reference(effect.get("anchor_id"))
                if effect.get("timing") != "manual" and effect["anchor_id"] is None:
                    effect.update(timing="manual", turns=None, anchor_id=None)
                effects.append(effect)
            monster["effects"] = effects

        from .scrying_glass_statblock_importing import prepare_setup_import
        self.context.STATE = prepare_setup_import(
            self.context, source, imported_monsters, id_map)

        await self.context.combatants_changed(monsters=True, characters=False)

        return {
            "name": name,
            "campaign": campaign,
            "monsters": len(imported_monsters),
        }
