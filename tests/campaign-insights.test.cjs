// SG-TODO-044: the Campaign insights button in Campaign Setup. DOM mocked; the page itself is
// covered by tests/test_campaign_insights_browser.py.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const exportCode = fs.readFileSync(path.join(__dirname, '../static/campaign-activity-export.js'), 'utf8');

test('Campaign insights in Campaign Setup opens the page of the active campaign', () => {
    const opened = [];
    const button = {listeners: {}, addEventListener(name, fn) { this.listeners[name] = fn; }};
    const notice = {textContent: ''};
    let campaign = {id: '7 & 8'};
    const ctx = {
        document: {readyState: 'complete', getElementById: id => (id === 'openCampaignInsights' ? button
            : id === 'campaignNotification' ? notice : null)},
        activeCampaign: () => campaign,
        open: (...args) => opened.push(args),
    };
    ctx.window = ctx;
    vm.createContext(ctx);
    vm.runInContext(exportCode, ctx);
    button.listeners.click();
    assert.deepEqual(opened, [['/insights?campaign=7%20%26%208', '_blank', 'noopener']]);
    campaign = null;
    button.listeners.click();
    assert.equal(opened.length, 1);
    assert.match(notice.textContent, /no active campaign/);
});
