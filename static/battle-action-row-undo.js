/* SG-TODO-037: an Undo button on each applied Battle actions row.
 * The server returns a receipt per applied row; undoing puts the row's target back while it is
 * still exactly as the row left it. An undone row shows "Undone" and stays locked.
 */
(() => {
    'use strict';
    if (window.scryingBattleRowUndo) return;
    let busy = false;
    const notice = text => {
        const node = document.getElementById('battleActionNotice');
        if (node) node.textContent = text;
    };

    async function undo(row, receipt, button) {
        if (busy || button.disabled || (typeof battleActionsApplying !== 'undefined' && battleActionsApplying)) return;
        busy = true;
        button.disabled = true;
        let done = false;
        try {
            await request('/api/battle/actions/undo', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({token: receipt.token}),
            });
            done = true;
            row.dataset.undone = 'true';
            const status = row.querySelector('.battle-action-applied-status');
            if (status) status.textContent = 'Undone';
            button.remove();
            notice(`Undid ${receipt.label}.`);
            await load(true);
            if (typeof battleStatisticsToken !== 'undefined') battleStatisticsToken = latest.statistics_token;
        } catch (error) {
            notice(done ? `Undid ${receipt.label}, but refresh failed: ${error.message}. Refresh before continuing.`
                : `Undo failed: ${error.message}`);
            // A row that is gone on the server (410) cannot be retried.
            if (!done && error?.status !== 410) button.disabled = false;
        } finally {
            busy = false;
        }
    }

    function attach(row, receipt) {
        if (!row || !receipt || row.querySelector('[data-row-undo]')) return;
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'battle-action-row-undo';
        button.setAttribute('data-row-undo', '');
        button.textContent = 'Undo';
        button.setAttribute('aria-label', `Undo: ${receipt.label}`);
        if (receipt.undoable && receipt.token) {
            button.addEventListener('click', () => undo(row, receipt, button));
            row.appendChild(button);
            return;
        }
        button.disabled = true;
        const note = document.createElement('span');
        note.className = 'battle-action-row-undo-note';
        note.id = `rowUndoNote-${Math.random().toString(36).slice(2)}`;
        note.textContent = receipt.reason || 'This row cannot be undone separately.';
        button.setAttribute('aria-describedby', note.id);
        row.append(button, note);
    }

    window.scryingBattleRowUndo = {attach};
})();
