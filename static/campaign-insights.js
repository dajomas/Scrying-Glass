/* SG-TODO-044: Campaign insights - Foes defeated and XP (whole party). The page is opened from
 * Campaign Setup with ?campaign=<id>; the API checks that the signed-in user owns the campaign.
 * All text via textContent.
 */
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    const number = value => typeof value === 'number' ? value.toLocaleString('en-US') : '–';

    function cell(tag, text, className) {
        const element = document.createElement(tag);
        element.textContent = text;
        if (className) element.className = className;
        return element;
    }

    function sessionLabel(session) {
        if (!session) return 'Unknown date';
        const date = new Date(`${session}T12:00:00`);
        return Number.isNaN(date.getTime()) ? session
            : date.toLocaleDateString(undefined, {year: 'numeric', month: 'short', day: 'numeric'});
    }

    function render(data) {
        $('insightsCampaign').textContent = data.campaign_name || '';
        $('foesDefeated').textContent = number(data.defeated);
        $('foesKinds').textContent = `${data.kinds} kind${data.kinds === 1 ? '' : 's'} of creature`;
        $('foesXp').textContent = number(data.xp);
        $('foesUnknown').textContent = number(data.xp_unknown);
        $('foesTotalCount').textContent = number(data.defeated);
        $('foesTotalXp').textContent = number(data.xp);
        const rows = data.creatures.map(kind => {
            const row = document.createElement('tr');
            const name = cell('th', kind.creature);
            name.scope = 'row';
            row.append(name,
                cell('td', kind.source || (kind.xp_each === null ? 'no statblock' : '')),
                cell('td', kind.cr || '–'),
                cell('td', kind.xp_each === null ? 'unknown' : number(kind.xp_each) + (kind.lair_xp ? ' (lair)' : '')),
                cell('td', number(kind.defeated)),
                cell('td', kind.xp_total === null ? '–' : number(kind.xp_total)));
            return row;
        });
        if (!rows.length) {
            const row = document.createElement('tr');
            const empty = cell('td', 'No foes defeated yet.');
            empty.colSpan = 6;
            row.append(empty);
            rows.push(row);
        }
        $('foesRows').replaceChildren(...rows);
        const highest = Math.max(1, ...data.sessions.map(session => session.xp));
        $('foesSessions').replaceChildren(...data.sessions.map(session => {
            const item = document.createElement('li');
            const bar = cell('span', '', 'insights-bar');
            bar.style.setProperty('--share', String(session.xp / highest));
            bar.setAttribute('aria-hidden', 'true');
            item.append(cell('span', sessionLabel(session.session), 'insights-bar-label'), bar,
                cell('span', `${number(session.xp)} XP · ${session.defeated} foe${session.defeated === 1 ? '' : 's'}`,
                    'insights-bar-value'));
            return item;
        }));
        if (!data.sessions.length) $('foesSessions').replaceChildren(cell('li', 'No sessions yet.'));
        $('foesView').hidden = false;
    }

    async function load() {
        const campaign = new URLSearchParams(location.search).get('campaign');
        const status = $('insightsStatus');
        if (!campaign) {
            status.textContent = 'No campaign chosen. Open Campaign insights from Campaign Setup.';
            return;
        }
        try {
            let response;
            try {
                response = await fetch(`/api/campaigns/${encodeURIComponent(campaign)}/foes-defeated`,
                    {credentials: 'same-origin', cache: 'no-store'});
            } catch {
                throw new Error('Connection to the server was lost.');
            }
            if (!response.ok) {
                let detail = null;
                try { detail = (await response.json())?.detail; } catch { detail = null; }
                throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status})`);
            }
            render(await response.json());
            status.textContent = '';
        } catch (error) {
            status.textContent = `Campaign insights could not be loaded: ${error.message}`;
        }
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load);
    else load();
    window.scryingCampaignInsights = {render, load, sessionLabel};
})();
