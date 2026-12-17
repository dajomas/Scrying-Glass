"""Admin activity endpoint handlers; route registration stays in AdminAPI."""

from __future__ import annotations
from typing import Any
from fastapi import File, Form

class AdminActivityMixin:
    """Implement admin activity handlers using the shared server context."""

    async def export_activity_log_json(self) -> Response:
        """Export activity log json."""
        content = self.context.json.dumps(
            self.context.STATE["activity_log"],
            indent=2,
            ensure_ascii=False,
        )

        return self.context.Response(
            content=content,
            media_type="application/json",
            headers={
                "Content-Disposition":
                    'attachment; filename="activity-log.json"',
            },
        )

    async def export_activity_log_csv(self) -> Response:
        """Export activity logs as CSV safe for spreadsheet applications."""
        formula_prefixes = (
            "=",
            "+",
            "-",
            "@",
            "\t",
            "\r",
            "\n",
            "＝",
            "＋",
            "－",
            "＠",
        )

        fieldnames = [
            "id",
            "timestamp",
            "round",
            "active_combatant_id",
            "active_combatant",
            "active_combatant_state",
            "target_combatant_id",
            "target_combatant",
            "target_combatant_state",
            "action",
            "amount",
            "critical",
            "note",
        ]

        def spreadsheet_safe(value: Any) -> Any:
            if not isinstance(value, str):
                return value

            return (
                f"'{value}"
                if value.startswith(formula_prefixes)
                else value
            )

        output = self.context.io.StringIO(newline="")
        writer = self.context.csv.DictWriter(
            output,
            fieldnames=fieldnames,
            extrasaction="ignore",
        )

        writer.writeheader()

        for entry in self.context.STATE["activity_log"]:
            if not isinstance(entry, dict):
                continue

            writer.writerow({
                field: spreadsheet_safe(entry.get(field, ""))
                for field in fieldnames
            })

        return self.context.Response(
            # BOM: lets Excel read the UTF-8 file correctly (arrows, accents).
            content="\ufeff" + output.getvalue(),
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition":
                    'attachment; filename="activity-log.csv"',
            },
        )

    async def export_campaign_activity_log_csv(self, campaign_id: str) -> Response:
        """SG-TODO-040: the activity logs of every setup of a campaign as one CSV with a Setup column."""
        from .scrying_glass_campaign_activity import csv_text, file_name
        ident = self.context.require_campaign(campaign_id)
        return self.context.Response(content="\ufeff" + csv_text(self.context, ident), media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{file_name(self.context, ident, "csv")}"'})

    async def export_campaign_activity_log_json(self, campaign_id: str) -> Response:
        """SG-TODO-040: the activity logs of every setup of a campaign as one JSON list with `setup`."""
        from .scrying_glass_campaign_activity import json_text, file_name
        ident = self.context.require_campaign(campaign_id)
        return self.context.Response(content=json_text(self.context, ident), media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{file_name(self.context, ident, "json")}"'})

    async def campaign_foes_defeated(self, campaign_id: str) -> dict[str, Any]:
        """SG-TODO-044: foes defeated and their XP for the whole party of a campaign."""
        from .scrying_glass_campaign_foes import overview
        return overview(self.context, self.context.require_campaign(campaign_id))

    async def campaign_insights(self, campaign_id: str) -> dict[str, Any]:
        """SG-TODO-043: everything the Campaign insights page shows (owner or superadmin)."""
        from .scrying_glass_campaign_insights import insights
        from .scrying_glass_campaign_display_insight import get as display_insight
        ident = self.context.require_campaign(campaign_id)
        meta = self.context.read_campaigns().get('campaigns', {}).get(str(ident), {})
        return {**insights(self.context, ident), 'display_insight': display_insight(meta)}

    async def clear_activity_log(self) -> dict[str, int]:
        """Clear runtime and active saved-setup logs without saving other edits."""
        cleared = len(self.context.STATE["activity_log"])
        async with self.context.LOCK:
            with self.context.STORAGE.transaction():
                reference = self.context.active_setup_reference()
                if reference is not None and self.context.active_setup_exists():
                    snapshot = self.context.STORAGE.load_setup(
                        reference["campaign_id"], reference["name"],
                    )
                    snapshot["activity_log"] = []
                    self.context.STORAGE.save_setup(
                        reference["campaign_id"], reference["name"], snapshot,
                    )
                self.context.STATE["activity_log"] = []
                self.context.save_state()
                # SG-TODO-045: the battles of this log leave the battle history.
                from .scrying_glass_integration import event_for_current_campaign
                event_for_current_campaign(self.context, 'history-changed', {
                    'reason': 'log-cleared', 'setup': reference['name'] if reference else None})
        await self.context.broadcast()
        return {"cleared": cleared}

