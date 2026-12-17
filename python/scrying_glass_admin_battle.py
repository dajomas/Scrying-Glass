"""Admin battle endpoint handlers; route registration stays in AdminAPI."""

from __future__ import annotations
from typing import Any
from fastapi import File, Form
from .scrying_glass_feature_rules import apply_hp
from .scrying_glass_turn_rules import permanently_dead,can_take_turn

class AdminBattleMixin:
    """Implement admin battle handlers using the shared server context."""

    async def battle_end(self) -> dict[str, str]:
        """Battle end: clear the battle and hide every combatant and lair (SG-TODO-028).

        Dead or downed creatures stay hidden until the GM shows them, resets them or the next
        battle starts.
        """
        from .scrying_glass_feature_rules import hide_at_battle_end
        battle_round = self.context.STATE.get("battle_round")
        if getattr(self.context, 'features', None) and type(battle_round) is int and battle_round >= 1:
            # SG-TODO-042: logged before the round is cleared, so the entry keeps its round.
            self.context.features.log('battle-end', None, note=f'Battle ended in round {battle_round}')
            # SG-TODO-045: record the battle (foes and outcome) while the end states are known.
            from python.scrying_glass_integration_battles import battle_finished
            battle_finished(self.context, None)
        self.context.clear_turns()
        self.context.STATE["battle_round"] = 0
        self.context.STATE["turn_successors_before_wrap"] = []
        self.context.STATE["battle_order"] = []
        self.context.STATE["turn_successors"] = []
        for combatant in self.context.entities():
            hide_at_battle_end(combatant)
        for lair in self.context.STATE.get('lairs', []):
            lair['visible'] = False

        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)

        return {"status": "ended"}

    async def reset_all(self):
        """Reset all."""
        battle_round = self.context.STATE.get("battle_round")
        if getattr(self.context, 'features', None) and type(battle_round) is int and battle_round >= 1:
            # SG-TODO-045: a battle stopped by Reset all is interrupted, not ended.
            self.context.features.log('battle-interrupted', None, note=f'Battle reset in round {battle_round}')
            from python.scrying_glass_integration_battles import battle_finished
            battle_finished(self.context, 'interrupted')
        for combatant in self.context.entities():
            self.context.reset_entity(combatant)

        for lair in self.context.STATE.get('lairs', []):
            lair.update(active=False, visible=False, in_turn=False)
        self.context.sort_admin_by_max_hp()
        self.context.STATE["battle_round"] = 0
        self.context.STATE["turn_successors_before_wrap"] = []
        self.context.STATE["battle_order"] = []
        self.context.STATE["turn_successors"] = []

        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)

        return {"status": "reset"}

    async def battle_start(self, payload: BattleStart):
        """Battle start."""
        if getattr(self.context,'features',None):
            self.context.features.store.save_snapshot(self.context.active_campaign(),self.context.STATE,'checkpoint','Before battle')
        self.context.begin_battle(payload.order)
        current = self.context.active_combatant()
        if getattr(self.context, 'features', None) and current:
            self.context.features.log('battle-start', current, note=f"Round 1: {current.get('name') or current['id']}'s turn")  # SG-TODO-042
            from python.scrying_glass_integration_battles import battle_started
            battle_started(self.context)  # SG-TODO-045
            self.context.features.expire(current['id'], 'start')
        self.context.sort_admin_by_initiative()

        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)

        return self.context.public_state()

    async def battle_next(self):
        """Battle next."""
        previous=self.context.active_combatant()
        remembered=self.context.STATE.get('turn_successors',[])
        if getattr(self.context,'features',None):
            self.context.features.expire(previous['id'] if previous else (remembered[-1] if remembered else None),'end')
        current = self.context.advance_turn()
        if getattr(self.context,'features',None) and current:
            self.context.features.log('turn', current,
                note=f"Round {self.context.STATE.get('battle_round')}: {current.get('name') or current['id']}'s turn")  # SG-TODO-042
            self.context.features.expire(current['id'],'start')

        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)

        return {"current": current}

    async def battle_previous(self):
        """SG-TODO-036: step the turn back; effects are left unchanged."""
        current = self.context.retreat_turn()
        if getattr(self.context, 'features', None):
            # SG-TODO-042: a correction of the turn, logged as such.
            self.context.features.log('turn-back', current,
                note=f"Round {self.context.STATE.get('battle_round')}: {current.get('name') or current['id']}'s turn (moved back)")
        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)
        return {"current": current}

    async def undo_battle_action_row(self, body: BattleActionRowUndo):
        """SG-TODO-037: undo one applied row while its target is exactly as the row left it."""
        from python.scrying_glass_battle_row_undo import undo_row
        result = undo_row(self.context, body.token)
        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)
        return result

    async def apply_battle_actions(self, payload: BattleActions) -> dict[str, Any]:
        """Apply battle actions."""
        actor = self.context.entity(payload.actor_id)

        if actor is not None and actor.get('kind') == 'lair':
            raise self.context.HTTPException(400, 'Use the lair action endpoint')
        if actor is None:
            raise self.context.HTTPException(404, "Active combatant was not found")

        if not actor.get("active"):
            raise self.context.HTTPException(400, "The turn owner must be active")

        if not actor.get("in_turn"):
            raise self.context.HTTPException(
                400,
                "Only the current active combatant may apply battle actions",
            )

        import copy
        from python.scrying_glass_statistics import reduce_stat, statistics_token, increase_max_hp
        from python.scrying_glass_feature_rules import grant_temp_hp, tracks_hp
        if any(row.action == 'reduce-stat' for row in payload.actions):
            if getattr(payload, 'statistics_token', None) != statistics_token(self.context):
                raise self.context.HTTPException(409, 'Encounter changed; reopen Battle actions before applying reductions')
        valid_actions = {"damage", "heal", "miss", "buff", "debuff", "reduce-stat", "increase-max-hp", "temp-hp", "temp-hp-replace"}
        temp_actions = {"temp-hp", "temp-hp-replace"}  # SG-TODO-027

        def logged_only(target, action, stat):
            # A character whose HP is not tracked (SG-TODO-024) can still be chosen for HP rows,
            # as for damage and healing: the row is logged, the HP values stay unchanged.
            return not tracks_hp(target) and (action in temp_actions or action == 'increase-max-hp'
                                              or (action == 'reduce-stat' and stat == 'max_hp'))
        prepared = []

        # Validate all rows before changing state, so a malformed row cannot leave
        # prior rows partially applied.
        for row in payload.actions:
            source_id = getattr(row, 'source_id', None)
            source = self.context.entity(source_id) if source_id else actor
            if source is None:
                raise self.context.HTTPException(404, "Source combatant was not found")
            if source.get('kind') == 'lair' or not source.get('active'):
                raise self.context.HTTPException(400, "Reaction source must be an active combatant")
            if source_id:
                if row.action not in {'damage', 'heal', 'miss'}:  # SG-TODO-038: a missed reaction attack
                    raise self.context.HTTPException(400, "Reactions support damage, healing or a miss only")
            elif not actor.get('alive', True):
                raise self.context.HTTPException(400, "A dead or down turn owner may only resolve reaction rows")
            if row.action not in valid_actions:
                raise self.context.HTTPException(400, "Unsupported battle action")

            target = self.context.entity(row.target_id)

            if target is not None and target.get('kind') == 'lair':
                raise self.context.HTTPException(400, 'Lairs cannot be targeted')
            if target is None:
                raise self.context.HTTPException(404, "Target combatant was not found")

            if not target.get("active"):
                raise self.context.HTTPException(
                    400,
                    f"Target {target['name']} must be active",
                )

            if permanently_dead(target) and not source_id:
                raise self.context.HTTPException(400,'Explicitly recover a dead combatant before applying battle actions')
            if row.action not in {'damage','heal','miss','increase-max-hp',*temp_actions} and not target.get("alive", True):
                raise self.context.HTTPException(
                    400,
                    f"Target {target['name']} must be alive for {row.action}",
                )

            stat = getattr(row, 'stat', None)
            if row.action != 'reduce-stat' and stat is not None:
                raise self.context.HTTPException(422, 'A statistic is only valid on a reduction row')
            only_logged = logged_only(target, row.action, stat)
            if row.action == 'reduce-stat' and not only_logged:
                try: reduce_stat(copy.deepcopy(target), stat, row.amount, source['id'])
                except ValueError as exc: raise self.context.HTTPException(422, str(exc)) from exc
            if row.action == 'increase-max-hp' and not only_logged:  # SG-TODO-025: a downed target may be raised too
                try: increase_max_hp(copy.deepcopy(target), row.amount, source['id'])
                except (ValueError, TypeError) as exc: raise self.context.HTTPException(422, str(exc)) from exc
            if row.action in temp_actions and row.amount is not None and not only_logged:  # allowed at 0 HP; no life-state change
                try: grant_temp_hp(copy.deepcopy(target), row.amount, replace=row.action == 'temp-hp-replace')
                except ValueError as exc: raise self.context.HTTPException(422, str(exc)) from exc
            if row.action in {"damage", "heal", "reduce-stat", "increase-max-hp", *temp_actions}:
                if row.amount is None or row.amount <= 0:
                    raise self.context.HTTPException(
                        400,
                        f"{row.action.title()} requires an amount greater than zero",
                    )
                amount: int | None = row.amount
            else:
                if row.amount is not None:
                    raise self.context.HTTPException(
                        400,
                        f"{row.action.title()} must not include an amount",
                    )
                amount = None

            critical=getattr(row,'critical_hit',False)
            if critical and row.action!='damage':
                raise self.context.HTTPException(422,'Critical hit applies only to damage')
            prepared.append((source,target,row.action,amount,critical,stat))

        # Apply only after every row passed validation.
        self.context.remember_turn_successors()

        from python.scrying_glass_activity_details import snapshot, statistics_snapshot, statistics_note, death_failure_note
        # SG-TODO-037: each row is applied through run_row and gets an undo receipt.
        def run_row(source, target, action, amount, critical, stat):
            before = snapshot(target)
            if logged_only(target, action, stat):
                kind = {'reduce-stat': 'statistic-reduced', 'increase-max-hp': 'max-hp-increased'}.get(action, 'temp-hp')
                self.context.features.log(kind, target, amount,
                    note=f"{target['name']}: HP not tracked; source: {source['name']}")
                return
            if action == 'reduce-stat':
                stats_before = statistics_snapshot(target)
                try: reduce_stat(target, stat, amount, source['id'])
                except ValueError as exc: raise self.context.HTTPException(422, str(exc)) from exc
                if not target.get('alive') and getattr(self.context, 'features', None):
                    self.context.features.clear_concentration(target['id'])
                note = statistics_note(target, stats_before) + f"; source: {source['name']}"
                self.context.features.log('statistic-reduced', target, amount, note=note)
                return
            if action in temp_actions:
                kept, granted = grant_temp_hp(target, amount, replace=action == 'temp-hp-replace')
                how = 'replaced' if action == 'temp-hp-replace' else ('kept higher' if kept > amount else 'granted')
                self.context.features.log('temp-hp', target, amount,
                    note=f"{target['name']}: Temporary HP {kept} → {granted} ({how}); source: {source['name']}")
                return
            if action == 'increase-max-hp':
                stats_before = statistics_snapshot(target)
                try: increase_max_hp(target, amount, source['id'])
                except ValueError as exc: raise self.context.HTTPException(422, str(exc)) from exc
                if can_take_turn(target):
                    self.context.insert_into_battle_order(target)
                note = statistics_note(target, stats_before) + f"; source: {source['name']}"
                self.context.features.log('max-hp-increased', target, amount, note=note)
                return
            if action == 'miss':  # SG-TODO-038: log only; the target is not changed
                self.context.log_battle_action(source, target, action, None, before)
                return
            if action == "damage":
                result=apply_hp(target,-amount,critical=critical)
                if getattr(self.context,'features',None):
                    # Resolve this transition before a later row can heal the source.
                    if not target.get('alive', True) and target.get('concentrating'):
                        self.context.features.clear_concentration(target['id'])
                    if result['instant_death']:
                        self.context.features.log('instant-death',target,note=f"Excess damage {result['excess']} ≥ maximum HP {target['max_hp']}")
                    elif result['failed_saves']:
                        self.context.features.log('death-save-failure',target,result['failed_saves'],note=death_failure_note(target,'damage at 0 HP'+(' (critical hit)' if critical else '')))
                    if target.get('concentrating'):
                        self.context.features.log('concentration-reminder',target,note='Resolve concentration manually')
            elif action == "heal":
                apply_hp(target,amount)

                if can_take_turn(target):
                    self.context.insert_into_battle_order(target)

            # SG-TODO-041: the critical-hit flag is logged with the damage row.
            self.context.log_battle_action(source, target, action, amount, before, critical)

        from python.scrying_glass_battle_row_undo import RowRecorder
        receipts = []
        for source, target, action, amount, critical, stat in prepared:
            recorder = RowRecorder(self.context, target)
            run_row(source, target, action, amount, critical, stat)
            receipts.append(recorder.finish(source, action, amount, stat, critical))

        self.context.clean_order()
        self.context.save_active_campaign_characters()
        await self.context.combatants_changed(monsters=True, characters=True)

        return {
            "applied": len(prepared),
            "rows": receipts,
            "activity_log": self.context.STATE["activity_log"],
        }
