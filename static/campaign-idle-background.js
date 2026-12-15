/* SG-TODO-039: Campaign Setup - the campaign background shown on the Client Display while no
 * battle is running (before Start battle, after End battle). A colour, a CSS background value or
 * an uploaded image, for the active campaign; errors go to the Campaign Setup notification.
 */
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    let busy = false;

    function current() {
        const campaign = typeof activeCampaign === 'function' ? activeCampaign() : null;
        return {id: campaign?.id ?? null, value: typeof campaign?.idle_background === 'string' ? campaign.idle_background : ''};
    }

    function preview(value) {
        const box = $('campaignIdlePreview');
        if (!box) return;
        box.style.background = '';
        if (value) {
            box.style.background = value;
            if (value.startsWith('url(')) {
                box.style.backgroundSize = 'cover';
                box.style.backgroundPosition = 'center';
            }
        }
        box.setAttribute('aria-label', value ? `Campaign background: ${value}` : 'No campaign background set');
    }

    function sync() {
        const {id, value} = current();
        const input = $('campaignIdleValue'), color = $('campaignIdleColor');
        if (!input) return;
        if (document.activeElement !== input) input.value = value;
        if (/^#[0-9a-fA-F]{6}$/.test(value)) color.value = value;
        preview(value);
        for (const control of ['campaignIdleValue', 'campaignIdleColor', 'campaignIdleImage', 'saveCampaignIdle', 'removeCampaignIdle'])
            if ($(control)) $(control).disabled = busy || !id;
        if ($('removeCampaignIdle')) $('removeCampaignIdle').disabled = busy || !id || !value;
    }

    async function run(operation, label, send) {
        const {id} = current();
        if (busy || !id) return;
        const feedback = window.scryingAdminFeedback;
        let ticket = null;
        try { ticket = feedback?.begin({lane: 'page', region: 'campaign', operation, target: JSON.stringify(['idle', id]), label}); }
        catch { ticket = null; }
        busy = true;
        sync();
        try {
            await send(id);
            if (ticket) feedback.resolve(ticket);
            await setups();
        } catch (error) {
            const text = `${label} failed: ${error.message}`;
            if (ticket) feedback.publish(ticket, {severity: 'error', text});
            else $('campaignNotification').textContent = text;
        } finally {
            busy = false;
            sync();
        }
    }

    const patch = background => id => request(`/api/campaigns/${encodeURIComponent(id)}/idle-background`, {
        method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({background}),
    });

    function start() {
        if (!$('campaignIdleValue')) return;
        $('campaignIdleColor').addEventListener('input', event => {
            $('campaignIdleValue').value = event.target.value;
            preview(event.target.value);
        });
        $('campaignIdleValue').addEventListener('input', event => preview(event.target.value.trim()));
        $('saveCampaignIdle').addEventListener('click', () => {
            const value = $('campaignIdleValue').value.trim();
            if (!value) {
                // A timed message with Dismiss, like every other Campaign Setup message.
                const text = 'Enter a background, choose a color or upload an image first.';
                const feedback = window.scryingAdminFeedback;
                let ticket = null;
                try { ticket = feedback?.begin({lane: 'page', region: 'campaign', operation: 'campaign.idle-background',
                    target: JSON.stringify(['idle', current().id]), label: 'Save campaign background'}); }
                catch { ticket = null; }
                if (ticket) feedback.publish(ticket, {severity: 'error', text});
                else $('campaignNotification').textContent = text;
                return;
            }
            run('campaign.idle-background', 'Save campaign background', patch(value));
        });
        $('removeCampaignIdle').addEventListener('click', () =>
            run('campaign.idle-background', 'Remove campaign background', patch(null)));
        $('campaignIdleImage').addEventListener('change', event => {
            const file = event.target.files?.[0];
            if (!file) return;
            run('campaign.idle-background', 'Upload campaign background', id => {
                const form = new FormData();
                form.append('image', file);
                return request(`/api/campaigns/${encodeURIComponent(id)}/idle-background-image`, {method: 'POST', body: form});
            }).finally(() => { event.target.value = ''; });
        });
        if (typeof renderCampaigns === 'function') {
            const original = renderCampaigns;
            renderCampaigns = function (...args) {
                const result = original.apply(this, args);
                sync();
                return result;
            };
        }
        sync();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
    window.scryingCampaignIdleBackground = {sync, preview};
})();
