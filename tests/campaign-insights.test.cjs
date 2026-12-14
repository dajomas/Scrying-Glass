// SG-TODO-044: the Campaign insights page (Foes defeated and XP) and its Campaign Setup button.
// DOM and HTTP are mocked.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../static/campaign-insights.js'), 'utf8');
const exportCode = fs.readFileSync(path.join(__dirname, '../static/campaign-activity-export.js'), 'utf8');
const tick = () => new Promise(resolve => setImmediate(resolve));

function node(tag = 'div') {
    return {tag, textContent: '', hidden: tag === 'section', children: [], style: {vars: {}, setProperty(k, v) { this.vars[k] = v; }},
        attributes: {}, setAttribute(k, v) { this.attributes[k] = v; },
        append(...items) { this.children.push(...items); }, replaceChildren(...items) { this.children = items; }};
}

function page(reply, search = '?campaign=7') {
    const ids = {};
    const calls = [];
    const ctx = {
        location: {search}, URLSearchParams,
        document: {readyState: 'complete', getElementById: id => (ids[id] ||= node(id === 'foesView' ? 'section' : 'div')),
            createElement: node},
        fetch: async (url, options) => { calls.push({url, options}); return reply(url); },
        Date, Number, Math, String,
    };
    ctx.window = ctx;
    vm.createContext(ctx);
    vm.runInContext(code, ctx);
    return {ids, calls};
}

const data = {
    campaign_id: '7', campaign_name: 'Ashen Vale', defeated: 3, xp: 7400, xp_unknown: 1, kinds: 3,
    creatures: [
        {creature: 'Ghoul', source: '5e.tools MM', cr: '1', xp_each: 200, lair_xp: false, defeated: 1, xp_total: 200},
        {creature: 'Ogre', source: '5e.tools MM', cr: '10', xp_each: 7200, lair_xp: true, defeated: 1, xp_total: 7200},
        {creature: 'Hooded figure', source: null, cr: null, xp_each: null, lair_xp: false, defeated: 1, xp_total: null},
    ],
    sessions: [{session: '2026-12-10', defeated: 1, xp: 200}, {session: '2026-12-11', defeated: 2, xp: 7200}],
    foes: [],
};

test('renders the totals, the creature rows and XP per session', async () => {
    const {ids, calls} = page(() => ({ok: true, json: async () => data}));
    await tick();
    assert.equal(calls[0].url, '/api/campaigns/7/foes-defeated');
    assert.equal(calls[0].options.cache, 'no-store');
    assert.equal(ids.foesView.hidden, false);
    assert.equal(ids.insightsStatus.textContent, '');
    assert.equal(ids.insightsCampaign.textContent, 'Ashen Vale');
    assert.deepEqual([ids.foesDefeated.textContent, ids.foesXp.textContent, ids.foesUnknown.textContent], ['3', '7,400', '1']);
    assert.equal(ids.foesKinds.textContent, '3 kinds of creature');
    const rows = ids.foesRows.children.map(row => row.children.map(cell => cell.textContent));
    assert.deepEqual(rows, [
        ['Ghoul', '5e.tools MM', '1', '200', '1', '200'],
        ['Ogre', '5e.tools MM', '10', '7,200 (lair)', '1', '7,200'],
        ['Hooded figure', 'no statblock', '–', 'unknown', '1', '–'],
    ]);
    const bars = ids.foesSessions.children;
    assert.equal(bars.length, 2);
    assert.equal(bars[1].children[1].style.vars['--share'], '1');
    assert.equal(bars[0].children[2].textContent, '200 XP · 1 foe');
    assert.equal(bars[1].children[2].textContent, '7,200 XP · 2 foes');
});

test('no foes yet, a refusal and a missing campaign are shown', async () => {
    const empty = page(() => ({ok: true, json: async () => ({...data, defeated: 0, xp: 0, xp_unknown: 0, kinds: 0,
        creatures: [], sessions: []})}));
    await tick();
    assert.equal(empty.ids.foesRows.children[0].children[0].textContent, 'No foes defeated yet.');
    assert.equal(empty.ids.foesSessions.children[0].textContent, 'No sessions yet.');
    const refused = page(() => ({ok: false, status: 403, json: async () => ({detail: 'This campaign is not assigned to you'})}));
    await tick();
    assert.equal(refused.ids.insightsStatus.textContent,
        'Campaign insights could not be loaded: This campaign is not assigned to you');
    assert.equal(refused.ids.foesView?.hidden ?? true, true);
    const none = page(() => assert.fail('no request'), '');
    await tick();
    assert.match(none.ids.insightsStatus.textContent, /No campaign chosen/);
    assert.equal(none.calls.length, 0);
});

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
