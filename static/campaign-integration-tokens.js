/* SG-TODO-045: a campaign's integration tokens (Looking Glass), for its owner or a superadmin.
 * Targets the campaign selected in Campaign Setup, like Viewer access. A new token's value is
 * shown once, in a read-only field with a Copy button; the list shows only its last four characters. */
(() => {
    'use strict';
    function install() {
        const panel = document.getElementById('campaignIntegrationTokens');
        if (!panel) return;
        const $ = id => document.getElementById(id);
        const heading = $('campaignTokensTitle'), rows = $('integrationTokenRows'), table = $('integrationTokenTable');
        const notice = $('integrationTokenNotice'), create = $('createIntegrationToken');
        const shown = $('integrationTokenShown'), value = $('integrationTokenValue');
        const selector = $('campaignSelect');
        let campaign = null, generation = 0, busy = false;
        const feedback = () => window.scryingAdminFeedback;
        const ticket = (operation, target, label) => feedback().begin({lane: 'page', region: 'campaignTokens',
            operation, target: JSON.stringify([operation, target]), label});

        async function api(url, options = {}) {
            const response = await fetch(url, {cache: 'no-store', ...options});
            const body = await response.json().catch(() => ({}));
            if (!response.ok) {
                throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${response.status})`);
            }
            return body;
        }
        const when = text => text ? new Date(text).toLocaleString() : null;
        const day = text => text ? new Date(text).toLocaleDateString() : null;

        function selected(data) {
            const allowed = Array.isArray(data.campaigns) ? data.campaigns : [];
            const id = String(selector?.value || '');
            return allowed.find(item => String(item.id) === id)
                || allowed.find(item => String(item.id) === String(data.active)) || allowed[0] || null;
        }

        function clear(text) {
            campaign = null;
            rows.replaceChildren();
            table.hidden = true;
            create.disabled = true;
            heading.textContent = 'Integration tokens (Looking Glass)';
            notice.textContent = text;
        }

        function cell(text, detail) {
            const td = document.createElement('td');
            td.textContent = text;
            if (detail) {
                const small = document.createElement('span');
                small.className = 'campaign-token-detail';
                small.textContent = detail;
                td.append(small);
            }
            return td;
        }

        function draw(data) {
            campaign = {id: String(data.campaign.id), name: data.campaign.name};
            heading.textContent = 'Integration tokens: ' + campaign.name;
            rows.replaceChildren();
            for (const token of data.tokens) {
                const tr = document.createElement('tr');
                tr.dataset.tokenId = token.id;
                const expired = token.expires_at && new Date(token.expires_at) <= new Date();
                tr.append(
                    cell(token.name, '…' + token.hint),
                    cell(token.scopes.includes('write') ? 'Read and write' : 'Read only'),
                    cell(when(token.created_at), 'by ' + token.created_by),
                    cell(token.last_used_at ? when(token.last_used_at) : 'Never', token.last_address || ''),
                    cell(token.expires_at ? (expired ? 'Expired ' : '') + day(token.expires_at) : 'Never'));
                const actions = document.createElement('td');
                const rotate = document.createElement('button');
                rotate.type = 'button';rotate.textContent = 'Replace';rotate.disabled = busy || expired;
                rotate.title = 'Create a new value for this token; the old value stops working';
                rotate.onclick = () => change('rotate', token);
                const revoke = document.createElement('button');
                revoke.type = 'button';revoke.textContent = 'Revoke';revoke.className = 'danger';revoke.disabled = busy;
                revoke.onclick = () => change('revoke', token);
                actions.append(rotate, revoke);
                tr.append(actions);
                rows.append(tr);
            }
            table.hidden = !data.tokens.length;
            notice.textContent = data.tokens.length ? '' : 'This campaign has no integration tokens.';
            create.disabled = busy;
        }

        async function refresh(force = false) {
            const request = ++generation;
            const loading = ticket('tokens.load', 'selected', 'Load integration tokens');
            try {
                const campaigns = await api('/api/campaigns');
                if (request !== generation) return;
                const target = selected(campaigns);
                if (!target) {
                    feedback().resolve(loading);
                    clear('No campaigns are assigned to your account.');
                    return;
                }
                const id = String(target.id);
                if (!force && campaign?.id === id) {feedback().resolve(loading);return;}
                if (campaign?.id !== id) hideValue();
                const data = await api(`/api/campaigns/${encodeURIComponent(id)}/integration-tokens`);
                if (request !== generation) return;
                draw(data);
                feedback().resolve(loading);
            } catch (error) {
                if (request === generation) {clear('');feedback().publish(loading, {severity: 'error', text: error.message});}
            }
        }

        function showValue(created) {
            value.value = created.token;
            shown.hidden = false;
            value.focus();
            value.select();
        }
        function hideValue() {
            value.value = '';
            shown.hidden = true;
        }

        async function run(operation, label, action, success) {
            if (!campaign || busy) return;
            const target = campaign.id;
            busy = true;create.disabled = true;
            const own = ticket(operation, target, label);
            try {
                const data = await action(target);
                if (campaign?.id === target) {
                    draw(data);
                    if (data.created) showValue(data.created);
                    feedback().publish(own, {severity: 'success', text: success(data)});
                } else feedback().resolve(own);
            } catch (error) {
                if (campaign?.id === target) feedback().publish(own, {severity: 'error', text: error.message});
                else feedback().resolve(own);
            } finally {
                busy = false;create.disabled = !campaign;
                if (campaign) refresh(true);
            }
        }

        create.onclick = () => {
            const name = $('integrationTokenName').value.trim();
            const scopes = $('integrationTokenScopes').value;
            const date = $('integrationTokenExpiry').value;
            if (!name) {
                feedback().publish(ticket('tokens.create', campaign?.id, 'Create token'),
                    {severity: 'error', text: 'Give the token a name, for example "Looking Glass – Thursday group".'});
                return;
            }
            const expires = date ? new Date(date + 'T23:59:59').toISOString() : null;
            run('tokens.create', 'Create token', target => api(
                `/api/campaigns/${encodeURIComponent(target)}/integration-tokens`, {
                    method: 'POST', headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({name, scopes, expires_at: expires})}),
            data => `Token ${data.created.name} created. Copy it now; it is shown only once.`)
                .then(() => {if (!shown.hidden) {$('integrationTokenName').value = '';$('integrationTokenExpiry').value = '';}});
        };

        function change(kind, token) {
            const question = kind === 'rotate'
                ? `Replace token “${token.name}”? Its current value stops working at once; paste the new value into Looking Glass.`
                : `Revoke token “${token.name}”? Anything using it loses access to this campaign at once.`;
            if (!confirm(question)) return;
            const path = `/api/campaigns/${encodeURIComponent(campaign.id)}/integration-tokens/${encodeURIComponent(token.id)}`;
            if (kind === 'rotate') {
                run('tokens.rotate', 'Replace token', () => api(path + '/rotate', {method: 'POST'}),
                    data => `Token ${data.created.name} replaced. Copy the new value now; it is shown only once.`);
            } else {
                hideValue();
                run('tokens.revoke', 'Revoke token', () => api(path, {method: 'DELETE'}),
                    () => `Token ${token.name} revoked.`);
            }
        }

        $('copyIntegrationToken').onclick = async () => {
            value.select();
            try {await navigator.clipboard.writeText(value.value);notice.textContent = 'Token copied.';}
            catch {notice.textContent = 'Copy it with Ctrl+C (Cmd+C on a Mac); the token is selected.';}
        };
        $('hideIntegrationToken').onclick = hideValue;

        const info = document.getElementById('activeCampaignInfo');
        if (info) new MutationObserver(() => refresh()).observe(info, {childList: true, subtree: true, characterData: true});
        if (selector) {
            selector.addEventListener('change', () => refresh());
            new MutationObserver(() => refresh()).observe(selector, {childList: true});
        }
        panel.addEventListener('toggle', () => {if (panel.open) refresh(true);});
        refresh();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install, {once: true});
    else install();
})();
