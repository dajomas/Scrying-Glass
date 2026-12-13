// SG-TODO-040: Export all activity logs (CSV/JSON) in Campaign Setup. DOM and HTTP are mocked.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../static/campaign-activity-export.js'), 'utf8');
const tick = () => new Promise(resolve => setImmediate(resolve));

function setup(reply, campaign = {id: '7', name: 'Lost Mine'}) {
    const buttons = {exportCampaignLogsCsv: {disabled: false, listeners: {}}, exportCampaignLogsJson: {disabled: false, listeners: {}}};
    for (const b of Object.values(buttons)) b.addEventListener = (name, fn) => { b.listeners[name] = fn; };
    const notice = {textContent: ''}, h = {calls: [], links: [], urls: [], records: [], resolved: []};
    const ctx = {
        document: {readyState: 'complete', getElementById: id => buttons[id] || (id === 'campaignNotification' ? notice : null),
            createElement: () => { const link = {clicks: 0, click() { this.clicks++; }, remove() { this.removed = true; }}; h.links.push(link); return link; },
            body: {append() {}}},
        activeCampaign: () => campaign, setTimeout: () => 0,
        URL: {createObjectURL: blob => { h.urls.push(blob); return 'blob:x'; }, revokeObjectURL() {}},
        fetch: async (url, options) => { h.calls.push({url, options}); return reply(url); },
        scryingAdminFeedback: {begin: spec => ({...spec}), publish: (t, r) => h.records.push({...r, operation: t.operation}),
            resolve: t => h.resolved.push(t.operation)},
    };
    ctx.window = ctx;
    vm.createContext(ctx);
    vm.runInContext(code, ctx);
    return Object.assign(h, {buttons, notice, click: async id => { await buttons[id].listeners.click(); await tick(); }});
}
const file = (name, body) => ({ok: true, status: 200, blob: async () => body,
    headers: {get: header => (header === 'Content-Disposition' ? `attachment; filename="${name}"` : null)}});

test('CSV and JSON download the files of the active campaign', async () => {
    const h = setup(url => file(url.endsWith('.csv') ? 'lost-mine-activity-logs.csv' : 'lost-mine-activity-logs.json', url));
    await h.click('exportCampaignLogsCsv');
    await h.click('exportCampaignLogsJson');
    assert.deepEqual(h.calls.map(c => c.url), ['/api/campaigns/7/activity-logs.csv', '/api/campaigns/7/activity-logs.json']);
    assert.equal(h.calls[0].options.cache, 'no-store');
    assert.deepEqual(h.links.map(l => [l.download, l.clicks, l.removed]),
        [['lost-mine-activity-logs.csv', 1, true], ['lost-mine-activity-logs.json', 1, true]]);
    assert.deepEqual(h.resolved, ['campaign.activity-export', 'campaign.activity-export']);
    assert.equal(h.buttons.exportCampaignLogsCsv.disabled, false);
});

test('a refusal, a lost connection and no active campaign are reported', async () => {
    const refused = setup(() => ({ok: false, status: 403, json: async () => ({detail: 'This campaign is not assigned to you'})}));
    await refused.click('exportCampaignLogsCsv');
    assert.deepEqual(refused.records, [{severity: 'error', operation: 'campaign.activity-export',
        text: 'Export all activity logs (CSV) failed: This campaign is not assigned to you'}]);
    assert.equal(refused.links.length, 0);
    const lost = setup(() => { throw new TypeError('Failed to fetch'); });
    await lost.click('exportCampaignLogsJson');
    assert.equal(lost.records[0].text, 'Export all activity logs (JSON) failed: Connection to the server was lost.');
    const none = setup(() => file('x', ''), null);
    await none.click('exportCampaignLogsCsv');
    assert.equal(none.calls.length, 0);
    assert.match(none.records[0].text, /there is no active campaign/);
});
