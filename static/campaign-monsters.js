/* Campaign Setup: list the monsters of every room (battle setup) of the active campaign and
 * show their statblocks; export them with their statblocks as a Markdown file.
 * Needs monster-statblock-common.js (API errors, dialog elements) and statblocks-render.js.
 * All text via textContent; errors go to the Campaign Setup notification.
 */
(() => {
    'use strict';
    const sb = () => window.scryingStatblockImport;
    const feedback = () => window.scryingAdminFeedback;
    const STATUS = {available: 'Show statblock', partial: 'Show statblock (partial)'};

    function ticket(operation, label) {
        try {
            return feedback()?.begin({lane: 'page', region: 'campaign', operation, target: operation, label}) || null;
        } catch {
            return null;
        }
    }
    const fail = (own, text) => {
        if (own) feedback().publish(own, {severity: 'error', text});
        else document.getElementById('campaignNotification').textContent = text;
    };
    const done = own => { if (own) feedback().resolve(own); };

    function shell(title) {
        const el = sb().element;
        const previous = document.activeElement;
        const status = el('p', {role: 'status', 'aria-live': 'polite', className: 'monster-statblock-dialog-status'});
        const body = el('div', {className: 'monster-statblock-dialog-body'});
        const actions = el('div', {className: 'monster-statblock-dialog-actions'});
        const dialog = el('dialog', {className: 'monster-statblock-dialog campaign-monsters-dialog', 'aria-label': title},
            [el('h2', {text: title}), status, body, actions]);
        document.body.append(dialog);
        dialog.showModal();
        const close = () => { if (dialog.open) dialog.close(); dialog.remove(); previous?.focus?.(); };
        const button = el('button', {type: 'button', text: 'Close'});
        button.addEventListener('click', close);
        dialog.addEventListener('cancel', event => { event.preventDefault(); close(); });
        actions.append(button);
        return {dialog, status, body, actions, close, closeButton: button};
    }

    const plain = value => (value === null || value === undefined || value === '' ? '—' : String(value));
    const query = (setup, id) => '?' + new URLSearchParams(setup === null ? {monster_id: id} : {setup, monster_id: id});

    async function showStatblock(room, monster) {
        const view = shell(`Statblock: ${plain(monster.name)}`);
        view.status.textContent = 'Loading statblock…';
        try {
            const body = await sb().api('/api/statblocks/campaign-monsters/statblock' + query(room.setup, monster.monster_id));
            if (!view.dialog.isConnected) return;
            if (!body.statblock) {
                view.status.textContent = 'This monster has no statblock.';
                return;
            }
            const label = body.statblock.source_label;
            view.status.textContent = `${room.label}${label ? ' — ' + label : ''}.`;
            const area = sb().element('div', {className: 'monster-statblock-preview', tabindex: '0', 'aria-label': 'Statblock'});
            if (window.ScryingStatblock) {
                area.append(window.ScryingStatblock.render(body.statblock, body.live || {},
                    {prefix: 'campaign-' + String(monster.monster_id).replace(/[^A-Za-z0-9_-]/g, '_') + '-'}));
            }
            view.body.append(area);
        } catch (error) {
            if (view.dialog.isConnected) view.status.textContent = `The statblock could not be shown: ${error.message}`;
        }
        view.closeButton.focus();
    }

    function table(data) {
        const el = sb().element;
        const head = el('thead', {}, [el('tr', {}, ['Room', 'Name', 'Species', 'HP', 'AC', 'Statblock']
            .map(text => el('th', {scope: 'col', text})))]);
        const body = el('tbody');
        for (const room of data.rooms) {
            for (const monster of room.monsters) {
                const cell = el('td');
                if (STATUS[monster.statblock]) {
                    const button = el('button', {type: 'button', text: STATUS[monster.statblock],
                        'aria-label': `${STATUS[monster.statblock]}: ${plain(monster.name)} (${room.label})`});
                    button.addEventListener('click', () => showStatblock(room, monster));
                    cell.append(button);
                } else {
                    cell.textContent = 'No statblock';
                }
                body.append(el('tr', {}, [
                    el('td', {text: room.label + (room.active && room.setup !== null ? ' (active)' : '')}),
                    el('th', {scope: 'row', text: plain(monster.name)}),
                    el('td', {text: plain(monster.species)}),
                    el('td', {text: `${plain(monster.hp)} / ${plain(monster.max_hp)}`}),
                    el('td', {text: plain(monster.ac)}), cell]));
            }
        }
        return el('div', {className: 'campaign-monsters-scroll'},
            [el('table', {className: 'campaign-monsters-table'}, [head, body])]);
    }

    async function list() {
        const button = document.getElementById('listCampaignMonsters');
        if (button.disabled) return;
        const own = ticket('campaign-monsters.list', 'List campaign monsters');
        button.disabled = true;
        try {
            const data = await sb().api('/api/statblocks/campaign-monsters');
            done(own);
            const name = data.campaign_name ? ` — ${data.campaign_name}` : '';
            const view = shell(`Campaign monsters${name}`);
            const count = data.rooms.reduce((total, room) => total + room.monsters.length, 0);
            const rooms = data.rooms.filter(room => room.monsters.length).length;
            view.status.textContent = count ? `${count} monster(s) in ${rooms} room(s).` : 'No monsters in this campaign.';
            if (count) view.body.append(table(data));
            view.closeButton.focus();
        } catch (error) {
            fail(own, `Campaign monsters could not be listed: ${error.message}`);
        } finally {
            button.disabled = false;
        }
    }

    async function exportMarkdown() {
        const button = document.getElementById('exportCampaignMonsters');
        if (button.disabled) return;
        const own = ticket('campaign-monsters.export', 'Export monsters');
        button.disabled = true;
        try {
            let response;
            try {
                response = await fetch('/api/statblocks/campaign-monsters/markdown', {credentials: 'same-origin', cache: 'no-store'});
            } catch {
                throw new Error('Connection to the server was lost.');
            }
            if (!response.ok) {
                const body = await response.json().catch(() => null);
                const {StatblockError} = sb();
                throw new StatblockError(response.status, body);
            }
            const blob = await response.blob();
            const name = /filename="([^"]+)"/.exec(response.headers.get('Content-Disposition') || '')?.[1] || 'campaign-monsters.md';
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = name;
            link.hidden = true;
            document.body.append(link);
            link.click();
            link.remove();
            setTimeout(() => URL.revokeObjectURL(url), 60000);
            done(own);
        } catch (error) {
            fail(own, `Export failed: ${error.message}`);
        } finally {
            button.disabled = false;
        }
    }

    function start() {
        document.getElementById('listCampaignMonsters')?.addEventListener('click', list);
        document.getElementById('exportCampaignMonsters')?.addEventListener('click', exportMarkdown);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
    window.scryingCampaignMonsters = {list, exportMarkdown};
})();
