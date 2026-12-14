/* SG-TODO-040: Campaign Setup - export the activity logs of every setup of the active campaign in
 * one CSV or JSON file (with a Setup column). Downloads through fetch so a refusal is shown in the
 * Campaign Setup notification instead of replacing the page.
 * SG-TODO-044: Campaign insights opens the insights page of the active campaign in a new tab.
 */
(() => {
    'use strict';
    const $ = id => document.getElementById(id);

    async function download(format, button) {
        const campaign = typeof activeCampaign === 'function' ? activeCampaign() : null;
        if (button.disabled) return;
        const feedback = window.scryingAdminFeedback;
        const label = `Export all activity logs (${format.toUpperCase()})`;
        let ticket = null;
        try { ticket = feedback?.begin({lane: 'page', region: 'campaign', operation: 'campaign.activity-export', target: format, label}); }
        catch { ticket = null; }
        const fail = text => {
            if (ticket) feedback.publish(ticket, {severity: 'error', text});
            else $('campaignNotification').textContent = text;
        };
        if (!campaign) {
            fail(`${label} failed: there is no active campaign.`);
            return;
        }
        button.disabled = true;
        try {
            let response;
            try {
                response = await fetch(`/api/campaigns/${encodeURIComponent(campaign.id)}/activity-logs.${format}`,
                    {credentials: 'same-origin', cache: 'no-store'});
            } catch {
                throw new Error('Connection to the server was lost.');
            }
            if (!response.ok) {
                let detail = null;
                try { detail = (await response.json())?.detail; } catch { detail = null; }
                throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status})`);
            }
            const blob = await response.blob();
            const name = /filename="([^"]+)"/.exec(response.headers.get('Content-Disposition') || '')?.[1]
                || `activity-logs.${format}`;
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = name;
            link.hidden = true;
            document.body.append(link);
            link.click();
            link.remove();
            setTimeout(() => URL.revokeObjectURL(url), 60000);
            if (ticket) feedback.resolve(ticket);
        } catch (error) {
            fail(`${label} failed: ${error.message}`);
        } finally {
            button.disabled = false;
        }
    }

    function openInsights() {
        const campaign = typeof activeCampaign === 'function' ? activeCampaign() : null;
        if (!campaign) {
            $('campaignNotification').textContent = 'Campaign insights: there is no active campaign.';
            return;
        }
        window.open(`/insights?campaign=${encodeURIComponent(campaign.id)}`, '_blank', 'noopener');
    }

    function start() {
        $('openCampaignInsights')?.addEventListener('click', openInsights);
        for (const [id, format] of [['exportCampaignLogsCsv', 'csv'], ['exportCampaignLogsJson', 'json']]) {
            const button = $(id);
            if (button) button.addEventListener('click', () => download(format, button));
        }
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
    window.scryingCampaignActivityExport = {download, openInsights};
})();
